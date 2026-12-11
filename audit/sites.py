"""Website crawler: the same view Google, Bing and link-preview bots get of your pages."""
from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict, deque
from urllib.parse import urljoin, urlparse, urldefrag

from bs4 import BeautifulSoup

from .common import Result, get, session

SHARE_MARKERS = ("twitter.com/intent", "x.com/intent", "bsky.app/intent", "facebook.com/sharer",
                 "pinterest.com/pin/create", "threads.net/intent", "navigator.share")
AFFILIATE_HOSTS = ("amazon.com", "amzn.to", "impact.com", "sjv.io", "pxf.io", "kraken.com",
                   "tradingview.com", "payhip.com", "gumroad.com", "ko-fi.com", "awin1.com",
                   "dpbolvw.net", "anrdoezrs.net", "jdoqocy.com", "tkqlhce.com", "kqzyfj.com")
SKIP_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".zip", ".mp4", ".mp3",
            ".css", ".js", ".ico", ".stl", ".json", ".xml", ".txt", ".woff", ".woff2")


def _norm(url: str) -> str:
    url, _ = urldefrag(url)
    p = urlparse(url)
    path = p.path or "/"
    return f"{p.scheme}://{p.netloc.lower()}{path}" + (f"?{p.query}" if p.query else "")


def _sitemap_urls(s, base: str, robots_txt: str) -> list[str]:
    maps = [l.split(":", 1)[1].strip() for l in robots_txt.splitlines()
            if l.lower().startswith("sitemap:")] or [urljoin(base, "/sitemap.xml")]
    out, seen = [], set()
    queue = deque(maps)
    while queue and len(seen) < 20:
        sm = queue.popleft()
        if sm in seen:
            continue
        seen.add(sm)
        try:
            r = get(s, sm)
            if r.status_code != 200:
                continue
            root = ET.fromstring(r.content)
        except Exception:
            continue
        for el in root.iter():
            if el.tag.endswith("loc") and el.text:
                loc = el.text.strip()
                (queue.append(loc) if root.tag.endswith("sitemapindex") else out.append(loc))
    return out


RETIRED: tuple = ()


def audit_site(cfg: dict) -> Result:
    base = cfg["url"].rstrip("/")
    host = urlparse(base).netloc.lower()
    bare = host.removeprefix("www.")
    res = Result(platform=f"Site: {bare}")
    rules = cfg.get("rules", {}) or {}
    max_pages = int(cfg.get("max_pages", 200))
    s = session()
    global RETIRED
    RETIRED = tuple(d.lower() for d in cfg.get("retired_domains", []))

    # robots + sitemap
    robots = ""
    try:
        rr = get(s, base + "/robots.txt")
        robots = rr.text if rr.status_code == 200 else ""
    except Exception:
        pass
    if not robots:
        res.add("low", "No robots.txt", "Add a robots.txt with a `Sitemap: https://%s/sitemap.xml` line." % bare)
    elif "disallow: /\n" in robots.lower().replace("\r", "") + "\n":
        res.add("high", "robots.txt blocks the whole site",
                "Remove `Disallow: /` — search engines are told not to crawl anything.")
    sm_urls = [u for u in _sitemap_urls(s, base, robots) if bare in urlparse(u).netloc.lower()]
    res.stats["sitemap_urls"] = len(sm_urls)
    if not sm_urls:
        res.add("medium", "No sitemap.xml found",
                "Publish a sitemap and submit it in Google Search Console and Bing Webmaster Tools "
                "so new tools/products get indexed fast.")

    # crawl
    queue = deque([_norm(base + "/")] + [_norm(u) for u in sm_urls])
    seen: set[str] = set()
    pages: dict[str, dict] = {}
    inbound = Counter()
    broken: dict[str, list[str]] = defaultdict(list)
    blocked = 0
    while queue and len(pages) < max_pages:
        url = queue.popleft()
        if url in seen:
            continue
        seen.add(url)
        if urlparse(url).path.lower().endswith(SKIP_EXT) or "/cdn-cgi/" in url:
            continue
        try:
            t0 = time.time()
            r = get(s, url, allow_redirects=True)
            elapsed = time.time() - t0
        except Exception as e:
            broken[url].append(f"error: {e.__class__.__name__}")
            continue
        time.sleep(0.25)  # be polite to your own host
        if r.status_code in (403, 429, 503) and "cf-" in " ".join(r.headers.keys()).lower():
            blocked += 1
        if r.status_code >= 400:
            broken[url].append(str(r.status_code))
            continue
        if "text/html" not in r.headers.get("Content-Type", ""):
            continue
        page = _check_page(r.url, r.text, r.headers, elapsed, bare)
        pages[_norm(r.url)] = page
        for link in page.pop("_internal_links"):
            inbound[link] += 1
            if link not in seen:
                queue.append(link)

    # Share buttons are often injected by a shared .js file: check those scripts once.
    script_has_share: dict[str, bool] = {}
    for p in pages.values():
        if p["share"]:
            continue
        for src in p["scripts"]:
            if src not in script_has_share:
                try:
                    sr = get(s, src)
                    script_has_share[src] = sr.status_code == 200 and any(m in sr.text.lower() for m in SHARE_MARKERS + ("intent/compose", "share"))
                except Exception:
                    script_has_share[src] = False
            if script_has_share[src]:
                p["share"] = True
                break

    res.stats["pages_crawled"] = len(pages)
    if blocked:
        res.add("high", f"{blocked} pages blocked by Cloudflare bot protection",
                "If search bots get the same challenge, pages won't index. In Cloudflare, make sure "
                "'Bot Fight Mode' isn't challenging verified bots.")
    if not pages:
        res.status = "error"
        res.note = "Could not crawl any HTML pages."
        return res

    # Aggregate issues across pages
    def group(key):
        return [u for u, p in pages.items() if p.get(key)]

    def ex(urls, n=4):
        paths = list(dict.fromkeys((urlparse(u).path or "/").rstrip("/") or "/" for u in urls))
        return ", ".join(paths[:n]) + (" …" if len(paths) > n else "")

    checks = [
        ("no_title", "high", "pages with no <title>", "Every page needs a unique title (50-60 chars) with the tool/product name first."),
        ("no_desc", "high", "pages with no meta description", "Add a 140-160 char description; it is the snippet people see in Google."),
        ("no_og_image", "high", "pages with no og:image (bare links when shared)",
         "Add <meta property=\"og:image\"> (1200x630). Without it, links posted to X, Bluesky, Pinterest, Discord show no picture and get far fewer clicks."),
        ("no_og_title", "medium", "pages missing og:title / og:description", "Add og:title and og:description so share cards have text."),
        ("no_twitter_card", "low", "pages missing twitter:card", "Add <meta name=\"twitter:card\" content=\"summary_large_image\"> for big preview cards on X."),
        ("noindex", "high", "pages set to noindex", "Remove the noindex meta/header unless you truly want them hidden from Google."),
        ("no_canonical", "low", "pages without a canonical URL", "Add <link rel=\"canonical\"> to avoid duplicate-page splits (www vs non-www, trailing slashes)."),
        ("h1_issue", "medium", "pages with zero or multiple <h1>", "Use exactly one H1 per page with the main keyword."),
        ("title_len", "low", "titles shorter than 20 or longer than 65 chars", "Keep titles 30-60 characters so Google doesn't cut them off."),
        ("desc_len", "low", "descriptions shorter than 70 or longer than 170 chars", "Aim for 140-160 characters."),
        ("thin", "medium", "thin pages (under 150 words of text)",
         "Add a short how-to, FAQ, or use cases. Search engines rank pages that explain what the tool does."),
        ("no_alt", "low", "pages with images missing alt text", "Describe images in alt text — helps image search and accessibility."),
        ("slow", "medium", "pages slower than 2.5s to respond", "Compress images, lazy-load embeds, trim big inline scripts."),
        ("no_viewport", "medium", "pages missing a mobile viewport tag", "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">."),
        ("amazon_untagged", "high", "pages with Amazon links missing your tag= (no commission)",
         "Every Amazon link needs ?tag=<your-tracking-id>, otherwise clicks earn nothing."),
        ("aff_no_rel", "low", "pages with affiliate links lacking rel=\"sponsored\" or nofollow",
         "Add rel=\"sponsored noopener\" to affiliate links; Google asks for it and it protects rankings."),
        ("no_schema", "low", "pages with no structured data (JSON-LD)",
         "Add Product / SoftwareApplication JSON-LD so Google can show price and rating rich results."),
    ]
    for key, sev, label, fix in checks:
        hit = group(key)
        if hit:
            share = len(hit) / len(pages)
            sev2 = sev if share >= 0.2 or sev == "high" else "low"
            res.add(sev2, f"{len(hit)} of {len(pages)} {label}", fix, "e.g. " + ex(hit))

    if rules.get("kofi"):
        miss = [u for u, p in pages.items() if not p["kofi"]]
        if miss:
            res.add("medium", f"{len(miss)} pages missing the Ko-fi footer (your site rule)",
                    "Add the amber 'Support me on Ko-fi' footer.", "e.g. " + ex(miss))
    if rules.get("share_buttons"):
        miss = [u for u, p in pages.items() if not p["share"]]
        if miss:
            res.add("low", f"{len(miss)} pages without share buttons (your site rule)",
                    "Add the share row (X, Bluesky, Facebook, Threads, Pinterest, Copy link).", "e.g. " + ex(miss))
    if rules.get("amazon_links"):
        skip_paths = tuple(rules.get("amazon_skip_paths", ["/"]))
        miss = [u for u, p in pages.items() if not p["amazon"] and (urlparse(u).path or "/") not in skip_paths]
        if miss:
            res.add("medium", f"{len(miss)} pages with no Amazon link (your 1-3 per page rule)",
                    "Add 1-3 relevant Amazon picks using the section's tracking ID.", "e.g. " + ex(miss))

    dead = {u: p["retired"] for u, p in pages.items() if p.get("retired")}
    if dead:
        n_links = sum(len(v) for v in dead.values())
        res.add("high", f"{len(dead)} pages still use the closed store ({n_links} links or images)",
                "Re-point buy buttons to Payhip/TpT, move store-hosted images into the site, and remove store "
                "cross-links before the store shuts down.",
                "e.g. " + ex(list(dead)))
        res.stats["closed_store_links"] = n_links

    # duplicates
    for key, label in (("title", "title"), ("desc", "meta description")):
        c = Counter(p[key] for p in pages.values() if p.get(key))
        dups = {k: v for k, v in c.items() if v > 1}
        if dups:
            n = sum(dups.values())
            sample = next(iter(dups))
            res.add("medium", f"{n} pages share a duplicate {label}",
                    f"Give each page its own {label} so they don't compete with each other.",
                    f"e.g. \"{sample[:70]}\" used {dups[sample]}x")

    # orphan pages (in sitemap but never linked)
    sm_set = {_norm(u) for u in sm_urls}
    orphans = [u for u in sm_set if u in pages and inbound[u] == 0 and u != _norm(base + "/")]
    if orphans:
        res.add("medium", f"{len(orphans)} pages in the sitemap that no other page links to",
                "Link them from the home page or a section page — unlinked pages get crawled rarely and rank poorly.",
                "e.g. " + ex(orphans))
    if broken:
        bl = list(broken)
        res.add("high", f"{len(broken)} broken URLs (4xx/5xx)",
                "Fix or redirect them; broken links waste crawl budget and lose visitors.",
                "e.g. " + "; ".join(f"{urlparse(u).path} → {broken[u][0]}" for u in bl[:5]))

    home = pages.get(_norm(base + "/"), {})
    res.profile = {"home_title": home.get("title", ""), "home_description": home.get("desc", ""),
                   "home_og_image": home.get("og_image", "")}
    res.top_posts = [{"title": urlparse(u).path or "/", "url": u, "inbound_links": n}
                     for u, n in inbound.most_common(5) if u in pages]
    res.stats["avg_words_per_page"] = round(sum(p["words"] for p in pages.values()) / len(pages))
    res.stats["avg_response_s"] = round(sum(p["elapsed"] for p in pages.values()) / len(pages), 2)
    return res


def _check_page(url: str, html: str, headers, elapsed: float, bare: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    def meta(attr, name):
        tag = soup.find("meta", attrs={attr: name})
        return (tag.get("content") or "").strip() if tag else ""

    title = (soup.title.string or "").strip() if soup.title and soup.title.string else ""
    desc = meta("name", "description")
    robots_meta = (meta("name", "robots") + " " + headers.get("X-Robots-Tag", "")).lower()
    h1s = soup.find_all("h1")
    imgs = soup.find_all("img")
    lower = html.lower()

    internal, amazon_untagged, aff_no_rel, has_amazon = [], False, False, False
    retired_hits = []
    for a in soup.find_all("a", href=True):
        href = urljoin(url, a["href"].strip())
        p = urlparse(href)
        if p.scheme not in ("http", "https"):
            continue
        h = p.netloc.lower().removeprefix("www.")
        if any(r in h for r in RETIRED):
            retired_hits.append(href)
        if h == bare:
            internal.append(_norm(href))
            continue
        if "amazon." in h or h == "amzn.to":
            has_amazon = True
            if h != "amzn.to" and "tag=" not in p.query:
                amazon_untagged = True
        if any(x in h for x in AFFILIATE_HOSTS) and "ko-fi.com" not in h:
            rel = " ".join(a.get("rel", [])).lower()
            if "sponsored" not in rel and "nofollow" not in rel:
                aff_no_rel = True

    for im in soup.find_all(["img", "source"]):
        src = " ".join(filter(None, [im.get("src"), im.get("srcset")]))
        if any(r in src.lower() for r in RETIRED):
            retired_hits.append(src.split()[0])

    for s in soup(["script", "style", "noscript"]):
        s.decompose()
    words = len(soup.get_text(" ", strip=True).split())

    return {
        "title": title, "desc": desc, "og_image": meta("property", "og:image"),
        "no_title": not title, "no_desc": not desc,
        "no_og_image": not meta("property", "og:image"),
        "no_og_title": not (meta("property", "og:title") and meta("property", "og:description")),
        "no_twitter_card": not meta("name", "twitter:card"),
        "noindex": "noindex" in robots_meta,
        "no_canonical": 'rel="canonical"' not in lower and "rel='canonical'" not in lower and "rel=canonical" not in lower,
        "h1_issue": len(h1s) != 1,
        "title_len": bool(title) and not (20 <= len(title) <= 65),
        "desc_len": bool(desc) and not (70 <= len(desc) <= 170),
        "thin": words < 150,
        "words": words,
        "no_alt": any(not (i.get("alt") or "").strip() for i in imgs),
        "slow": elapsed > 2.5, "elapsed": elapsed,
        "no_viewport": 'name="viewport"' not in lower,
        "no_schema": "application/ld+json" not in lower,
        "amazon_untagged": amazon_untagged, "aff_no_rel": aff_no_rel,
        "kofi": "ko-fi.com" in lower, "share": any(m in lower for m in SHARE_MARKERS),
        "amazon": has_amazon,
        "retired": retired_hits,
        "scripts": list(dict.fromkeys(
            urljoin(url, t["src"]) for t in BeautifulSoup(html, "html.parser").find_all("script", src=True)
            if urlparse(urljoin(url, t["src"])).netloc.lower().removeprefix("www.") == bare))[:10],
        "_internal_links": list(dict.fromkeys(internal)),
    }
