"""Shared helpers: HTTP session, findings, and post-performance analysis."""
from __future__ import annotations

import re
import statistics
import time
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import requests

UA = "BuyItSocialAudit/1.0 (+https://buyittradeit.com; self-audit of own accounts)"
TZ = ZoneInfo("America/New_York")
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2, "info": 3}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def set_timezone(name: str) -> None:
    global TZ
    TZ = ZoneInfo(name)


def session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    return s


def get(s: requests.Session, url: str, *, retries: int = 2, pause: float = 0.0, **kw):
    """GET with small retry/backoff. Returns Response (never raises on HTTP status)."""
    kw.setdefault("timeout", 25)
    last_exc = None
    for attempt in range(retries + 1):
        try:
            r = s.get(url, **kw)
            if r.status_code in (429, 502, 503, 504) and attempt < retries:
                wait = int(r.headers.get("Retry-After", "0") or 0) or (2 ** attempt * 3)
                time.sleep(min(wait, 30))
                continue
            if pause:
                time.sleep(pause)
            return r
        except requests.RequestException as e:  # network hiccup
            last_exc = e
            time.sleep(2 ** attempt)
    raise last_exc  # type: ignore[misc]


@dataclass
class Finding:
    severity: str          # high | medium | low | info
    title: str             # short problem statement
    fix: str               # what to do about it
    detail: str = ""       # numbers / examples
    platform: str = ""


@dataclass
class Result:
    platform: str
    status: str = "ok"                 # ok | skipped | error
    note: str = ""                     # why skipped / error text
    profile: dict = field(default_factory=dict)
    stats: dict = field(default_factory=dict)
    findings: list = field(default_factory=list)
    top_posts: list = field(default_factory=list)

    def add(self, severity, title, fix, detail=""):
        self.findings.append(Finding(severity, title, fix, detail, self.platform))

    def to_dict(self):
        d = asdict(self)
        return d


def skipped(platform: str, note: str) -> Result:
    return Result(platform=platform, status="skipped", note=note)


URL_RE = re.compile(r"https?://[^\s)\"'<>]+", re.I)


def has_link(text: str | None) -> bool:
    return bool(text and URL_RE.search(text))


def own_link(text: str | None, own_domains: list[str]) -> bool:
    t = (text or "").lower()
    return any(d in t for d in own_domains)


def parse_dt(value) -> datetime | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    v = str(value).strip().replace("Z", "+00:00")
    for fmt in (None, "%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S %Z"):
        try:
            dt = datetime.fromisoformat(v) if fmt is None else datetime.strptime(str(value).strip(), fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue
    return None


def analyze_posts(res: Result, posts: list[dict], metric: str, label: str, *,
                  url_key: str = "url", title_key: str = "title", followers: int | None = None) -> None:
    """Generic performance analysis.

    Each post dict should carry: created (datetime), <metric> (number),
    optional has_link (bool), hashtags (int), url, title.
    Adds stats, top posts and findings to res.
    """
    posts = [p for p in posts if p.get("created") is not None and p.get(metric) is not None]
    if not posts:
        res.stats["posts_analyzed"] = 0
        return
    vals = [float(p[metric]) for p in posts]
    now = datetime.now(timezone.utc)
    newest = max(p["created"] for p in posts)
    oldest = min(p["created"] for p in posts)
    span_weeks = max((newest - oldest).days / 7, 1)
    days_since = (now - newest).days
    median = statistics.median(vals)

    res.stats.update({
        "posts_analyzed": len(posts),
        f"avg_{label}": round(statistics.mean(vals), 1),
        f"median_{label}": round(median, 1),
        f"total_{label}": int(sum(vals)),
        "posts_per_week": round(len(posts) / span_weeks, 1),
        "days_since_last_post": days_since,
        "zero_" + label + "_posts": sum(1 for v in vals if v == 0),
    })

    ranked = sorted(posts, key=lambda p: p[metric], reverse=True)
    res.top_posts = [{"title": (p.get(title_key) or "")[:100], "url": p.get(url_key, ""),
                      label: p[metric], "date": p["created"].astimezone(TZ).strftime("%Y-%m-%d")}
                     for p in ranked[:5]]

    # Outliers: posts that did 3x the median — study what they share
    if median > 0:
        hits = [p for p in posts if p[metric] >= 3 * median]
        if hits:
            res.stats["breakout_posts"] = len(hits)

    if days_since > 30:
        res.add("high", f"No new posts in {days_since} days",
                "Algorithms push active accounts. Even 1-2 posts a week keeps the account in rotation.")
    elif days_since > 10:
        res.add("medium", f"Last post was {days_since} days ago",
                "Keep a steady rhythm; a gap this long resets momentum.")

    zero_share = res.stats["zero_" + label + "_posts"] / len(posts)
    if len(posts) >= 10 and zero_share >= 0.4 and followers is not None and followers < 200:
        res.add("medium", f"{zero_share:.0%} of posts got 0 {label} (small audience: {followers} followers)",
                "Not a penalty — just a small reach. Grow it: reply to bigger accounts in your niche, use 2-4 hashtags, "
                "post at your best hour (below), and follow/engage with people who post about the same topics.")
    elif len(posts) >= 10 and zero_share >= 0.4:
        res.add("high", f"{zero_share:.0%} of posts got 0 {label}",
                "Posts are not being shown to anyone. Check for labels/flags on the account, "
                "and test posts without links, with an image, at a different time of day.")

    # Link vs no-link
    with_l = [float(p[metric]) for p in posts if p.get("has_link")]
    without = [float(p[metric]) for p in posts if p.get("has_link") is False]
    if len(with_l) >= 3 and len(without) >= 3:
        a, b = statistics.mean(with_l), statistics.mean(without)
        res.stats[f"avg_{label}_with_link"] = round(a, 1)
        res.stats[f"avg_{label}_no_link"] = round(b, 1)
        if b > 0 and a < 0.6 * b:
            res.add("medium", f"Posts with links get {a / b:.0%} of the {label} of posts without",
                    "Post the hook without a link and put the link in a reply or in your bio/pinned post.",
                    f"{len(with_l)} link posts avg {a:.1f} vs {len(without)} no-link posts avg {b:.1f}")
        if len(with_l) / (len(with_l) + len(without)) > 0.7:
            res.add("low", "Over 70% of posts are link posts",
                    "Mix in value posts (tips, charts, clips) so the feed doesn't read as ads.")

    # Hashtags
    tagged = [float(p[metric]) for p in posts if p.get("hashtags", 0) > 0]
    untagged = [float(p[metric]) for p in posts if "hashtags" in p and p.get("hashtags", 0) == 0]
    if len(tagged) >= 3 and len(untagged) >= 3:
        res.stats[f"avg_{label}_hashtags"] = round(statistics.mean(tagged), 1)
        res.stats[f"avg_{label}_no_hashtags"] = round(statistics.mean(untagged), 1)

    # Best weekday / hour (local time)
    by_day, by_hour = defaultdict(list), defaultdict(list)
    for p in posts:
        lt = p["created"].astimezone(TZ)
        by_day[WEEKDAYS[lt.weekday()]].append(float(p[metric]))
        by_hour[lt.hour].append(float(p[metric]))
    day_avgs = {d: statistics.mean(v) for d, v in by_day.items() if len(v) >= 2}
    hour_avgs = {h: statistics.mean(v) for h, v in by_hour.items() if len(v) >= 2}
    if day_avgs:
        best = max(day_avgs, key=day_avgs.get)
        res.stats["best_weekday"] = f"{best} (avg {day_avgs[best]:.1f})"
    if hour_avgs:
        best_h = max(hour_avgs, key=hour_avgs.get)
        res.stats["best_hour_local"] = f"{best_h:02d}:00 (avg {hour_avgs[best_h]:.1f})"


def sort_findings(findings: list[Finding]) -> list[Finding]:
    return sorted(findings, key=lambda f: SEVERITY_ORDER.get(f.severity, 9))
