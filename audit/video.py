"""Video platforms: YouTube, Twitch, Kick, Dailymotion, Odysee."""
from __future__ import annotations

import os
import re

from .common import Result, analyze_posts, get, has_link, own_link, parse_dt, session, skipped


def _iso_dur(d: str) -> int:
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


# ---------------------------------------------------------------- YouTube
def youtube(cfg: dict, own: list[str]) -> Result:
    key = os.getenv("YOUTUBE_API_KEY")
    if not cfg.get("handle"):
        return skipped("YouTube", "No handle in config.yml")
    if not key:
        return skipped("YouTube", "Add a YOUTUBE_API_KEY secret (free, Google Cloud console → YouTube Data API v3).")
    s, api = session(), "https://www.googleapis.com/youtube/v3"
    res = Result("YouTube")
    r = get(s, f"{api}/channels", params={"part": "snippet,statistics,contentDetails,brandingSettings,status",
                                          "forHandle": cfg["handle"], "key": key}).json()
    if not r.get("items"):
        res.status, res.note = "error", f"Channel not found / API error: {str(r.get('error', ''))[:200]}"
        return res
    ch = r["items"][0]
    sn, st, br = ch["snippet"], ch["statistics"], ch.get("brandingSettings", {}).get("channel", {})
    res.profile = {"title": sn.get("title"), "subscribers": int(st.get("subscriberCount", 0)),
                   "total_views": int(st.get("viewCount", 0)), "videos": int(st.get("videoCount", 0)),
                   "country": sn.get("country", "")}
    if ch.get("status", {}).get("madeForKids"):
        res.add("high", "Channel is set to Made for Kids",
                "Studio → Settings → Channel → Advanced: set 'No, not made for kids' (unless it truly is). "
                "Kids channels lose comments, notifications, and most recommendations.")
    if len(sn.get("description", "")) < 150:
        res.add("medium", "Channel description is very short",
                "Write 2-3 sentences with keywords (futures trading, day trading tools, live streams) and your site links.")
    if not br.get("keywords"):
        res.add("low", "No channel keywords set", "Studio → Settings → Channel → Basic info → Keywords.")
    if not sn.get("country"):
        res.add("low", "No channel country set", "Set country to United States (Settings → Channel → Basic info).")
    if not br.get("unsubscribedTrailer"):
        res.add("low", "No channel trailer for new visitors",
                "Set a 30-60s trailer so non-subscribers see what the channel is about.")

    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, token = [], None
    while len(ids) < int(cfg.get("max_videos", 200)):
        p = {"part": "contentDetails", "playlistId": uploads, "maxResults": 50, "key": key}
        if token:
            p["pageToken"] = token
        pr = get(s, f"{api}/playlistItems", params=p).json()
        ids += [i["contentDetails"]["videoId"] for i in pr.get("items", [])]
        token = pr.get("nextPageToken")
        if not token:
            break
    vids = []
    for i in range(0, len(ids), 50):
        vr = get(s, f"{api}/videos", params={"part": "snippet,statistics,status,contentDetails",
                                             "id": ",".join(ids[i:i + 50]), "key": key}).json()
        vids += vr.get("items", [])

    posts, kids, no_tags, short_desc, no_links, comments_off, bad_title, not_public = ([] for _ in range(8))
    shorts_v, long_v = [], []
    for v in vids:
        vs, vst, vstat = v["snippet"], v["status"], v.get("statistics", {})
        url = f"https://youtu.be/{v['id']}"
        t = vs.get("title", "")
        dur = _iso_dur(v["contentDetails"].get("duration", ""))
        views = int(vstat.get("viewCount", 0))
        if vst.get("privacyStatus") != "public":
            not_public.append(t)
            continue
        if vst.get("madeForKids"):
            kids.append(t)
        if not vs.get("tags"):
            no_tags.append(t)
        if len(vs.get("description", "")) < 200:
            short_desc.append(t)
        if not own_link(vs.get("description"), own):
            no_links.append(t)
        if "commentCount" not in vstat:
            comments_off.append(t)
        if not (20 <= len(t) <= 70):
            bad_title.append(t)
        (shorts_v if dur <= 180 else long_v).append(views)
        likes = int(vstat.get("likeCount", 0))
        posts.append({"created": parse_dt(vs.get("publishedAt")), "views": views, "title": t, "url": url,
                      "has_link": has_link(vs.get("description")), "hashtags": len(vs.get("tags", []) or []),
                      "likes": likes})

    def eg(lst):
        return "e.g. " + "; ".join(x[:50] for x in lst[:3])

    n = max(len(posts), 1)
    ok_words = [w.lower() for w in cfg.get("kids_ok_keywords", [])]
    intended = [t for t in kids if any(w in t.lower() for w in ok_words)]
    check = [t for t in kids if t not in intended]
    if check:
        res.add("high", f"{len(check)} video(s) marked Made for Kids that don't look like kids content",
                "If it isn't for kids: Studio → Content → select → Edit → Audience → 'No, it's not made for kids'. "
                "If it is, add a word from its title to kids_ok_keywords in config.yml.", eg(check))
    if intended:
        res.add("info", f"{len(intended)} kids video(s) marked Made for Kids on purpose",
                "Fine as-is. Kids videos don't hurt your other videos, but they get no comments, notifications or end screens.")
    if no_tags:
        res.add("medium" if len(no_tags) / n > 0.3 else "low", f"{len(no_tags)} of {n} videos have no tags",
                "Add 5-10 tags: topic, ticker/market, 'futures trading', tool name.", eg(no_tags))
    if short_desc:
        res.add("medium" if len(short_desc) / n > 0.3 else "low", f"{len(short_desc)} of {n} videos have short descriptions (<200 chars)",
                "First 2 lines = keyword summary; then links, chapters, and hashtags. YouTube search reads descriptions.", eg(short_desc))
    if no_links:
        res.add("high" if len(no_links) / n > 0.5 else "medium", f"{len(no_links)} of {n} videos don't link to your sites",
                "Put buyittradeit.com / buyitprintables.com (and the relevant affiliate link) in the first 2 lines of every description.",
                eg(no_links))
    if comments_off:
        res.add("medium", f"{len(comments_off)} videos have comments turned off",
                "Comments are an engagement signal; turn them on (hold-for-review is fine).", eg(comments_off))
    if bad_title:
        res.add("low", f"{len(bad_title)} titles are under 20 or over 70 characters",
                "Aim for 40-60 chars with the hook/keyword first.", eg(bad_title))
    if not_public:
        res.stats["unlisted_or_private"] = len(not_public)
    if shorts_v and long_v:
        a, b = sum(shorts_v) / len(shorts_v), sum(long_v) / len(long_v)
        res.stats["avg_views_shorts"] = round(a, 1)
        res.stats["avg_views_long"] = round(b, 1)
        better = "Shorts" if a > b else "long videos"
        res.add("info", f"{better} average more views ({max(a, b):.0f} vs {min(a, b):.0f})",
                f"Lean into {better} for reach; use the other format to convert viewers.")
    analyze_posts(res, posts, "views", "views")
    return res


# ---------------------------------------------------------------- Twitch
def twitch(cfg: dict, own: list[str]) -> Result:
    cid, sec = os.getenv("TWITCH_CLIENT_ID"), os.getenv("TWITCH_CLIENT_SECRET")
    if not cfg.get("login"):
        return skipped("Twitch", "No login in config.yml")
    if not (cid and sec):
        return skipped("Twitch", "Add TWITCH_CLIENT_ID / TWITCH_CLIENT_SECRET secrets (free app at dev.twitch.tv/console).")
    s = session()
    tok = s.post("https://id.twitch.tv/oauth2/token", data={"client_id": cid, "client_secret": sec,
                                                            "grant_type": "client_credentials"}, timeout=20).json()
    s.headers.update({"Client-Id": cid, "Authorization": f"Bearer {tok.get('access_token', '')}"})
    api = "https://api.twitch.tv/helix"
    res = Result("Twitch")
    u = get(s, f"{api}/users", params={"login": cfg["login"]}).json().get("data", [])
    if not u:
        res.status, res.note = "error", "User not found"
        return res
    u = u[0]
    bid = u["id"]
    chan = (get(s, f"{api}/channels", params={"broadcaster_id": bid}).json().get("data") or [{}])[0]
    fol = get(s, f"{api}/channels/followers", params={"broadcaster_id": bid}).json()
    res.profile = {"display_name": u.get("display_name"), "followers": fol.get("total"),
                   "broadcaster_type": u.get("broadcaster_type") or "none",
                   "category": chan.get("game_name"), "title": chan.get("title"), "tags": chan.get("tags", [])}
    if not u.get("description"):
        res.add("medium", "Empty Twitch bio", "Add a 1-2 line bio with what you stream and when.")
    if not u.get("offline_image_url"):
        res.add("low", "No offline banner", "Upload an offline banner with your stream schedule and site URL.")
    if not chan.get("tags"):
        res.add("medium", "No stream tags", "Add tags like Trading, Futures, StockMarket, English — tags drive Twitch browse.")
    if not chan.get("game_name"):
        res.add("medium", "No category set", "Set a category (e.g. 'Just Chatting' or 'Stocks & Crypto' if available).")
    vids = get(s, f"{api}/videos", params={"user_id": bid, "first": 100, "type": "archive"}).json().get("data", [])
    vids += get(s, f"{api}/videos", params={"user_id": bid, "first": 100, "type": "highlight"}).json().get("data", [])
    clips = get(s, f"{api}/clips", params={"broadcaster_id": bid, "first": 100}).json().get("data", [])
    res.stats["clips"] = len(clips)
    res.stats["vods"] = len(vids)
    if not clips:
        res.add("medium", "No clips on the channel",
                "Clip 2-3 best moments per stream; clips are what show up in Twitch discovery and can be reposted to Shorts.")
    if not vids:
        res.add("low", "No saved VODs/highlights",
                "Turn on 'Store past broadcasts' (Settings → Stream) so new visitors have something to watch.")
    posts = [{"created": parse_dt(v.get("created_at")), "views": v.get("view_count", 0),
              "title": v.get("title"), "url": v.get("url")} for v in vids]
    analyze_posts(res, posts, "views", "views")
    return res


# ---------------------------------------------------------------- Kick
def kick(cfg: dict, own: list[str]) -> Result:
    cid, sec = os.getenv("KICK_CLIENT_ID"), os.getenv("KICK_CLIENT_SECRET")
    if not cfg.get("slug"):
        return skipped("Kick", "No slug in config.yml")
    if not (cid and sec):
        return skipped("Kick", "Add KICK_CLIENT_ID / KICK_CLIENT_SECRET secrets (kick.com → Settings → Developer → create app).")
    s = session()
    tok = s.post("https://id.kick.com/oauth/token", data={"client_id": cid, "client_secret": sec,
                                                          "grant_type": "client_credentials"}, timeout=20).json()
    s.headers.update({"Authorization": f"Bearer {tok.get('access_token', '')}"})
    res = Result("Kick")
    d = get(s, "https://api.kick.com/public/v1/channels", params={"slug": cfg["slug"]}).json().get("data") or []
    if not d:
        res.status, res.note = "error", "Channel not found"
        return res
    c = d[0]
    cat = (c.get("category") or {}).get("name")
    res.profile = {"slug": c.get("slug"), "title": c.get("stream_title"), "category": cat,
                   "live": (c.get("stream") or {}).get("is_live")}
    if not c.get("channel_description"):
        res.add("medium", "Empty Kick channel description", "Add a short bio with what you stream, schedule and site link.")
    if not c.get("banner_picture"):
        res.add("low", "No Kick banner", "Upload a banner with your brand and schedule.")
    if not cat:
        res.add("medium", "No category set on Kick", "Set a category so you appear in browse.")
    res.stats["note"] = "Kick's official API does not expose followers/VOD stats yet."
    return res


# ---------------------------------------------------------------- Dailymotion (public API, no key)
def dailymotion(cfg: dict, own: list[str]) -> Result:
    user = cfg.get("username")
    if not user:
        return skipped("Dailymotion", "No username in config.yml")
    s, api = session(), "https://api.dailymotion.com"
    res = Result("Dailymotion")
    u = get(s, f"{api}/user/{user}", params={"fields": "id,screenname,description,followers_total,videos_total,views_total,avatar_240_url,cover_250_url,url,website_url"}).json()
    if "error" in u:
        res.status, res.note = "error", str(u["error"].get("message", u["error"]))[:200]
        return res
    res.profile = {k: u.get(k) for k in ("screenname", "followers_total", "videos_total", "views_total", "url")}
    if not u.get("description"):
        res.add("medium", "Empty Dailymotion channel description", "Add a keyword-rich description and your site links.")
    if not u.get("website_url"):
        res.add("low", "No website on the Dailymotion profile", "Set your website to buyittradeit.com or buyitprintables.com.")
    posts, no_tags, no_desc, no_link = [], [], [], []
    for page in range(1, 6):
        vr = get(s, f"{api}/user/{user}/videos", params={
            "fields": "id,title,description,tags,views_total,likes_total,created_time,duration,channel,url",
            "limit": 100, "page": page, "sort": "recent"}).json()
        for v in vr.get("list", []):
            if not v.get("tags"):
                no_tags.append(v["title"])
            if len(v.get("description") or "") < 100:
                no_desc.append(v["title"])
            if not own_link(v.get("description"), own):
                no_link.append(v["title"])
            posts.append({"created": parse_dt(v.get("created_time")), "views": v.get("views_total", 0),
                          "title": v.get("title"), "url": v.get("url"), "hashtags": len(v.get("tags") or []),
                          "has_link": has_link(v.get("description"))})
        if not vr.get("has_more"):
            break
    n = max(len(posts), 1)
    if no_tags:
        res.add("medium", f"{len(no_tags)} of {n} videos have no tags",
                "Dailymotion search leans on tags — add 5-10 per video.", "e.g. " + "; ".join(no_tags[:3]))
    if no_desc:
        res.add("medium", f"{len(no_desc)} of {n} videos have little or no description",
                "Add 2-3 sentences describing the tool plus the link to it.", "e.g. " + "; ".join(no_desc[:3]))
    if no_link:
        res.add("high" if len(no_link) / n > 0.5 else "medium", f"{len(no_link)} of {n} tool ad videos don't link to your sites",
                "These are ads — every description should link straight to the tool's page.")
    analyze_posts(res, posts, "views", "views")
    return res


# ---------------------------------------------------------------- Odysee (public LBRY API, no key)
def odysee(cfg: dict, own: list[str]) -> Result:
    ch = cfg.get("channel")
    if not ch:
        return skipped("Odysee", "No channel in config.yml")
    s = session()
    proxy = "https://api.na-backend.odysee.com/api/v1/proxy"
    res = Result("Odysee")

    def call(method, params):
        r = s.post(f"{proxy}?m={method}", json={"jsonrpc": "2.0", "method": method, "params": params, "id": 1}, timeout=30)
        return r.json().get("result", {})

    resolved = call("resolve", {"urls": [ch]}).get(ch, {})
    if not resolved or "error" in resolved:
        res.status, res.note = "error", f"Channel {ch} not found"
        return res
    val = resolved.get("value", {})
    res.profile = {"name": resolved.get("name"), "title": val.get("title"),
                   "claims": resolved.get("meta", {}).get("claims_in_channel")}
    if not val.get("description"):
        res.add("medium", "Empty Odysee channel description", "Add a description with keywords and your site links.")
    if not val.get("tags"):
        res.add("medium", "No channel tags on Odysee", "Add tags (trading, futures, stocks, livestream) — Odysee discovery is tag-driven.")
    if not val.get("cover"):
        res.add("low", "No Odysee channel cover image", "Upload a cover banner.")
    items = []
    for page in range(1, 5):
        r = call("claim_search", {"channel": ch, "page_size": 50, "page": page, "order_by": ["release_time"],
                                  "no_totals": True, "claim_type": ["stream"]})
        batch = r.get("items", [])
        items += batch
        if len(batch) < 50:
            break
    claim_ids = [i["claim_id"] for i in items]
    views = {}
    try:
        for i in range(0, len(claim_ids), 50):
            vr = get(s, "https://api.odysee.com/file/view_count", params={"claim_id": ",".join(claim_ids[i:i + 50])}).json()
            for cid_, n in zip(claim_ids[i:i + 50], vr.get("data") or []):
                views[cid_] = n
    except Exception:
        pass
    posts, no_tags, mature, no_thumb, no_link = [], [], [], [], []
    for it in items:
        v = it.get("value", {})
        t = v.get("title", it.get("name", ""))
        tags = [x.lower() for x in v.get("tags", [])]
        if not tags:
            no_tags.append(t)
        if "mature" in tags:
            mature.append(t)
        if not v.get("thumbnail", {}).get("url"):
            no_thumb.append(t)
        if not own_link(v.get("description"), own):
            no_link.append(t)
        posts.append({"created": parse_dt(int(v.get("release_time") or it.get("timestamp") or 0) or None),
                      "views": views.get(it["claim_id"]), "title": t, "url": it.get("permanent_url", ""),
                      "hashtags": len(tags), "has_link": has_link(v.get("description"))})
    if mature:
        res.add("high", f"{len(mature)} upload(s) tagged 'mature'",
                "Mature-tagged content is hidden from most Odysee feeds. Remove the tag unless required.", "e.g. " + "; ".join(mature[:3]))
    if no_tags:
        res.add("medium", f"{len(no_tags)} uploads with no tags", "Add 3-5 tags per upload.", "e.g. " + "; ".join(no_tags[:3]))
    if no_thumb:
        res.add("medium", f"{len(no_thumb)} uploads with no thumbnail", "Add a custom thumbnail.")
    if no_link and items:
        res.add("low", f"{len(no_link)} of {len(items)} uploads don't link to your sites", "Add your site link in each description.")
    if views:
        analyze_posts(res, posts, "views", "views")
    else:
        res.stats["posts_analyzed"] = len(items)
        res.stats["note"] = "Odysee view counts unavailable without login; checked metadata only."
    return res
