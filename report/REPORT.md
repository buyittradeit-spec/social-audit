# Social & Site Audit — Dec 11, 2026 06:40 PM EST

**5 high · 20 medium · 20 low** priority fixes found across 9 platforms.

## Overview

| Platform | Status | Followers | Posts checked | Avg per post | Top issue |
|---|---|---|---|---|---|
| Site: buyittradeit.com | ✅ |  | 24 |  | 🔴 1 of 24 pages with no og:image (bare links when shared) |
| Site: buyitprintables.com | ✅ |  | 600 |  | 🔴 510 pages still use the closed store (511 links or images) |
| YouTube | ✅ | 523 | 200 | 95.5 views | 🔴 1 video(s) marked Made for Kids that don't look like kids content |
| Twitch | ⏭️ skipped |  |  |  |  |
| Kick | ⏭️ skipped |  |  |  |  |
| Dailymotion | ✅ | 4 | 52 | 0.3 views | 🔴 75% of posts got 0 views |
| Odysee | ✅ |  | 2 |  | 🟠 No channel tags on Odysee |
| Bluesky | ✅ | 69 | 182 | 0.3 engagement | 🟠 13 link posts show a card with no image |
| Mastodon | ✅ | 3 | 30 | 0.3 engagement | 🟠 4 posts marked sensitive/CW |
| Threads | ⏭️ skipped |  |  |  |  |
| Reddit | ⏭️ skipped |  |  |  |  |
| Tumblr | ✅ |  | 20 |  | 🟡 7 posts use fewer than 5 tags |
| Pinterest | ✅ |  |  |  | 🟠 2 of 24 recent pins have short/empty descriptions |
| X | ⏭️ skipped |  |  |  |  |

## Fix these first

1. 🔴 **Site: buyittradeit.com — 1 of 24 pages with no og:image (bare links when shared)**  
   ↳ Add <meta property="og:image"> (1200x630). Without it, links posted to X, Bluesky, Pinterest, Discord show no picture and get far fewer clicks.  
   _e.g. /poster/overlay_
2. 🔴 **Site: buyittradeit.com — 1 of 24 pages set to noindex**  
   ↳ Remove the noindex meta/header unless you truly want them hidden from Google.  
   _e.g. /poster/overlay_
3. 🔴 **Site: buyitprintables.com — 510 pages still use the closed store (511 links or images)**  
   ↳ Re-point buy buttons to Payhip/TpT, move store-hosted images into the site, and remove store cross-links before the store shuts down.  
   _e.g. /, /3d-printables, /brightzy, /budget-finance …_
4. 🔴 **YouTube — 1 video(s) marked Made for Kids that don't look like kids content**  
   ↳ If it isn't for kids: Studio → Content → select → Edit → Audience → 'No, it's not made for kids'. If it is, add a word from its title to kids_ok_keywords in config.yml.  
   _e.g. buyittradeit  Live Stream_
5. 🔴 **Dailymotion — 75% of posts got 0 views**  
   ↳ Posts are not being shown to anyone. Check for labels/flags on the account, and test posts without links, with an image, at a different time of day.
6. 🟠 **Site: buyittradeit.com — 1 pages missing the Ko-fi footer (your site rule)**  
   ↳ Add the amber 'Support me on Ko-fi' footer.  
   _e.g. /poster/overlay_
7. 🟠 **Site: buyitprintables.com — 21 pages with no Amazon link (your 1-3 per page rule)**  
   ↳ Add 1-3 relevant Amazon picks using the section's tracking ID.  
   _e.g. /brightzy, /christmas, /coloring-books, /coloring-page-maker …_
8. 🟠 **Site: buyitprintables.com — 159 pages share a duplicate title**  
   ↳ Give each page its own title so they don't compete with each other.  
   _e.g. "Become an Affiliate | BuyIt Printables" used 2x_
9. 🟠 **YouTube — 154 of 200 videos have no tags**  
   ↳ Add 5-10 tags: topic, ticker/market, 'futures trading', tool name.  
   _e.g. Al Bielek; Will $NVDA hold up $QQQ $SOXL #NQ_F $TSLA $SPCX; Bitcoin: The Weekend Reversal — Capitulation or Re_
10. 🟠 **YouTube — 116 of 200 videos have short descriptions (<200 chars)**  
   ↳ First 2 lines = keyword summary; then links, chapters, and hashtags. YouTube search reads descriptions.  
   _e.g. #NQ_F #ES_F with DJ  FROGGY; Free ai clips; #NQ_F #ES_F_
11. 🟠 **Dailymotion — 52 of 52 videos have no tags**  
   ↳ Dailymotion search leans on tags — add 5-10 per video.  
   _e.g. Traveling Time with AI – Part 1: The Two Bushes; Tradingview; Chart Reader: Is This Chart Bullish or Bearish? Free AI Tool_
12. 🟠 **Dailymotion — 16 of 52 videos have little or no description**  
   ↳ Add 2-3 sentences describing the tool plus the link to it.  
   _e.g. Tradingview; Turn Your Stream Into Shorts Free with BuyitStreams; We Voted Out the Wrong Kid - Clanker Imposter_
13. 🟠 **Odysee — No channel tags on Odysee**  
   ↳ Add tags (trading, futures, stocks, livestream) — Odysee discovery is tag-driven.
14. 🟠 **Bluesky — 13 link posts show a card with no image**  
   ↳ Your page is missing og:image (see the Site section) or the card was attached before it loaded.
15. 🟠 **Bluesky — 76% of posts got 0 engagement (small audience: 69 followers)**  
   ↳ Not a penalty — just a small reach. Grow it: reply to bigger accounts in your niche, use 2-4 hashtags, post at your best hour (below), and follow/engage with people who post about the same topics.
16. 🟠 **Mastodon — 4 posts marked sensitive/CW**  
   ↳ Drop the content warning on normal posts; it hides them behind a click.
17. 🟠 **Mastodon — 1 images without alt text**  
   ↳ Mastodon culture strongly favors alt text; many users won't boost images without it.
18. 🟠 **Mastodon — 80% of posts got 0 engagement (small audience: 3 followers)**  
   ↳ Not a penalty — just a small reach. Grow it: reply to bigger accounts in your niche, use 2-4 hashtags, post at your best hour (below), and follow/engage with people who post about the same topics.
19. 🟠 **Pinterest — 2 of 24 recent pins have short/empty descriptions**  
   ↳ Pinterest is a search engine: write 1-2 keyword sentences ("printable Christmas activity pack for kids").

## Site: buyittradeit.com

**Profile:** home_title: BUYITTRADEIT — Free Futures & Day Trading Tools · home_description: Free futures & day trading tools: volatility calculator, gap fill odds, macro data, eval pacing tracker and paper trading. Built from 20 years trading ES & NQ. · home_og_image: https://buyittradeit.com/og-image.png

**Stats:** sitemap urls: 21 · pages crawled: 24 · avg words per page: 470 · avg response s: 0.16

- 🔴 **1 of 24 pages with no og:image (bare links when shared)** — Add <meta property="og:image"> (1200x630). Without it, links posted to X, Bluesky, Pinterest, Discord show no picture and get far fewer clicks. _(e.g. /poster/overlay)_
- 🔴 **1 of 24 pages set to noindex** — Remove the noindex meta/header unless you truly want them hidden from Google. _(e.g. /poster/overlay)_
- 🟠 **1 pages missing the Ko-fi footer (your site rule)** — Add the amber 'Support me on Ko-fi' footer. _(e.g. /poster/overlay)_
- 🟠 **4 pages share a duplicate title** — Give each page its own title so they don't compete with each other. _(e.g. "BUYITTRADEIT — Free Futures & Day Trading Tools" used 2x)_
- 🟠 **4 pages share a duplicate meta description** — Give each page its own meta description so they don't compete with each other. _(e.g. "Free futures & day trading tools: volatility calculator, gap fill odds" used 2x)_
- 🟡 **1 of 24 pages missing og:title / og:description** — Add og:title and og:description so share cards have text. _(e.g. /poster/overlay)_
- 🟡 **1 of 24 pages missing twitter:card** — Add <meta name="twitter:card" content="summary_large_image"> for big preview cards on X. _(e.g. /poster/overlay)_
- 🟡 **1 of 24 thin pages (under 150 words of text)** — Add a short how-to, FAQ, or use cases. Search engines rank pages that explain what the tool does. _(e.g. /blackjack)_
- 🟡 **3 of 24 pages with affiliate links lacking rel="sponsored" or nofollow** — Add rel="sponsored noopener" to affiliate links; Google asks for it and it protects rankings. _(e.g. /, /chart-reader)_
- 🟡 **7 of 24 pages with no structured data (JSON-LD)** — Add Product / SoftwareApplication JSON-LD so Google can show price and rating rich results. _(e.g. /app, /blackjack, /poster, /poster/recap …)_

<details><summary>Top performers</summary>

- [/](https://buyittradeit.com/) — inbound_links: 17 
- [/ib-levels/](https://buyittradeit.com/ib-levels/) — inbound_links: 10 
- [/pivots/](https://buyittradeit.com/pivots/) — inbound_links: 10 
- [/expected-move/](https://buyittradeit.com/expected-move/) — inbound_links: 10 
- [/rollover/](https://buyittradeit.com/rollover/) — inbound_links: 9 

</details>

## Site: buyitprintables.com

**Profile:** home_title: BuyIt Printables — browser software, tools, games & printables · home_description: Low-cost software that runs in your browser: video editor, games, trading, business and automotive tools, AI makers, plus printables, planners and a free 3D… · home_og_image: https://buyitprintables.com/img/og/home.jpg

**Stats:** sitemap urls: 441 · pages crawled: 600 · closed store links: 511 · avg words per page: 771 · avg response s: 0.08

- 🔴 **510 pages still use the closed store (511 links or images)** — Re-point buy buttons to Payhip/TpT, move store-hosted images into the site, and remove store cross-links before the store shuts down. _(e.g. /, /3d-printables, /brightzy, /budget-finance …)_
- 🟠 **21 pages with no Amazon link (your 1-3 per page rule)** — Add 1-3 relevant Amazon picks using the section's tracking ID. _(e.g. /brightzy, /christmas, /coloring-books, /coloring-page-maker …)_
- 🟠 **159 pages share a duplicate title** — Give each page its own title so they don't compete with each other. _(e.g. "Become an Affiliate | BuyIt Printables" used 2x)_
- 🟠 **159 pages share a duplicate meta description** — Give each page its own meta description so they don't compete with each other. _(e.g. "Share BuyIt Printables and earn a commission on every sale you send ou" used 2x)_
- 🟠 **5 pages in the sitemap that no other page links to** — Link them from the home page or a section page — unlinked pages get crawled rarely and rank poorly. _(e.g. /realistic-armadillo-desert-set, /ornaments, /cozy-cabin-set, /christmas-tree-ornaments-printable …)_
- 🟡 **3 of 600 descriptions shorter than 70 or longer than 170 chars** — Aim for 140-160 characters. _(e.g. /cozy-cabin-set, /baby-feeding-sleep-tracker, /ai-clips)_
- 🟡 **2 of 600 thin pages (under 150 words of text)** — Add a short how-to, FAQ, or use cases. Search engines rank pages that explain what the tool does. _(e.g. /orbit-defender, /strike-night)_
- 🟡 **49 of 600 pages with images missing alt text** — Describe images in alt text — helps image search and accessibility. _(e.g. /, /card-maker, /chore-chart-generator, /christmas …)_
- 🟡 **554 of 600 pages with affiliate links lacking rel="sponsored" or nofollow** — Add rel="sponsored noopener" to affiliate links; Google asks for it and it protects rankings. _(e.g. /, /3d-printables, /brightzy, /budget-finance …)_
- 🟡 **501 of 600 pages with no structured data (JSON-LD)** — Add Product / SoftwareApplication JSON-LD so Google can show price and rating rich results. _(e.g. /3d-printables, /brightzy, /budget-finance, /business-templates …)_
- 🟡 **15 pages without share buttons (your site rule)** — Add the share row (X, Bluesky, Facebook, Threads, Pinterest, Copy link). _(e.g. /gig-rush, /greasy-spoon, /midnight-fishing, /orbit-defender …)_

<details><summary>Top performers</summary>

- [/terms](https://buyitprintables.com/terms) — inbound_links: 599 
- [/privacy](https://buyitprintables.com/privacy) — inbound_links: 599 
- [/](https://buyitprintables.com/) — inbound_links: 583 
- [/3d-printables](https://buyitprintables.com/3d-printables) — inbound_links: 566 
- [/christmas](https://buyitprintables.com/christmas) — inbound_links: 566 

</details>

## YouTube

**Profile:** title: buyittradeit  · subscribers: 523 · total_views: 22563 · videos: 265 · country: US

**Stats:** avg views shorts: 199.4 · avg views long: 26.2 · posts analyzed: 200 · avg views: 95.5 · median views: 8.0 · total views: 19099 · posts per week: 2.9 · days since last post: 1 · zero views posts: 17 · breakout posts: 53 · avg views with link: 135.4 · avg views no link: 45.8 · avg views hashtags: 287.0 · avg views no hashtags: 38.3 · best weekday: Wed (avg 293.1) · best hour local: 12:00 (avg 713.3)

- 🔴 **1 video(s) marked Made for Kids that don't look like kids content** — If it isn't for kids: Studio → Content → select → Edit → Audience → 'No, it's not made for kids'. If it is, add a word from its title to kids_ok_keywords in config.yml. _(e.g. buyittradeit  Live Stream)_
- 🟠 **154 of 200 videos have no tags** — Add 5-10 tags: topic, ticker/market, 'futures trading', tool name. _(e.g. Al Bielek; Will $NVDA hold up $QQQ $SOXL #NQ_F $TSLA $SPCX; Bitcoin: The Weekend Reversal — Capitulation or Re)_
- 🟠 **116 of 200 videos have short descriptions (<200 chars)** — First 2 lines = keyword summary; then links, chapters, and hashtags. YouTube search reads descriptions. _(e.g. #NQ_F #ES_F with DJ  FROGGY; Free ai clips; #NQ_F #ES_F)_
- 🟠 **99 of 200 videos don't link to your sites** — Put buyittradeit.com / buyitprintables.com (and the relevant affiliate link) in the first 2 lines of every description. _(e.g. Al Bielek; Traveling Time with AI – Part 1: The Two Bushes; Trader Volatility Toolkit Pro)_
- 🟡 **No channel trailer for new visitors** — Set a 30-60s trailer so non-subscribers see what the channel is about.
- 🟡 **77 titles are under 20 or over 70 characters** — Aim for 40-60 chars with the hook/keyword first. _(e.g. Al Bielek; ai clips scifi; IB Levels)_
- 🔵 **2 kids video(s) marked Made for Kids on purpose** — Fine as-is. Kids videos don't hurt your other videos, but they get no comments, notifications or end screens.
- 🔵 **Shorts average more views (199 vs 26)** — Lean into Shorts for reach; use the other format to convert viewers.

<details><summary>Top performers</summary>

- [You failed ONE day, not your eval 😤 30% off trader tools #Shorts](https://youtu.be/YMVs4RS9H_A) — views: 6999 2026-11-18
- [Free Tools for Streamers: Post Everywhere, Recap & QR Overlay 🔴](https://youtu.be/0UbsrKRHGdE) — views: 2933 2026-10-20
- [NQ for life rap version](https://youtu.be/jJi3vnevMeI) — views: 1479 2026-09-06
- [Midnight Fishing 🎣 Free Retro Game – Play in Your Browser](https://youtu.be/gqI3YF9LDbI) — views: 1243 2026-10-31
- [We Voted Out the Wrong Kid - Clanker Imposter](https://youtu.be/P-Vro6BWxHs) — views: 1238 2026-10-31

</details>

## Twitch

_skipped: Add TWITCH_CLIENT_ID / TWITCH_CLIENT_SECRET secrets (free app at dev.twitch.tv/console)._

## Kick

_skipped: Add KICK_CLIENT_ID / KICK_CLIENT_SECRET secrets (kick.com → Settings → Developer → create app)._

## Dailymotion

**Profile:** screenname: buyittradeit · followers_total: 4 · videos_total: 52 · views_total: 14 · url: https://www.dailymotion.com/buyit_pzd38

**Stats:** posts analyzed: 52 · avg views: 0.3 · median views: 0.0 · total views: 14 · posts per week: 6.5 · days since last post: 5 · zero views posts: 39 · avg views with link: 0.3 · avg views no link: 0.2 · best weekday: Sun (avg 0.7) · best hour local: 22:00 (avg 1.0)

- 🔴 **75% of posts got 0 views** — Posts are not being shown to anyone. Check for labels/flags on the account, and test posts without links, with an image, at a different time of day.
- 🟠 **52 of 52 videos have no tags** — Dailymotion search leans on tags — add 5-10 per video. _(e.g. Traveling Time with AI – Part 1: The Two Bushes; Tradingview; Chart Reader: Is This Chart Bullish or Bearish? Free AI Tool)_
- 🟠 **16 of 52 videos have little or no description** — Add 2-3 sentences describing the tool plus the link to it. _(e.g. Tradingview; Turn Your Stream Into Shorts Free with BuyitStreams; We Voted Out the Wrong Kid - Clanker Imposter)_
- 🟠 **21 of 52 tool ad videos don't link to your sites** — These are ads — every description should link straight to the tool's page.
- 🟡 **No website on the Dailymotion profile** — Set your website to buyittradeit.com or buyitprintables.com.

<details><summary>Top performers</summary>

- [Dragons climax](https://www.dailymotion.com/video/xbl4jm2) — views: 2 2026-10-10
- [Traveling Time with AI – Part 1: The Two Bushes](https://www.dailymotion.com/video/xc2wg1a) — views: 1 2026-12-06
- [Trader Volatility Toolkit Pro](https://www.dailymotion.com/video/xbyhqjq) — views: 1 2026-11-20
- [IB Levels Calculator for NQ & ES Futures (Free)](https://www.dailymotion.com/video/xbxmkyu) — views: 1 2026-11-17
- [White noise maker](https://www.dailymotion.com/video/xbwelji) — views: 1 2026-11-13

</details>

## Odysee

**Profile:** name: @buyittradeit · title: Chess, Futures trading · claims: 2

**Stats:** posts analyzed: 2 · note: Odysee view counts unavailable without login; checked metadata only.

- 🟠 **No channel tags on Odysee** — Add tags (trading, futures, stocks, livestream) — Odysee discovery is tag-driven.
- 🟡 **No Odysee channel cover image** — Upload a cover banner.
- 🟡 **2 of 2 uploads don't link to your sites** — Add your site link in each description.

## Bluesky

**Profile:** handle: buyittradeit.bsky.social · followers: 69 · following: 95 · posts: 202

**Stats:** posts analyzed: 182 · avg engagement: 0.3 · median engagement: 0.0 · total engagement: 59 · posts per week: 2.5 · days since last post: 0 · zero engagement posts: 138 · avg engagement with link: 0.4 · avg engagement no link: 0.3 · avg engagement hashtags: 0.5 · avg engagement no hashtags: 0.2 · best weekday: Fri (avg 0.5) · best hour local: 08:00 (avg 1.4)

- 🟠 **13 link posts show a card with no image** — Your page is missing og:image (see the Site section) or the card was attached before it loaded.
- 🟠 **76% of posts got 0 engagement (small audience: 69 followers)** — Not a penalty — just a small reach. Grow it: reply to bigger accounts in your niche, use 2-4 hashtags, post at your best hour (below), and follow/engage with people who post about the same topics.
- 🟡 **No Bluesky banner image** — Add a banner — profiles without one look inactive.
- 🟡 **20 images posted without alt text** — Add alt text — Bluesky users and feeds favor it.
- 🔵 **Using a .bsky.social handle** — You can switch your handle to your own domain (e.g. @buyittradeit.com) — a free verified-looking handle that also links your site.

<details><summary>Top performers</summary>

- [New free tool: Midnight Fishing 🎣 a free retro fishing game you can play in your browser

Play: buyi](https://bsky.app/profile/buyittradeit.bsky.social/post/3mz6cskjvkk2x) — engagement: 8 2026-10-31
- [New track 🎶 Limit Order. Made this one with Suno, hope you vibe with it! Full songs + live trading s](https://bsky.app/profile/buyittradeit.bsky.social/post/3mxwt4nsx3s26) — engagement: 3 2026-10-15
- [Risk first: before you click buy, know where you're wrong. Set the stop, size the trade so a loss is](https://bsky.app/profile/buyittradeit.bsky.social/post/3n3dezhzwvk2k) — engagement: 2 2026-11-27
- [BuyIt Printables — browser software, tools, games & printables - Black Friday is here now buyitprint](https://bsky.app/profile/buyittradeit.bsky.social/post/3n3bhhgbr3k2e) — engagement: 2 2026-11-27
- [Play Putt Party free on BuyIt Printables: buyitprintables.com

9 holes of retro pixel mini golf righ](https://bsky.app/profile/buyittradeit.bsky.social/post/3mznzi3nef22w) — engagement: 2 2026-11-06

</details>

## Mastodon

**Profile:** acct: @buyittradeit@mastodon.social · followers: 3 · following: 19 · posts: 38 · bot: False

**Stats:** posts analyzed: 30 · avg engagement: 0.3 · median engagement: 0.0 · total engagement: 8 · posts per week: 10.0 · days since last post: 0 · zero engagement posts: 24 · avg engagement with link: 0.3 · avg engagement no link: 0.2 · avg engagement hashtags: 0.3 · avg engagement no hashtags: 0.1 · best weekday: Thu (avg 0.6) · best hour local: 18:00 (avg 1.0)

- 🟠 **4 posts marked sensitive/CW** — Drop the content warning on normal posts; it hides them behind a click.
- 🟠 **1 images without alt text** — Mastodon culture strongly favors alt text; many users won't boost images without it.
- 🟠 **80% of posts got 0 engagement (small audience: 3 followers)** — Not a penalty — just a small reach. Grow it: reply to bigger accounts in your niche, use 2-4 hashtags, post at your best hour (below), and follow/engage with people who post about the same topics.
- 🟡 **No header image** — Upload a header banner.

<details><summary>Top performers</summary>

- [On Fed days, the 2:00 PM ET statement and the 2:30 press conference can move ES and NQ quickly, and ](https://mastodon.social/@buyittradeit/117645765454387939) — engagement: 3 2026-11-19
- [Before taking a trade on ES, NQ, SPY, QQQ, BTC, or natural gas, I pull up the Expected Move Calculat](https://mastodon.social/@buyittradeit/117769981340701646) — engagement: 1 2026-12-11
- [Nasdaq futures (NQ) expected moves, mapped out. Anchor 26,895.50. One standard deviation today is ±5](https://mastodon.social/@buyittradeit/117742315263002547) — engagement: 1 2026-12-06
- [Bitcoin is about 30% lower than this time last year, hovering around $64K.  Largest put position on ](https://mastodon.social/@buyittradeit/117666955428821422) — engagement: 1 2026-11-23
- [Kraken is giving away €500,000 to one winner in its Holiday Deposit Sweepstakes (Nov 20 – Jan 7). En](https://mastodon.social/@buyittradeit/117650127244989148) — engagement: 1 2026-11-20

</details>

## Threads

_skipped: Add a THREADS_ACCESS_TOKEN secret (Meta developer app with threads_basic + threads_manage_insights)._

## Reddit

_skipped: No username in config.yml_

## Tumblr

**Stats:** note: No TUMBLR_API_KEY: metadata from RSS only (no notes counts). · posts analyzed: 20

- 🟡 **7 posts use fewer than 5 tags** — Add more tags (topic, product type, audience).

## Pinterest

**Stats:** recent pins in feed: 24 · note: Pinterest RSS shows your latest ~25 pins (no view/save counts). Add an API token later for analytics. · days since last pin: 0

- 🟠 **2 of 24 recent pins have short/empty descriptions** — Pinterest is a search engine: write 1-2 keyword sentences ("printable Christmas activity pack for kids").

<details><summary>Top performers</summary>

- [Check daily, weekly, and monthly 1 and 2 sigma expected move levels from VIX, VX](https://www.pinterest.com/pin/1101341283919692109/) —  2026-12-11
- [Looking for a fun way to help kids build reading skills at home? Scan the QR cod](https://www.pinterest.com/pin/1101341283919672961/) —  2026-12-11
- [Traveling Time with AI – Part 1: The Two Bushes + @dailymotion](https://www.pinterest.com/pin/1101341283919302734/) —  2026-12-06
- [Print your own Christmas gift wrap and matching gift tags at home. Instant downl](https://www.pinterest.com/pin/1101341283919237892/) —  2026-12-05
- [Learn first signs together. ASL Starter Flash Cards for beginners are $2 during ](https://www.pinterest.com/pin/1101341283918899621/) —  2026-12-01

</details>

## X

_skipped: X has no free read access without an API token. Run the manual checklist in this section (add an X_BEARER_TOKEN secret if you ever get API read access)._
**Manual checklist (do these yourself, takes 5 minutes):**
- [ ] Settings → Privacy and safety → Your posts → UNcheck 'Mark media you post as having material that may be sensitive'.
- [ ] Open your profile in a private/incognito window — if it shows 'This account doesn't exist' or posts are missing, it's restricted.
- [ ] From another account, search `from:<handle>` under Latest — if nothing shows, you have a search ban.
- [ ] Check whether your replies are collapsed under 'Show more replies' on others' posts (reply deboost).
- [ ] Check Settings → Your account → Account information → 'Country' and 'Protected posts' (should be off).


## Not covered automatically

Rumble, Flipboard, Quora, Vero, iHub and Instagram have no free public API for this. Check them by hand: bio has your site link, avatar matches your brand, last post is recent.
