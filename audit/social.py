"""Social platforms: Bluesky, Mastodon, Reddit, Tumblr, Pinterest, Threads, X."""
from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET

from .common import Result, analyze_posts, get, has_link, own_link, parse_dt, session, skipped

TAG_RE = re.compile(r"(?:^|\s)#\w+")


# ---------------------------------------------------------------- Bluesky (public AppView, no key)
def bluesky(cfg: dict, own: list[str]) -> Result:
    h = cfg.get("handle")
    if not h:
        return skipped("Bluesky", "No handle in config.yml")
    s, api = session(), "https://public.api.bsky.app/xrpc"
    res = Result("Bluesky")
    p = get(s, f"{api}/app.bsky.actor.getProfile", params={"actor": h}).json()
    if "error" in p:
        res.status, res.note = "error", p.get("message", p["error"])
        return res
    res.profile = {"handle": p.get("handle"), "followers": p.get("followersCount"),
                   "following": p.get("followsCount"), "posts": p.get("postsCount")}
    labels = [l.get("val") for l in p.get("labels", []) if not str(l.get("val", "")).startswith("!no-unauth")]
    if labels:
        res.add("high", f"Moderation labels on your profile: {', '.join(labels)}",
                "Labels hide or blur you for many users. Appeal in Settings → Moderation → 'Your labels' (or via the labeler's profile).")
    if p.get("labels") and any(l.get("val") == "!no-unauthenticated" for l in p["labels"]):
        res.add("medium", "Profile hidden from logged-out visitors",
                "Settings → Moderation → turn off 'Discourage apps from showing my account to logged-out users' so links to you work for everyone.")
    if not p.get("description"):
        res.add("medium", "Empty Bluesky bio", "Add a bio with what you post plus your site.")
    elif not own_link(p.get("description"), own):
        res.add("low", "Bluesky bio doesn't mention your sites", "Add buyittradeit.com / buyitprintables.com to the bio.")
    if not p.get("banner"):
        res.add("low", "No Bluesky banner image", "Add a banner — profiles without one look inactive.")
    if not p.get("pinnedPost"):
        res.add("low", "No pinned post", "Pin your best intro post with your main link.")
    if h.endswith(".bsky.social") and own:
        res.add("info", "Using a .bsky.social handle",
                f"You can switch your handle to your own domain (e.g. @{own[0]}) — a free verified-looking handle that also links your site.")

    posts, cursor, flagged, no_alt, card_no_thumb = [], None, [], 0, 0
    for _ in range(int(cfg.get("max_pages", 4))):
        params = {"actor": h, "limit": 100, "filter": "posts_no_replies"}
        if cursor:
            params["cursor"] = cursor
        f = get(s, f"{api}/app.bsky.feed.getAuthorFeed", params=params).json()
        for item in f.get("feed", []):
            if item.get("reason"):  # repost by you
                continue
            post = item["post"]
            rec = post.get("record", {})
            text = rec.get("text", "")
            emb = post.get("embed", {}) or {}
            etype = emb.get("$type", "")
            link = has_link(text) or "external" in etype
            if "external" in etype and not emb.get("external", {}).get("thumb"):
                card_no_thumb += 1
            for img in emb.get("images", []) or []:
                if not img.get("alt"):
                    no_alt += 1
            if post.get("labels"):
                flagged.append(text[:60])
            eng = post.get("likeCount", 0) + post.get("repostCount", 0) + post.get("replyCount", 0) + post.get("quoteCount", 0)
            rkey = post["uri"].rsplit("/", 1)[-1]
            posts.append({"created": parse_dt(rec.get("createdAt")), "engagement": eng, "title": text,
                          "url": f"https://bsky.app/profile/{p.get('handle')}/post/{rkey}",
                          "has_link": link, "hashtags": len(TAG_RE.findall(text))})
        cursor = f.get("cursor")
        if not cursor:
            break
    if flagged:
        res.add("high", f"{len(flagged)} posts carry moderation labels", "Check those posts and appeal if wrong.",
                "e.g. " + "; ".join(flagged[:3]))
    if card_no_thumb:
        res.add("medium", f"{card_no_thumb} link posts show a card with no image",
                "Your page is missing og:image (see the Site section) or the card was attached before it loaded.")
    if no_alt:
        res.add("low", f"{no_alt} images posted without alt text", "Add alt text — Bluesky users and feeds favor it.")
    analyze_posts(res, posts, "engagement", "engagement", followers=p.get("followersCount"))
    return res


# ---------------------------------------------------------------- Mastodon (public API, no key)
def mastodon(cfg: dict, own: list[str]) -> Result:
    inst, user = cfg.get("instance"), cfg.get("username")
    if not (inst and user):
        return skipped("Mastodon", "No instance/username in config.yml")
    s, api = session(), f"https://{inst}/api/v1"
    res = Result("Mastodon")
    a = get(s, f"{api}/accounts/lookup", params={"acct": user}).json()
    if "error" in a:
        res.status, res.note = "error", a["error"]
        return res
    res.profile = {"acct": f"@{a.get('acct')}@{inst}", "followers": a.get("followers_count"),
                   "following": a.get("following_count"), "posts": a.get("statuses_count"), "bot": a.get("bot")}
    if a.get("discoverable") is False:
        res.add("high", "Account is not discoverable",
                "Preferences → Public profile → Privacy and reach: turn ON 'Feature profile and posts in discovery algorithms'.")
    if a.get("indexable") is False:
        res.add("medium", "Posts are excluded from search",
                "Preferences → Public profile → Privacy and reach: turn ON 'Include public posts in search results'.")
    if a.get("noindex"):
        res.add("low", "Profile asks search engines not to index it",
                "Turn off 'Opt-out of search engine indexing' so Google can find your Mastodon profile.")
    if a.get("bot"):
        res.add("info", "Account is flagged as an automated (bot) account",
                "Correct and honest for scheduled posting; some users filter bots. Keep it if posting is automated.")
    if "missing" in (a.get("avatar") or ""):
        res.add("medium", "Default Mastodon avatar", "Upload your brand avatar.")
    if "missing" in (a.get("header") or ""):
        res.add("low", "No header image", "Upload a header banner.")
    fields = a.get("fields", [])
    if not any(own_link(f.get("value"), own) for f in fields):
        res.add("medium", "No website in profile fields", "Add a profile field 'Website' → https://buyittradeit.com.")
    elif not any(f.get("verified_at") for f in fields):
        res.add("low", "Website link isn't verified (no green check)",
                f"Add <a rel=\"me\" href=\"https://{inst}/@{user}\">Mastodon</a> to your site's footer, then re-save the profile field.")
    if not a.get("note"):
        res.add("medium", "Empty Mastodon bio", "Add a bio with hashtags people follow (#trading #futures #stocks).")

    posts, max_id, unlisted, no_alt, sensitive, no_lang = [], None, 0, 0, 0, 0
    for _ in range(int(cfg.get("max_pages", 5))):
        params = {"limit": 40, "exclude_replies": "true", "exclude_reblogs": "true"}
        if max_id:
            params["max_id"] = max_id
        batch = get(s, f"{api}/accounts/{a['id']}/statuses", params=params).json()
        if not isinstance(batch, list) or not batch:
            break
        for st in batch:
            if st.get("visibility") == "unlisted":
                unlisted += 1
            if st.get("sensitive"):
                sensitive += 1
            if not st.get("language"):
                no_lang += 1
            no_alt += sum(1 for m in st.get("media_attachments", []) if not m.get("description"))
            text = re.sub(r"<[^>]+>", " ", st.get("content", ""))
            eng = st.get("favourites_count", 0) + st.get("reblogs_count", 0) + st.get("replies_count", 0)
            posts.append({"created": parse_dt(st.get("created_at")), "engagement": eng, "title": text.strip(),
                          "url": st.get("url"), "has_link": bool(st.get("card")) or has_link(text),
                          "hashtags": len(st.get("tags", []))})
        max_id = batch[-1]["id"]
    n = max(len(posts), 1)
    if unlisted:
        res.add("high" if unlisted / n > 0.3 else "medium", f"{unlisted} of {n} posts are Unlisted",
                "Unlisted posts never appear in hashtag feeds or public timelines. Set default visibility to Public "
                "(Preferences → Other → Posting defaults) and in the scheduler.")
    if sensitive:
        res.add("medium", f"{sensitive} posts marked sensitive/CW", "Drop the content warning on normal posts; it hides them behind a click.")
    if no_alt:
        res.add("medium", f"{no_alt} images without alt text",
                "Mastodon culture strongly favors alt text; many users won't boost images without it.")
    tagged = sum(1 for p in posts if p["hashtags"])
    if posts and tagged / n < 0.5:
        res.add("medium", f"Only {tagged} of {n} posts use hashtags",
                "Mastodon has no algorithm — hashtags are how strangers find you. Use 2-4 per post.")
    if no_lang and no_lang / n > 0.3:
        res.add("low", f"{no_lang} posts have no language set", "Set posting language to English so language-filtered feeds include you.")
    analyze_posts(res, posts, "engagement", "engagement", followers=a.get("followers_count"))
    return res


# ---------------------------------------------------------------- Reddit (official OAuth app-only)
def reddit(cfg: dict, own: list[str]) -> Result:
    user = cfg.get("username")
    if not user:
        return skipped("Reddit", "No username in config.yml")
    cid, sec = os.getenv("REDDIT_CLIENT_ID"), os.getenv("REDDIT_CLIENT_SECRET")
    if not (cid and sec):
        return skipped("Reddit", "Add REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET secrets (reddit.com/prefs/apps → 'script' app).")
    s = session()
    s.headers["User-Agent"] = f"script:buyit-social-audit:v1.0 (by /u/{user})"
    tok = s.post("https://www.reddit.com/api/v1/access_token", auth=(cid, sec),
                 data={"grant_type": "client_credentials"}, timeout=20).json()
    s.headers["Authorization"] = f"Bearer {tok.get('access_token', '')}"
    api = "https://oauth.reddit.com"
    res = Result("Reddit")
    ar = get(s, f"{api}/user/{user}/about")
    if ar.status_code == 404:
        res.add("high", "Profile returns 404 — possible shadowban or suspension",
                "Log in and visit reddit.com/appeals, or message the Reddit admins.")
        res.status = "ok"
        return res
    a = ar.json().get("data", {})
    res.profile = {"name": a.get("name"), "link_karma": a.get("link_karma"), "comment_karma": a.get("comment_karma"),
                   "account_age_days": None}
    created = parse_dt(a.get("created_utc"))
    if created:
        from datetime import datetime, timezone
        res.profile["account_age_days"] = (datetime.now(timezone.utc) - created).days
    if a.get("is_suspended"):
        res.add("high", "Account is suspended", "Appeal at reddit.com/appeals.")
    if (a.get("subreddit") or {}).get("over_18"):
        res.add("high", "Profile is marked NSFW", "User settings → Profile → turn off 'NSFW' so posts aren't hidden.")
    posts, removed, own_dom, subs = [], [], 0, {}
    after = None
    for _ in range(3):
        params = {"limit": 100, "sort": "new"}
        if after:
            params["after"] = after
        d = get(s, f"{api}/user/{user}/submitted", params=params).json().get("data", {})
        for c in d.get("children", []):
            p = c["data"]
            if p.get("removed_by_category") or p.get("selftext") == "[removed]":
                removed.append(f"r/{p['subreddit']}: {p['title'][:40]}")
            target = (p.get("url") or "") + " " + (p.get("selftext") or "")
            if own_link(target, own):
                own_dom += 1
            subs.setdefault(p["subreddit"], []).append(p.get("score", 0))
            posts.append({"created": parse_dt(p.get("created_utc")), "score": p.get("score", 0),
                          "title": p.get("title"), "url": "https://reddit.com" + p.get("permalink", ""),
                          "has_link": not p.get("is_self")})
        after = d.get("after")
        if not after:
            break
    n = max(len(posts), 1)
    if removed:
        res.add("high", f"{len(removed)} of {n} posts were removed by mods/filters",
                "Read each sub's rules before posting; many ban self-promo or need account age/karma.", "e.g. " + "; ".join(removed[:4]))
    if posts and own_dom / n > 0.1:
        res.add("high", f"{own_dom / n:.0%} of your posts link to your own sites",
                "Reddit's self-promotion guideline is about 10%. Above that, posts get filtered and the account can be flagged as spam. "
                "Post helpful content and comments; link only when asked.")
    if subs:
        best = sorted(((sum(v) / len(v), k, len(v)) for k, v in subs.items() if len(v) >= 2), reverse=True)[:3]
        if best:
            res.stats["best_subreddits"] = ", ".join(f"r/{k} (avg {a_:.0f}, {n_} posts)" for a_, k, n_ in best)
    analyze_posts(res, posts, "score", "score")
    return res


# ---------------------------------------------------------------- Tumblr (official API key; RSS fallback)
def tumblr(cfg: dict, own: list[str]) -> Result:
    blog = cfg.get("blog")
    if not blog:
        return skipped("Tumblr", "No blog in config.yml")
    s, res = session(), Result("Tumblr")
    host = blog if "." in blog else f"{blog}.tumblr.com"
    key = os.getenv("TUMBLR_API_KEY")
    posts = []
    if key:
        info = get(s, f"https://api.tumblr.com/v2/blog/{host}/info", params={"api_key": key}).json()
        b = info.get("response", {}).get("blog", {})
        res.profile = {"name": b.get("name"), "posts": b.get("posts"), "title": b.get("title")}
        if b.get("is_nsfw") or b.get("is_adult"):
            res.add("high", "Blog is flagged mature/NSFW",
                    "Mature blogs are hidden from search and dashboards for most users. Turn off 'Mature' in blog settings or request a review.")
        if not b.get("description"):
            res.add("medium", "Empty Tumblr blog description", "Add a description with your site link.")
        for off in range(0, 200, 50):
            r = get(s, f"https://api.tumblr.com/v2/blog/{host}/posts",
                    params={"api_key": key, "limit": 50, "offset": off, "notes_info": "false"}).json()
            batch = r.get("response", {}).get("posts", [])
            for p in batch:
                posts.append({"created": parse_dt(p.get("timestamp")), "notes": p.get("note_count", 0),
                              "title": p.get("summary") or p.get("slug", ""), "url": p.get("post_url"),
                              "tags": p.get("tags", []), "hashtags": len(p.get("tags", [])),
                              "has_link": p.get("type") == "link" or has_link(p.get("summary"))})
            if len(batch) < 50:
                break
    else:
        r = get(s, f"https://{host}/rss")
        if r.status_code != 200:
            res.status, res.note = "error", f"RSS returned {r.status_code}; add TUMBLR_API_KEY for full data."
            return res
        root = ET.fromstring(r.content)
        for it in root.iter("item"):
            tags = [c.text for c in it.findall("category") if c.text]
            posts.append({"created": parse_dt(it.findtext("pubDate")), "title": it.findtext("title") or "",
                          "url": it.findtext("link"), "tags": tags})
        res.stats["note"] = "No TUMBLR_API_KEY: metadata from RSS only (no notes counts)."
    n = max(len(posts), 1)
    untagged = [p for p in posts if not p.get("tags")]
    few = [p for p in posts if 0 < len(p.get("tags", [])) < 5]
    if untagged:
        res.add("high" if len(untagged) / n > 0.3 else "medium", f"{len(untagged)} of {n} posts have no tags",
                "Tumblr search and discovery run almost entirely on tags. Use 5-15 per post; the first 5 matter most for search.")
    if few:
        res.add("low", f"{len(few)} posts use fewer than 5 tags", "Add more tags (topic, product type, audience).")
    if posts and "notes" in posts[0]:
        analyze_posts(res, posts, "notes", "notes")
    else:
        res.stats["posts_analyzed"] = len(posts)
    return res


# ---------------------------------------------------------------- Pinterest (public RSS)
def pinterest(cfg: dict, own: list[str]) -> Result:
    user = cfg.get("username")
    if not user:
        return skipped("Pinterest", "No username in config.yml")
    s, res = session(), Result("Pinterest")
    r = get(s, f"https://www.pinterest.com/{user}/feed.rss")
    if r.status_code != 200:
        res.status, res.note = "error", f"RSS feed returned {r.status_code}"
        return res
    root = ET.fromstring(r.content)
    pins = []
    for it in root.iter("item"):
        desc = re.sub(r"<[^>]+>", " ", it.findtext("description") or "").strip()
        pins.append({"title": it.findtext("title") or "", "desc": desc, "created": parse_dt(it.findtext("pubDate")),
                     "url": it.findtext("link")})
    res.stats["recent_pins_in_feed"] = len(pins)
    res.stats["note"] = "Pinterest RSS shows your latest ~25 pins (no view/save counts). Add an API token later for analytics."
    if pins:
        from datetime import datetime, timezone
        newest = max((p["created"] for p in pins if p["created"]), default=None)
        if newest:
            days = (datetime.now(timezone.utc) - newest).days
            res.stats["days_since_last_pin"] = days
            if days > 7:
                res.add("medium", f"No new pins in {days} days",
                        "Pinterest rewards fresh pins daily; schedule 3-5 a day (new products, seasonal printables).")
        short = [p for p in pins if len(p["desc"]) < 50]
        if short:
            res.add("medium", f"{len(short)} of {len(pins)} recent pins have short/empty descriptions",
                    "Pinterest is a search engine: write 1-2 keyword sentences (\"printable Christmas activity pack for kids\").")
        untitled = [p for p in pins if len(p["title"]) < 15]
        if untitled:
            res.add("low", f"{len(untitled)} pins with very short titles", "Use descriptive, keyword-first titles up to 100 chars.")
    else:
        res.add("high", "Pinterest feed is empty", "Your pins may be on boards set to secret, or the account has no public pins.")
    res.top_posts = [{"title": p["title"][:80], "url": p["url"],
                      "date": p["created"].strftime("%Y-%m-%d") if p["created"] else ""} for p in pins[:5]]
    return res


# ---------------------------------------------------------------- Threads (official API, your own token)
def threads(cfg: dict, own: list[str]) -> Result:
    tok = os.getenv("THREADS_ACCESS_TOKEN")
    if not tok:
        return skipped("Threads", "Add a THREADS_ACCESS_TOKEN secret (Meta developer app with threads_basic + threads_manage_insights).")
    s, api, res = session(), "https://graph.threads.net/v1.0", Result("Threads")
    me = get(s, f"{api}/me", params={"fields": "id,username,threads_biography", "access_token": tok}).json()
    if "error" in me:
        res.status, res.note = "error", me["error"].get("message", "")[:200]
        return res
    res.profile = {"username": me.get("username")}
    if not me.get("threads_biography"):
        res.add("medium", "Empty Threads bio", "Add a bio with your niche and link.")
    lst = get(s, f"{api}/me/threads", params={"fields": "id,text,timestamp,permalink,media_type", "limit": 100,
                                              "access_token": tok}).json().get("data", [])
    posts = []
    for t in lst[:100]:
        ins = get(s, f"{api}/{t['id']}/insights", params={"metric": "views,likes,replies,reposts,quotes",
                                                          "access_token": tok}).json().get("data", [])
        m = {d["name"]: (d.get("values") or [{}])[0].get("value", d.get("total_value", {}).get("value", 0)) for d in ins}
        posts.append({"created": parse_dt(t.get("timestamp")), "views": m.get("views", 0), "title": t.get("text", ""),
                      "url": t.get("permalink"), "has_link": has_link(t.get("text")),
                      "hashtags": len(TAG_RE.findall(t.get("text") or ""))})
    analyze_posts(res, posts, "views", "views")
    return res


# ---------------------------------------------------------------- X (official API v2; optional)
X_CHECKLIST = [
    "Settings → Privacy and safety → Your posts → UNcheck 'Mark media you post as having material that may be sensitive'.",
    "Open your profile in a private/incognito window — if it shows 'This account doesn't exist' or posts are missing, it's restricted.",
    "From another account, search `from:<handle>` under Latest — if nothing shows, you have a search ban.",
    "Check whether your replies are collapsed under 'Show more replies' on others' posts (reply deboost).",
    "Check Settings → Your account → Account information → 'Country' and 'Protected posts' (should be off).",
]


def x(cfg: dict, own: list[str]) -> Result:
    handles = cfg.get("handles") or []
    if not handles:
        return skipped("X", "No handles in config.yml")
    tok = os.getenv("X_BEARER_TOKEN")
    res = Result("X")
    res.stats["manual_checklist"] = X_CHECKLIST
    if not tok:
        res.status = "skipped"
        res.note = ("X has no free read access without an API token. Run the manual checklist in this section "
                    "(add an X_BEARER_TOKEN secret if you ever get API read access).")
        return res
    s = session()
    s.headers["Authorization"] = f"Bearer {tok}"
    r = get(s, "https://api.x.com/2/users/by", params={
        "usernames": ",".join(handles),
        "user.fields": "created_at,description,public_metrics,protected,verified_type,url,pinned_tweet_id,withheld"}).json()
    if "data" not in r:
        res.status, res.note = "error", str(r.get("title") or r.get("detail") or r)[:200]
        return res
    res.profile = {}
    posts = []
    for u in r["data"]:
        pm = u.get("public_metrics", {})
        res.profile[u["username"]] = {"followers": pm.get("followers_count"), "posts": pm.get("tweet_count"),
                                      "verified": u.get("verified_type", "none")}
        if u.get("withheld"):
            res.add("high", f"@{u['username']} is withheld in some countries", "Check X email notices; appeal in the Help Center.")
        if u.get("protected"):
            res.add("high", f"@{u['username']} posts are protected", "Turn off Protect your posts so anyone can see them.")
        if not u.get("pinned_tweet_id"):
            res.add("low", f"@{u['username']} has no pinned post", "Pin an intro post with your site link.")
        tw = get(s, f"https://api.x.com/2/users/{u['id']}/tweets", params={
            "max_results": 100, "exclude": "replies,retweets",
            "tweet.fields": "created_at,public_metrics,possibly_sensitive,entities"}).json()
        sens = 0
        for t in tw.get("data", []):
            m = t.get("public_metrics", {})
            sens += bool(t.get("possibly_sensitive"))
            posts.append({"created": parse_dt(t.get("created_at")), "views": m.get("impression_count", 0),
                          "title": f"@{u['username']}: {t.get('text', '')}",
                          "url": f"https://x.com/{u['username']}/status/{t['id']}",
                          "has_link": bool(t.get("entities", {}).get("urls")),
                          "hashtags": len(t.get("entities", {}).get("hashtags", []))})
        if sens:
            res.add("high", f"@{u['username']}: {sens} recent posts flagged possibly_sensitive",
                    "This hides them from logged-out users and search. Uncheck the sensitive-media setting (checklist item 1).")
    analyze_posts(res, posts, "views", "views")
    return res
