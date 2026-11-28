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
  - Renderer patches: `weather-met.js` (icons and 7-day forecast), `weather-extremes.js`, `calendar-view.js` (month view), `home-reminders.js` (bins, clocks, festive, birthdays; exposes `window.briefReminders` and fires `brief-reminders-updated`), `tabs-dida.js` (News, AI, Fun, Dida views, `showBriefView`, 7-day `briefWithinWeek`), `tv-feedback.js`, `tonight-cleanup.js`, `tv-picks-artwork.js`, `scenery-facts.js`, `dida-activities.js`, `dida-library.js`, `hq-birthday-balloons.js`, `story-images-enhance.js`, `arsenal-result-image.js`.
  - `js/sky-weather-fx.js`: canvas weather motion for the Weather tile (`window.skyWeatherFx.set(host, condition)`).
  - `js/living-sky.js` + `css/living-sky.css` (loaded last): the v7 Living sky Home, sky gradient, Your day line, bento tiles, detail sheets, footer Fact of the day, hidden white menu, back links and browser history.
- **Data** (`data/`): `pete.json`, `sofia.json` (keys: `updatedLabel`, `worldFact`, `weather` incl. `daily`, `hourly`, `yesterdayExtremes`, `calendar`, `arsenal` (Pete only), `lead`, `interests`, `watch`, `watchAlternatives`, `sections` {AI, Arsenal news (Pete), Local news, Sweden (Sofia), Fun}, `refreshStatus`), `fact-catalog.json`, `fact-history.json`, `tv-picks-history.json`, `story-images.json`, `fun-catalog.json`, `occasions.json`, `calendar-colors.json`, `refresh-status.json`.
- **Pipeline** (`scripts/run_refresh.py` orchestrates; a failing component is carried forward, never the whole edition):
  1. `refresh.py`: news (Local, AI, Sweden, Arsenal news, Fun), calendar ICS, world fact, base weather, Arsenal block. Seven-day news window via `within_news_window()`. Feeds via `fetch_feed()` (browser UA, retries): `google_news()` plus `publisher_news(section)` from `PUBLISHER_FEEDS`; `report_feed_health()` emits warnings. No Bing.
  2. `enrich_weather_v2.py` → `enrich_weather_metoffice.met_weather()`: Met Office daily + `hourly_today()` + England extremes.
  3. `enrich_arsenal.py`, `finalize_arsenal.py`, `enrich_next_fixture.py`.
  4. `enrich_tv_picks.py`: 3 picks, 1–2 documentaries, 6 alternatives.
  5. `refresh_story_images.py`.
  6. `validate_brief.py`: protected-rule gate.
  - Runners: Windows task `DailyBriefMorningRefresh` (`scripts/daily_refresh_runner.ps1`) and GitHub Actions `Morning refresh` (backup). `refresh_weather_only.py` runs four times a day.
- **Tests**: `python -m unittest discover -s tests -p 'test_*.py'` (204 tests at v7.2; tests must patch `google_news` *and* `publisher_news`, otherwise they make real network calls); `node --test tests/inbox-view.test.cjs`; `python scripts/responsive_ui_check.py` (Playwright, needs `python -m http.server 4173` running; it pins the browser clock to 09:00 on the edition date and opens the hidden menu and sheets through helpers `nav_click`, `open_menu`, `open_sheet`).

## 4. Working notes for Claude sessions

- The cloud sandbox cannot reach the Met Office, TVMaze images or Wikimedia Commons (proxy 403). Images from those hosts look broken in sandbox screenshots only. Do not claim the Met Office hourly parser is verified until a real refresh shows `weather.hourly`.
- `pip install -r requirements.txt` fails on the system Python (sgmllib3k); use a venv: `python3 -m venv <scratch>/venv && <scratch>/venv/bin/pip install -r requirements.txt playwright==1.63.0`.
- For Playwright through the sandbox proxy, launch Chromium with `proxy={'server': 'http://127.0.0.1:41817', 'bypass': '127.0.0.1,localhost'}`.
- Preview a stale edition by installing the Playwright clock at that edition's morning; otherwise the seven-day news rule correctly empties the news tiles.
- Work on the branch the session names; push only to it unless Pete explicitly allows `main`. Publishing live means merging to `main`.
- After any build, refresh, deployment or QA task, end with the **Live briefs** section from `AGENTS.md`.

## 5. Current state (update every session)

- **Specification**: master brief v7.3 (28 Nov 2026). Claude/Anthropic-first AI; framed high-res Fact of the day. Living sky Home, hidden white menu, footer Fact of the day, publisher RSS feeds merged into news, canvas weather motion.
- **Branch**: v7 and v7.1 merged to `main` on 28 Nov 2026 (fast-forward to `ffe6c91`, Pete's "merge"); work branch `claude/amazing-hawking-r2kpol`.
- **GitHub Actions**: nothing ran between 18 Nov 12:52 UTC and 28 Nov (Actions was effectively off); Pete changed the Actions permission on 28 Nov and run 401 succeeded. Keep "Allow actions created by GitHub" enabled or checkout/setup-python and Pages will fail.
- **Data freshness**: Actions was re-enabled by Pete on 28 Nov (must allow GitHub-created actions); run 401 published the 28 Nov edition. Scheduled runs should resume from the next 05:00.
- **Open items**:
  - Met Office hourly parsing (`hourly_today`) returned nothing on the 28 Nov refresh: the live page structure differs from the fixture. `met_weather()` now logs `::warning title=Met Office hourly not parsed::` with the table structure; read it from the next run's log and fix the parser.
  - 28 Nov refresh: Google News returned no entries to the GitHub runner (Local 0, Arsenal news 0 fresh, AI only from OpenAI's feed). Fixed by browser-UA fetching with retries plus publisher RSS feeds (`PUBLISHER_FEEDS`); the publisher feed URLs were not reachable from the sandbox and are unverified until a run's warnings show which return items.
  - Arsenal last result (24 Nov, 1–1 v Dortmund) lacked summary/stadium, so it was carried forward from 18 Nov.
  - Run 403 (28 Nov) failed: the new picture check fetched Commons with a browser user agent, which Wikimedia refuses, so every candidate failed and the refresh stopped. Fixed: Commons always uses the descriptive `UA`; no verifiable picture → fact text-only + warning, never a stopped edition. Lesson: **Wikimedia needs the descriptive UA; news sites need the browser UA.**
  - Met Office hourly: run 404's samples showed the hourly data is a `<table class="forecast-table hourly-table" data-date=…>` with `7am`-style times; `hourly_today()` now targets it (fixed 28 Nov; confirm `weather.hourly` is non-empty after the next run). `hourly_from_steps()` remains a fallback.
  - Run 404: fact replaced by `al-ayyala-cultural-dance-uae` (2,200×1,466 picture); AI led by 4 official Anthropic posts.
  - Run 402 (28 Nov) confirmed Google News works again with the browser user agent (10 AI stories, 5 Anthropic). It picked `gagaku-imperial-court-music`, whose Commons picture is only 429×189; v7.3 selection now rejects such facts. 11+ catalogue facts are known to be undersized (12 Nov audit).
  - 74 of the unused fact-catalogue entries point at missing Commons files (12 Nov audit); Pete to decide.
  - The UI check's Fun sale-card assertion fails on the stale 18 Nov data (pre-existing).

## 6. Decision log (Pete's decisions, newest first)

- **28 Nov 2026 (latest)**: Pete only uses Claude: Claude and Anthropic AI stories always have preference. The fact of the day must always have a high-res, visually stunning picture, perfectly framed next to it.
- **28 Nov 2026 (later)**: Remove Did you know?; keep just the fact of the day. AI news must not be empty (it was, because Google News failed). Never use Bing; use other story sources (publishers' own feeds). The desktop rain effect looked out of line; make it a much more dynamic, high-quality effect.
- **28 Nov 2026**: Greeting stays dynamic (Good morning/afternoon/evening). Replace the footer "fact of the day" with a section of simple, fascinating facts you click to find out more, with a small picture and effect ("Did you know?", drawn from already-published verified catalogue facts, excluding the last 30 days). Arsenal tile: last result for two days after a match, otherwise next fixture: approved. Navigation: an ultra-cool, white, dynamic, well-hidden menu; main navigation is by clicking through the single page. Publish when done. Keep detailed CLAUDE.md and DESIGN.md as the knowledge bank, read before answering.
- **27 Nov 2026**: Living sky redesign (v7): sky gradient, Geist, template summary, Your day line, bento tiles with detail sheets, new Home order; remove Markets and UK News; Local/AI/Sweden last 7 days only; Local up to 12; TV Picks 3 with 1–2 documentaries, 6 alternatives.
- Earlier decisions are recorded in `docs/CHANGELOG.md` and the master brief (for example 5 Nov resilient refresh, 28 Oct no paywalls, 24 Sep Career removed and Fun added, 15–16 Oct Anthropic-first AI and wild facts).
