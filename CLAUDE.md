# CLAUDE.md: Daily Briefs knowledge bank

This file is the central knowledge bank for Claude working on Pete's Daily Briefs. **Read it in full before answering any question or making any change**, then read the files it points to. Keep it current: every change that alters behaviour, design, data, process or a decision must update this file in the same commit.

## 1. Read before answering (in this order)

1. `AGENTS.md`: repository rules and hard rules (jobs, weather, Arsenal, links, no paid/AI APIs, Live briefs output).
2. `docs/MASTER-BRIEF-CURRENT.md`: the specification and single source of truth. The newest dated section wins over older wording.
3. `DESIGN.md`: the visual and interaction system (tokens, layout, components, motion, navigation).
4. `docs/CHANGELOG.md`: newest entries first; read at least the last five.
5. `docs/QA-CHECKLIST.md`: what must be checked after material work.

If a request conflicts with the master brief, say so and wait for Pete. If the build conflicts with the brief, the brief wins.

## 2. Keep this knowledge bank up to date

After every change, in the same commit:

| What changed | Update |
| --- | --- |
| Anything at all | `docs/CHANGELOG.md` (new dated entry at the top) and section 5 of this file if the state changed |
| An approved specification change | `docs/MASTER-BRIEF-CURRENT.md` (bump the version) and section 6 here (decision log) |
| Anything visual or interactive | `DESIGN.md` (tokens, component spec and its design history) |
| A new QA expectation | `docs/QA-CHECKLIST.md` |
| Files, scripts, pipeline or workflow | Section 3 or 4 here, and `README.md` |

Never record invented data, sources or test results. Mark anything unverified as unverified.

## 3. Project map

- **Site**: static GitHub Pages app, no build step. `index.html` is the whole single page; `pete/` and `sofia/` redirect to `/?profile=pete|sofia&locked=1&icon=v3`.
- **Live**: Pete https://postworkculture.github.io/daily-briefs/pete/ · Sofia https://postworkculture.github.io/daily-briefs/sofia/ (published from `main`).
- **Front end** (`js/`, `css/`, loaded in order by `index.html`):
  - `js/app.js`: global `state` (declared with `const`, so it is **not** `window.state`), profile loading, paywall gate, greeting, weather/calendar/Arsenal/TV renderers.
  - Renderer patches: `weather-met.js` (icons and 7-day forecast), `weather-extremes.js`, `calendar-view.js` (month view), `home-reminders.js` (bins, clocks, festive, birthdays; exposes `window.briefReminders` and fires `brief-reminders-updated`), `tabs-dida.js` (News, AI, Fun, Dida views, `showBriefView`, 7-day `briefWithinWeek`), `tv-feedback.js`, `tonight-cleanup.js`, `tv-picks-artwork.js`, `scenery-facts.js`, `dida-activities.js` (one activity a day, `DAILY_COUNT`), `dida-library.js`, `hq-birthday-balloons.js`, `story-images-enhance.js`, `arsenal-result-image.js`, `geo-quiz.js` (Geography tile, titled "Today’s Around the World Quiz"; `window.briefGeoQuiz.questionsFor(dateKey)`).
  - `js/dida-fx.js`: canvas bubbles/glints for the Dida tile (`window.didaFx.mount(host, colour)`).
  - `js/sky-weather-fx.js`: canvas weather motion for the Weather tile (`window.skyWeatherFx.set(host, condition)`).
  - `js/living-sky.js` + `css/living-sky.css` (loaded last): the v7 Living sky Home, sky gradient, Your day line, bento tiles, detail sheets, footer Fact of the day, hidden menu (v7.17 compact translucent panel with `.nav-glide`; button removed in v7.23, toggled internally by `window.skyMenu`), back links and browser history.
- **Data** (`data/`): `pete.json`, `sofia.json` (keys: `updatedLabel`, `worldFact`, `weather` incl. `daily`, `hourly`, `yesterdayExtremes`, `calendar`, `arsenal` (Pete only), `lead`, `interests`, `watch`, `watchAlternatives`, `sections` {AI, Arsenal news (Pete), Local news, Sweden (Sofia), Fun}, `refreshStatus`), `fact-catalog.json`, `fact-history.json`, `geo-quiz.json` (quiz bank: `startDate`, `perDay`, `questions[]` with `answer`, `wrong`, `explanation`, `sourceUrl`, `region` (europe/world); played in file order), `tv-picks-history.json`, `story-images.json`, `fun-catalog.json`, `occasions.json`, `calendar-colors.json`, `refresh-status.json`.
- **Pipeline** (`scripts/run_refresh.py` orchestrates; a failing component is carried forward, never the whole edition):
  0. `refresh_gate.py`: `edition_for()` → morning/afternoon/evening slot; scheduled runs publish each slot once (crons in `morning-refresh.yml`).
  1. `refresh.py`: news (Local, AI, Sweden, Arsenal news, Fun; Local shown via `local_display()`: home area wins a place, then newest first), calendar ICS, world fact (`fact_on_theme()`: culture/tradition/record facts first), base weather, Arsenal block. Seven-day news window via `within_news_window()`. Feeds via `fetch_feed()` (browser UA, retries): `google_news()` plus `publisher_news(section)` from `PUBLISHER_FEEDS`; `report_feed_health()` emits warnings. No Bing.
  2. `enrich_weather_v2.py` → `enrich_weather_metoffice.met_weather()`: Met Office daily + `hourly_today()` + England extremes.
  3. `enrich_arsenal.py`, `finalize_arsenal.py`, `enrich_next_fixture.py`.
  4. `enrich_tv_picks.py`: 3 picks, 1–2 documentaries, 6 alternatives; lanes `dark-documentary`, `police-series`, `apple-premiere`, `top-season` (v7.25).
  5. `refresh_story_images.py`.
  6. `validate_brief.py`: protected-rule gate.
  - Runners: Windows task `DailyBriefMorningRefresh` (`scripts/daily_refresh_runner.ps1`) and GitHub Actions `Morning refresh` (backup). `refresh_weather_only.py` runs four times a day.
- **Tests**: `python -m unittest discover -s tests -p 'test_*.py'` (236 tests on 9 Dec 2026; tests must patch `google_news` *and* `publisher_news`, otherwise they make real network calls); `node --test tests/inbox-view.test.cjs`; `python scripts/responsive_ui_check.py` (Playwright, needs `python -m http.server 4173` running; it pins the browser clock to 09:00 on the edition date and opens the hidden menu (via `window.skyMenu`) and sheets through helpers `nav_click`, `open_menu`, `open_sheet`).

## 4. Working notes for Claude sessions

- The cloud sandbox cannot reach the Met Office or TVMaze images (proxy 403). The `daily-briefs` cloud environment (4 Dec 2026) allows `commons.wikimedia.org` and `upload.wikimedia.org`, but Wikimedia throttles the sandbox IP after a few requests (HTTP 429). Wikimedia serves only standard thumbnail widths (https://w.wiki/GHai); use 1920 px renditions. Images from those hosts look broken in sandbox screenshots only. Do not claim the Met Office hourly parser is verified until a real refresh shows `weather.hourly`.
- `pip install -r requirements.txt` fails on the system Python (sgmllib3k); use a venv: `python3 -m venv <scratch>/venv && <scratch>/venv/bin/pip install -r requirements.txt playwright==1.63.0`.
- For Playwright through the sandbox proxy, launch Chromium with `proxy={'server': 'http://127.0.0.1:41817', 'bypass': '127.0.0.1,localhost'}`.
- Preview a stale edition by installing the Playwright clock at that edition's morning; otherwise the seven-day news rule correctly empties the news tiles.
- Work on the branch the session names. **Standing permission (Pete, 30 Nov 2026): after every finished, checked change, merge it to `main` and push without asking** (publishing live means merging to `main`), then push the work branch to match.
- After any build, refresh, deployment or QA task, end with the **Live briefs** section from `AGENTS.md`.
- **Local desktop sessions (Pete's Windows PC)**: the clone lives at `C:\Users\peteb\Documents\AI\Claude\Projects\Daily Brief` with a `.venv` (Python 3.14). Run `git fetch` first: on 9 Dec 2026 this clone was 106 commits behind `origin/main` and held one unpushed commit. Prefix Python with `$env:PYTHONUTF8='1'`. In PowerShell, piping `git show` into Python adds a BOM; read old editions with `subprocess` instead.
- **Doc roles** (single source of truth): the master brief says *what* must exist; `DESIGN.md` says *how it looks*; this file holds project state and Pete's decisions; `AGENTS.md` holds the hard rules (`docs/PROJECT-INSTRUCTIONS.md` is its ChatGPT copy and must match it). When two disagree, the newest dated master-brief section wins.

## 5. Current state (update every session)

- **Specification**: master brief v7.26 (7 Dec 2026): Geography quiz themes are population, wars, name changes, what countries are famous for and food (75 river/sea questions replaced from 7 Dec); v7.25: TV Picks lanes are crime/murder/scandal docs, police series (24 Hours in Custody and similar), new Apple TV+ series or seasons and new seasons of top shows (no sci-fi or sport); v7.24: no "Refreshed" time in the footer; v7.23: burger menu removed (navigation by tiles, sheets and back links); v7.22 (4 Dec 2026): Spotlight mini quiz; Coming up highlighted with a warm tint (writing pad rolled back); v7.21: AI last in Sofia's brief; smaller Dida picture; fact pictures via the Commons API and 1,920 px standard renditions; v7.20: Sofia's Sweden above AI (both full width); Dida canvas bubbles/glints at Weather-rain quality; v7.19: one Dida suggestion a day (single picture-and-steps card); Sofia greeted `Hi Sofia`; v7.18: Local news strictly newest first (Molesey/Hampton Court still win a place); fact of the day on cultures, traditions, records and mind-blowing human facts; v7.17: compact translucent right-aligned menu with fluid hover; v7.16: Geography above AI; after a round it asks for another round, No minimises the tile; v7.15: Geography quiz prefers Europe (mostly 2 European + 1 world question a day, 267 questions); v7.14: Coming up shows the next birthday instead of the clock change; Home Birthday tile removed; v7.13: Arsenal tile shows the next game (any competition) instead of the league position; v7.12: dateline shows the edition name without a time; v7.11: every news list newest first (within the Molesey-first and Claude-first groups); v7.10: Geography quiz tile (3 questions a day, both profiles); v7.9: Home order Coming up before Arsenal, AI above TV Picks; v7.8: Claude/Anthropic AI newest first; three daily editions (05:00/12:30/17:30), interactive Your day, smaller greeting and menu; Around the world tile removed (fact only in the footer); Dida full row; playful Dida mosaic; Molesey/Hampton Court first in Local News. Claude/Anthropic-first AI; framed high-res Fact of the day. Living sky Home, hidden white menu, footer Fact of the day, publisher RSS feeds merged into news, canvas weather motion.
- **Branch**: all work is merged to `main` (v7.26, 7 Dec 2026); work branch `claude/amazing-hawking-r2kpol` mirrors it.
- **GitHub Actions**: running again since 28 Nov (Pete changed the Actions permission; keep "Allow actions created by GitHub"). Scheduled runs fire with delays of up to ~50 minutes (the 12:30 slot ran at 12:48 and 13:20 UTC).
- **Editions (v7.7)**: Afternoon edition verified on 28 Nov (run 410): `edition` recorded, fact of the day unchanged, TV Picks identical to the morning and to `tv-picks-history.json`, Local News led by a Hampton Court story. Evening edition verified on 28 Nov (17:53, push-triggered run after `1b3f76d`): slot `evening`, same fact and TV Picks. The scheduled 17:30 cron had not fired by then (GitHub delay). Bug found and fixed: `refresh.py` overwrote `weather` before the Met Office merge, so earlier hours were lost; `carry_todays_hourly()` now keeps them; first observable on 29 Nov (today's hourly already started at 17:00 in both editions): unverified.
- **Verified on live data (28 Nov, runs 402–405, UI check 309 green)**: Google News works with the browser UA and publisher feeds return items (no feed warnings); Local news 12; AI led by official Anthropic posts with no non-article pages; the fact of the day `al-ayyala-cultural-dance-uae` has a 2,200×1,466 picture; **Met Office hourly verified**: 17 hourly entries (07:00–23:00) with temperature, rain chance and condition from `<table class="forecast-table hourly-table">`.
- **Lessons**: Wikimedia needs the descriptive `UA`; news sites need the browser UA (`NEWS_HEADERS`). Tests must patch `google_news` and `publisher_news`.
- **Open items**:
  - **Publication timing (9 Dec review)**: GitHub's scheduled runs fire hours late (the 8 Dec morning edition published at 15:17 UTC; by 09:41 UTC on 9 Dec no 9 Dec edition existed). The local backup task `DailyBriefMorningRefresh` has failed every day since 18 Nov (result 0x8007010B, invalid directory): it still points at the old `C:\Users\peteb\OneDrive\Documents\...` path. Fix: Pete runs `scripts/install_daily_task.ps1` once from an elevated PowerShell in the current clone.
  - **Front-end review (9 Dec, not yet fixed; each needs Pete's go-ahead)**: Your day plots `weather.hourly` even when `weather.hourlyDate` is not today (yesterday's rain band shown before the morning edition); Coming up sheet always shows "Clocks go back" (never the March change); views render twice per load (`tabs-dida.js` wraps `render` and `app.js` calls `renderProfileViews` again); `renderDay` adds a `document` pointerdown listener on every call; legacy `app.js` weather renderer still references removed ids and "Best outdoors"; `calendar-view.js` freezes "today" at load; Home tiles and News/AI pages filter differently (the top two AI stories on 8 Dec were the same Claude encryption story); stale `?v=` tags on October-changed CSS/JS; 58 px hero padding kept for the removed menu button; Dida offers autumn activities in December; back link pushes history instead of going back.
  - Yesterday in England: carried 7–8 Dec because the runner found no photo for Chillingham, Northumberland; the same lookup works from Pete's PC (Chillingham Castle courtyard), so likely Wikimedia throttling on the runner (unverified). The photo `alt` text is taken from the Commons description and can include Wikidata boilerplate.
  - Arsenal last result: fixed 9 Dec. A completed result without ESPN venue data now takes its stadium from the verified ground table (`home_away_stadium()` in `enrich_arsenal.py`), so it no longer stays carried once the next-fixture card has moved on (Tottenham 1–1, 6 Dec, was stuck behind Brentford 2 Dec). Verified locally against live sources; first published refresh unverified.
  - Geography bank lasts 89 days (until 25 Feb 2027), then repeats; add questions before then (append whole days of 2 `europe` + 1 `world`, keep the total a multiple of 3; themes per v7.26, no rivers/seas). Wikipedia links unverified from the sandbox.
  - 5–7 Dec fact pictures missing (the Commons size lookup failed on the runner, leaving only the refused `?width=2400` link): fixed 7 Dec with the 1,920 px `Special:Redirect` fallback and a 1,920 × 900 rule; **verified** by run 47849821366 (Georgian polyphony, 1,920 × 1,280). Why the lookup failed is unverified.
  - 4 Dec fact picture: fixed in v7.21 and **verified** by the push-triggered refresh (run 47352561800, 14:18 UTC): Gagaku replaced by `italy-pantelleria-bush-vines` with a cached 1,920 × 1,280 picture. Many catalogue facts have small Commons originals (12 of the 15 checked on 4 Dec): the usable reserve is smaller than `fact_reserve.py` reports.
  - Fun is empty: no catalogue events fall in the window; `data/fun-catalog.json` needs new verified events (catalogue maintenance).
  - Fact catalogue: 74 unused entries point at missing Commons files and 11+ are undersized (12 Nov audit); the picture check now skips them, but the reserve of usable facts is smaller than the 90 "unused" reported. Pete to decide on replenishment.

## 6. Decision log (Pete's decisions, newest first)

- **7 Dec 2026**: Top of the page is fine as it is (edition name and date stay; only the footer refresh line went in v7.24). Sofia's AI section now looks fine (closes the 4 Dec query; no build change, so likely a stale cached copy).
- **7 Dec 2026 (v7.26)**: Too many river/sea quiz questions; wants population, wars, changes of name, what countries are famous for, cuisine – interesting things.
- **4 Dec 2026 (v7.25)**: TV Picks should be crime documentaries, new Apple series or a new season of an existing top-10 show, any crime or scandal docs, murder docs, and police series like 24 Hours in Custody. ("Top 10" approximated by TVMaze popularity; sci-fi and sport dropped; 1–2 documentary rule kept.)
- **4 Dec 2026 (v7.24)**: Remove the "refreshed 8:41pm" text from both briefs.
- **4 Dec 2026 (v7.23)**: Remove the burger menu from both briefs. Asked for Sofia's AI to match Pete's: no difference found in the build; asked Pete what differs.
- **4 Dec 2026 (v7.22)**: Spotlight for the quiz. Roll back the Coming up writing pad; give it a slightly different, more special background colour instead.
- **4 Dec 2026 (v7.21)**: Fix the fact picture. AI to the bottom of Sofia's brief. Dida picture slightly smaller so it stays in its frame. Coming up as a writing pad: option A on white with pink writing. Quiz to stand out subtly as a mini quiz: show examples before publishing.
- **4 Dec 2026 (v7.20)**: In Sofia's, Sweden above AI. Dida card effect much higher quality, like the Weather rain.
- **3 Dec 2026 (v7.19)**: Just 1 Dida suggestion a day. Sofia's brief says "Hi Sofia".
- **1 Dec 2026 (v7.18)**: Local news must be in most recent order. With the geography quiz, the fact of the day is about cultures, traditions, Guinness world records or mind-blowing facts.
- **1 Dec 2026 (v7.17)**: Burger menu smaller, more transparent, right-aligned, with ultra-modern fluid hover effects.
- **1 Dec 2026 (v7.16)**: Geography above AI; offer another round when done; No minimises the section. Title it "Today’s Around the World Quiz".
- **1 Dec 2026 (v7.15)**: Quiz questions should prefer Europe but still include other countries.
- **30 Nov 2026 (v7.14)**: Coming up counts down to the next birthday instead of the clock change; remove the duplicate Birthday tile at the bottom.
- **30 Nov 2026**: Merge, publish and push automatically from now on (no need to ask before merging to `main`).
- **30 Nov 2026 (v7.13)**: Show the next Arsenal game (any competition) instead of the Premier League position on the tile.
- **29 Nov 2026 (v7.12)**: Remove the time from the edition label (e.g. Evening edition). Publish v7.10–v7.12.
- **29 Nov 2026 (v7.11)**: Most recent articles listed first (applied everywhere; Molesey-first and Claude-first groups kept).
- **29 Nov 2026 (v7.10)**: A Geography section in both briefs, 3 questions each day.
- **29 Nov 2026 (v7.9)**: Move AI above TV Picks; Coming up before Arsenal.
- **28 Nov 2026 (v7.8)**: "There is no way there is no AI news for 3 days": the AI tile opened with 3–5-day-old Anthropic posts although today's Claude stories were in the data; Claude/Anthropic now lead newest first.
- **28 Nov 2026 (v7.7)**: Go with morning, afternoon and evening editions, but keep the fact of the day and TV Picks the same each day. The menu text and the Good morning greeting were far too big. The Your day weather diagram should show a precise time on hover (tap on phone).
- **28 Nov 2026 (v7.6)**: Remove Around the world next to Dida; just have the fact of the day at the bottom, as it was duplicated.
- **28 Nov 2026 (v7.5)**: The Dida section should show more pictures (too much white space) and be super fun with dynamic moving effects.
- **28 Nov 2026 (v7.4)**: Local news should give preference to any news or events in West or East Molesey or Hampton Court (shown first). The Your day graphic looked better on mobile than desktop (fixed: drawn at real pixel size). Desktop live link showed no news: fresh loads were fine; likely cached old scripts, so every changed script now has a new version tag.
- **28 Nov 2026 (latest)**: Pete only uses Claude: Claude and Anthropic AI stories always have preference. The fact of the day must always have a high-res, visually stunning picture, perfectly framed next to it.
- **28 Nov 2026 (later)**: Remove Did you know?; keep just the fact of the day. AI news must not be empty (it was, because Google News failed). Never use Bing; use other story sources (publishers' own feeds). The desktop rain effect looked out of line; make it a much more dynamic, high-quality effect.
- **28 Nov 2026**: Greeting stays dynamic (Good morning/afternoon/evening). Replace the footer "fact of the day" with a section of simple, fascinating facts you click to find out more, with a small picture and effect ("Did you know?", drawn from already-published verified catalogue facts, excluding the last 30 days). Arsenal tile: last result for two days after a match, otherwise next fixture: approved. Navigation: an ultra-cool, white, dynamic, well-hidden menu; main navigation is by clicking through the single page. Publish when done. Keep detailed CLAUDE.md and DESIGN.md as the knowledge bank, read before answering.
- **27 Nov 2026**: Living sky redesign (v7): sky gradient, Geist, template summary, Your day line, bento tiles with detail sheets, new Home order; remove Markets and UK News; Local/AI/Sweden last 7 days only; Local up to 12; TV Picks 3 with 1–2 documentaries, 6 alternatives.
- Earlier decisions are recorded in `docs/CHANGELOG.md` and the master brief (for example 5 Nov resilient refresh, 28 Oct no paywalls, 24 Sep Career removed and Fun added, 15–16 Oct Anthropic-first AI and wild facts).
