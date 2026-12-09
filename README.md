# BuyIt Social & Site Audit

A crawler that looks at **your own** sites and social accounts the way search engines,
link-preview bots and platform APIs see them. It writes a ranked list of fixes to
`report/REPORT.md`, appends follower and engagement numbers to `report/history.csv` so you can
watch growth week to week, and runs free on GitHub Actions every Monday.

Official APIs and public feeds only. No scraping behind logins, no fake views.

## What it checks

| Platform | Key needed? | What it finds |
|---|---|---|
| buyittradeit.com / buyitprintables.com | none | missing titles/descriptions, **missing og:image (bare share links)**, noindex, broken links, orphan pages, thin pages, slow pages, **Amazon links without your tag**, affiliate links without rel="sponsored", your site rules (Ko-fi footer, share buttons, 1-3 Amazon links) |
| YouTube | `YOUTUBE_API_KEY` (free) | **Made-for-Kids videos**, no tags, short descriptions, **videos not linking your sites**, comments off, Shorts vs long performance, best day/hour, top videos |
| Twitch | `TWITCH_CLIENT_ID` + `_SECRET` (free) | empty bio, no tags/category, no clips, no VODs, VOD views |
| Kick | `KICK_CLIENT_ID` + `_SECRET` (free) | description, banner, category |
| Dailymotion | none | no tags, empty descriptions, tool ads that don't link to the tool |
| Odysee | none | **"mature" tags (hidden from feeds)**, missing tags/thumbnails, views |
| Bluesky | none | **moderation labels**, hidden from logged-out users, link cards with no image, alt text, best times |
| Mastodon | none | **not discoverable / not searchable**, **Unlisted posts**, hashtag use, alt text, unverified website link |
| Threads | `THREADS_ACCESS_TOKEN` | views per post, link vs no-link, best times |
| Reddit | `REDDIT_CLIENT_ID` + `_SECRET` (free) | shadowban/suspension, NSFW profile, removed posts, **self-promo over 10%**, best subreddits |
| Tumblr | none (RSS) / `TUMBLR_API_KEY` for notes | untagged posts, mature-flagged blog |
| Pinterest | none (RSS) | days since last pin, empty pin descriptions |
| X | manual checklist / `X_BEARER_TOKEN` | sensitive-media flag, search ban, protected/withheld |

Rumble, Flipboard, Quora, Vero, iHub and Instagram have no free public API for this kind of check,
so the report lists them as things to check by hand.

## Setup

1. **Check the handles in `config.yml`.** In particular, fill in your Reddit username and confirm
   your Mastodon instance and Bluesky handle.
2. **Add the keys you have** under the repo's Settings → Secrets and variables → Actions →
   New repository secret, using the names in the table above. Any platform without a key is
   skipped; nothing breaks.
3. **Run it.** Go to Actions → Social & Site Audit → Run workflow. When it finishes, open
   `report/REPORT.md` in the repo. The same report also appears on the run's summary page.

To run only a few checks, type them into the **only** box when you start a run, e.g.
`sites,youtube`.

### Getting the free keys
- **YouTube:** console.cloud.google.com → new project → enable "YouTube Data API v3" →
  Credentials → API key.
- **Twitch:** dev.twitch.tv/console → Register app (redirect URL `http://localhost`) → copy the
  Client ID and generate a secret.
- **Kick:** kick.com → Settings → Developer → Create app → Client ID and Secret.
- **Reddit:** reddit.com/prefs/apps → "create app" → type *script* → copy the ID (under the name)
  and the secret.
- **Tumblr:** tumblr.com/oauth/apps → register → copy the "OAuth consumer key" (that is the API key).
- **Threads:** developers.facebook.com → create app → Threads use case → generate a long-lived
  token with threads_basic and threads_manage_insights.

## Run locally
```
pip install -r requirements.txt
python -m audit.run
```
Offline test (no network needed): `pip install responses && python -m tests.test_offline`
