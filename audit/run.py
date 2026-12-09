"""Entry point: python -m audit.run  (reads config.yml, writes report/)."""
from __future__ import annotations

import csv
import json
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

import yaml

from . import common, social, sites, video
from .common import Result, sort_findings

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report"

PLATFORMS = [
    ("youtube", video.youtube), ("twitch", video.twitch), ("kick", video.kick),
    ("dailymotion", video.dailymotion), ("odysee", video.odysee),
    ("bluesky", social.bluesky), ("mastodon", social.mastodon), ("threads", social.threads),
    ("reddit", social.reddit), ("tumblr", social.tumblr), ("pinterest", social.pinterest),
    ("x", social.x),
]

FOLLOWER_KEYS = ("subscribers", "followers", "followers_total")


def _safe(name, fn, *args) -> Result:
    try:
        return fn(*args)
    except Exception as e:  # one platform failing must not kill the run
        traceback.print_exc()
        return Result(platform=name, status="error", note=f"{e.__class__.__name__}: {str(e)[:200]}")


def main(config_path: str = "config.yml") -> int:
    cfg = yaml.safe_load((ROOT / config_path).read_text()) or {}
    common.set_timezone(cfg.get("timezone", "America/New_York"))
    own = [d.lower() for d in cfg.get("own_domains", [])]
    only = set(filter(None, os.getenv("AUDIT_ONLY", "").split(",")))

    results: list[Result] = []
    for site in cfg.get("sites", []) or []:
        if only and "sites" not in only:
            break
        print(f"→ crawling {site['url']}", flush=True)
        results.append(_safe(site["url"], sites.audit_site, site))
    for key, fn in PLATFORMS:
        if only and key not in only:
            continue
        print(f"→ {key}", flush=True)
        results.append(_safe(key, fn, cfg.get(key) or {}, own))

    _cross_platform(results)
    OUT.mkdir(exist_ok=True)
    (OUT / "data").mkdir(exist_ok=True)
    stamp = datetime.now(common.TZ)
    data = {"generated": stamp.isoformat(), "results": [r.to_dict() for r in results]}
    (OUT / "data" / "latest.json").write_text(json.dumps(data, indent=2, default=str))
    _append_history(results, stamp)
    md = render(results, stamp)
    (OUT / "REPORT.md").write_text(md)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(md)
    print(f"✓ report written: {OUT / 'REPORT.md'}")
    return 0


def _cross_platform(results: list[Result]) -> None:
    ok = [r for r in results if r.status == "ok" and not r.platform.startswith("Site:")]
    stale = [r.platform for r in ok if (r.stats.get("days_since_last_post") or 0) > 30]
    if len(stale) >= 3:
        results.append(Result(platform="Cross-platform", findings=[common.Finding(
            "medium", f"{len(stale)} platforms inactive 30+ days: {', '.join(stale)}",
            "If you're keeping them all, put each on the Grokbot schedule at least weekly, or pin a "
            "'find me at buyittradeit.com' post so visitors aren't stranded.", platform="Cross-platform")]))


def _followers(r: Result):
    for k in FOLLOWER_KEYS:
        if isinstance(r.profile.get(k), (int, float)):
            return r.profile[k]
    if r.platform == "X" and r.profile:
        return sum(v.get("followers") or 0 for v in r.profile.values() if isinstance(v, dict))
    return None


def _append_history(results, stamp):
    path = OUT / "history.csv"
    new = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "platform", "status", "followers", "posts_analyzed", "avg_metric", "findings_high", "findings_total"])
        for r in results:
            avg = next((v for k, v in r.stats.items() if k.startswith("avg_") and not k.endswith(("_link", "_hashtags", "_shorts", "_long"))
                        and isinstance(v, (int, float))), "")
            w.writerow([stamp.strftime("%Y-%m-%d"), r.platform, r.status, _followers(r) if _followers(r) is not None else "",
                        r.stats.get("posts_analyzed", ""), avg,
                        sum(1 for f in r.findings if f.severity == "high"), len(r.findings)])


ICON = {"high": "🔴", "medium": "🟠", "low": "🟡", "info": "🔵"}


def render(results: list[Result], stamp) -> str:
    L = [f"# Social & Site Audit — {stamp.strftime('%b %d, %Y %I:%M %p %Z')}", ""]
    allf = sort_findings([f for r in results for f in r.findings])
    counts = {s: sum(1 for f in allf if f.severity == s) for s in ICON}
    L.append(f"**{counts['high']} high · {counts['medium']} medium · {counts['low']} low** priority fixes found "
             f"across {sum(1 for r in results if r.status == 'ok')} platforms.\n")

    L += ["## Overview", "", "| Platform | Status | Followers | Posts checked | Avg per post | Top issue |",
          "|---|---|---|---|---|---|"]
    for r in results:
        if r.platform == "Cross-platform":
            continue
        avg = next((f"{v} {k[4:]}" for k, v in r.stats.items() if k.startswith("avg_")
                    and not k.endswith(("_link", "_hashtags", "_shorts", "_long", "_page", "_s"))), "")
        top = sort_findings(r.findings)[0] if r.findings else None
        status = {"ok": "✅", "skipped": "⏭️ skipped", "error": "⚠️ error"}[r.status]
        fol = _followers(r)
        L.append(f"| {r.platform} | {status} | {fol if fol is not None else ''} | {r.stats.get('posts_analyzed', r.stats.get('pages_crawled', ''))} "
                 f"| {avg} | {(ICON[top.severity] + ' ' + top.title) if top else ''} |")

    L += ["", "## Fix these first", ""]
    picked, per = [], {}
    for f in allf:  # max 3 per platform so one site doesn't crowd out the rest
        if f.severity in ("high", "medium") and per.get(f.platform, 0) < 3:
            picked.append(f)
            per[f.platform] = per.get(f.platform, 0) + 1
    for i, f in enumerate(picked[:20], 1):
        L.append(f"{i}. {ICON[f.severity]} **{f.platform} — {f.title}**  \n   ↳ {f.fix}" + (f"  \n   _{f.detail}_" if f.detail else ""))
    if not any(f.severity in ("high", "medium") for f in allf):
        L.append("Nothing high or medium priority. 🎉")

    for r in results:
        L += ["", f"## {r.platform}", ""]
        if r.status != "ok":
            L.append(f"_{r.status}: {r.note}_")
        if r.profile:
            L.append("**Profile:** " + " · ".join(f"{k}: {v}" for k, v in r.profile.items() if v not in (None, "", [])))
            L.append("")
        stats = {k: v for k, v in r.stats.items() if k != "manual_checklist"}
        if stats:
            L.append("**Stats:** " + " · ".join(f"{k.replace('_', ' ')}: {v}" for k, v in stats.items()))
            L.append("")
        if r.stats.get("manual_checklist"):
            L.append("**Manual checklist (do these yourself, takes 5 minutes):**")
            L += [f"- [ ] {c}" for c in r.stats["manual_checklist"]]
            L.append("")
        for f in sort_findings(r.findings):
            L.append(f"- {ICON[f.severity]} **{f.title}** — {f.fix}" + (f" _({f.detail})_" if f.detail else ""))
        if r.top_posts:
            L += ["", "<details><summary>Top performers</summary>", ""]
            for p in r.top_posts:
                metric = next((f"{k}: {v}" for k, v in p.items() if k not in ("title", "url", "date")), "")
                L.append(f"- [{p.get('title') or p.get('url')}]({p.get('url')}) — {metric} {p.get('date', '')}")
            L += ["", "</details>"]

    L += ["", "## Not covered automatically", "",
          "Rumble, Flipboard, Quora, Vero, iHub and Instagram have no free public API for this. "
          "Check them by hand: bio has your site link, avatar matches your brand, last post is recent.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    sys.exit(main(*(sys.argv[1:2])))
