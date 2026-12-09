"""Offline smoke test: every module runs against fake API responses (no network).

Run:  pip install responses && python -m tests.test_offline
"""
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import responses

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from audit import run  # noqa: E402

NOW = datetime.now(timezone.utc)


def iso(days):
    return (NOW - timedelta(days=days, hours=days % 7)).strftime("%Y-%m-%dT%H:%M:%SZ")


HOME = """<html><head><title>BuyItTradeIt — Free Futures Trading Tools</title>
<meta name="description" content="Free tools for futures day traders: volatility, gap fill, pivot points.">
<meta name="viewport" content="width=device-width"></head><body><h1>Tools</h1>
<a href="/pit-board/">Pit Board</a> <a href="/broken/">x</a>
<a href="https://www.amazon.com/dp/B000">book</a> <a href="https://ko-fi.com/x">Ko-fi</a>
<img src="a.png"></body></html>"""
PIT = """<html><head><title>Pit Board</title></head><body><h1>Pit</h1><h1>Board</h1>
<a href="https://x.com/intent/tweet?url=1">share</a></body></html>"""


def mock_all(rs):
    R = re.compile
    # sites
    rs.add(responses.GET, R(r"https://(buyittradeit|buyitprintables)\.com/robots\.txt"),
           body="User-agent: *\nAllow: /\n")
    rs.add(responses.GET, R(r"https://(buyittradeit|buyitprintables)\.com/sitemap\.xml"),
           body='<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                '<url><loc>https://buyittradeit.com/</loc></url><url><loc>https://buyittradeit.com/orphan/</loc></url></urlset>')
    for host in ("buyittradeit", "buyitprintables"):
        rs.add(responses.GET, f"https://{host}.com/", body=HOME, content_type="text/html")
        rs.add(responses.GET, f"https://{host}.com/pit-board/", body=PIT, content_type="text/html")
        rs.add(responses.GET, f"https://{host}.com/broken/", status=404)
    rs.add(responses.GET, "https://buyittradeit.com/orphan/", body=PIT, content_type="text/html")

    # youtube
    yt = "https://www.googleapis.com/youtube/v3"
    rs.add(responses.GET, R(yt + "/channels.*"), json={"items": [{
        "snippet": {"title": "buyittradeit", "description": "short"},
        "statistics": {"subscriberCount": "120", "viewCount": "5000", "videoCount": "3"},
        "contentDetails": {"relatedPlaylists": {"uploads": "UU1"}},
        "brandingSettings": {"channel": {}}, "status": {"madeForKids": False}}]})
    rs.add(responses.GET, R(yt + "/playlistItems.*"), json={"items": [
        {"contentDetails": {"videoId": f"v{i}"}} for i in range(12)]})
    rs.add(responses.GET, R(yt + "/videos.*"), json={"items": [{
        "id": f"v{i}", "snippet": {"title": f"ES futures live stream recap day {i}", "publishedAt": iso(i * 3),
                                   "description": "watch" + (" https://buyittradeit.com" if i % 2 else ""),
                                   "tags": ["futures"] if i % 3 else []},
        "status": {"privacyStatus": "public", "madeForKids": i == 4},
        "statistics": {"viewCount": str(10 * i if i != 7 else 900), "likeCount": "1", "commentCount": "0"},
        "contentDetails": {"duration": "PT45S" if i % 2 else "PT2H1M"}} for i in range(12)]})

    # twitch
    rs.add(responses.POST, "https://id.twitch.tv/oauth2/token", json={"access_token": "t"})
    rs.add(responses.GET, R(r"https://api\.twitch\.tv/helix/users.*"), json={"data": [{"id": "1", "display_name": "buyittradeit", "description": ""}]})
    rs.add(responses.GET, R(r"https://api\.twitch\.tv/helix/channels/followers.*"), json={"total": 55})
    rs.add(responses.GET, R(r"https://api\.twitch\.tv/helix/channels\?.*"), json={"data": [{"title": "ES live", "game_name": "", "tags": []}]})
    rs.add(responses.GET, R(r"https://api\.twitch\.tv/helix/videos.*"), json={"data": [
        {"created_at": iso(i * 2), "view_count": i, "title": f"VOD {i}", "url": "u"} for i in range(5)]})
    rs.add(responses.GET, R(r"https://api\.twitch\.tv/helix/clips.*"), json={"data": []})

    # kick
    rs.add(responses.POST, "https://id.kick.com/oauth/token", json={"access_token": "k"})
    rs.add(responses.GET, R(r"https://api\.kick\.com/public/v1/channels.*"), json={"data": [{"slug": "buyittradeit", "stream_title": "x", "category": None}]})

    # dailymotion
    rs.add(responses.GET, R(r"https://api\.dailymotion\.com/user/buyittradeit\?.*"),
           json={"screenname": "buyittradeit", "followers_total": 3, "videos_total": 4, "views_total": 40, "description": ""})
    rs.add(responses.GET, R(r"https://api\.dailymotion\.com/user/buyittradeit/videos.*"), json={"has_more": False, "list": [
        {"id": str(i), "title": f"Tool ad {i}", "description": "", "tags": [], "views_total": i, "created_time": int((NOW - timedelta(days=i)).timestamp()), "url": "u"} for i in range(6)]})

    # odysee
    rs.add(responses.POST, R(r".*proxy\?m=resolve"), json={"result": {"@buyittradeit": {"name": "@buyittradeit", "value": {"title": "BIT", "tags": []}, "meta": {"claims_in_channel": 2}}}})
    rs.add(responses.POST, R(r".*proxy\?m=claim_search"), json={"result": {"items": [
        {"claim_id": "c1", "name": "a", "value": {"title": "Stream 1", "tags": ["mature"], "release_time": str(int(NOW.timestamp()) - 86400)}, "permanent_url": "lbry://a"},
        {"claim_id": "c2", "name": "b", "value": {"title": "Stream 2", "tags": [], "thumbnail": {"url": "t"}}, "timestamp": int(NOW.timestamp())}]}})
    rs.add(responses.GET, R(r"https://api\.odysee\.com/file/view_count.*"), json={"data": [5, 9]})

    # bluesky
    bs = "https://public.api.bsky.app/xrpc"
    rs.add(responses.GET, R(bs + "/app.bsky.actor.getProfile.*"), json={"handle": "buyittradeit.bsky.social", "followersCount": 40, "followsCount": 100, "postsCount": 50, "description": "", "labels": []})
    rs.add(responses.GET, R(bs + "/app.bsky.feed.getAuthorFeed.*"), json={"feed": [
        {"post": {"uri": f"at://did/app.bsky.feed.post/r{i}", "record": {"text": f"post {i} #trading" if i % 2 else f"post {i}", "createdAt": iso(i)},
                  "embed": {"$type": "app.bsky.embed.external#view", "external": {}} if i % 3 == 0 else {},
                  "likeCount": 0 if i % 3 == 0 else 4, "repostCount": 0, "replyCount": 0, "quoteCount": 0}} for i in range(12)]})

    # mastodon
    ms = "https://mastodon.social/api/v1"
    rs.add(responses.GET, R(ms + "/accounts/lookup.*"), json={"id": "9", "acct": "buyittradeit", "followers_count": 10, "following_count": 5, "statuses_count": 30,
                                                            "discoverable": False, "indexable": False, "bot": True, "avatar": "x/missing.png", "header": "h.png", "fields": [], "note": ""})
    rs.add(responses.GET, R(ms + r"/accounts/9/statuses\?(?!.*max_id).*"), json=[
        {"id": str(100 - i), "visibility": "unlisted" if i < 6 else "public", "sensitive": False, "language": "en", "media_attachments": [{"description": None}],
         "content": f"<p>Daily post {i}</p>", "favourites_count": i % 2, "reblogs_count": 0, "replies_count": 0, "created_at": iso(i), "url": "u", "tags": [], "card": None} for i in range(10)])
    rs.add(responses.GET, R(ms + r"/accounts/9/statuses\?.*max_id.*"), json=[])

    # pinterest + tumblr RSS
    rss = ('<rss><channel>' + "".join(
        f"<item><title>Pin {i}</title><link>https://pin/{i}</link><description>short</description>"
        f"<pubDate>{(NOW - timedelta(days=9 + i)).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate></item>" for i in range(4)) + "</channel></rss>")
    rs.add(responses.GET, "https://www.pinterest.com/buyittradeit/feed.rss", body=rss)
    rs.add(responses.GET, "https://buyittradeit.tumblr.com/rss", body=rss)


def main():
    for k in ("YOUTUBE_API_KEY", "TWITCH_CLIENT_ID", "TWITCH_CLIENT_SECRET", "KICK_CLIENT_ID", "KICK_CLIENT_SECRET"):
        os.environ[k] = "fake"
    with responses.RequestsMock(assert_all_requests_are_fired=False) as rs:
        mock_all(rs)
        rc = run.main("config.yml")
    md = (Path(run.OUT) / "REPORT.md").read_text()
    for must in ("Fix these first", "Made for Kids", "og:image", "Unlisted", "mature", "Amazon links missing your tag",
                 "Manual checklist", "not discoverable", "No clips", "Ko-fi footer"):
        assert must in md, f"missing in report: {must}"
    print("OFFLINE TEST PASSED, rc =", rc)


if __name__ == "__main__":
    main()
