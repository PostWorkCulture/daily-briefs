## 18 December 2026: Full bug-fix pass & Living Sky v7.27 unification

- **Sub-page navigation fixed (`css/living-sky.css`)**: Changed `#view-home.sky-home` to `#view-home.sky-home.active` so opening Calendar, Fun, News, Arsenal, AI, Dida or Birthdays hides Home instead of stacking 2,900 px of Home above the destination.
- **05:00 local runner hardened (`scripts/daily_refresh_runner.ps1`)**: Aborts any interrupted `.git/rebase-merge` / `rebase-apply` state before pulling and in the `Catch` block, ensures branch `main`, and clears dirty `data`/`assets` so a failed morning can never jam future 05:00 runs. Local clone cleared of stuck 11 Dec rebase and GitHub push bound to `PostWorkCulture`.
- **Met Office forecast wording (`scripts/enrich_weather_metoffice.py`, `tests/test_metoffice_daily.py`)**: Expanded `CONDITIONS` & `CONDITION_ALIASES` for singular/compound Met Office alt strings (`Light shower` → `Light showers`, `Heavy shower` → `Heavy showers`, `Thick cloud` → `Overcast`, `Light cloud`) and added parent container fallback in `daily_blocks()`, eliminating `"Forecast"` placeholder cards (Saturday 19 Dec now reads `Light showers`).
- **England extremes photo filter (`scripts/enrich_weather_v2.py`, `tests/test_weather_place_matching.py`)**: Added `INTERIOR_DETAIL` regex rejecting indoor/ceiling/plaque/memorial close-ups (e.g. Shobdon church ceiling detail).
- **Arsenal H2H & Windows `strftime` (`scripts/enrich_next_fixture.py`, `tests/test_result_autofill.py`)**: Fixed `normalize_kickoff()` to use `safe_strftime()` and `parse_meeting()` to check `competitions[0].status` when `event.status` is `None`. Live Manchester United H2H now resolves (`Arsenal 2–3 Manchester United · 25 Jan 2026 · ESPN`).
- **Social media & Sweden feeds (`scripts/refresh.py`, `tests/test_section_content_types.py`)**: Added `social_media_post()` rejecting Facebook/Instagram/TikTok/Reddit and `bbc.in`/`fb.me` links from editorial sections; added free public-service Radio Sweden English (`api.sr.se/api/rss/program/2054`) and SVT Nyheter (`svt.se/nyheter/rss.xml`) to `PUBLISHER_FEEDS["Sweden"]` alongside corporate press-wire filtering (`is_sweden_press_wire()`).
- **Fun official URLs (`scripts/fun_activities.py`, `data/fun-catalog.json`)**: Updated `kingston-christmas-market-2026` (`www.kingstonchristmasmarket.co.uk`) and `hampton-court-ice-rink-2026` (`hamptoncourtpalaceicerink.co.uk`) to live HTTP 200 sites; Fun now shows 12 verified active listings.
- **Frontend polish & Living Sky unification (master brief v7.27)**: Added `#skyJump` quick-jump frosted pill bar (`index.html`, `js/living-sky.js`, `css/living-sky.css`); unified `.sky-sheet .forecast-strip` into 7 frosted columns on desktop (scroll-snap on mobile) and softened sub-page `.tab-panel` / `.calendar-page` / `.birthday-panel` surfaces into frosted Living Sky glass; added `.coming-badge` countdown pills, subtle Arsenal crimson rim & `Matchday`/`Tomorrow` badge, `.day-now-temp` readout, multi-day timed event clamping (`dayRelHour()`), dynamic `<meta name="theme-color">`, `escHtml()` in `js/app.js`, hidden empty `#tvPreferences`, removed `loading="lazy"` on Fact img, gated hidden-menu pointer listeners, and bumped cache tags to `?v=20261218-v7-28`.
- **Validation**: Refreshed today's edition (`scripts/run_refresh.py`) and verified `validate_brief.py`, 243 Python tests, 5 Node tests, `responsive_ui_check.py` (mobile, desktop, widescreen), and Playwright screenshots across Home, sheets, and sub-pages.

## 9 December 2026: Review fixes (Pete: "fix all of the found, not fixed parts")

- **Your day** (`js/living-sky.js`): hourly values are plotted only when `weather.hourlyDate` is today (London date); otherwise the line and rain band stay off and the note reads "Today’s hourly Met Office temperatures are not in this edition yet." Today's forecast is matched on the Europe/London date, so a phone on Swedish time still finds it. The tooltip's document listener is added once instead of on every redraw (every 5 minutes, resize and focus).
- **Coming up** (`js/home-reminders.js`): the clocks card shows the next change either way: "Clocks go forward · Sunday 28 March" (last Sunday of March) as well as "Clocks go back" in October. It never showed the March change before.
- **Pages render once per load** (`js/app.js`, `js/tabs-dida.js`): `loadProfile()` rendered the News, AI, Fun and Dida views twice. Verified in the browser: one Dida mount per load.
- **One list for Home and the pages** (`window.briefLists` in `js/tabs-dida.js`): the Local news, Sweden and AI Home tiles and the News/AI pages now use the same filters (seven days, "what's on" excluded, duplicate local stories removed, non-article pages hidden, stock-market items last in the Claude group). Verified identical for Pete and Sofia.
- **Duplicate AI story**: 8 Dec carried five reports of "Anthropic bans/blocks/bars/locks down Claude ... encryption/codebreaking". Synonyms added to `AI_STORY_SYNONYMS` (`scripts/refresh.py`) and the browser mirror; one copy is kept. New test in `tests/test_ai_dedupe_and_chinese.py`.
- **Calendar page** (`js/calendar-view.js`): "today" is read fresh, so a page left open overnight highlights the right day and Today jumps there.
- **Back link** (`js/living-sky.js`): `← Today's brief` returns to the Home history entry instead of adding a new one, so the phone's Back gesture leaves the brief rather than reopening the page just left.
- **Removed leftovers**: the 58 px mobile hero padding kept for the removed menu button (`css/living-sky.css`); the menu-button scroll listener; `worldDetail()` (its container no longer exists); the legacy `renderWeather()` in `js/app.js` no longer touches removed elements or shows "Best outdoors" (it could throw on a slow load and blank the brief).
- **Dida** (`js/dida-activities.js`): the two fallen-leaf activities appear only in September–November.
- **Cache tags**: every CSS/JS link in `index.html` and `js/calendar-cleanup.js` now carries `?v=20261209-v7-27` (several still had September/October tags).
- **Yesterday in England** (`scripts/enrich_weather_v2.py`): Commons lookups wait and retry on HTTP 429/5xx (`commons_get()`), so a throttled runner no longer gives up on a place photo; Commons "Wikidata has entry …" template text is dropped from photo alt text (`photo_alt()`). Tests added.
- **Fun**: 12 verified dated events added to `data/fun-catalog.json` for December–February (Chessington, Bentall Centre Santa's Grotto, Orleans House Gallery, Richmond Park winter carriage rides, Bushy Park carols, Brooklands Museum, Kingston STWC grotto, Kempton Steam Museum, Landmark Arts Centre panto). Each official page returned 200 and every evidence string was found (checked twice). Three older entries now fail their page check and are skipped by the refresh: `kingston-christmas-market-2026` (404), `christmas-at-kew-2026` and `hampton-court-ice-rink-2026` (403). Fun shows the new events after the next refresh.
- **Fact pictures** (`data/fact-catalog.json`): 56 unused facts whose Commons file was missing or too small now point at freely licensed Commons photos of at least 2,200 × 1,000 (only `image`, `imagePage` and `photoCredit` changed; sizes rechecked through the Commons API). A second pass (Pete: "if there are no facts with pictures then find some more") replaced the weak matches with pictures that show the subject (a truffle dog hunting, a charreada, a caber toss at Helensburgh, Kaustinen fiddlers, a polonaise), swapped the Hardanger fiddle and duduk portraits for landscape photos, and found pictures for 20 of the remaining facts. Four facts with no free picture on Commons were retired (`editorialStatus: "retired"`: Krakelingen, punto cubano, Rabinal Achí, quan họ) and replaced by four new facts taken from their UNESCO pages: Kırkpınar oil wrestling, the Mevlevi Sema, Kabuki stage machinery and Indonesian batik. **All 81 unused on-theme facts now have a free picture of at least 2,200 × 1,000** (independently rechecked through the Commons API). Sutartinės and Makonde keep portrait pictures (Commons has no landscape one); the card crops them to their centre.
- **AGENTS.md / docs/PROJECT-INSTRUCTIONS.md**: the jobs rule now opens "No job listings appear anywhere in the brief" (it said "Jobs belong only in Career", which was removed on 24 September). Same rule otherwise.
- **Checks**: full Python suite and Node test pass; `responsive_ui_check.py` passes on mobile, desktop and widescreen; browser checks on both profiles (stale-hour note, clocks forward card, single render, Home/page lists identical, back link, Sofia's tile order, mobile hero width).

## 9 December 2026: Docs brought back in line with v7.26

- **`DESIGN.md`**: removed stale descriptions that contradicted the brief (dateline time, footer refresh line, Birthday tile span, menu button shown as live); Sofia's `Hi Sofia` added; the second Coming up row is labelled as its surface. **`docs/QA-CHECKLIST.md`**: footer has no refresh time; full refresh targets 05:00 (not 06:00). **`docs/PROJECT-INSTRUCTIONS.md`**: now matches `AGENTS.md` (reads CLAUDE.md and DESIGN.md; Live briefs output). **`CLAUDE.md`**: doc roles, local-PC working notes, test count, and the open items from a full review (late GitHub schedule, broken local task path, front-end bugs). No build change.
- **Conflict noted, not changed**: the AGENTS.md hard rule still opens "Jobs belong only in Career" although Career was removed on 24 September; the rest of the rule is correct. Left for Pete.

## 9 December 2026: Arsenal latest result stuck on Brentford (2 Dec); unpushed 13 Nov work landed

- **Problem (found in a full review)**: since 6 December every edition carried `arsenal.lastResult` forward, so Pete's brief still showed Brentford 1–1 (2 Dec) instead of Tottenham Hotspur 1–1 Arsenal (6 Dec). ESPN returned no completed matches, so the stadium could only come from the previous edition's next-fixture card; the 6 Dec evening run already had a next fixture of Real Madrid, so that reuse never matched again and the result stayed incomplete (no stadium, so no summary) for good.
- **`scripts/enrich_arsenal.py`**: new `home_away_stadium()`. When the stadium is still missing and the feed says whether Arsenal were home or away, the ground comes from the same verified table the next-fixture card uses (`enrich_next_fixture.stadium_for()`: Emirates Stadium at home, `STADIUMS` away). Never for a final or the Community Shield (possible neutral ground) or a ground not in the table; the fail-closed rule for any other missing field is unchanged.
- **Checked live (9 Dec, local run, data restored afterwards)**: `Sun 6 Dec · Tottenham Hotspur 1–1 · Tottenham Hotspur Stadium · Premier League · 4:30pm`, scorers from BBC Sport (Kudus 37'; Gabriel Magalhães 74'), summary composed by `with_factual_summary()`.
- **Tests**: two new tests in `tests/test_result_autofill.py`.
- **Also landed**: the 13 November commit (Bridgefoot, Cumbria weather extreme and 5 wild facts) had been made on the local clone but never pushed; it is rebased onto v7.26 and pushed with this change.

## 7 December 2026: Header unchanged; Sofia's AI confirmed

- **Pete**: "Top of the page fine." The header keeps the edition name and date; no build change.
- **Pete**: "Sofia's also now looks fine." Closes the 4 Dec AI query with no build change (a stale cached copy remains the likely cause, unverified).

## 7 December 2026: Geography quiz on population, wars, name changes, fame and food (master brief v7.26)

- **Pete**: "There's too many questions about rivers/seas in the quiz and not that interested in them." Then: "I want population, wars, changes of name, countries famous for, cuisine – interesting things."
- `data/geo-quiz.json`: from today's set (index 24, 7 Dec) onward, 75 water-themed questions (rivers, seas, lakes, straits, oceans, waterfalls, canals) were replaced in the same slots and regions (51 Europe, 24 world) by new questions: name changes (Leningrad, Stalingrad, Constantinople, Kristiania, Siam, Ceylon, Burma, Saigon, Bombay, Persia, Zaire…), wars (Waterloo, Winter War, Hastings, Westphalia, Falklands, Opium Wars, Korean armistice…), population (UK, Sweden, Iceland, Malta, Berlin, Vatican, USA, Indonesia), famous for (sauna, Lego, fado, flamenco, Rubik's Cube, tulip mania, Oktoberfest, ABBA, Bollywood, Sudan's pyramids…) and cuisine (paella, goulash, pierogi, moussaka, Sachertorte, haggis, borscht, kimchi, ceviche, pho, poutine, tacos al pastor…). Same-day answers stay distinct; the cycle stays 267 questions. Today's quiz changed mid-day, so answers already given today no longer show.
- Already-played days (29 Nov–6 Dec) are unchanged. Three remaining questions only mention water in passing (Baku, the Caucasus, Finland's lakes).
- `tests/test_geo_quiz.py`: at most 3 water-themed questions from 7 Dec onward.
- **Unverified**: facts written from knowledge; Wikipedia links not opened from the sandbox.

## 7 December 2026: Fact of the day picture restored

- **Found while checking the quiz**: no fact picture since 5 Dec (Gagaku 5 Dec, Kecak 6 Dec, Noh 7 Dec). The 7 Dec refresh log shows all 15 candidates failing fast with `HTTPError` (the Commons size lookup evidently failed, so only the refused `?width=2400` link was tried), The text-only fallback (Noh) was rightly refused: its original is only 1,500 px wide, so the 1,920 px copy was upscaled.
- `scripts/refresh.py`: `standard_width_link()` tries the 1,920 px `Special:Redirect` link when the size lookup fails; the size rule is now the published size only (at least 1,920 × 900, as `validate_brief.py` already checks; originals of 1,920–2,199 px are no longer skipped); the warning names the HTTP status.
- Tests: the standard-width link is tried first without a size lookup; a 2,000 px original is accepted, a 1,600 px one is not. 233 tests pass.
- **Verified** by the push-triggered refresh (run 47849821366, 15:06 UTC): the size lookup worked, Noh was skipped for its 1,500 px original, and `georgia-polyphonic-singing-ensemble-basiani` was published with a cached 1,920 × 1,280 picture (today's fact therefore changed mid-day). The cause of the earlier failed lookups on the runner is unverified (the sandbox gets HTTP 429 from Wikimedia).
- Follow-up: the cache step keeps the original-size check, so an upscaled copy of a small original is never published.

## 4 December 2026: TV Picks follow Pete's crime and police list (master brief v7.25)

- **Pete**: "TV picks should be: Crime Documentaries / New Apple Series or new season of existing top 10 announced / Any crime or scandal docs / Murder docs / Police series like 24 hours in custody or similar etc."
- `scripts/enrich_tv_picks.py` `preference_lane()`: lanes are now `dark-documentary` (crime, murder, scandal, police or forensic documentaries; war/history no longer qualify on their own), `police-series` (police reality/factual shows such as 24 Hours in Custody, and scripted Crime dramas with police or detective terms), `apple-premiere` (Apple TV+ episode 1) and `top-season` (episode 1 of a show with TVMaze weight ≥ 90, the stand-in for "top 10"). Sci-fi, sport and generic thriller/mystery lanes removed; Reality is no longer excluded outright (only police reality passes). Weights for `silo`, sci-fi and sport removed; `police`, `custody` and `detective` added.
- `validate_brief.py` and `responsive_ui_check.py` accept the new lanes (and still the old ones, so today's carried-forward picks pass).
- Tests: sport is never eligible; police series and top-show seasons are eligible; Silo no longer qualifies. 230 tests pass.
- **Unverified**: TVMaze is blocked from the sandbox; the push-triggered refresh on GitHub is the first real run.

## 4 December 2026: Refresh time removed from the footer (master brief v7.24)

- **Pete**: "Remove the e.g. refreshed 8:41pm text from both too."
- `js/living-sky.js` `footer()`: the `.sky-refresh` line is no longer rendered (without the time it would only repeat the header date). Version tag bumped.
- **Validation**: Playwright (phone, both profiles): no "refreshed" text on the page, Fact of the day still shown, no page errors. `responsive_ui_check.py` passes on mobile, desktop and widescreen.

## 4 December 2026: Burger menu removed (master brief v7.23)

- **Pete**: "Make Sofia's AI section the same format and rules as mine." No difference found: both data files hold the same 10 AI stories (one `ai` list in `refresh.py`), and in Playwright both Home AI tiles are full width (`tile-ai tile-wide`) with the same 4 stories, and the AI pages are identical. Asked Pete what differs; a cached older copy on Sofia's phone is the likely cause (unverified).
- **Pete**: "Then remove the burger menu from both, it's not needed."
- `index.html`: `#skyMenuButton` hidden; `css/living-sky.css`: `.sky-menu-button{display:none!important}`; `js/living-sky.js`: `window.skyMenu` exposes the internal menu toggle. Version tags bumped.
- `scripts/responsive_ui_check.py`: `open_menu`/`close_menu` use `window.skyMenu`; the menu hover-colour check is replaced by a check that no menu button is visible; the navigation loop no longer measures the button.
- **Validation**: Playwright on a phone for both profiles: menu button not visible; from each Home tile's sheet, every destination opens (Calendar, Fun, Birthdays, News, AI, Dida, and Arsenal for Pete) with a visible back link; no page errors. `responsive_ui_check.py` passes on mobile, desktop and widescreen; 228 tests pass.

## 4 December 2026: Spotlight mini quiz; Coming up highlighted (master brief v7.22)

- **Pete**: "Spotlight for quiz." "Also let's roll back the coming up and instead just give it a slightly different, more special background colour to show that it's different and more important than the other cards."
- `css/geo-quiz.css`, `js/geo-quiz.js`: Spotlight (circling gradient edge, per-card progress bar `--p`, lettered answers, `Mini quiz` chip with answered count, then score and streak).
- `css/living-sky.css`: writing pad removed; `.tile-coming` warm amber-to-rose tint, warm edge and glow. `index.html`: Caveat font removed; version tags bumped. `scripts/responsive_ui_check.py`: Coming up's title is back in the light-ink check; new check that its background differs from the other tiles.
- **Validation**: Playwright on desktop and phone: fresh quiz, one answer (`Mini quiz · 1 / 3`), full round (`Mini quiz · 2/3 today`, Another round prompt), no page errors; Coming up screenshot beside Weather, Today and Arsenal. `responsive_ui_check.py` passes on mobile, desktop and widescreen; 228 tests pass.

## 4 December 2026: AI last for Sofia; Coming up writing pad; smaller Dida picture; fact picture fix (master brief v7.21)

- **Pete**: "Yes, fix the fact picture and also move AI to the bottom of Sofia's brief." "Make the activity picture in Dida slightly smaller so it doesn't cross out of its frame box." "Change Coming up to be more of a writing pad/shopping list style - show that before publish too." "Option A out of the 3 for Coming up but with a white background, and use a pink instead of the red writing." Quiz restyle: three previews shown, waiting for Pete's choice (not published).
- **Fact picture, cause** (checked from this sandbox once `commons.wikimedia.org` and `upload.wikimedia.org` were allowed): the 4 Dec run warned "no high-resolution picture cached". Gagaku's Commons original is 429 × 189; 12 of the next 15 candidates have originals below 2,200 × 1,000 (via the Commons API); `upload.wikimedia.org` now answers non-standard thumbnail widths (the catalogue's `?width=2400`) with HTTP 400 "Use thumbnail sizes listed on https://w.wiki/GHai" and original files with HTTP 429. So the 15-download limit ran out and the fallback published Gagaku text-only.
- **Fact picture, fix** (`scripts/refresh.py`): `commons_prefetch()` (Commons API, 50 titles per call) gives every candidate's original size; `fact_picture_too_small()` skips small ones without downloading; `download_fact_image()` fetches the 1,920 px standard rendition (`commons_rendition()`), then the old link; `_get_with_retry()` waits 4/10/20 s on HTTP 429; only real downloads count towards `FACT_IMAGE_CHECK_LIMIT`. `validate_brief.py` now requires the cached picture to be at least 1,920 × 900. `run_refresh.py` passes each step's `::warning` lines through (they were captured and dropped). 3 new tests (228 pass).
- **Verified on GitHub**: this sandbox's IP is throttled by Wikimedia (HTTP 429), but the push-triggered refresh (run 47352561800, 14:18 UTC) re-checked today's fact, replaced Gagaku with `italy-pantelleria-bush-vines` and cached its 1,920 × 1,280 picture. The Responsive UI check run beside it (47352561778) failed only because it tested the commit before that refresh (Gagaku, no picture).
- `js/living-sky.js` `layout()`: AI moves after Dida for Sofia. `css/living-sky.css`: Coming up writing pad; Dida picture 92% with margin, 1fr/1fr columns, `isolation:isolate`, picture `border-radius:inherit`; `js/dida-fx.js` tilt ±3°/±4°. `index.html`: Caveat font; version tags bumped.
- `scripts/responsive_ui_check.py`: Coming up's title is no longer on the dark canvas; a new check confirms the white pad, Caveat items and pink dates.
- **Validation**: Playwright screenshots (Pete desktop, Sofia desktop and phone): tile order ends `tvTile, didaTile, aiTile` for Sofia and `aiTile, tvTile, didaTile` for Pete; Dida picture tilted to the corner stays inside its tile; no page errors. `responsive_ui_check.py` passes on mobile, desktop and widescreen (scratch copy with a stand-in fact picture, as on 4 Dec v7.20).

## 4 December 2026: Sweden above AI; high-quality Dida motion (master brief v7.20)

- **Pete**: "In Sofias move sweden above AI section. In both briefs change the Dida card effect to something much higher quality, same quality as the rain in weather."
- `index.html`: `#swedenTile` now precedes `#aiTile`; `js/living-sky.js` `layout()` makes both `.tile-wide` (full rows); `css/living-sky.css` `.tile-sweden.tile-wide`.
- New `js/dida-fx.js` (`window.didaFx.mount(host, colour)`): canvas bubbles, glints and bokeh, pointer repel, tap to pop, 3D picture tilt with sheen; DPR-aware, pauses off-screen/hidden, off under reduced motion. `didaTile()` mounts it on a stable `.dida-fx` layer in `#didaTile`; the CSS confetti and bob are removed. Version tags bumped.
- **Validation**: Playwright screenshots (phone and desktop, both profiles): bubbles render behind the card, hover tilts the picture, no page errors; Sofia: Sweden top 1421 px, AI 1629 px, both 1382 px wide on desktop. 225 tests pass. `responsive_ui_check.py` passes on mobile, desktop and widescreen, run on a scratch copy whose fact picture was a local stand-in: today's edition has no `localImage` for the fact (Wikimedia picture not cached), so the check's picture wait fails in the sandbox with or without this change.

## 3 December 2026: One Dida suggestion a day; Hi Sofia (master brief v7.19)

- **Pete**: "Make it just 1 suggestion a day for Dida. Make it so if my wife Sofia opens it on her phone it says Hi Sofia."
- `js/dida-activities.js`: `DAILY_COUNT = 1`; the rotation advances one activity per day (was four), so all 12 come round every 12 days. `js/living-sky.js` `didaTile()`: a single `.dida-solo` card (picture with `Today's adventure` badge beside the title and numbered steps); sheet shows the one card. `css/living-sky.css`: `.dida-solo` layout.
- `js/app.js` `greetingFor(profile)`: `Hi Sofia` for Sofia, time-of-day greeting for Pete; used by `render()` and `living-sky.js` `refreshGreeting()`. Assumption: "on her phone" means her brief on any device.
- `scripts/responsive_ui_check.py`: expects `Hi Sofia` and one Dida card. Version tags bumped.
- **Validation**: Playwright on a 390 px phone (Sofia: `Hi Sofia`, one Dida card) and 1440 px desktop (Pete: `Good evening, Pete`, one Dida card), no page errors. `responsive_ui_check.py` passes on mobile, desktop and widescreen.

## 1 December 2026: Local news newest first; culture-and-records fact of the day (master brief v7.18)

- **Pete**: "Local news is still not in most recent order. Now that we have geog quizz, make the fact of the day around cultures, traditions, guiness world records or crazy mind blowing facts."
- Local news: `scripts/refresh.py` `local_display()` (home-area stories win a place, then newest first) replaces `home_area_first()` at all three call sites; `validate_brief.py` now asserts newest first; `js/tabs-dida.js` `briefLocalOrder()` and the Home tile use the same rule, so the live page is in date order straight away.
- Fact of the day: `FACT_THEME`/`FACT_GEOGRAPHY` and `fact_on_theme()` in `refresh.py`; `world_fact_for_today()` picks on-theme facts first (88 of the 94 unused catalogue facts qualify; 6 nature/geography ones are held back). Next candidates include Vanuatu sand drawing, mariachi, flamenco, tango and gagaku. Today's fact is unchanged.
- **Validation**: 225 tests pass (new: home-area keeps its place but display is newest first; culture/record facts beat geography facts). Local order on the current data is strictly newest first. `responsive_ui_check.py` passes. `validate_brief.py` fails locally only on "stale TV Picks" because the sandbox date is ahead of the data, not on these changes.

## 1 December 2026: Compact translucent menu with fluid hover (master brief v7.17)

- **Pete**: "The burger menu should open as a smaller, more transparent menu that is aligned to the right and should also have some ultra modern, cool hover over effects that are very fluid."
- `css/living-sky.css`: `#primaryNav` is a 264 px right-aligned frosted panel (was full-screen white) that springs open from the button; rows slide in; `.nav-glide` highlight, haloed dots, row nudge. `js/living-sky.js`: the glide element follows hover/keyboard focus and the pointer (`--gy`, `--gh`, `--gc`, `--mx`, `--my`); a click outside closes the menu. Version tags bumped.
- **Validation**: Playwright screenshots on desktop and mobile (panel 264 × 398 px at top right, glide on News), outside click closes, no page errors. `responsive_ui_check.py` (menu colours, dots, single column, navigation) passes on mobile, desktop and widescreen.

## 1 December 2026: Geography above AI; another round or minimise (master brief v7.16)

- **Pete**: "Geography should appear above AI section then when the quiz is done it should ask if you want another round, if no is chosen then the section minimises."
- `index.html`: `#geoTile` moved between Local news and AI. `js/geo-quiz.js`: `Another round?` Yes/No after each completed round, extra rounds (`roundSet()`, day + 43 + k), minimised bar (`.geo-min`, `.geo-mini`) stored per day in `localStorage` (`geoQuiz:{profile}:ui`); streak now counts the daily round only. `css/geo-quiz.css`: prompt, pills, minimised bar. Version tags bumped.
- Renamed on screen to **Today’s Around the World Quiz** (Pete: "and name it Todays Around the World Quizz"); the heading wraps to two lines on a 360 px phone, with no overflow.
- **Validation**: Playwright on desktop and mobile: answer 3, Yes, round 2 has three new questions, answer, No, tile shrinks (97 px desktop) and stays minimised after reload, `Play another round` starts round 3; no page errors, no horizontal overflow. 223 tests and `responsive_ui_check.py` pass.

## 1 December 2026: Geography quiz prefers Europe (master brief v7.15)

- **Pete**: "Give a preference in the quiz questions for more Europe based but still include other countries."
- `data/geo-quiz.json`: `region` on every question; 93 new European questions (capitals, rivers, mountains, islands and seas, several UK, Scandinavian and local ones such as Bushy Park); reordered after the first three days so days are mostly 2 Europe + 1 world, with no repeated answer within a day. 267 questions = 89 days.
- `tests/test_geo_quiz.py`: region field, at least 60% Europe, every later day has a European question, at least 85% of later days have two, no repeated answers in a day. 223 tests pass; `responsive_ui_check.py` passes. New Wikipedia links not openable from the sandbox: unverified.

## 30 November 2026: Next birthday in Coming up; Birthday tile removed (master brief v7.14)

- **Pete**: "Instead of when clocks go back have a countdown to whoevers birthday is next, then remove the then duplicate birthday section at the bottom."
- `js/living-sky.js` `comingFace()`: the `Clocks go back` row is replaced by the next birthday from `window.briefReminders.sortedOccasions()` (with `turning N`); `birthdayTile()` and the `#birthdayTile` markup are removed. Version tag bumped.
- **Validation**: Playwright on both profiles (30 Nov): Coming up reads `Recycling · Today`, `Adina’s birthday (turning 5) · Today`, `Christmas Day · In 25 days`; no Birthday tile; no page errors. `responsive_ui_check.py` passes on mobile, desktop and widescreen.

## 30 November 2026: Tiles no longer glitch while scrolling

- **Pete**: "When you scroll down some of the sections appear temporarily cut in half/half glitched."
- Cause (most likely): every tile and the Fact of the day card used `backdrop-filter: blur(22px) saturate(140%)` over the fixed full-page sky layer, so the browser re-blurred about a dozen large tiles on every scroll frame and painted some in halves. The sky behind is a smooth gradient, so the blur added nothing visible. Removed from `.tile` and `.sky-fact` in `css/living-sky.css` (menu button, back link and sheet keep theirs); version tag bumped.
- **Validation**: full-page screenshots before/after on desktop and mobile look the same (mean pixel difference about 1%). `responsive_ui_check.py` passes. The glitch itself could not be reproduced in the headless browser, so the fix is unverified until seen on Pete's devices.

## 30 November 2026: Standing permission to publish

- **Pete**: "Yes, merge/publish/push automatically moving forward." Recorded in `CLAUDE.md` (working notes and decision log). v7.13 merged to `main`.

## 30 November 2026: Arsenal tile shows the next game, not the league position (master brief v7.13)

- **Pete**: "Show the next Arsenal game (whichever competition) instead of the place in premier league table."
- `js/living-sky.js` `arsenalTile()`: the `ars-pos` block is gone from the tile; after a recent result the next fixture follows it (`.ars-next`, `css/living-sky.css`). Version tags bumped.
- `scripts/responsive_ui_check.py`: `edition_clock()` now views an edition just after its `edition.publishedAt` when that is later than 09:00; the evening edition held Local stories from 17:00, which the browser correctly treated as future-dated at 09:00, so the Local News order check failed on the check itself, not the page.
- **Validation**: Playwright on the 29 Nov evening data: `Last result · Arsenal 2–2 Manchester City`, then `Next · Premier League · Brentford (A) · Wed 2 Dec · 8:15pm`; no page errors. `responsive_ui_check.py` passes on mobile, desktop and widescreen.

## 29 November 2026: Edition label without time (master brief v7.12)

- **Pete**: "Remove times from e.g. evening edition." `editionLabel()` in `js/living-sky.js` now returns the edition name only (was `Evening edition · 17:53`). Footer refresh time unchanged.
- **Merged to `main`** with v7.10 (Geography quiz) and v7.11 (newest first), at Pete's go-ahead.

## 29 November 2026: Most recent articles first (master brief v7.11)

- **Pete**: "Ensure that most recent articles are listed first."
- Found out of order: the Home AI tile kept non-Claude stories in refresh order; the Sweden list on the News page and Arsenal Club news kept source order. Now all newest first (`js/living-sky.js` `claudeFirst()` also uses the AI page's tiers; `js/tabs-dida.js` Sweden; `js/app.js` Club news). Molesey/Hampton Court-first and Claude-first groups are kept, newest first within them. Script version tags bumped.
- **Validation**: Playwright read the displayed order of every list against `publishedAt` on the 28 Nov data (Pete and Sofia): all newest first within their groups, no page errors. 222 tests and `responsive_ui_check.py` (mobile, desktop, widescreen) pass.

## 29 November 2026: Geography quiz (master brief v7.10)

- **Pete**: "I want a section in both briefs to help learn geography, possibly 3 questions each day."
- New `data/geo-quiz.json` (174 hand-written questions, each with an explanation and a Wikipedia link), `js/geo-quiz.js`, `css/geo-quiz.css`, and a `#geoTile` in `index.html` after Dida. Same 3 questions for both profiles each London day; answers and streak in `localStorage` (per device).
- **Validation**: new `tests/test_geo_quiz.py` (catalogue shape, 4 distinct options, explanation, Wikipedia source); 222 tests pass. Playwright: answering, persistence after reload, sheet, no horizontal overflow on desktop and mobile, no page errors; `responsive_ui_check.py` passes on mobile, desktop and widescreen. The Wikipedia links could not be opened from the sandbox (proxy 403): unverified.

## 29 November 2026: Home order, Coming up before Arsenal, AI above TV Picks (master brief v7.9)

- **Pete**: "Move AI section above tv picks. Coming up before arsenal."
- `index.html`: tiles reordered to Weather, Today, Coming up, Arsenal, Local news, AI, Sweden, TV Picks, Dida, Birthday. No CSS or JS change (Coming up and Arsenal still pair side by side; Pete's AI still spans the row).
- **Validation**: `responsive_ui_check.py` passes on mobile, desktop and widescreen.

## 28 November 2026: Claude-first AI is now newest first (master brief v7.8)

- **Pete**: "There is no way there is no AI news for 3 days." The evening edition held fresh stories (Karpathy/Claude Code, a Claude response story, the OpenAI–Apple countersuit, DeepSeek), but `anthropic_first()` and the browser's `claudeFirst()` pinned Anthropic's own posts (23–25 Nov) above them, so the AI tile opened with 3–5-day-old items. Both now order the Claude/Anthropic group newest first (stock chatter last). Test updated; 220 tests pass.

## 28 November 2026 (fix): keep earlier hours through the full refresh

- Afternoon edition verified (run 410: `edition` afternoon, same fact and TV Picks as the morning). Its `weather.hourly` started at 17:00 because `refresh.py` replaced the weather block before `enrich_weather_v2.py` could merge in the morning's hours. New `carry_todays_hourly()` in `refresh.py` keeps today's hourly values for the merge. Test added.

## 28 November 2026: Morning, afternoon and evening editions; interactive Your day; smaller type (master brief v7.7)

- **Pete**: "Go but obviously keep the fact of the day each day and TV picks. The text when the burger menu is way too big as so is the Good morning Pete. The weather diagram you should be able to hover over (click on phone) to see a precise time in the day."
- **Editions**: `scripts/refresh_gate.py` gains `EDITIONS`/`edition_for()`/`published_edition()`; scheduled runs publish Morning 05:00, Afternoon 12:30 and Evening 17:30 (London) once each (`morning-refresh.yml` adds `30 11-13,16-18` and `0 12-13,17-18` UTC retries). `refresh.py` writes `edition` into both profiles and carries today's TV Picks/alternatives forward; `enrich_tv_picks.py` keeps today's picks (`todays_picks_already_published`). The fact of the day already reuses today's history row.
- **Weather**: `keep_earlier_hours()` keeps today's past hourly values (flag `earlier`) across weather refreshes; `hourlyDate` added.
- **Front end**: dateline shows the edition and time; the page checks for a newer edition every 15 minutes and on tab focus; greeting/summary update with the time of day. Your day scrubber (hover/tap/arrow keys). Greeting `clamp(34px,6vw,64px)`, menu items `clamp(22px,3vw,34px)`.
- **Checks**: new gate, TV-keep and earlier-hours tests (221 tests). `responsive_ui_check.py` no longer requires a DeepSeek/Qwen/Moonshot story every day (Chinese-lab stories are optional; when present they must be at the bottom). Passes on mobile, desktop and widescreen.

## 28 November 2026: Around the world tile removed (master brief v7.6)

- **Pete**: "Remove around the world next to Dida and just have the fact of the day at the bottom as it's duplicated."
- `index.html`: the `#sceneryPanel` tile is removed (`scenery-facts.js` stays loaded and is a no-op without its elements). `css/living-sky.css`: Dida spans the full row with four pictures across above 820 px. The fact selection, history and picture rules are unchanged; the fact shows once, in the footer card.
- `scripts/responsive_ui_check.py`: fact assertions now target the footer Fact of the day card (text, source link, place line, picture loaded, full colour); the News hover check retries until the pointer is on the card (same as Birthday). Passes on mobile, desktop and widescreen.

## 28 November 2026: Playful Dida tile (master brief v7.5)

- **Pete**: "The Dida section could show more/more pictures as there's lots of white space - this should be a super fun section with dynamic moving effects too."
- `js/living-sky.js` `didaTile()` now renders all four of today's activities (from the Dida page's own cards) as a 2×2 mosaic with colour-framed 16:9 illustrations, colourful titles and a `Today's adventure` badge; the sheet shows all four with steps. `css/living-sky.css`: staggered bobbing, slow picture drift, springy hover lift/tilt, rising confetti bubbles in the activity colours; all off under reduced motion. Around the world centres its fact vertically when the row grows.
- **Validation**: responsive UI check passes on mobile, desktop and widescreen.

## 28 November 2026: Molesey and Hampton Court first, Your day redrawn, cache-busting (master brief v7.4)

- **Pete**: "Local news should give preference to any news, events in West or East Molesey or Hampton Court." The home-area pattern now includes Hampton Court; a Hampton Court search was added; `home_area_first()` puts home-area stories first (newest first), then the rest newest first, in `refresh.py` (selection, top-up, final gate), `validate_brief.py`, the News view (`tabs-dida.js`) and the Home tile. This replaces the strict newest-to-oldest display rule.
- **Pete**: "The your day graphic appears a lot better on mobile than desktop." The SVG was a fixed 1000×190 drawing stretched to the page, so desktop scaled type and strokes up (350 px tall on widescreen) and the wettest hatch covered ~11 hours. Now drawn at the real pixel width with constant type, fixed height, tighter heaviest-rain window, soft night panels, and no empty event band.
- **Pete**: "My live link on desktop shows no news." A fresh load of the live code and data shows 6 local and 4 AI stories on Home and 12/10 in the News/AI views. Several changed scripts (`app.js`, `tabs-dida.js`, `home-reminders.js`, `tv-feedback.js`, `tonight-cleanup.js`) still had old `?v=` tags, so a browser could mix cached old code with new; every changed script and style now carries `?v=20261128-v7-5`.
- **Validation**: 214 tests; `responsive_ui_check.py` passes on mobile, desktop and widescreen with no bypasses.

## 28 November 2026 (verified): hourly temperatures live

- Run 405 (push `ea875f6`) published 17 Met Office hourly entries (07:00–23:00, temperature, rain chance, condition), so the Your day line now draws its temperature curve and wettest-window hatching from real data. AI is led by four official Anthropic posts with no headline-less items. Responsive UI check 309 passed. CLAUDE.md current state updated.

## 28 November 2026 (fix): Met Office hourly table found, junk AI headline filtered

- **Run 404 succeeded**: the fact of the day was replaced by `al-ayyala-cultural-dance-uae` with a 2,200×1,466 picture; AI leads with four official Anthropic posts; Local news 12. Its diagnostic revealed the Met Office layout: `<table class="forecast-table hourly-table" data-date=...>` with times `7am … 11pm` and a `Weather symbols and temperature` row; `hourly_today()` had looked only at the first element with today's date (a summary panel).
- **`scripts/enrich_weather_metoffice.py`**: `hourly_today()` now selects today's `table`, understands `7am`/`12pm` times, and recognises rows by class or header text (time, weather symbols and temperature, feels-like skipped, chance of precipitation). Test built from the observed layout.
- **AI**: headlines need at least three words (a Google News item titled "- Anthropic" was published); enforced in `ai_item_is_article()` and in the browser.

## 28 November 2026 (fix): Weather tile alignment

- **Pete**: the Weather box was not aligned with the boxes to its right. Cause: the Today tile keeps the legacy `calendar-priority` class (for its renderers), whose `margin-top:18px` pushed it and the row below 18 px down. `css/living-sky.css` now zeroes margins on all bento tiles (`#skyBento>.tile{margin:0!important}`). Measured at 1,000 / 1,366 / 1,920 px: Weather, Today, Arsenal and Coming up share top and bottom edges.

## 28 November 2026 (fix): fact picture check, Met Office step layout, UI check

- **Run 403 failed (nothing published; the live site kept run 402's edition)**: the v7.3 fact-picture check downloaded Commons images with the browser user agent, which Wikimedia refuses, so all 15 candidates failed and `refresh.py` stopped. `download_fact_image()` now uses the descriptive `UA`. If no candidate's picture can be verified, the next fact publishes text-only with a `World fact picture` warning, and the validator warns instead of failing; a low-resolution picture is still never shown or cached.
- **Met Office hourly**: run 402's diagnostic showed 130 `data-date` elements and no hourly table rows (a step layout). New `hourly_from_steps()` reads per-step elements (time, °, %, symbol alt) and needs at least 4 steps; the diagnostic now includes sample elements. Unverified against the live page.
- **`scripts/responsive_ui_check.py`**: an empty in-window Fun catalogue is accepted as an honest empty state (the empty message must show); sale-card checks apply only when sale items are published.
- **Tests**: 212 pass.

## 28 November 2026 (latest): Claude first, framed high-res Fact of the day (master brief v7.3)

- **Pete**: "I only use Claude, so Claude and Anthropic AI stories should always have preference." "The fact of the day should always have a high res, visually stunning picture, perfectly framed next to it."
- **Run 402** confirmed the v7.2 Google News fix (AI 10 stories, 5 Anthropic/Claude) but published an Anthropic company page (`Co-Founders & Executives`), a Yahoo Finance quote page, and a fact (`gagaku-imperial-court-music`) whose picture is only 429×189.
- **`scripts/refresh.py`**: `ANTHROPIC_AI_MAX` 5 → 7; `anthropic_first()` ranks official anthropic.com news/research/engineering first, then other Claude/Anthropic reporting, then stock-market chatter; `ai_item_is_article()` rejects anthropic.com non-news pages and finance quote pages before ranking, at assembly and for carried items (`SECTION_SCOPE_CHECKS["AI"]`). Fact selection takes `check_fact_image`: candidates (up to 15) are downloaded and measured; below 2,200×1,000 or missing → skipped with a warning; today's fact is replaced if its picture fails; no qualifying candidate → refuses rather than publish low-res. `cache_world_fact_image()` reuses the checked download and refuses small pictures.
- **`scripts/validate_brief.py`**: the cached fact picture must exist and be ≥2,200×1,000.
- **Front end**: the footer Fact of the day is a framed glass card with the picture beside it (stacked on mobile), shown only after a high-resolution load. The AI tile sorts Claude/Anthropic first and hides non-article pages in the browser too.
- **Tests**: new `tests/test_ai_and_fact_quality.py` (7 tests). 211 tests pass.

## 28 November 2026 (later): Fact of the day back, news sources hardened, new weather motion (master brief v7.2)

- **First refresh since 18 Nov** (run 401, manual dispatch after Actions was re-enabled) published 28 Nov, but Google News returned no entries to the runner: Local news 0, Arsenal news 0 fresh (7 carried), AI only 6 OpenAI feed items (no Anthropic), and Met Office hourly values were empty. The Arsenal last result (24 Nov v Dortmund) lacked summary/stadium and was carried forward.
- **`scripts/refresh.py`**: new `fetch_feed()` (browser user agent, Accept-Language, three attempts with backoff on 429/5xx). `google_news()` uses it and records failures. New `PUBLISHER_FEEDS` + `publisher_news()` merge publishers' own RSS into Local (Surrey Comet, Richmond and Twickenham Times, Surrey Live, BBC Surrey, BBC London), AI (Guardian AI, The Verge AI, TechCrunch AI), Arsenal news (BBC Sport, Guardian) and Sweden (Guardian). `rss()` also uses `fetch_feed()`. `report_feed_health()` writes `::warning`s naming failed queries/feeds. A briefly added Bing fallback was removed before release at Pete's request; no Bing source is used. Feed URLs were unreachable from the build sandbox and are unverified until the next run's warnings.
- **`scripts/enrich_weather_metoffice.py`**: logs `Met Office hourly not parsed` with the live table structure when `hourly_today()` finds nothing.
- **Front end**: Did you know? removed (markup, JS, CSS); the footer Fact of the day is restored. New `js/sky-weather-fx.js` canvas weather motion replaces the CSS stripes (see DESIGN.md).
- **Tests**: new `tests/test_news_feed_fallback.py` (browser headers and age limit, failure reporting, publisher feeds filling Local when Google is down, no Bing requests); Local tests patch `publisher_news`. 204 tests pass.

## 28 November 2026: Hidden white menu, Did you know?, knowledge bank (master brief v7.1)

- **Pete's decisions on the v7 preview**: the greeting stays dynamic; the footer fact becomes a section of simple facts with click-to-find-out-more and a small picture; the Arsenal tile rule is approved; navigation becomes an ultra-cool, white, dynamic, well-hidden menu, with main navigation by clicking the single page; publish when done; keep detailed CLAUDE.md and DESIGN.md as the knowledge bank.
- **Navigation** (`js/living-sky.js`, `css/living-sky.css`, `index.html`): new corner button `#skyMenuButton` opens `#primaryNav` restyled as a full-screen white menu (staggered light Geist items, destination-colour dots, Esc/selection closes, page `inert` while open; the button tucks to 40% while scrolling down). The desktop rail, mobile bottom bar and their reserved space are gone. Sheets gained destination buttons (`Open News`, `Open AI`, `Days out nearby`, `All birthdays`); every destination page gets a `← Today's brief` link; destination changes push browser history (`#view`), and back returns to the brief.
- **Did you know?** (`#factsTile`): three facts a day from already-published, non-retired catalogue entries older than 30 days (fetched from `data/fact-catalog.json` and `data/fact-history.json` in the browser), with round Commons thumbnails, hover zoom and a sheet with the full fact, a slowly zooming picture and the source link. Failed images fall back to a sky-gradient disc. The footer now shows only the refresh time.
- **Knowledge bank**: new `CLAUDE.md` (read order, update rules, project map, sandbox notes, current state, decision log) and `DESIGN.md` (tokens, layout, components, motion, accessibility, design history). `AGENTS.md` and `README.md` point to them.
- **`scripts/responsive_ui_check.py`**: navigation goes through `nav_click`/`open_menu`/`close_menu`; the menu geometry, colour-dot hover, back-link and stay-hidden checks replace the rail and bottom-bar checks; the Chromebook shell limit is 1180 px now that the rail is gone.
- **Validation**: 200 Python tests and the Node test pass; the responsive check passes on mobile, desktop and widescreen with only its pre-existing Fun sale-card data assertion (stale 18 Nov data) bypassed.
- **Published**: merged to `main` (fast-forward to `ffe6c91`). GitHub Actions has run nothing since 18 Nov, and this push triggered no Pages build, so the live site may not update until Actions runs again (see CLAUDE.md, Current state).

## 27 November 2026: Living sky redesign (master brief v7)

- **Approved specification change (Pete)**: Home redesigned as "Living sky" and content rules changed; master brief updated to v7.0 (new `Living sky` section; superseded lines marked v7).
- **Front end** (no build step): new `css/living-sky.css` and `js/living-sky.js`; `index.html` Home rebuilt as a header (date, `05:00 edition`, huge light Geist greeting, template summary), a "Your day" 06:00–midnight line, and a bento grid of frosted tiles with detail sheets (`<dialog>`). Existing renderers keep their containers, which now sit in tiles or sheets: 7-day forecast and England extremes (Weather sheet), calendar summary filters and Month view (Today sheet), Coming up artwork cards (Coming up sheet), TV feedback controls (TV sheet). Sky gradient follows computed sunrise/sunset for KT8 2LE and the written Met Office condition. Navigation and every destination are unchanged.
- **`js/app.js`**: time-of-day greeting; TV Picks render 3. **`js/tonight-cleanup.js`, `js/tv-feedback.js`**: 3 picks; refills keep 1–2 documentaries. **`js/tabs-dida.js`**: Local, AI and Sweden filtered to the last seven days in the browser; Local shows up to 12. **`js/home-reminders.js`**: exposes its bin/clock/occasion helpers and fires `brief-reminders-updated` (no visible change).
- **`scripts/refresh.py`**: UK News removed (builder, queries, positive/negative filters, section). New `within_news_window()` (7 days) applied to Local, AI and Sweden at fetch, to carried top-ups and as a final gate; Local is one 7-day pass capped at 12 (no 14→30-day widening); `site:anthropic.com` 21d → 7d; the hard-coded October Anthropic fallback stories removed; Chinese-lab search 10d → 7d and retention 21d → 7d.
- **`scripts/enrich_tv_picks.py`**: `PICK_COUNT` 3, documentaries 1–2 (cap never relaxed), alternatives 6. **`scripts/run_refresh.py`**: TV freshness check expects 3; UK News mapping removed.
- **`scripts/enrich_weather_metoffice.py`**: additive `hourly_today()` parser writes `weather.hourly` (time, temp, rain chance, written condition) from the Met Office hourly table; returns nothing rather than guessing. Not yet verified against the live page (the Met Office host is blocked from the build sandbox); the first refresh will confirm it, and the Home line shows an honest note until then.
- **`scripts/validate_brief.py`**: exactly 3 picks with 1–2 documentaries; ≤6 alternatives; Local ≤12; Local/AI/Sweden items within 7 days; no `UK news` or Markets section.
- **`scripts/responsive_ui_check.py`**: greeting, canvas and colour assertions moved to v7; sheet-aware Coming up/Calendar/extremes/TV checks; browser clock pinned to 09:00 on the edition's date so seven-day filtering is checked against the edition being tested; hover checks wait for transitions to settle.
- **Tests**: `tests/test_uk_positive_news.py` deleted; TV, Local, carry-forward and Met Office hourly tests updated/added. 200 Python tests pass; Node test passes.
- **Known**: the committed data is the 18 November edition (the morning refresh has not published since); `validate_brief.py` and the Fun sale-card UI assertion fail on that stale data both before and after this change.

## 13 November 2026: Yesterday in England could not place Bridgefoot; 5 wild facts added

- **Problem (found in the daily check)**: the 13 November edition carried yesterday's England extremes forward ("England town/county could not be verified for Bridgefoot"). The Met Office listed Bridgefoot (North West England) as the coldest place at -4.6°C, but its station link opens the St. Bees Head page (name mismatch, rightly rejected) and OpenStreetMap's first "Bridgefoot" is in Angus, Scotland.
- **`scripts/enrich_weather_v2.py`**: `Bridgefoot` → `("Bridgefoot", "Cumbria")` in `KNOWN_ENGLISH_PLACES`, with a verified exact-place photo (`The main road through Bridgefoot - geograph.org.uk - 4249358.jpg`, Graham Robson · CC BY-SA 2.0, geotagged 54.649, -3.465, the Cumbrian village). New test in `tests/test_enrich_weather_v2.py`.
- **Facts: add 5 wild facts** (each source opened; each Commons image checked as existing, freely licensed and at least 2,200 × 1,000):
  - `micronesia-nan-madol-basalt-islet-city` (UNESCO WHC 1503; Uhooep, CC BY-SA 4.0)
  - `yemen-shibam-mud-brick-skyscrapers` (UNESCO WHC 192; Ala Askool, CC BY-SA 4.0)
  - `poland-wieliczka-salt-carved-chapels` (UNESCO WHC 32; Arian Zwegers, CC BY 2.0)
  - `benin-ganvie-stilt-village-we-survived` (AFD; Dr. Ondřej Havelka, CC BY-SA 4.0)
  - `mali-djenne-largest-mud-building` (Guinness World Records; Ralf Steinberger, CC BY 2.0)
- **Wild reserve**: 5 → 10 unused (101 human-first unused overall). The 12 November catalogue audit (missing or undersized Commons images on most older unused facts) still awaits Pete's decision.
- **Validation**: 198/198 tests; `validate_brief.py` passes.
- **Note (9 December 2026)**: this commit was made on 13 November but never pushed; it was rebased onto v7.26 on 9 December.

## 12 November 2026: Around the world showed the wrong photo; 5 wild facts added

- **Problem (found in the daily check)**: since 6 November every Around the world card has shown the Skellig Michael photo from 5 November. The Commons files named for 6–12 November (Valencia Fallas, Namur stilts, Día de Muertos, Qeswachaka, Qoyllur Rit'i, Kumbh Mela, Kalbelia) do not exist. When the download failed, `cache_world_fact_image()` kept the previous `assets/scenery/world-fact.webp` without a warning.
- **`scripts/refresh.py`**: a failed fact-image download now deletes the stale cached photo and raises a `::warning`. The card can show no photo, but never one of a different place. New test `WorldFactImageCacheTests` in `tests/test_world_facts.py`.
- **Catalogue audit (Commons API, 12 Nov)**: 74 of the 98 unused facts point at Commons files that do not exist, and 11 more are smaller than 2,200 × 1,000. Most came in with the 1 October "expand fact reserve through 2027" commit. These entries are unchanged and need verified images (or retiring) before they are selected; Pete to decide.
- **`morocco-tbourida-equestrian-charge`** (next in the wild queue): the missing image was replaced with `L'art de Tbourida (Fantasia ) Marocaine.jpg` (Houssain tork · CC BY-SA 4.0, 5,568 × 3,712), and the fact text and location were rewritten to match the UNESCO ICH page (15–25 riders, collective round of blanks, sixteenth century).
- **Facts: add 5 wild facts** (each source opened; each Commons image checked as existing, freely licensed and at least 2,200 × 1,000):
  - `chile-chinchorro-oldest-mummies` (UNESCO decision 7967; WeHaKa, CC BY-SA 4.0)
  - `tristan-da-cunha-most-remote-inhabited-island` (Guinness World Records; michael clarke stuff, CC BY-SA 2.0)
  - `russia-oymyakon-coldest-inhabited-village` (Guinness World Records; Ilya Varlamov, CC BY-SA 4.0)
  - `ethiopia-lalibela-rock-hewn-churches` (UNESCO WHC 18; Bernard Gagnon, CC BY-SA 3.0)
  - `papua-new-guinea-840-languages` (Guinness World Records; Kahunapule Michael Johnson, CC BY-SA 2.0)
- **Wild reserve**: 1 → 6 unused (97 human-first unused overall).
- **Validation**: 197/197 tests; `validate_brief.py` passes.

## 8 November 2026: Calendar shows every event again

- **Problem (Pete)**: the calendar was missing entries. Three causes: (1) since the local Windows runner took over on 2 November it had no `GOOGLE_CALENDAR_ICS_URL` (only GitHub Actions had the secret), so every run silently republished the 2 November calendar; Parents Evening (19 Nov), Christmas Show (8 Dec) and later edits never appeared. (2) Recurring events were never expanded: Google's iCal feed stores a weekly event once with an RRULE, so the weekly school pickups (Footy, Playball, Crafts, Choir) and most "Kids" weekends were dropped. (3) Only the primary calendar was read; the Kids and CC calendars were ignored.
- **`scripts/refresh.py`**: `expand_calendar()` expands RRULE/RDATE with `python-dateutil` (already a dependency), skips EXDATEs and cancelled instances, swaps in edited instances (RECURRENCE-ID), and keeps weekly events at the same local time across the clock change. `GOOGLE_CALENDAR_ICS_URL` may now hold several secret iCal addresses (space, comma or new-line separated; `GOOGLE_CALENDAR_ICS_URL_2`, `_3`... also work). One unreachable calendar keeps its own events from the previous edition; the others still refresh. Each event carries a `feed` id for this.
- **Local runner settings**: `refresh.py` reads `KEY=VALUE` lines from the git-ignored `.env.local` at the repo root (environment variables win), so the Windows runner gets the same calendar addresses as Actions.
- **Visibility**: a calendar that could not be refreshed is now recorded in `refreshStatus.carriedSections.Calendar` and as a `::warning`, instead of silently reusing the old list.
- **Validation**: `tests/test_calendar_feed.py` (7 tests); suite 196/196.

## 5 November 2026: Full review and tidy-up (Pete's request)

- **Dead code removed**: the Career/LinkedIn job pipeline in `scripts/refresh.py` (18 functions and 16 regex constants, ~520 lines, unreachable since Career was removed on 24 September) with its test module `tests/test_career_scope.py` and `data/career-verified.json`; unused helpers `display_location()` (`enrich_weather_v2.py`), `norm_url()` (`refresh_story_images.py`); unused imports; seven never-called browser functions (`watchBadge`, `mondayEnd` in `app.js`; `birthdayRowText` in `home-reminders.js`; `svgKey` in `hq-birthday-balloons.js`; `seasonalBlocks`, `zoneHead` in `tabs-dida.js`). `news_item_is_job_vacancy()` and the job-board rejection rules stay because News still uses them.
- **Orphaned cached news images**: 953 unreferenced files (79 MB) under `assets/news-images/` deleted; `refresh_story_images.py` now prunes images no current rule points at after every run (`prune_orphaned_images()`, tested), so the repository stops growing by ~2 MB a day.
- **Unreferenced brand files removed**: three superseded manifests (`daily-brief-open-horizon-v1/v2`, `daily-brief-v2`), the root `favicon-32.png`, and 25 old Open Horizon/v2 icon variants. `site.webmanifest` stays as the origin-level fallback the responsive check requires; `favicon.ico` and `apple-touch-icon.png` stay at the root for browsers that request them by convention.
- **Filing**: editable PNG masters moved to `assets/icons/masters/` (the balloon generator updated), one-off tools to `scripts/tools/`, the Google Apps Script calendar sync to `scripts/integrations/`; `local-notes/` is git-ignored for private notes kept beside the clone (the 29 October handoff pack, which contains saved memory, moved there).
- **Docs**: README rewritten to describe the current layout, pipeline and runners; stale Career sentence in `AGENTS.md` and `docs/PROJECT-INSTRUCTIONS.md` corrected.
- **Unchanged**: every section, route, control, style, data source and the three Dida illustrations not yet used (documented in `assets/dida/README.md`).
- **Follow-up (same day)**: the first Morning refresh after this change failed at `git pull --rebase` because the pruned images were unstaged deletions; both runners now stage with `git add -A -- data/*.json assets/weather-extremes assets/scenery assets/news-images`. Test runs no longer emit `::warning` annotations (they patch the warning helpers), so the Actions summary only shows real carry-forwards.
- **Validation**: 189 Python tests and 5 Node tests pass; `scripts/responsive_ui_check.py` passes on mobile, desktop and widescreen; a headless pass over every view on both profiles shows no page errors and no missing local resources.

## 5 November 2026: One failing component no longer stops the Morning refresh

- **Approved specification change (Pete)**: Master brief updated to v6.2. Trigger: every failure since October (Fleetwood, Lille, Bayern, Liverpool, Slavia Prague results; the BBC page switching to upcoming-only; TVMaze or Met Office outages) stopped the whole edition, so a broken Arsenal result left both briefs stale.
- **New `scripts/run_refresh.py`**: Replaces the seven-script list in both runners. It snapshots the last published edition, runs each pipeline script in its own process, and after each step checks the component it owns (Met Office forecast + England extremes; Arsenal latest result, next fixture and league position; five same-day TV Picks; story-image rules). A failed step or an incomplete component is carried forward from the snapshot after trying its alternative source (the lightweight Met Office forecast when the extremes page fails; a still-current previous next-fixture card; the previous edition's TV Picks with their history). It then runs `scripts/validate_brief.py`; any rejected component is mapped to a carry-forward and the validator runs again, so only an unrepairable protected rule (facts, previous edition unreadable) exits non-zero. If `refresh.py` itself fails, the previous edition is republished with today's fact, calendar and timestamp and every section marked carried.
- **`scripts/refresh.py`**: `resilient_section()` wraps AI, Arsenal news, Local, UK, Sweden and Fun: a feed that raises or returns fewer than the section minimum (10 Local, 10 UK, 3 others) is topped up from the previous edition's items that still pass scope, paywall and content-type checks (fresh items first; Local stays newest-first). Transfer and Reporter-watch feeds and Tonight recommendations fall back to empty rather than raising. Topped-up sections are recorded in `refreshStatus.carriedSections`.
- **`scripts/validate_brief.py`**: Reads `refreshStatus.carriedForward` (today's date only) and waives only the matching same-day rules: TV Picks `generatedDate`/history-date (air-date window widened by one day) when `watch` is carried; next-fixture staleness when `arsenal.nextFixture` is carried. Every other rule is unchanged and still applies to carried data.
- **Runners**: `scripts/daily_refresh_runner.ps1` and `.github/workflows/morning-refresh.yml` call `run_refresh.py`, keep the validator as the final gate, and log the carried components. Workflow timeout raised to 25 minutes to leave room for the validator repair loop.
- **Visibility**: `refreshStatus` in both profile JSON files and new `data/refresh-status.json` (committed with the data) list carried components, topped-up sections and failed steps with the error text; GitHub Actions shows them as warnings. No interface element was added; a visible "carried from yesterday" note on the brief needs Pete's approval.
- **Validation**: New `tests/test_run_refresh.py` (14 tests: Arsenal/TV/weather/image carry-forward, expired fixture not carried, validator-message mapping, repair loop, unrepairable rule, section top-up incl. scope/paywall on carried items). Full suite 194/194. End-to-end dry run in the maintenance sandbox with Met Office extremes, TVMaze, BBC/ESPN and Google News all unreachable: edition produced and validated with weather, Arsenal result and TV Picks carried and four sections topped up, instead of failing.

## 5 November 2026: BBC results filter for the Arsenal latest result

- **Cause**: The 05:00 run on 5 November stopped in `scripts/finalize_arsenal.py` ("Arsenal lastResult is incomplete ... scorersLabel, summary, scorers") for Slavia Prague 1–2 Arsenal. BBC Sport's current-month Arsenal page now lists only upcoming fixtures by default while one remains, so `bbc_results()` found no finished November matches (Sunday's Liverpool result had parsed before the page switched). The page with `?filter=results` lists Slavia Prague and Liverpool with their goals.
- **Fix (`scripts/enrich_arsenal.py`)**: `bbc_results()` requests `?filter=results` for this month and last, keeps the unfiltered page as a fallback, and merges duplicates. Matching, the score check and the fail-closed rule are unchanged.
- **Validation**: New fetch test in `tests/test_result_autofill.py`; full suite passes. Checked live on GitHub Actions before pushing.

## 1 November 2026: Arsenal latest result completes itself

- **Cause**: Every new Arsenal result (Lille, Nottingham Forest, Bayern Munich, Fleetwood Town) stopped the Morning refresh in `scripts/finalize_arsenal.py` until a hand-written `verified_<opponent>_result()` was added. Three gaps: (1) `enrich_completed_result()` read scorers and venue from the ESPN summary header, which normally carries neither (ESPN puts them in `keyEvents` and `gameInfo`); (2) the stadium already published on the previous day's next-fixture card was not reused; (3) no summary was produced when Sky supplied the result.
- **Fix**: `scripts/enrich_arsenal.py` now reads scoring plays from ESPN `keyEvents` (penalties and own goals flagged, shoot-out kicks excluded) and the venue from `gameInfo`, and drops the scorer list unless it adds up exactly to the score. When the result feeds omit the stadium, it reuses the stadium from the previous edition's `nextFixture` for the same opponent and date. Because `refresh.py` rebuilds the Arsenal block before enrichment, the previous edition is read from the last commit (`git show HEAD:data/pete.json`). `scripts/finalize_arsenal.py` `with_factual_summary()` composes a one-line summary only from verified fields (scorers, score, opponent, stadium, competition), and records a 0–0 as "No scorers".
- **Scorer source (probe on GitHub Actions, 1 Nov)**: ESPN returned no completed Arsenal matches at all and Sky match pages carry no scorer data, so scorers now come from BBC Sport's embedded results state (`parse_bbc_results()`, this month and last), used only when date, opponent and score match and the goals add up exactly. Checked live against the October results page: Leeds, Lille, Nottingham Forest, Bayern Munich (Kane penalty flagged), Everton and Fleetwood Town all parsed correctly.
- **Live result (1 Nov, 18:51 UTC dispatch)**: Liverpool 0–1 Arsenal published automatically: K. Havertz 16' (BBC Sport), Anfield (previous next-fixture card), summary composed from those fields; no hand-written record. Follow-up: a match with a completed result is no longer kept as the next fixture during the three-hour in-progress window.
- **Slavia Prague (next fixture, Wed 4 Nov)**: The card showed stadium TBC and no previous meeting. Added Fortuna Arena to `STADIUMS` and Slavia Prague 0–3 Arsenal (4 Nov 2025, UEFA Champions League, ESPN) to `HISTORICAL_MEETINGS` in `scripts/enrich_next_fixture.py`. A "TBC" stadium is never carried into a result or a summary.
- **Unchanged rule**: If scorers, stadium, competition, kickoff or summary still cannot be verified, publication still fails as the master brief requires; a hand-verified record can still be added as before. The enrichment log now prints the lastResult fields for diagnosis.
- **Validation**: New `tests/test_result_autofill.py` (8 tests: ESPN keyEvents/gameInfo, penalty flag, shoot-out exclusion, mismatched scorer count rejected, stadium carried from nextFixture, summary wording, 0–0, no summary without complete inputs). Arsenal test modules pass; the live ESPN response is checked by a Morning refresh run after the Liverpool match.

## 1 November 2026: Liverpool previous meeting

- **Cause**: The 1 November edition showed "No previous meeting found" for the upcoming Liverpool v Arsenal fixture (Sun 1 Nov, Anfield).
- **Fix (`scripts/enrich_next_fixture.py`)**: Added `liverpool` to `HISTORICAL_MEETINGS`: Arsenal 0–0 Liverpool, 8 Jan 2026, Premier League, from the PremierLeague.com match report. No other rule, section or layout changed.
- **Validation**: Module imports and the new entry resolves; Python tests run below.

## 30 October 2026: Reinstaller for the local Windows morning task

- **Cause**: No edition was published by 05:00 on 30 October. GitHub's scheduled Morning refresh did not start between 04:00 and 06:30 UTC, and the local `DailyBriefMorningRefresh` task wrote nothing to `daily-refresh.log`, so it never launched (most likely the laptop was asleep or on battery). The edition was published by a manual `workflow_dispatch` run at 08:28 UTC.
- **Fix (Pete chose to rely on the local runner)**: New `scripts/install_daily_task.ps1` re-registers `DailyBriefMorningRefresh` at 04:55 Windows local time (follows GMT/BST), with wake-to-run, start-when-available after a missed run, allowed on battery, network required, three 15-minute restarts and a two-hour limit, and enables wake timers on mains and battery. The runner itself is unchanged and still waits for 05:00 London and skips once both profiles are current.
- **Unchanged**: Runner, refresh scripts, validator, GitHub workflows, sections, layout and data.
- **Validation**: Not executed from the maintenance sandbox (no Windows shell); Pete runs it once from an elevated PowerShell and the script prints the next run time.

## 29 October 2026: Local Windows runner gated to 05:00 London and to the protected-rule validator

- **Cause**: Every Morning refresh commit since at least 20 October was pushed by the local Windows Task Scheduler job (`scripts/daily_refresh_runner.ps1`, author PostWorkCulture), not GitHub Actions. The task fires at a fixed UTC time, so after the clocks went back on 25 October it ran at 04:00 GMT and editions showed "refreshed 4:00am". Because the local run published first, the GitHub 05:00 run always found today's edition already published and its protected-rule validator never ran. The runner also never checked exit codes (PowerShell `$ErrorActionPreference = "Stop"` does not apply to native commands), so a failing `finalize_arsenal.py` or test suite still committed and pushed. This is how the incomplete 19, 20, 22 and 28 October editions were published.
- **Fix (Pete chose to keep the local runner)**: The inline validator in `.github/workflows/morning-refresh.yml` moved unchanged into new `scripts/validate_brief.py`; the workflow now runs that file, and the local runner runs the same file before publishing. The runner now: waits until 05:00 Europe/London when triggered up to 90 minutes early (skips if earlier); checks both profiles, not only Pete, for today's London date; runs the tests first, as Actions does; stops on any non-zero exit from git, tests, refresh scripts or the validator; commits only the data paths, rebases and pushes; restores the last published data on failure so the next run can pull cleanly; sets `PYTHONUTF8=1` so the validator reads UTF-8 JSON on Windows; and logs real London timestamps per line.
- **Unchanged**: Refresh scripts, validator rules, GitHub schedule and gate, sections, layout and data.
- **Validation**: `scripts/validate_brief.py` passes on the published 29 October data. The runner was exercised under PowerShell 7.4 with mocked git/python: success publishes; a failure in `finalize_arsenal.py` or the validator stops before commit/push and exits 1; an already-published day skips.

## 28 October 2026 (evening): Reuters added to the paywall list

- Pete reports Reuters articles now ask readers to pay, so Reuters (source name and every `reuters.com` page) joins `scripts/paywall.py` and the mirrored list in `js/app.js`, and leaves the Transfer watch trusted list. Syndicated copies on free sites (e.g. Yahoo Finance) remain eligible. Master brief updated.
- Validation: tests updated; Python, Node and responsive checks pass.

## 28 October 2026: No paywalled articles anywhere in the brief

- **Approved specification change (Pete)**: Master brief updated to v6.1. Trigger: today's AI lead was a Financial Times story ("Anthropic’s seven founders tighten grip ahead of blockbuster IPO") that is subscriber-only.
- **New `scripts/paywall.py`**: Rejects subscription-paywalled publishers by Google News/RSS source name, destination domain (subdomains included), paywalled sections of free sites (Reuters Breakingviews, NYT Athletic, National Geographic magazine/premium), "(subscription required)"-style markers and publisher names appended to headlines.
- **Applied everywhere articles enter the brief**: `editorial_news()` (AI, Chinese-lab slots, Arsenal Club news, Sweden, UK), Local News scope, Transfer watch scope, a final gate in `build_profiles()`, `finalize_arsenal.py` (Arsenal news, transfers, Home Arsenal card) and new Around the world selections (facts with paywalled source links are skipped; none of the unused facts were affected).
- **Browser safety net** (`js/app.js` `stripPaywalled()`): Mirrors the publisher/domain list and strips paywalled items from every section, Arsenal lists and Home cards as data loads, substituting the next readable story for a removed Home card.
- **Conflict resolved by Pete's instruction**: The Athletic/The New York Times leave the Transfer watch trusted list (both are paywalled); Reporter watch X posts are unaffected.
- **Local News fix found by today's data**: The browser duplicate rule hid any fire story whenever a Kingston market-fire story was listed, so the separate Surbiton house blaze vanished and the responsive check failed. Now only a second story about the same market fire counts as a repeat.
- **Related quality fix**: Encyclopedia/dictionary pages (Britannica, Wikipedia, Investopedia) are excluded from editorial sections; today's AI list contained a Britannica entry.
- **Validation**: New `tests/test_paywall.py`; 167/167 Python tests and 5/5 Node tests pass (`loadProfile()` calls the browser gate only when it is defined, so the isolated Inbox/loader test still runs); `scripts/responsive_ui_check.py` passes on mobile, desktop and widescreen.

## 28 October 2026: Verified Fleetwood Town 1–1 Arsenal (5–3 pens) result

- **Cause**: The 28 October edition was pushed outside GitHub Actions at 04:01, so the Morning refresh validator never ran. It published Arsenal's Carabao Cup fourth-round tie at Fleetwood Town (Tue 27 Oct) as a bare `1–1` with no scorers, stadium or summary, because no hand-verified record existed. The Responsive UI check on that commit (run 40629997568) failed with "Arsenal last result lacks score, kickoff or stadium".
- **Fix** (`scripts/finalize_arsenal.py`): Added `verified_fleetwood_town_result()` from the Sky Sports match report and live page (Loupalo-Bi 21'; Gyokeres 50'; Fleetwood won 5–3 on penalties; Highbury Stadium; 8pm kick-off; Carabao Cup), at the top of the `apply_last_result_fallback()` chain from 22:00 on 27 October. Result shown as `1–1 (lost 3–5 pens)`, following the existing Como shoot-out format. No other Arsenal rule, section or layout changed.
- **Validation**: 160/160 Python tests pass; a dry run of `apply_last_result_fallback()` on today's data selects the verified record. The Morning refresh triggered by this push republishes both briefs.

## 22 October 2026: Met Office "MRSC" station designator dropped from Yesterday in England places

- **Cause**: The 22 October edition (pushed outside GitHub Actions at 05:01, so the Morning refresh validator never ran) was published without the Yesterday in England cards. The Met Office named the hottest England station "Bridlington MRSC" (the HM Coastguard Maritime Rescue Sub-Centre station in Bridlington). The place check kept "MRSC" as part of the town, so the Commons photo searches looked for the literal phrase "Bridlington MRSC" and found no exact-place photo; `yesterdayExtremes` carried "No verified landmark, civic, town-centre or exact-place photo found for Bridlington MRSC, East Riding of Yorkshire". The Responsive UI check on that commit failed with "pete hot weather card has no local image".
- **Fix** (`scripts/enrich_weather_v2.py`): `tidy_place_name()` now drops a trailing `MRSC` station designator, and `place_name_matches()` tidies the Met Office station-page heading the same way, so the station is matched, labelled and photographed as `Bridlington, East Riding of Yorkshire` (`Town, County`). Matching, geocoding, image rules, sources and the refresh validator are otherwise unchanged. No layout, renderer or other section changed.
- **Arsenal result (same run)**: The Morning refresh triggered by this fix (run 39720365136) then stopped in `scripts/finalize_arsenal.py` with "Arsenal lastResult is incomplete" for Bayern Munich 2–2 Arsenal (UEFA Champions League, Wed 21 Oct), because no hand-verified record existed. Added `verified_bayern_munich_result()` from the Sky Sports match report and live page (Eze 25', Rice 82'; Davies 35', Kane 61' pen; Allianz Arena; 8pm kick-off) as the fallback from 22:00 on 21 October. No other Arsenal rule changed.
- **Validation**: Two new tests in `tests/test_weather_place_matching.py` (designator dropped from place parts and matching; mocked Met Office station page heading "Bridlington Mrsc (East Riding of Yorkshire)"); 160/160 Python tests pass. The maintenance sandbox cannot reach the Met Office, OpenStreetMap or Commons, so the live result depends on the Morning refresh run triggered by this push.
- **Live result**: Morning refresh run 39721284606 (push) passed the protected-rule validator and published both briefs at 05:14 (`Thursday, 22 October 2026 · refreshed 5:14am`); pages-build-deployment run 39721453951 succeeded. Yesterday in England now shows `Bridlington, East Riding of Yorkshire · 14.7°C` and `East Hampshire, Hampshire · 3.1°C`; Arsenal shows Bayern Munich 2–2 Arsenal. `scripts/responsive_ui_check.py` passes on mobile, desktop and widescreen with the refreshed data.

## 20 October 2026: Bare "Role - Place" vacancy titles quarantined from News

- **Cause**: The 20 October edition (pushed outside GitHub Actions at 05:01, so the Morning refresh validator never ran) led Local News, and the Home interest cards for both Pete and Sofia, with `Mobile Vehicle Technician - Esher` (Teddington Nub News via Google News). It is a job advert (the same title is listed on JobToday). The vacancy check only recognised salary, day-rate, IR35, vacancy wording, job-board sources, job URLs and directory titles, so a bare role-and-place title passed. This breaches the hard rule that jobs belong only in Career.
- **Fix** (`scripts/refresh.py`): Added `JOB_ROLE_PLACE_TITLE` to `news_item_is_job_vacancy()`. A title made only of a Title-Case role ending in a job noun (technician, engineer, assistant, driver, receptionist, etc.), a dash and a short place name (optionally `(Hybrid)`/`(Remote)`) is treated as a vacancy. Because the same function feeds `editorial_news()`, `local_news_item_is_in_scope()` and `section_content_type_errors()`, it applies to fresh, cached and fallback items before selection and again in the publication validator. Rejected listings are not moved to Career. No other section, source, layout or rule changed.
- **Validation**: Two new tests in `tests/test_section_content_types.py` (four role-and-place vacancy titles rejected from Local News; five editorial headlines containing role words kept). 158/158 Python tests pass. A scan of 360 article titles published in both profiles over the last 33 data commits flags only this advert. The protected-rule validator now rejects today's published data with "Local news contains a job vacancy: Mobile Vehicle Technician - Esher"; the Morning refresh triggered by this push republishes both briefs.
- **Live result**: Morning refresh run 39367709264 (push) passed the protected-rule validator and published both briefs at 05:05 (`Tuesday, 20 October 2026 · refreshed 5:05am`); pages-build-deployment run 39367877188 succeeded and the Responsive UI check passed. The advert is gone from Local News and the Home interest cards for Pete and Sofia; Local News now leads with `Skoumbourdis double snatches Esher victory with a minute to spare`.

## 19 October 2026: Colon-separated Met Office station names in Yesterday in England; verified Arsenal 1–0 Nottingham Forest result

- **Cause**: The 19 October edition was published without the Yesterday in England cards. The Met Office named an extreme station "Wight: St Catherines Point" (area, colon, site). The place check only split names on commas, so neither the linked Met Office station page heading nor the OpenStreetMap lookup could match it, and `yesterdayExtremes` carried an error. As on 17 October, today's commit was pushed outside GitHub Actions, so the Morning refresh validator that normally blocks this never ran (the Responsive UI check on that commit failed with "pete hot weather card has no local image").
- **Fix** (`scripts/enrich_weather_v2.py` `place_parts()`): Met Office names are now split on colons as well as commas, most specific part first (`St Catherines Point`, then `Wight`), using the same matching, geocoding and photo rules as the 17 October multi-part fix. No label rule, source, layout, renderer or other section changed.
- **Arsenal result (same run)**: The Morning refresh re-run triggered by this fix then stopped in `scripts/finalize_arsenal.py` with "Arsenal lastResult is incomplete" for Nottingham Forest 0–1 Arsenal (Premier League, Sun 18 Oct). The commit pushed outside Actions had published that result without scorers, stadium or summary. Added `verified_nottingham_forest_result()` from the Sky Sports match report and live page (Madueke 80'; City Ground; 4:30pm kick-off) as the fallback from 18:30 on 18 October. No other Arsenal rule changed.
- **Live result**: The 05:09 Morning refresh (run 39198041106) passed the protected-rule validator and Pages deployed. Yesterday in England now shows `Wight, Isle of Wight · 16.0°C` (photo: Isle of Wight from the ISS, NASA/Chris Hadfield, public domain) and `Kielder, Northumberland · -2.5°C`; Arsenal shows Nottingham Forest 0–1 Arsenal with Madueke 80'. The hot card's label uses the wider Met Office area part (`Wight`) rather than the exact site (`St Catherines Point`); which lookup produced it could not be checked from the maintenance sandbox, so it is left for Pete's decision. `scripts/responsive_ui_check.py` passes on mobile, desktop and widescreen with the refreshed data.
- **Validation**: Two new tests in `tests/test_weather_place_matching.py` (colon-separated parts, and a mocked Met Office station page for the colon form); 156/156 Python tests pass. The maintenance sandbox cannot reach the Met Office, OpenStreetMap or Commons, so the live result depends on the Morning refresh re-run triggered by this push.

## 17 October 2026: Better place checks for Yesterday in England

- **Cause**: The 17 October edition was published without the Yesterday in England cards. The Met Office named the extreme station "London, St James'S Park". The place check only looked at the text before the comma ("London"), so the Met Office station page heading and the OpenStreetMap lookup could not confirm a town and county, and `yesterdayExtremes` carried an error. Today's commit was also pushed outside GitHub Actions, so the Morning refresh validator that normally blocks this never ran.
- **Fix** (`scripts/enrich_weather_v2.py`): Multi-part Met Office names are now split into their parts, with the most specific first (`St James's Park`, then `London`), and title-case artefacts such as `James'S` are tidied. The linked Met Office station page is accepted when its heading matches any part. OpenStreetMap is queried with the exact site first (`St James's Park, London`), then each wider part, and results must be in England (`GB-ENG`); a London address with no county field is Greater London. The Commons photo search now targets the exact site rather than the wider city.
- **Label (Pete's decision)**: A named site inside a city is shown as the site and its county, e.g. `St James's Park, Greater London`, matching Heathrow, Kew and Northolt. If only the wider city can be confirmed, the card shows the city and its county instead. Single-part station names behave as before.
- **Unchanged**: Met Office remains the only source; the town/county and exact-place image rules and the refresh validator are unchanged. No layout, renderer or other section changed.
- **Named-site photos (follow-up)**: The first refresh with the fix showed `St James's Park, Greater London` (17.1°C) but picked a photo of the entrance to St James's Park Underground station, which is not the park. When the exact place is a named site (park, gardens, common, heath, green, reservoir, airport), Commons photos of a station, Underground, tube or platform are now skipped unless the place itself is a station.
- **Site image from the map (follow-up)**: Skipping the station photo let an open Commons search pick a museum object (a 1666 Westminster token mould). For a named site, or any multi-part Met Office name, the photo is now the image Wikidata records (P18) for the exact feature OpenStreetMap identifies, via its `wikidata` tag, checked as being in England and in the same county. The keyword search remains the fallback and now skips museum objects (Portable Antiquities finds, coins, tokens, moulds, artefacts).
- **Validation**: New `tests/test_weather_place_matching.py` (16 tests, mocked Met Office, OpenStreetMap, Wikidata and Commons responses); 154/154 Python tests pass. `scripts/responsive_ui_check.py` passes on mobile, desktop and widescreen with the refreshed data.
- **Live result**: The 08:24 refresh shows `St James's Park, Greater London · 17.1°C` with a photo of the park (Diamond Jubilee Floral Crown, St James's Park, Paul Farmer, CC BY-SA 2.0, via geograph). That image came from the keyword-search fallback, not the Wikidata route, which returned nothing on this run. Why could not be checked from the maintenance sandbox, which has no access to OpenStreetMap or Wikidata. The cold card (Kielder, Northumberland) is unchanged.

## 16 October 2026: AI deduplication, live Chinese-lab slots, and a wild Around the world queue

- **Approved specification change (Pete)**: Master brief updated to v6.0.
- **AI deduplication** (`scripts/refresh.py` `dedupe_ai_stories()`, mirrored in `js/tabs-dida.js` `aiOrder()`): Stories are the same event when headlines share two or more distinctive words, share a URL, or report the same company's business development (valuation/IPO, funding, legal, outage, layoffs, deal) within two days. The highest-priority copy is kept (e.g. the two FTC subpoena reports and the Telegraph/Reuters Anthropic valuation reports now appear once).
- **Live Chinese-lab slots** (`live_chinese_ai()`): The three hardcoded DeepSeek/Qwen/Kimi items are removed. Each refresh pulls current Chinese frontier-lab news from Google News, requires the lab to be the headline's main subject (rejecting e.g. "Meta's answer to Qwen", Kimi Antonelli, share-price items), collapses repeats (four DeepSeek outage reports become one) and rotates one story per lab. Recent live picks are retained for up to 21 days if the feed fails; otherwise fewer items are shown.
- **Wild facts**: Added 14 newly sourced, image-verified facts and placed them first: Toraja families keeping their dead at home, La Tomatina (Guinness), Alert (most northerly inhabited place), Himba otjize, the 85-letter Taumata hill name, Whittier's town-in-one-building, Famadihana, La Rinconada (highest city), Saidai-ji Hadaka Matsuri, Iten's Home of Champions, Mount Athos's 1,000-year ban on women, Santa Cruz del Islote, Batu Caves at Thaipusam and Jeanne Calment (oldest person ever). Boosted 14 existing wild entries (Kumbh Mela, Mir diamond pit, Dead Sea, Kawah Ijen sulphur miners, Sagada hanging coffins, Skellig Michael, Meteora, Q'eswachaka rope bridge, Qoyllur Rit'i, Fallas, Tbourida, Día de Muertos, Namur stilt jousting, Kalbelia). Selection prefers `editorialBoost: "wild"` and avoids repeating the previous day's category; the reserve report now counts wild stock (28).
- **Sources/images**: Each new fact was checked against its source page (National Geographic, Guinness World Records, Government of Canada, CNN, Atlas Obscura, Smithsonian, Copernicus, JNTO, World Marathon Majors, TheJournal.ie/AFP, Britannica). All 14 Commons images load at 2,272 × 1,704 or larger.
- **Follow-up fixes (same day)**: (1) A new browser helper named `aiCompany()` shadowed the existing logo picker and blanked every AI logo; it is renamed `aiStoryCompany()`. (2) AI logos and ordering were reading the Google News redirect URL (`news.google.com`), so any Google News story (DeepSeek, Qwen, Moonshot, Meta) showed a Google logo and was tiered as Google. Logo, tier and Google-filter matching now ignore Google News redirect URLs (server `ai_text()` and browser `aiCompany()`/`aiOrder()`). (3) Anthropic and Google stories are deduplicated before their caps, so a removed duplicate frees its slot. (4) Stories naming the same model and version (e.g. two `Gemini 4 Argon` posts, or `Claude Opus 5.5` coverage) now count as one story.
- **Validation**: New `tests/test_ai_dedupe_and_chinese.py`, plus wild-selection and category-variety tests; 138/138 Python tests pass; `scripts/responsive_ui_check.py` passes on mobile, desktop and widescreen.

## 15 October 2026: Anthropic/Claude leads AI; Google limited to major announcements

- **Approved specification change (Pete)**: Anthropic is now the favoured AI company. Master brief updated to v5.9, superseding the Google-first AI rule.
- **Sources**: Added live Anthropic coverage (`site:anthropic.com` and Anthropic/Claude Google News queries) so Claude stories no longer depend on the hardcoded fallback. Candidates are merged before selection instead of being cut at seven first.
- **Selection** (`scripts/refresh.py`, `anthropic_first()` replaces `google_first()`): Anthropic/Claude first (newest first, up to five); Google/DeepMind/Gemini only for major announcements (new model names such as `Gemini 4 …`, or launch/release/unveil/introduce/announce wording; tips, guides, safety, partnership and other minor posts rejected), at most two; then OpenAI and others; Chinese labs remain last.
- **Display** (`js/tabs-dida.js`, `aiOrder()`): Same tiering in the browser: Anthropic → Google → others → Chinese labs, newest first within each tier. Layout, logos and styling unchanged.
- **Validation**: Replaced the Google-first test with an Anthropic-first/major-Google test; 126/126 Python tests and Node tests pass.

## 15 October 2026: Restore the seven-day Met Office forecast

- **Cause**: The Met Office forecast page changed its day tabs to short labels (`Fri 16`, no month), moved each day's condition into the weather-symbol alt text, and moved rain chance into the hourly tables. `scripts/enrich_weather_metoffice.py` only accepted `Today`, so the Weather strip showed one day labelled `Forecast` with no rain chance.
- **Fix**: The parser now accepts short day labels, takes each date from the card's `<time datetime>`, reads the condition from the symbol alt text, and uses the peak hourly chance of precipitation for each day. Still Met Office only for KT8 2LE; icons still follow the written condition, never rain probability alone. No layout or renderer change.
- **Validation**: New `tests/test_metoffice_daily.py` mirrors the live page structure (seven days, conditions, temperatures, peak rain); 126/126 Python tests pass.

## 15 October 2026: Verified Arsenal 3–0 Lille result unblocks the morning refresh; Arsenal stream-spam filter

- **Cause**: Every scheduled Morning refresh on 15 October failed in `scripts/finalize_arsenal.py` because the latest completed match (Arsenal 3–0 Lille, Champions League, Tue 13 Oct) had no verified scorers, summary or stadium, so the protected-result rule correctly refused publication and both briefs stayed on the 14 October edition.
- **Fix**: Added `verified_lille_result()` from the Sky Sports match report (Timber 64', Eze 67', Saka 71'; Emirates Stadium; 8pm kick-off) and made it the fallback from 22:00 on 13 October. No other section, rule or data source changed.
- **Arsenal news spam filter**: Added `spam_stream_item()` to `scripts/finalize_arsenal.py`, removing pirate live-stream spam (e.g. `!$>[LIVE!#NOW]* … live Stream!`) from Arsenal news, Arsenal match-centre news and the Home Arsenal interest card. Genuine broadcast guides (Arsenal.com, Goal.com) remain eligible.
- **Responsive UI check false positive**: The Local News duplicate-fire guard in `scripts/responsive_ui_check.py` failed whenever any two headlines mentioned fire (failing since 14 October on a Surbiton house blaze plus a Kingston Christmas Market update). It now flags fire stories only when they name the same local place, preserving its purpose of catching the same incident twice. Selection and display are unchanged.
- **Checked, unchanged**: The published JSON still carries a `UK news` section and a `bestOutdoor` weather field, but neither is rendered (News shows only Sweden/Local News; the Met Office weather renderer ignores `bestOutdoor`), so no visible requirement is breached and the pipeline was left untouched.
- **Validation**: 124/124 Python unit tests pass, including a new stream-spam test; `finalize_arsenal.py` completes on the published data with the full Lille result and no spam item.

## 11 October 2026: Arsenal scorers verification, enhanced card font sizes & West Molesey home news

- **Arsenal scorers verification & pipeline hardening**:
  - Restored verified scorers (`Calafiori 28'`, `Bruno Guimarães 74'` · `Rutter 14'`), stadium (`Emirates Stadium`), and match summary for the 10 Oct 2026 2–1 victory over Leeds United in `data/pete.json`.
  - Updated `scripts/enrich_arsenal.py` to preserve existing verified scorers, scorers label, stadium, and summary when updating completed matches, preventing transient or empty ESPN schedule data from erasing verified scorers during morning refreshes. Added support for `--dry-run`.
  - Added unit test `test_snapshot_preserves_existing_verified_scorers_when_espn_empty` in `tests/test_enrich_arsenal.py`.
- **Arsenal Last Game & Next Game typography & readability**:
  - Substantially increased font sizes across `#lastResultCard` and `#nextFixtureCard` to make both cards clear and effortless to read on mobile and desktop:
    - **Last result card**: Category kicker increased to `11px` (`var(--arsenal-red)`); scoreline increased to `25px` navy; date/stadium meta increased to `13px` (`#55607a`); `SCORERS` kicker increased to `11px`; scorer names increased to `14px` bold navy with natural mixed-case typography (`text-transform: none`); match summary increased to `13px` (`#374151`) with `1.45` line-height.
    - **Next fixture card**: Kicker increased to `11px`; opponent name increased to `25px` navy; fixture facts field labels (`STADIUM`, `ACTUAL KICK-OFF`, `COMPETITION`, `TV CHANNEL`, `SCORE LAST TIME THEY PLAYED`) increased to `11px` bold red; values increased from `11px` to `14px` bold navy; supporting details increased to `11.5px`.
    - Maintained fully responsive layout with zero horizontal overflow on mobile (`390px`), desktop (`1280px`), and widescreen (`1600px`).
- **Local News Molesey home area coverage & hub balancing**:
  - Expanded Local News RSS queries in `scripts/refresh.py` with dedicated 30-day queries targeting Pete's home in West Molesey, East Molesey, Hurst Pool, Hurst Park, Molesey Heath, and Elmbridge Borough Council (`site:elmbridge.gov.uk`).
  - Recognized `Elmbridge Borough Council` and `London Daily News` as authoritative local publications, and defined `LOCAL_HOME_AREA_PLACES` and `local_home_area_item()` for Molesey home area detection.
  - Implemented hub balancing in `select_local_news()` with neighbouring town quotas (Kingston, Teddington, Surbiton, Esher, Hampton) and Tier 1 home area prioritization so high-volume neighbouring feeds do not crowd out Molesey stories, while preserving strict newest-to-oldest final chronological ordering.
  - Hardened quality and sports filtering: excluded bare locality topic tags (e.g. `Hinchley Wood - BBC`) and sports squad/fixture reports (`Transfermarkt`, `FotMob`, `The Rugby Paper`, club rosters).
  - Added unit test `test_selection_prioritises_home_area_molesey_news` in `tests/test_local_news_order.py`.
- **Validation**:
  - Verified 123/123 Python unit tests, 5/5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 10 October 2026: Fix corrupted date characters and UTF-8 mojibake in Fun section

- **Root-cause encoding fix**:
  - Added explicit `encoding='utf-8'` to `Path.read_text()` in `scripts/fun_activities.py` and `scripts/refresh.py` to prevent Windows default CP1252 decoding of UTF-8 text files.
  - Re-synced authoritative clean event and sale entries from `data/fun-catalog.json` into `data/pete.json` and `data/sofia.json`, eliminating all residual double-encoded sequences (`Ã¢â‚¬â€œ`, `Ã‚Â·`, `Ã‚Â£`, `Ã¢â‚¬â„¢`, `ÃƒÂ©`).
- **Client-side defensive sanitization**:
  - Added `cleanMojibake()` helper in `js/tabs-dida.js` to automatically sanitize titles, date ranges, summaries, locations, and costs before rendering into cards, ensuring date badges and details tables always render cleanly.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: Transparent red sale tiles in Fun section

- **Subtle transparent red styling for sale tiles**:
  - Replaced the opaque solid dark red background (`linear-gradient(135deg, #b71c1c, #8e0000)`) with a translucent red tint (`linear-gradient(135deg, rgba(220, 38, 38, 0.15), rgba(185, 28, 28, 0.08))`).
  - Replaced the solid red border with a subtle transparent red border (`1px solid rgba(239, 68, 68, 0.28)`).
  - Removed the prominent red outer glow shadow (`box-shadow: none`).
  - Softened the discount badge to a quiet pastel rose pill (`color: #fca5a5; background: rgba(239, 68, 68, 0.16); border: 1px solid rgba(239, 68, 68, 0.25)`).
  - Streamlined CTA button with transparent accents and responsive hover states.
  - Sanitized date range strings in H&M and Zara sales to standard clean hyphens (`9-19 October 2026`, `10-28 October 2026`).
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: Clean Arsenal section headers, remove emojis, align Transfer watch text, and strip 'Unconfirmed' / 'Trusted report' labels

- **Arsenal headers**:
  - Removed "Latest" from before "Club news" (`<h3>Club news</h3>`).
  - Removed "TRUSTED SOURCES ONLY" kicker from above Transfer watch (`<h3 id="arsenalTransfersTitle">Transfer watch</h3>`).
  - Removed "UNCONFIRMED · PUBLIC X POSTS" strap and "Useful early signals..." description from above Reporter watch (`<h4>Reporter watch</h4>`).
- **Tile copy & metadata**:
  - Removed "Unconfirmed" and "Trusted report" labels completely from all transfer and rumour cards.
  - Kept verified sources and dates clean and legible (`Sky Sports · Fri 9 Oct`, `X · Fabrizio Romano · Fri 9 Oct`).
- **Emoji removal across all articles**:
  - Stripped all emojis from all news, transfers, rumours, and general articles clientside (`stripEmojis`), during Python finalization, and in the data store.
  - Cleaned broken trailing quotes and truncated sentence fragments in transfer rumours.
- **Transfer watch text alignment**:
  - Standardized `.arsenal-transfer-head` flex alignment to vertically center the `Transfer watch` title with the source pills (`Arsenal.com`, `Sky Sports`).
  - Set `.arsenal-transfer-item` and `.arsenal-news-item` `.section-story-copy` to full-height flex column layout (`height: 100%; flex: 1 1 auto; justify-content: space-between`).
  - Anchored headlines to the top with left alignment and pinned metadata baselines to the bottom with `margin-top: auto`, creating a neat, uniform grid alignment across all rows.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: Single 3D glossy birthday balloon and Fun poster-style cards with custom event colour themes & red sales

- **Single birthday balloon**:
  - Replaced the triple-balloon clusters with high-definition, transparent-background **single** 3D glossy realistic balloons with curling ribbon bows for all birthday tiles and Home reminder cards (`birthday-balloons-girl-1..3.webp`, `birthday-balloons-boy-1..3.webp`).
  - Preserved dedicated gender-coded palettes:
    - **Girls**: Pink, purple, and sunny yellow balloons with matching ribbons.
    - **Boys**: Royal blue, cyan / sky blue, and emerald green balloons with matching ribbons.
  - Sized and rendered cleanly with stationary hover states and zero layout shift.
- **Fun section sales**:
  - Transformed top sale tiles (`.fun-sale-card`) with a vibrant red gradient background (`linear-gradient(135deg, #b71c1c, #8e0000)`), crisp white typography, bold discount pill badge, and white CTA button (`Shop ↗`).
- **Fun section events (Poster style)**:
  - Redesigned event cards (`.fun-story.fun-poster`) inspired by the attached poster design:
    - Deep dark background with prominent 2px solid rounded border (`border-radius: 20px`).
    - Centered top strap/kicker (`.fun-poster-intro`), large bold uppercase primary title (`h4.fun-poster-title`), elegant cursive/italic script secondary title (`.fun-poster-sub`), and centered location.
    - Standout date and time pill badge (`.fun-date-pill`).
    - Centered summary copy, practical details container (`dl.fun-details`), and prominent pill action button (`.fun-link`).
  - Implemented dynamic custom event colour themes:
    - **Halloween**: Vibrant orange text, border, and date badge (`#ff7a00`).
    - **Christmas**: Festive red (`#ef4444`), white, and green (`#22c55e`).
    - **Autumn / Art Fairs**: Warm golden yellow (`#f5b700`).
    - **Heritage / Transport / Steam**: Vintage brass amber (`#f59e0b`).
    - **Food & Drink Festivals**: Rich beer gold (`#eab308`).
    - **Nature & Botanical**: Lush emerald green (`#10b981`).
    - **Default / General**: Poster gold (`#ffd214`).
- Maintained max 2 events per row across desktop (`repeat(2, minmax(0, 1fr))`) and single-column on mobile.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: Gender-specific colour palettes for glossy triple-balloon clusters

- Retained the high-definition 3D glossy triple-balloon cluster style (tied with curly ribbons) while applying dedicated gender-specific colour palettes:
  - **Girls**: Festive combinations featuring pink, yellow, and purple balloons with matching curled ribbons (`birthday-balloons-girl-1.webp`, `birthday-balloons-girl-2.webp`, `birthday-balloons-girl-3.webp`).
  - **Boys**: Boy colours featuring blues, cyans, and emerald greens with matching curled ribbons (`birthday-balloons-boy-1.webp`, `birthday-balloons-boy-2.webp`, `birthday-balloons-boy-3.webp`).
- Updated `js/home-reminders.js` and `js/hq-birthday-balloons.js` with `balloonSrcFor(name)` to automatically assign the appropriate gender palette variant to each birthday card and Home reminder card.
- Updated `docs/MASTER-BRIEF-CURRENT.md` to specify gender-specific triple-balloon clusters.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: Match all content below Latest Club news (Transfer watch and Reporter watch) to white/red theme

- Converted the entire section below Latest Club news (Transfer watch and Reporter watch) to the same clean white/red colour format:
  - Container `.arsenal-transfers` transitioned from dark navy gradient to the panel's clean light paper background with a subtle top border (`rgba(7,29,73,.12)`).
  - Category kickers (`TRUSTED SOURCES ONLY`, `UNCONFIRMED · PUBLIC X POSTS`) updated to bold uppercase Arsenal red (`#e30613`).
  - Section titles (`Transfer watch`, `Reporter watch`) styled in crisp deep navy (`#071d49`).
  - Source links (`.arsenal-transfer-sources a`) restyled as clean white pills with deep navy ink, subtle border, and vibrant red hover.
  - Transfer and Reporter cards (`.arsenal-transfer-item`, `.arsenal-rumour-item`) converted from dark/yellow tinted backgrounds to clean white cards (`background: #fff; border: 1px solid rgba(7,29,73,.12)`) with deep navy headlines (`#071d49`), muted secondary metadata (`#66728c`), and red edge-glow on hover/focus.
- Updated `scripts/responsive_ui_check.py` to assert that transfer cards use the white theme and deep navy typography with red hover feedback.
- Updated `docs/MASTER-BRIEF-CURRENT.md` to record the approved white/red theme across all content below match centre.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: Format Birthday tiles on separate lines and update balloon style to glossy triple balloons

- Formatted all Birthday tiles on three clean, separate lines:
  - Line 1: `Name` (`.birthday-name`, 16px, 700 bold, crisp white).
  - Line 2: `Birthdate - Day` (`.birthday-date`, 13px, 500 medium, silver e.g. `12th December - Saturday`).
  - Line 3: `Turns...` (`.birthday-milestone`, 12.5px, 600 semibold, festive gold accent e.g. `Turns 1!` or anniversary duration).
- Replaced previous code-generated SVG balloons in birthday cards and Home reminders with high-definition, transparent-background glossy triple-balloon artwork (red, gold, and blue balloons tied with curled ribbons) sourced from Pete's attachment (`assets/icons/birthday-balloons.webp` and `assets/icons/birthday-balloons.png`).
- Preserved single code-native balloon icon (`.nav-balloon`) for bottom navigation.
- Maintained clean Signal Grid dark surface (`#0b0e0c`) without dividing lines and stationary cyan hover/focus edge-glow.
- Updated `docs/MASTER-BRIEF-CURRENT.md` to reflect the multi-line card format and new balloon artwork.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: Enlarge news titles, remove news card arrows, match Arsenal fixture card to white score theme, and format Arsenal articles like News section

- Enlarged news card titles to 16px font size with comfortable 1.35 line height and 600 weight across all news cards.
- Removed arrows (`↗`) completely from all news cards in both clientside templates (`js/tabs-dida.js`) and styles (`css/signal-grid.css`).
- In the Arsenal section, kept the top red banner and the latest score box on the left, while matching the dark blue nearest fixture box (`#nextFixtureCard`) to the same clean white card colour theme as the latest score box (white background, 5px red top border, deep navy headings, red labels, and dark navy fixture facts).
- Formatted all Arsenal articles below the match centre (Club news, Transfer watch, and Reporter watch) to follow the exact format of the News section: balanced 2-column desktop grid (single-column on mobile), max 2 articles per row, generous 16px headlines, clean metadata, 160px publisher pictures on the right when available, and no arrows.
- Updated `docs/MASTER-BRIEF-CURRENT.md` to record the approved Arsenal match card white theme and News section article formatting.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 9 October 2026: High-definition TV pick artwork across all profiles and automated refreshes

- Replaced low-resolution TV pick portrait posters with crisp, high-definition 16:9 widescreen artwork (including 1920x1080 Full HD and 3840x2160 4K Ultra HD) across Pete and Sofia briefs, specifically upgrading Stacey Dooley (`593120.jpg`), Global Eye (`1467592.jpg`), and Aileen Wuornos (`1609030.jpg`).
- Enhanced `scripts/enrich_tv_picks.py` with TVMaze show gallery lookup (`/shows/{id}/images`), automatically querying and prioritizing high-resolution widescreen background imagery over low-resolution vertical posters for all future automated morning refreshes.
- Updated `scripts/responsive_ui_check.py` to ensure rotation-tolerant Dida assertions across calendar days.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 8 October 2026: AI row spacing, Fun green removal, ultra-compact sale tiles, max 2 events per row, and removing checked dates

- In the AI section, significantly increased spacing between article rows (`gap: 18px !important;`, row padding `16px 20px !important;`, min-height 56px) so each article row has generous breathing room and is uncrowded.
- In the Fun section, removed all green accents, borders, and text from the top sale tiles; redesigned them into ultra-compact ribbons (`min-height: 36px`, `padding: 6px 12px`, `font-size: 12.5px`, neutral silver/white discount and cta).
- Removed all green from other Fun event cards and details: `.fun-location` set to neutral silver/grey (`#a0aba4`), `.fun-link` set to crisp white underlined link (`#f4f7f2`), `.fun-field` dividers set to subtle neutral border (`rgba(255,255,255,.08)`), and active filter buttons set to dark neutral charcoal.
- Enforced a strict maximum of 2 events per row across desktop and widescreen viewports (`grid-template-columns: repeat(2, minmax(0, 1fr)) !important;`), single-column on mobile.
- Removed all "Checked [date]" verification metadata from Fun cards, aligning with the principle that all information in the brief is verified daily.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 8 October 2026: Dida daily 4-activity rotation with people-free high-definition still-life photography

- Configured Dida to pick exactly 4 distinct activities each day based on the calendar date, rotating smoothly through a curated 12-activity library.
- Created custom high-definition editorial still-life photography for all 12 activities in `assets/dida/*.webp` with zero visible people (no hands, faces, or silhouettes), perfectly framed in 16:9 aspect ratio and matching the warm, clean Daily Brief aesthetic.
- Enhanced Dida cards with 16:9 media previews (`.dida-card-media`, `.dida-card-img`), vibrant cycling title colours, and clean 3-step instructions arranged in a balanced 2-column grid on desktop and 1-column on mobile.
- Updated `scripts/refresh.py` and profile data to guarantee Anthropic Claude and Chinese frontier providers (DeepSeek, Qwen, Moonshot) remain persistent in the AI section with Chinese providers at the bottom.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen.

## 8 October 2026: Clean lines across Calendar, Fun, News, and Birthday; restore prominent AI company logos; simplify Dida to 3-step activities

- Removed dividing lines under dates/headers across Calendar (`#view-calendar .calendar-page-head`), Fun (`#view-fun .section-head`, `.fun-intro`), and Birthday (`#view-birthdays .section-head`, `.birthday-panel .section-head`, `.birthday-card`, `.birthday-list`, `.occasion-month`).
- News section header cleaned: removed redundant `News` title and dividing line; `Local News` is now the sole title in `#view-news`.
- Restored prominent AI frontier company logos (Google Gemini, Anthropic, OpenAI, DeepSeek, Qwen, Moonshot) in the AI story rows with 36px white rounded badges and 24px SVG brand marks.
- Completely simplified the Dida section into clean activity cards with distinct colorful titles (cycling vibrant palette), exactly 3 numbered steps per activity starting with `Autumn Colour Hunt`, and removed all save favourite/sticker/accordion interactions.
- All 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen pass.

## 8 October 2026: Restore verified news photography and eliminate duplicate news stories

- Restored verified publisher pictures for all Local News stories in `#view-news`: each card displays its verified publisher imagery (`.story-media`, min 1200x675 source) cleanly framed on the right (desktop) or top (mobile).
- Implemented robust multi-article topic and entity deduplication across both `scripts/refresh.py` and clientside `js/tabs-dida.js`: multi-article coverage of the same local event (such as the Kingston Market Place fire or pub licensing objections) is deduplicated to a single latest story, ensuring the top 10 stories remain varied and distinct.
- Structured news cards in a clean 2-column grid (`repeat(2, minmax(0, 1fr))` on desktop, single-column on mobile) with soft readable typography (font weight 500, line-height 1.4), avoiding heavy bolding or bulky top formatting.
- Updated `data/pete.json`, `data/sofia.json`, and `data/story-images.json` with deduplicated stories and exact publisher image mappings.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 8 October 2026: Remove line under Hey Pete, remove Pete/Sofia toggle, clean birthdays with gender-specific balloon colours, single-line News and AI with Chinese providers at bottom, and remove UK News

- Removed the dividing line under "Hey Pete" / "Hey Sofia" (`.hero`, `#view-home > .hero`).
- Removed the Pete/Sofia toggle (`.profile-switch`): Pete and Sofia access their respective briefs directly via dedicated routes (`/pete/`, `/sofia/`) with no toggle between them.
- Cleaned up Birthdays completely: eliminated excessive borders, multi-colored backgrounds, and pink accents in favour of a minimal dark Signal Grid card (`#0b0e0c`) with subtle borders.
- Updated Birthday row text format to: `Name - Date - Day - TURNS X!` (e.g. `Trey - 12th December - Saturday - TURNS 1!`).
- Enhanced Birthday balloons with dedicated gender-specific colour palettes: girls receive girly balloon colours (pinks, purples, soft magentas, rose) and boys receive blues and greens.
- Removed UK News completely from News (`#view-news`); News now exclusively features Local News.
- Formatted Local News as the top 10 local stories, single line each (`.tab-story.story-row`), with all old lead/support/stream top formatting removed.
- Formatted AI as the top 10 AI stories, single line each (`.tab-story.story-row`), adding Anthropic/Claude and Chinese frontier providers (DeepSeek, Qwen, Moonshot) with Chinese providers placed strictly at the bottom.
- All 119 unit tests, 5 node tests, and Playwright responsive checks across mobile, desktop, and widescreen pass.

## 8 October 2026: Fun section intro update, compact sale cards at top, and removal of icons and tags

- Updated the Fun section intro text in `index.html` to `'30 Minutes from home'`.
- Removed all tags (`.fun-tags`, including Sales, Shopping, Autumn, etc.) from the top of cards in the Fun section.
- Removed all section icons (`.section-story-icon`) from the Fun section for a clean editorial presentation.
- Redesigned sale items into much smaller, compact sale cards (`.fun-sale-card`) rendered at the top of Fun in a dedicated responsive grid (`.fun-sales-grid`) before regular activities.
- Each sale card displays simple, high-signal details: sale status/headline (e.g. `Prime Day Sale Now On`), event date range, discount percentage (e.g. `Up to 50% off`), and direct shopping link.
- Enriched sale entries in `data/fun-catalog.json`, `data/pete.json`, and `data/sofia.json` with `saleHeadline`, `saleDate`, `discount`, and `isSale: true`.
- Updated Fun section specifications in `docs/MASTER-BRIEF-CURRENT.md` and Playwright responsive checks in `scripts/responsive_ui_check.py`.

## 8 October 2026: Cap News and AI sections to a maximum of 2 items per row

- Enforced a strict maximum of two items per row across News (`#view-news`) and AI (`#view-ai`) across all desktop and widescreen viewports.
- Updated `.story-stream-grid` in `css/editorial-system.css`, `css/fluid-widescreen.css`, and `css/signal-grid.css` to `grid-template-columns: repeat(2, minmax(0, 1fr)) !important;` with `grid-column: auto !important;`, replacing 3- and 4-column desktop spans.
- Maintained mobile single-column stacking and desktop lead-and-supporting 2-column horizontal rhythm.
- Verified all 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 8 October 2026: Text-only menu navigation, removal of lime green accents, AI section alignment, and Fun section expansion

- Removed all icons from the primary menu navigation across desktop and mobile; the navigation now displays clean, elegant text only (`Home`, `Calendar`, `Fun`, `News`, `Arsenal`, `AI`, `Dida`, `Birthday`).
- Removed lime green horizontal accent bars everywhere, including under "Hey", "Weather", "Calendar", "Coming up", and all section and tab headings.
- Replaced lime green highlights on today's forecast card, weather SVG icons, calendar summary numbers, calendar rows, event times, lead story borders, and navigation active states with clean, calm neutral tones.
- Formatted the AI section to follow the exact same simple editorial format as News: softened `<h4>` headline weights (550), relaxed line heights (1.40), clean 1.55 body copy, and neutral section icons.
- Softened high-contrast News typography in `css/signal-grid.css`: reduced harsh bold `<h4>` font-weight to medium/semi-medium (550 on stories, 580 on lead), relaxed cramped line heights to 1.40 (stories) and 1.28 (lead), expanded letter spacing, and smoothed paragraph reading rhythm with line height 1.55.
- Extended the Fun activities calendar eligibility window in `scripts/fun_activities.py` and `js/fun-events.js` from 2 months to 3 calendar months (current month plus next two calendar months, i.e. October through December).
- Expanded `ALLOWED_HOSTS` in `scripts/fun_activities.py` to support major retail sales and regional event sources: Amazon UK, Next UK, Zara UK, H&M UK, Bentall Centre Kingston, Kew Gardens, and Chessington.
- Expanded `data/fun-catalog.json` with 12 new verified activities spanning autumn retail sales (Amazon Prime Big Deal Days, Next Clearance, Zara Mid-Season, H&M Member Sale, Bentalls Kingston Autumn Promotions), Halloween trails and fright nights (Kew Gardens After-Dark Trail, Chessington Howl'o'ween, Kingston Trick-or-Treat Trail), and winter festive events (Kingston Traditional European Christmas Market, Hampton Court Palace Festive Ice Rink, Christmas at Kew, Landmark Sparkle Craft Fair).
- Updated `data/pete.json` and `data/sofia.json` with 16 refreshed, verified activities for October, November, and December.
- Updated boundary calendar tests in `tests/test_fun_activities.py` and master specification in `docs/MASTER-BRIEF-CURRENT.md`.

## 4 October 2026: Update web page and bookmark icon to bright lime green DB mark

- Generated new ultra-simple icon assets with a solid bright lime green background (`#7CF46A`) and bold white **DB** lettering.
- Replaced production icons across all formats and resolutions: `daily-brief-signal-grid-512-v3.png`, `daily-brief-signal-grid-master-v3.png` (1024x1024), `daily-brief-signal-grid-192-v3.png`, `daily-brief-signal-grid-touch-v3.png` (180x180), `daily-brief-signal-grid-favicon-32-v3.png`, and `daily-brief-signal-grid-maskable-512-v3.png`.
- Rebuilt multi-size `favicon.ico` (16, 24, 32, 48, 64, 128, 256) and root `apple-touch-icon.png` to maintain full origin-level browser compatibility.
- Updated `docs/MASTER-BRIEF-CURRENT.md` to reflect the approved icon specification.
- Verified 119 Python unit tests, 5 Node tests, and Playwright responsive checks across mobile, desktop, and widescreen viewports.

## 4 October 2026: Move TV Picks metadata to bottom, enforce explicit channels, and expand obscure world facts

- Reordered TV Picks card DOM layout in `js/app.js` (`renderWatch`) so the programme title (`<b>`) and blurb (`<p class="watch-blurb">`) appear above the yellow channel/availability metadata (`<small class="watch-meta">`).
- Adjusted `.tonight-block .watch-card small` styling in `css/tv-picks-restored.css` to sit naturally beneath the blurb with `margin-top: 6px; margin-bottom: 0`.
- Implemented `watchMeta()` helper in `js/app.js` to normalize numeric/abbreviated channel names (e.g. `5` to `Channel 5`) and guarantee that every TV pick visibly and reliably identifies its channel or streaming service.
- Enforced strict channel normalization and mandatory non-empty platform validation in `scripts/enrich_tv_picks.py`, preventing generic `TVMaze`/`TV` fallbacks or raw channel numbers.
- Cleaned existing instances in `data/pete.json` and `data/sofia.json` where `The Incident Room` previously displayed raw `5` instead of `Channel 5`.
- Expanded `data/fact-catalog.json` with 14 verified obscure facts, Guinness World Records, remote tribes, and bizarre geographic/population anomalies (Bajau Sea Nomads' genetically enlarged spleens, Oymyakon coldest town, Darvaza Door to Hell, Coober Pedy underground desert town, Catatumbo lightning record, Mount Thor vertical cliff, Point Roberts Canadian border anomaly, Baldwin Street steepest street, Chimborazo closest place to outer space, Hadza hunter-gatherer tribe, Dallol sulfur desert, Baarle-Hertog 22 border enclaves, Mir diamond mine vortex, and Dead Sea lowest point).
- Verified all 14 new facts against live Wikimedia Commons image endpoints with 100% resolution, credit, and license compliance.
- Updated `docs/MASTER-BRIEF-CURRENT.md` to reflect the refined TV card layout and expanded obscure fact/world record scope.
- Verified 119 Python unit tests, 5 Node tests, and responsive layout checks across mobile, desktop, and widescreen viewports.

## 3 October 2026: Move what's on items to Fun and expand high-quality news images

- Sourced and routed "what's going on" / "what's on" / "things to do" weekend listings exclusively into the Fun section as verified community activities (`teddington-family-fun-weekend-2026` and `kingston-cultural-celebrations-2026`) in `data/fun-catalog.json`, `data/pete.json`, and `data/sofia.json`.
- Enforced strict rejection of "what's on" / "what's going on" items from Local News across build queries and selection in `scripts/refresh.py` and client-side rendering in `js/tabs-dida.js`.
- Added `teddington.nub.news` and `kingston.nub.news` to `ALLOWED_HOSTS` in `scripts/fun_activities.py`.
- Implemented Google News URL resolution in `scripts/refresh_story_images.py` to decode opaque redirect links directly to publisher articles and extract exact OpenGraph social imagery.
- Sourced, validated, and cached high-quality, well-framed 1200x675 (16:9) WebP images in `assets/news-images/` for stories across Local News and UK News.
- Expanded the per-view image limit from 5 to 30 in `js/story-images-enhance.js` and `scripts/refresh_story_images.py`, dramatically increasing visual rich media in the News section.
- Added regression tests in `tests/test_section_content_types.py` verifying "what's on" items are excluded from Local News and accepted as activities in Fun.
- Updated `docs/MASTER-BRIEF-CURRENT.md`, `.github/workflows/morning-refresh.yml`, and `scripts/daily_refresh_runner.ps1`.
- Verified 119 Python unit tests, 5 Node tests, and responsive UI Playwright checks pass cleanly across mobile, desktop, and widescreen viewports.

## 2 October 2026: Elevate Around the World with astonishing human-first feats and retire dull cultural listings

- Retired dull mariachi band fact (`mariachi-string-trumpet-music`) and commonplace folklore listings (`flamenco-andalusian-cante-baile`, `tango-buenos-aires-milonga`, `fado-urban-popular-song-lisbon`, `reggae-music-jamaica-kingston`) in `data/fact-catalog.json`.
- Published today's replacement fact: The Living Root Bridges of Meghalaya (`meghalaya-living-root-bridges`), highlighting 500-year-old botanical suspension engineering across monsoon torrents in the wettest place on Earth.
- Downloaded and cached 3840x2371 high-resolution photograph to `assets/scenery/world-fact.webp` with cache-busting digest `2cab50c90200`.
- Expanded the human-first fact queue with verified extraordinary feats of human adaptation and subterranean engineering (Derinkuyu underground city, Lake Titicaca Uros floating reed islands, Meteora cliff monasteries, Kawah Ijen volcanic sulfur miners, Sagada hanging cliff coffins, and Skellig Michael 6th-century beehive monastery).
- Maintained a verified human-first reserve of 105 unused facts in `data/fact-catalog.json`, ensuring uninterrupted daily publication through 2027.
- Verified clean passes across all 117 unit tests, node tests, and responsive viewports (mobile, desktop, widescreen).

## 2 October 2026: Ensure Google updates are always top in the AI section

- Updated `js/tabs-dida.js` renderer to replace `openAIFirst()` with `googleFirst()`, ensuring Google, Google DeepMind, and Gemini updates always lead the AI section.
- Updated `scripts/refresh.py` to prioritize Google DeepMind and Google Technology RSS feeds, include Google DeepMind / Gemini in the news query, and apply `google_first()` during profile builds.
- Re-sorted today's AI feeds in `data/pete.json` and `data/sofia.json`, promoting Google DeepMind's Gemini 4 Argon update to the top of the AI section and Pete's lead story.
- Added unit test `test_google_updates_are_always_top_in_ai` in `tests/test_section_content_types.py`.
- Verified clean passes across all 117 unit tests, node tests, and responsive viewports (mobile, desktop, widescreen).
- Updated `docs/MASTER-BRIEF-CURRENT.md` to reflect Pete's approved specification.

## 2 October 2026: Prioritise crime and scandals on Netflix, BBC, and Channel 4 in TV Picks and refine card display


- Updated `scripts/enrich_tv_picks.py` to boost base service weights for Netflix, BBC (iPlayer, One, Two, Three, Four), and Channel 4 to 55–60.
- Added explicit +160 scoring bonus for crime, scandal, investigative, and true-crime programmes streaming or broadcast on Netflix, BBC, and Channel 4, ensuring quality public broadcaster and streaming titles displace minor cable reruns.
- Exposed explicit `channel`, `releaseDate`, and `releaseDateLabel` properties on TV candidate dictionaries.
- Updated `js/app.js` `renderWatch()` to visibly display programme title (`<b>`), blurb (`<p class="watch-blurb">`), channel/service, and release date (`<small class="watch-meta">`).
- Removed category badges and category tag repetition from TV cards, reflecting that section criteria already define the editorial scope.
- Enhanced `css/tv-picks-restored.css` to cleanly style and clamp `.watch-blurb` (2 lines on mobile/supporting desktop cards, 3 lines on desktop lead card) with crisp text shadow and legible gold channel/date metadata.
- Replaced low-resolution Wikimedia thumbnail for today's Around the World mariachi fact with a 3840x2564 photograph and updated local WebP cache.
- Added unit tests in `tests/test_enrich_tv_picks.py` validating preferred-service crime/scandal priority and field availability.
- All 116 unit tests, node inbox tests, and responsive UI tests pass across mobile, desktop, and widescreen viewports.
- Updated `docs/MASTER-BRIEF-CURRENT.md` to record the approved specification change.

## 1 October 2026: Fix Around the World scenery image rendering and replenish clean catalogue through 2027


- Diagnosed missing scenery image caused by overly restrictive candidate dimensions (2200x1000) in `js/scenery-facts.js` that rejected standard and HD photos.
- Reduced minimum dimension threshold to 320x240 and implemented local-first caching with remote fallback in `js/scenery-facts.js`.
- Implemented build-time WebP optimization and caching (`assets/scenery/world-fact.webp`) in `scripts/refresh.py` with version digest hashes to avoid third-party Wikimedia rate limits.
- Staged `assets/scenery/*.webp` in `.github/workflows/morning-refresh.yml` and `scripts/daily_refresh_runner.ps1`, and added path trigger in `.github/workflows/responsive-ui-check.yml`.
- Replaced 76 unparsed wikitext entries with 85 curated, verified UNESCO Intangible Cultural Heritage facts, expanding the active reserve to 104 unused facts (guaranteeing daily facts through mid-January 2027).
- Added explicit assertions in `scripts/responsive_ui_check.py` verifying `#sceneryImage` visibility and decoded natural dimensions across mobile, desktop, and widescreen viewports.

## 1 October 2026: Protect calendar persistence on refresh and resolve responsive layout check

- Guarded `scripts/refresh.py` against wiping calendar events when `GOOGLE_CALENDAR_ICS_URL` is omitted or unavailable, retaining verified existing future events.
- Restored verified calendar schedule in Pete and Sofia profile datasets, fixing month grid assertion in `scripts/responsive_ui_check.py`.
- Added configurable port support in `scripts/responsive_ui_check.py` for isolated local smoke validation.
- All 114 unit tests, node inbox tests, and responsive Playwright checks (mobile, desktop, widescreen) pass cleanly.

## 1 October 2026: Add native Windows Task Scheduler daily runner

- Registered a local Windows scheduled task (`DailyBriefMorningRefresh`) configured to trigger daily at 05:00 AM with `WakeToRun` and `StartWhenAvailable`.
- Created `scripts/daily_refresh_runner.ps1` to sync with GitHub, run the full pipeline locally, validate content, and commit/push directly to GitHub Pages independently of GitHub cloud queue delays.
- Added `.gitignore` for python cache and local runner logs.

## 1 October 2026: Fix calendar month boundary in career test fixture and publish 1 October edition

- Isolated career scope test fixture by freezing `refresh.NOW` during test execution, preventing 30-day vacancy freshness checks from expiring across month boundaries.
- Completed full data refresh and validation for Thursday, 1 October 2026.

## 30 September 2026: Replenish human-first fact reserve for remainder of the year

- Sourced and verified 97 new human-first world facts from UNESCO Intangible Cultural Heritage with verified Wikimedia Commons photography and regional context.
- Expanded the human-first fact reserve to 96 unused items, guaranteeing daily publication without exhaustion through January 2027.
- Resolved fact catalogue exhaustion error that halted morning publication.
- Completed full data refresh and validation for Wednesday, 30 September 2026.

## 28 September 2026: Align morning refresh to 05:00 UK time for pre-05:30 publication

- Pete requested that the daily brief is refreshed, published, and ready before waking up at 5:30am, without late morning execution.
- Aligned the morning freshness gate in `scripts/refresh_gate.py` to 05:00 Europe/London time.
- Updated `.github/workflows/morning-refresh.yml` scheduled cron triggers to `0 4-6 * * *` and `30 4-6 * * *`, triggering at 04:00 UTC in BST (05:00 London) and 05:00 UTC in GMT (05:00 London), with half-hour backup triggers through 06:30 UTC.
- Capped recovery retry opportunities at 06:30 UTC, eliminating later runs through 08:30 UTC / 10:30 BST once the brief is published.
- Added regression tests in `tests/test_refresh_gate.py` verifying the 05:00 London gate threshold, summer and winter UTC boundaries, and updated workflow cron specifications.
- Updated master specification in `docs/MASTER-BRIEF-CURRENT.md` to version 5.8.

## 28 September 2026: Keep women's result reports out of men's match data

- A trusted Chelsea–Arsenal Women's Super League report was misclassified as the men's latest result and correctly stopped publication because it lacked the six protected match fields.
- Added explicit WSL/UWCL competition signals and a fixture-window guard: a report inside a confirmed gap between the men's last result and next fixture is ignored, while a late report matching the real last result is retained.
- Added regression coverage for the WSL marker, the confirmed men's fixture gap and late same-match reports. The protected score, scorers, competition, summary, kickoff and stadium publication gate remains unchanged.

## 27 September 2026: Restore independent daily delivery recovery

- At 07:46 London, no morning GitHub run existed for today; the independent recovery automation was disabled. Yesterday’s regression repair remained in place.
- Re-enabled the existing recovery automation at 05:30 London with hourly checks through 10:30, live-site verification for both profiles, duplicate-run avoidance and explicit instructions to remain enabled.
- Triggered today’s recovery. No content validations or UI requirements were weakened. GitHub scheduler non-delivery cause is not established.

## 26 September 2026: Repair morning refresh regression fixture

- The Fun outage test read changing published data but expected a fixed check date, blocking the 05:30 refresh after yesterday’s successful edition.
- Isolate Fun tests with temporary catalogue/profile fixtures; explicitly test preservation of a newer cached date and both sides of the seven-day fallback boundary. Production freshness and publication guards remain intact.

## 24 September 2026: Simplify Fun to this month and next

- Removed all Fun filter controls for both profiles.
- Fresh, cached and browser-rendered Fun items must have valid dates and overlap today through the end of next calendar month. Ongoing events remain eligible; expired events and undated attractions do not.
- Preserved the catalogue for later months and all unrelated brief content.

# 24 September 2026 — Event-led Fun within roughly 30 minutes

- Moved Fun immediately before News for both profiles.
- Replaced repetitive permanent palace outings with seven dated events across Surbiton, Twickenham, Teddington, Hanworth and Weybridge, plus one labelled park option. Official dates, booking links and age guidance checked.
- Added event-category filters and route checks from KT8 2LE; drive catchment is approximate and traffic-dependent. Daily selection caps venue repetition and regular outings.
- Local News geography and unrelated sections remain unchanged.

## 24 September 2026: Replace Career with local family Fun

- Replace Career in both profile navigation bars and views with Fun, preserving the existing slot and responsive dark design.
- Publish seven verified local ideas from Historic Royal Palaces, The Royal Parks and Kingston Heritage, with dates, location, ages, cost guidance and official links. Add outdoor, indoor and seasonal filters.
- Stop daily job discovery and remove jobs from both profile payloads. Keep News isolation guards.
- Recheck curated activity sources independently during morning refresh, expire dated events, and retain original verification dates during bounded seven-day fallback. A failed activity does not fail the brief.
- Update the master specification, content validation and responsive checks for the approved replacement.

## 24 September 2026: Temporarily remove Inbox from the brief

- Hide the desktop Inbox destination and mobile Home entry for both profiles at Pete's request.
- Disable direct Inbox opening, private redirects and embedded frames; preserve standalone Inbox service.
- Refresh the script cache key and update routing tests and responsive navigation expectations.

## 22 September 2026: Google Calendar API color synchronization (Option 2)

- Implemented automated Google Calendar event color synchronization in `scripts/refresh.py` via `GOOGLE_CALENDAR_COLORS_URL`, allowing live color mapping directly from Pete's Google Calendar account while gracefully falling back to `data/calendar-colors.json`.
- Provided standalone Google Apps Script integration in `scripts/google_apps_script_calendar_sync.js` (`doGet` Web App endpoint and `syncCalendarColors` console runner) reading `event.getColor()` from the native Google Calendar API.
- Configured `.github/workflows/morning-refresh.yml` to supply `GOOGLE_CALENDAR_COLORS_URL` secret to the morning refresh job.
- Added unit tests in `tests/test_refresh_transfer_scope.py` covering calendar color fetching and fallback.

## 22 September 2026: Calendar colours, transfer deduplication, and Twitter watch expansion

- Restored calendar event colour propagation in `scripts/refresh.py` by adding `base_google_uid()` to normalize Google Calendar recurring event UIDs (stripping `_R...` instance suffixes so base UIDs match), checking direct iCalendar `COLOR` and `X-APPLE-CALENDAR-COLOR` attributes, and adding keyword fallback mappings in `data/calendar-colors.json`.
- Mapped all 19 current calendar events in `data/pete.json` and `data/sofia.json` to their Google Calendar palette colours (football/footy to Basil green `#51b749`, dentist to Banana yellow `#fbd75b`, birthday parties to Grape purple `#dbadff`, personal events to Flamingo `#ff887c`, kids to Graphite `#e1e1e1`, half term / halloween to Tangerine `#ffb878`, and time off to Sage `#7ae7bf`).
- Implemented transfer story deduplication (`dedupe_transfer_updates`) in `scripts/refresh.py` and `scripts/finalize_arsenal.py`, comparing player/subject identity words so near-identical articles covering the same development retain only the newest report. Consolidated the duplicate Max Dowman loan stories in `arsenal.transfers` down to a single trusted report.
- Added regression tests in `tests/test_refresh_transfer_scope.py` for recurring calendar UID normalization and transfer story deduplication.
- Expanded Reporter Watch in `scripts/refresh.py` by querying allowlisted reporter profiles (`site:x.com/{handle}`) with Arsenal first-team entity matching (`ARSENAL_FIGURES`) and non-Arsenal club filtering, populating 5 fresh, verified posts from James Benge, Fabrizio Romano, and Charles Watts under `arsenal.transferRumours`.
- Sofia's profile remains untouched with zero Arsenal content or private inbox access.

## 22 September 2026: Restore verified Leeds United previous meeting and cross-platform date parity

- Added verified previous meeting for upcoming fixture Arsenal vs Leeds United: Arsenal 4–1 Leeds United, 1 Apr 2023, Premier League, Emirates Stadium, sourced from BBC Sport / PremierLeague.com.
- Added `leeds united` and `leeds` entries to `HISTORICAL_MEETINGS` in `scripts/enrich_next_fixture.py` and regenerated Pete's next fixture record in `data/pete.json`.
- Added unit test regression coverage in `tests/test_enrich_arsenal.py` verifying Leeds United historical meeting retrieval.
- Implemented platform-safe `safe_strftime` cross-platform helper across `scripts/enrich_tv_picks.py`, `scripts/enrich_next_fixture.py`, `scripts/finalize_arsenal.py`, `scripts/enrich_arsenal.py`, and `scripts/refresh.py` resolving MSVC `ValueError: Invalid format string` for `%-d` and `%-I` on Windows while maintaining character-identical output on Linux.
- All 102 unit tests and 4 node integration tests pass locally. Sofia's profile and data remain completely unaffected.

## 20 September 2026: Verified Brighton result recovery

- The protected Sunday catch-up detected Brighton 3–0 Arsenal but stopped before publication because the incoming Sky score lacked the scorers, summary and stadium required by the Arsenal card.
- Added the complete result verified against Sky Sports and Reuters: Pascal Groß 31', Charalampos Kostoulas 45' and Chema Andrés 57', Premier League, 3pm kick-off and Amex Stadium.
- Normalised the trusted short name `Brighton` and structured name `Brighton and Hove Albion` as the same club, preventing a false same-day disagreement without weakening score checks.
- Preserved Sky Sports and BBC Sport verification when their Leeds fixture is reconciled with the official Premier League record, preventing the correct fixture from losing its required independent source labels.
- The verified record completes the partial result only after full time; it does not relax any required-field, freshness or first-team guard.
- Scope is limited to the Arsenal result dependency and regression coverage. News/Career separation, the fact catalogue and today's selected fact remain unchanged.

## 16 September 2026: Verified Ipswich result recovery

- The protected Wednesday catch-up detected Ipswich Town 2–4 Arsenal but stopped before publication because the incoming Arsenal.com score lacked the scorers, summary, kick-off and stadium required by the Arsenal card.
- Added the complete result verified against Sky Sports and Reuters: Max Dowman 7' and 47', Noni Madueke 16', Mikel Merino 58', Carabao Cup, 8pm kick-off and Portman Road.
- The verified record completes the partial result only after full time; it does not relax any required-field, freshness or first-team guard.
- Scope is limited to the Arsenal result dependency and regression coverage. News/Career separation, the fact catalogue and today's selected fact remain unchanged.

## 13 September 2026: Verified Sunderland result recovery

- The protected Sunday catch-up detected Sunderland 0–2 Arsenal but stopped before publication because Sky's structured score lacked the scorers, summary, kick-off and stadium required by the Arsenal card.
- Added the complete result verified against Sky Sports and Reuters: Bruno Guimarães 58', Bukayo Saka 90+7' (pen), Premier League, 8pm kick-off and Stadium of Light.
- The verified record completes the partial live result only after full time; it does not relax the required-field or freshness guards.
- Scope is limited to the Arsenal result dependency and regression coverage. News/Career separation, the fact catalogue and today's selected fact remain unchanged.

## 12 September 2026: Repair Topcliffe image blocking today's refresh

- Morning run 34675213736 failed its protected weather validation because the pinned Topcliffe photo filename did not exist (HTTP 404).
- Corrected it to Gordon Hatton's Church Street from above, Geograph 6179037. Verified the Commons source page, Topcliffe location, CC BY-SA 2.0 credit and original 3945 × 2762 image on 12 September. Use its actual original-file URL and retain local 1600 × 900 output.
- Added regression coverage for the corrected source and attribution. No content validation was weakened.
- Verified original download and local 1600 × 900 render. Responsive workflow 34675363724 passed. Full refresh 34675448559 passed every protected content check and committed both 12 September editions.

## 12 September 2026: Align morning refresh to 05:30 UK time

- Pete changed the requested daily refresh time to 05:30. The repository still held a 06:00 gate; aligned the gate and UTC triggers to 05:30 Europe/London across GMT and BST.
- Preserve half-hour stale-edition recovery and skip retries once both profiles are current.
- Added summer/winter UTC boundary coverage; all seven schedule tests passed. Schedule published in PR #53. Today's full refresh passed after the separately documented Topcliffe image correction.

## 9 September 2026: Remove unwanted navigation branding and contain Inbox

- Requested: remove Open Horizon / Live briefing and keep Inbox inside the navigation box.
- Removed the branding markup and styles. The desktop navigation now scrolls internally on short screens, with buttons retaining their usable height.
- Recorded that unrequested branding, labels and interface additions require Pete’s explicit approval; this supersedes the former navigation branding requirement.
- Preserved mobile navigation, Pete-only Inbox routing and all brief content.
- Validation: all four Inbox routing tests pass locally. Responsive UI workflow 34390485053 passed the existing content guards and mobile (390 px), desktop (1366 px) and widescreen (1920 px) browser checks, including navigation containment and removed branding. PR #49 merged; GitHub Pages publication follows.

## 9 September 2026: Pete-only private Inbox integration

Status: validated and published on 9 September 2026.

- Requested: bring the Inbox Command Centre into Pete's brief, excluding Sofia. Pete permits private access where useful.
- Added: Pete-only Inbox navigation on desktop and a Home button on mobile into an owner-authenticated companion brief. The mobile bar keeps eight 44px-or-wider destinations. Same-origin email frame retains existing Inbox functionality; public pages never load email content.
- Protected: Sofia's profile, routes and public access; all existing brief destinations, data, content selection and refresh workflows; Inbox authorisation and triage schedule.
- Startup repair: resolve the current render function after JSON finishes downloading; ignore a response for a profile that is no longer active. This fixes a race exposed by the new script load and protects profile isolation.
- Release infrastructure: use Chromium system libraries already installed on the hosted Ubuntu runner, avoiding a repeatedly broken unrelated apt index; actual browser checks remain mandatory.
- Validation: 89 existing Python tests and four new Inbox profile/routing/startup tests pass. Private-route allowlist, owner access and upstream credential isolation checked separately in the Inbox project. Responsive CI passed on 390px mobile, 1366px desktop and 1920px widescreen, including Pete/Sofia route isolation. GitHub Pages deployment and owner-only companion deployment both succeeded. Live signed-in Gmail interaction still requires Pete's session.
- Conflicts/unexpected changes: none. The private companion does not remove Pete's old public pages.
- Master brief: v5.4 records the authorised integration and privacy boundary.

## 9 September 2026: Restore previous Napoli meeting

- Corrected the pinned empty previous-meeting field to Napoli 0–1 Arsenal, 18 April 2019, Europa League, checked against Pete's AiScore H2H page and Arsenal's own match report. AiScore uses a different display timezone; the card uses the UK match date.
- Empty pinned meeting metadata no longer bypasses the normal lookup. Added Europa League to recent-history searches and regression coverage for both the exact Napoli card and empty pinned data.
- Updated only Pete's next-fixture previousMeeting field; the latest-result card and fixture details are preserved.

## 9 September 2026: Jobs directory isolation and permanent project memory

Status: implemented; release verification pending.

- Removed `Jobs in Teddington | Sales` from both profiles. Fifteen Local News articles remain in each; Career and unrelated content are unchanged.
- Root cause: the Google News redirect concealed a publisher jobs directory, which had neither vacancy wording nor salary. Added directory and recruitment-round-up title checks and root jobs/careers/vacancies URL checks to the shared selection and publication validator.
- Recorded the permanent jobs-only-in-Career rule in AGENTS.md, PROJECT-INSTRUCTIONS.md, the master brief and QA checklist, explicitly covering previews, caches and fallback data.
- Regression checks cover the exact indexed title across all editorial sections, directory URLs and legitimate employment reporting.

## 9 September 2026: Sky and BBC next-fixture protection

Status: recovery repair prepared; publication follows the protected responsive and morning-refresh gates.

- Morning incident: neither of the first two scheduled refresh opportunities was emitted, leaving both public profiles dated 8 September. The merge-triggered catch-up path will refresh 9 September immediately.
- Fixture sources: added BBC Sport's embedded current-day and forward-month fixture data as an independent structured source alongside Sky Sports, without relying on visible page wording.
- Selection safety: Sky remains first preference; BBC can rescue a nearer European or cup match before ESPN or the Premier League-only fallback. A still-upcoming verified fixture survives a partial response, but publication fails once it expires if neither Sky nor BBC provides a replacement.
- Current verification: Sky Sports, BBC Sport and Arsenal.com all identify Napoli v Arsenal on Wednesday 9 September at 8:00pm as the nearest men's first-team fixture. Its verified stadium is Stadio Diego Armando Maradona.
- Content and reserve checks: both 8 September profile files have valid article/job separation and no vacancy leak; the active unused human-first reserve is 21, so no catalogue maintenance is required.
- Scope protected: no visual, profile, calendar, weather, news, Career, TV, Dida, Birthday, fact selection or unrelated Arsenal behaviour changed.

# 8 September 2026: Reject contractor adverts from News

Status: implemented, release verification pending

- Fixed the exact Cybersecurity Engineer £495pd / Outside IR35 advert leaking from Kingston Nub News through Google News. Existing checks covered annual salaries but missed contractor rates.
- Added daily/hourly rate, role-plus-IR35 and direct publisher job-path detection to the shared editorial filter and publication contract.
- Removed the advert from both Local News lists and their Local interest cards; 15 local articles remain per profile. Career eligibility is unchanged, so this non-qualifying vacancy is not moved into Career.
- Added regression coverage for the exact leak, rate variants, publisher jobs paths, and legitimate employment reporting. No presentation or unrelated section changes.

# Daily Briefs Changelog

Newest entries go first.


## 8 September 2026: Stable reduced-motion release check

Status: recovery repair prepared; publication follows the protected responsive gate

- Symptom: the post-merge responsive repeat intermittently sampled the page while its instant reduced-motion scroll was still settling, then a retry timed out while waiting for a compound readiness condition.
- Repair: wait independently for the profile greeting and attached News data, allow one additional reload for runner startup variance, and assert the completed scroll position before sampling animation styles.
- Behaviour protected: the check still requires immediate navigation, no bottom-navigation animation and no meaningful card transition for people who prefer reduced motion.
- Scope protected: no brief content, styling, interaction, route, profile data, fact selection or catalogue entry changed.



## 8 September 2026: Verified human-first fact reserve replenishment

Status: maintenance prepared; publication follows the protected catalogue and responsive release gates

- Reserve trigger: after today's selected fact was recorded, six active unused human-first facts remained, below the seven-fact maintenance threshold.
- Replenishment: added 15 unused human-first facts, restoring the forward reserve to 21 without changing today's selected fact or fact history.
- Editorial range: the new facts span community custodians, remote population, living traditions, human records, music, dance, festivals and craft across Europe, Africa, Asia and the South Atlantic.
- Evidence: every addition has an authoritative UNESCO, government, Guinness World Records or national-tourism source, explicit location context and a directly matched, reusable Wikimedia Commons image with attribution.
- Isolation: this catalogue maintenance is separate from the 8 September brief recovery and changes no profile content, route, layout, section contract or current selection.


## 7 September 2026: Fluid widescreen layout

Status: implemented; publication follows the normal responsive and protected release gates

- Requested change: stop the brief remaining compressed inside a narrow desktop rail on widescreen monitors and use the available display space dynamically.
- Responsive rail: preserved the existing mobile and Chromebook widths, then made the editorial surface grow fluidly from 1,400 px up to a controlled 1,920 px maximum.
- Adaptive grids: wide News streams move from three to four columns when space permits; Career and Dida grids add columns through content-sized `auto-fit` rules instead of fixed counts.
- Scope protected: no section order, content, data, profile behaviour, navigation, colour treatment, imagery, refresh logic, or mobile/Chromebook layout changed.
- Validation: the responsive browser suite now includes a 1,920 × 1,080 widescreen viewport in addition to mobile and desktop coverage.
- Master brief update: version 5.2 records Pete's approved fluid widescreen specification.

## 7 September 2026: Verified Arsenal v Chelsea result fallback

Status: recovery repair prepared; publication follows the protected responsive and morning-refresh gates.

- Protected dependency: the live feed confirmed Arsenal's 2–1 win over Chelsea but omitted the scorer, summary, kickoff and stadium fields required for publication.
- Repair: added the fully verified 6 September result as the newest deterministic fallback, using Reuters for the match account and scorers, ESPN for structured scorer minutes and Chelsea FC for the 4:30pm kickoff and Emirates Stadium.
- Result details: Kai Havertz 25', Martin Ødegaard 50'; Premier League; Emirates Stadium; 4:30pm kickoff.
- Scope protected: no other fixture, section, route, styling, fact data or master-brief rule changed.

## 7 September 2026: Date-stable Arsenal fixture regression

Status: recovery repair prepared; publication follows the protected responsive and morning-refresh gates.

- Root cause: the fixture-priority regression used the live clock, so its 6 September Chelsea fixture became historical on 7 September and the test incorrectly expected it to remain upcoming.
- Repair: pin that isolated test to 1 September 2026, preserving its intended proof that the nearer Sky fixture beats a later official fallback while leaving live fixture selection unchanged.
- Scope protected: no production code, data, section content, styling, routes, fact catalogue or master-brief rule changed.
- Validation: all 77 unit tests pass locally after the repair.

## 5 September 2026: Illustrated Dida activities and relevance improvements

Status: release prepared in PR #39; protected QA and publication outcomes are recorded in the release checks.

- Approved by Pete: implement the proposed Dida, News, TV, Career and reliability improvements.
- Dida: three original full-colour illustrations, 36 complete activities, clearer Play together / Explore this season / Parent guide zones, seasonal selector, device-local favourites, removable tried-it stickers and a non-repeating picker. Existing reference ideas and CDC source retained; birthday prompts no longer hardcode turning six.
- News: require context for ambiguous local namesakes, remove expired weekend listings/duplicate local reports/weather forecasts, tighten family activity tags, and reject adversarial positive-word matches. Replace Local/UK data with the validated current pool.
- TV: Already watched / Not interested feedback, saved per profile on this device, individual restoration, and up to 12 approved current alternatives. Five primary recommendations retain the documentary-led interest gate.
- Career: researched primary descriptions, salaries and office options for six exact vacancies, official employer links, labelled LinkedIn listing dates, and a time-limited evidence catalogue. Journey times remain explicitly unverified.
- Reliability: low fact stock warns separately; actual exhaustion still fails safely. Shared writer concurrency and field-level weather merging prevent stale editorial overwrites or profile extremes leaking across profiles. Morning publication no longer restores all JSON snapshots over new main commits.
- Validation: 77 unit tests pass locally; browser interaction and responsive results are recorded by PR #39 checks.

## 5 September 2026: Permanent section isolation and morning recovery monitor

Status: published via PR #37; protected checks and live verification passed

- Root cause: the refreshed Local News pool admitted an expired Business Analyst vacancy because feed results had no explicit content type and the low-value filter recognised only narrow vacancy wording such as `jobs available`.
- Immediate correction: removed the vacancy from Pete and Sofia Local News and their Home interest cards. Existing News items are now explicitly marked as articles; Career remains explicitly marked as jobs.
- Permanent boundary: Local News, UK News, Sweden, AI, and Arsenal Club news accept articles only. Career accepts jobs only. Vacancy-shaped optional feed results are quarantined before ranking and cannot count towards News minimums.
- Defence in depth: generated profiles are rejected before writing if any section has a missing or incorrect content type, and the protected publication workflow repeats the same validation after all enrichments.
- Regression coverage: exact expired-salary listing, job-board source, job schema, both directions of section bleed, and legitimate reporting about jobs being created are covered.
- Morning incident: GitHub emitted no scheduled Morning refresh event on 5 September. The subsequent catch-up safely stopped first on an exhausted human-first fact queue and then on a missing verified Spadeadam image. The cron was re-registered with eight GMT/BST-safe half-hour opportunities; the fact reserve and Spadeadam mapping were repaired before the successful 09:56 publication.
- Reliability: activated an independent daily 06:35 Europe/London freshness monitor outside GitHub Actions so a missing schedule event is detected and recovered rather than waiting for Pete to report it. It stays silent when both profiles are current and reports only when recovery is needed or blocked.
- Master brief update: version 5.0 records the permanent cross-section content contract and treats it as project memory for every future refresh.
- Validation and publication: 72 unit tests and the protected mobile/Chromebook browser gate passed. PR #37 was squash-merged as `0d02d3c`; the contract-enforced refresh committed `b98252d`, Pages deployment #326 passed, and both public routes and JSON feeds returned HTTP 200 with 16 Local News articles, six Career jobs, and no section-type errors.

## 5 September 2026: Missed-schedule recovery

Status: final recovery prepared after protected catch-ups exposed two independent content blockers

- Confirmed that GitHub emitted none of the eight scheduled `Morning refresh` retry events on 5 September even though the workflow remained marked active.
- Re-saved the unchanged 05:00 to 08:30 UTC half-hour window as two explicit cron entries so GitHub re-registers the schedule after the recent repository visibility change.
- Updated the dedicated recovery trigger to start today's refresh immediately after merge.
- Preserved the 06:00 Europe/London freshness gate, retry behaviour, protected validation, data rules, layout, and styling.
- Root-cause limit: GitHub does not expose why it omitted the schedule events, so the visibility change is plausible context rather than a proven cause.
- First catch-up result: all 65 regression tests passed, then publication stopped safely because every approved human-first Around the World fact had already been used.
- Queue repair: added ten source-verified, image-credited human-first stories spanning community traditions, music, theatre, language, festivals, hospitality, textiles and storytelling.
- Preventive guard: the test suite now requires at least seven unused, active human-first facts, providing advance warning before the daily queue can be exhausted again.
- Second catch-up result: data refresh completed, then publication stopped because today's coldest England location, Spadeadam, had no pre-verified exact-place photograph.
- Weather repair: added a 2,349 by 1,515 exact-place Spadeadam photograph by Ben Brooksbank under CC BY-SA 2.0, plus a regression test for the location and image mapping.

## 4 September 2026: Career light-grey treatment

Status: implemented; publication follows the normal responsive and Pages gates

- Replaced the Career field-label and navigation yellow with neutral light grey `#D4D8D5` across both profiles.
- Replaced the legacy yellow Career icon fallback with a light-grey treatment.
- Preserved Career content, ordering, seven-field layout, card surfaces, and the existing stationary cyan hover/focus glow.
- Protected scope: no other destination, data, imagery, layout, or responsive behaviour changed.

## 4 September 2026: Arsenal next-fixture source repair

Status: implemented; publication follows the normal responsive, refresh, and Pages gates

- Corrected the next fixture from the stale `Leeds United · 10 October` fallback to `Arsenal v Chelsea · Sunday 6 September · 4:30pm`.
- Root cause: Sky changed the fixture page's hidden localisation copy, while the parser still required the old English sentence `are scheduled to play`; every September fixture was discarded before nearest-date selection.
- Source hardening: parse Sky's embedded structured match state for date, kickoff, teams, competition, broadcaster, match URL, and result status, while retaining the older text parser only as fallback.
- Outage safety: if the Sky fixture feed temporarily disappears, retain a still-upcoming verified fixture instead of jumping to a later fallback opponent.
- Scope protection: require one side to be exactly `Arsenal`, preventing `Arsenal Women` or other similarly named teams from entering the men's first-team feed.
- Regression proof: added current-format parser coverage, women's-team rejection, nearest-source ordering, and complete Chelsea fixture-detail tests.
- Protected scope: no layout, styling, prior result, league position, news, transfers, other profile data, or non-Arsenal section changed.

## 4 September 2026: Strict, documentary-led TV Picks

Status: implemented; publication follows the normal responsive, refresh, and Pages gates

- Root cause: TV interests were implemented as score boosts, so any recent programme with artwork could still fill the list after stronger titles were excluded by the three-day freshness rule.
- Hard eligibility: every pick must now be a dark or investigative documentary, dark crime/thriller/mystery, `Silo` or other science fiction, a new Apple TV+ premiere, or an allowed World Cup, UEFA Euros, or Wimbledon programme.
- Documentary mix: require at least three qualifying documentaries, fail instead of publishing a weaker mix, and cap them at four when another eligible category is available.
- Hard exclusions: nature, travel, gardening, medical, food, light crime-comedy, routine enforcement factual shows, reality, Gary Barlow, news, talk, game shows, daily soaps, and generic documentaries cannot act as filler.
- Freshness: the recent-title rule is now a modest ranking penalty instead of an absolute fresh-first partition, so it cannot force a weaker off-profile title above a strong match.
- Current proof: the 4 September schedule produces `True Crime Presents`, `The Murder Detective`, `Global Eye`, `Check-In To Murder`, and `Vigil`; `Europe's Wild Kingdoms`, `Ludwig`, `Lioness`, and `Reacher` no longer fill today's selection.
- Scope protected: five cards, exact full-colour artwork, dates, links, services, the seven-day schedule window, layout, profiles, and every non-TV section remain unchanged.
- Master brief update: version 4.8 records Pete's strict TV eligibility and documentary-led mix.
- Protected-data repair: replaced the rejected geological fallback with the source-verified human story of La Gomera's whistled Spanish and made fact selection fail safely when no unused human-first item remains.

## 3 September 2026: Family-first Local News and public-sector AI careers

Status: merged and validated; GitHub Pages redeployment is blocked

- Publication: squash-merged PR #29 to `main` as `b798a16d142be4efe4857bf7e59c0b236e6d947b` after all 56 unit tests and the protected responsive release gate passed.
- Hosting note: GitHub Pages returned its own 404 after the merge and did not start a new `pages build and deployment` run for the release commits. Re-enable or re-save the repository's Pages source before marking the public routes live.

- Local News: expanded the target from 12 to 16 stories, added searches focused on local papers and publications, and prioritised family activities, parks, festivals, seasonal events, workshops, trails, and open days.
- Sports rule: routine local scores, results, match reports, fixtures, tables, and round-ups are excluded. Openings, major changes, and significant participatory events remain eligible.
- Career scope: both profiles now show only explicitly AI-related UK public-sector jobs, superseding Sofia's former private-sector product-role rules and Pete's broader digital/data scope.
- Career presentation: jobs are newest first and every card shows `Job Title`, `Company`, `Description`, `Salary`, `Posted Date`, `Where it was posted`, and `Location` in that exact order. Missing publisher values are stated rather than inferred.
- Fallback safety: previous Career data can be reused only when it already satisfies the same public-sector, AI-related, seven-field contract.
- Refresh guard: replaced Sofia's superseded remote-product validation with the shared public-sector AI and seven-field contract so future morning refreshes enforce the new rule.
- Files changed: `scripts/refresh.py`, `scripts/responsive_ui_check.py`, `tests/test_local_news_order.py`, `tests/test_career_scope.py`, `.github/workflows/morning-refresh.yml`, `js/tabs-dida.js`, `css/tabs-dida.css`, `index.html`, generated profile data, master brief, QA checklist, and changelog.
- Master brief update: version 4.7 records the approved Local News and Career rules.

## 3 September 2026: Two calendar summary filters

Status: published; responsive browser validation passed at 390 × 844 and 1,366 × 900

- Publication: squash-merged PR #28 to `main` as `342ffe25bb6bea1b6397c2c96c485215b1501e0a` after all 50 unit tests and the full responsive release gate passed; the Pages deployment succeeded.

- Requested change: replace the four Home calendar summary filters with exactly two: `Today / tomorrow` and `This month`.
- Combined range: the first filter includes events overlapping either today or tomorrow, counts multi-day events once, and is selected by default.
- Presentation: both numbered filters share one row at mobile and Chromebook/desktop widths and retain the existing stationary edge-glow and keyboard-focus treatment.
- Protected scope: the dedicated month Calendar, refreshed event feed, section order, profile behaviour, and all non-Calendar content remain unchanged.
- Refresh note: the merge-triggered content refresh was rejected before committing because it produced fewer than 10 Local News items. The existing live data remained intact; this did not affect the calendar release.
- Master brief update: version 4.6 records Pete's approved two-filter specification.

## 3 September 2026: Calendar view and Signal Grid icon

Status: published; responsive browser validation passed at 390 × 844 and 1,366 × 900

- Publication: squash-merged PR #27 to `main` as `001fb6c21aebd57efd4f2c702e94bce63b4c733c` after all 50 unit tests and the full responsive release gate passed.

- Home priority: moved Calendar directly below Weather and above Coming up.
- Calendar destination: added a Monday-first six-week month grid with previous, Today, and next controls, mobile event indicators, desktop event titles, and a selected-day agenda.
- Data protection: the month view uses only the existing refreshed calendar events and preserves their dates, titles, colours, summaries, and real links.
- Identity: replaced the earlier Open Horizon sunrise icon with Pete's new text-free Signal Grid horizon and radar mark, using immutable v3 filenames across the Home nav, favicons, Apple touch, Android, maskable, manifest, tile, and link-preview metadata.
- Responsive navigation: added Calendar to the labelled desktop rail and compact mobile navigation for both profiles.
- Master brief update: version 4.5 records the approved section order, month-view behaviour, and icon direction.

## 3 September 2026: Signal Grid redesign

Status: published; responsive browser validation passed at 390 × 844 and 1,366 × 900

- Publication: merged PR #26 to `main` as `09833ec9e45ae93ef19f22fab579f71399405ef3` after the full repository release gate passed.
- Release-gate repair: the morning refresh had exhausted the active human-first fact queue and selected a general geological fact. Added a source-verified UNESCO falconry item, selected it for 3 September, and preserved the no-repeat history.

- Selected direction: Pete approved Option 3, `Signal Grid`, as the production visual system.
- Canvas and typography: replaced the blue canvas and light-card system with a near-black technical grid, graphite modules, warm-white copy, precise rules, restrained signal-green highlights, and a wider labelled Open Horizon desktop rail.
- Colour imagery: Around the world and all TV Picks explicitly retain full-colour source imagery with no grayscale or desaturation filter.
- Existing identities: Arsenal keeps its official red, navy, white, and yellow match-centre system. Birthday keeps bright pink accents and colourful balloons. Dida keeps its three-zone structure and bright green identity, translated onto graphite surfaces.
- Coming up: the four compact cards retain their supplied artwork, ordering, dynamic copy, and left/right separation while moving from pastel fills to dark cards with distinct colour rails.
- Scope protected: no section order, route, profile behaviour, morning refresh logic, calendar data, news rules, Arsenal data, or TV selection logic changed. The only content correction was the release-gate world fact repair above.
- Rollback: preserved `backup/pre-signal-grid-2026-09-03` before implementation.
- Master brief update: version 4.4 records the approved visual system.

## 2 September 2026: Positive-only UK News

Status: implemented; publication follows the normal CI, refresh, and Pages gates

- Requested change: UK News must contain only positive stories.
- Selection rule: require explicit constructive or uplifting evidence in each headline or summary and reject conflict, crime, deaths, disaster, scandal, crisis, fear-led, adversarial, and otherwise distressing stories.
- Source rule: replace the BBC general front-page feed with the BBC UK feed plus three targeted UK-positive Google News searches covering science and health, community and charity, and conservation, investment, jobs, and regeneration.
- Freshness rule: search the latest 14 days first and extend to 30 days only when needed to fill the 12-story target. Never use negative stories as fallback; the existing minimum of 10 remains protected and publication fails if it cannot be met.
- Validation added: unit coverage for accepted and rejected tone, filtering before newest-first limiting, and a protected publication assertion that every UK News item remains positive.
- Scope protected: no Local News geography, profile, route, section order, styling, imagery, weather, calendar, Arsenal, AI, Career, Dida, Birthday, TV Picks, fact, or 6am scheduling behaviour changed.

## 1 September 2026: Strict KT8 Local News boundary

Status: implemented; publication follows the normal CI, refresh, and Pages gates

- Requested change: Local News must contain only stories about East or West Molesey, Kingston, Hampton, Teddington, Hampton Court, Walton-on-Thames, or places genuinely close to KT8 2LE.
- Geography rule: replaced broad Elmbridge and generic area matching with an explicit local cluster covering the named places plus Hampton Wick, Hampton Hill, Bushy Park, Thames Ditton, Long Ditton, Hinchley Wood, Esher, Hersham, Surbiton, and Sunbury-on-Thames.
- Evidence rule: every accepted story must name an approved place or unmistakable local landmark in its headline or summary. Search-query matches, publisher names, and generic Surrey, Elmbridge, or London references are insufficient; unrelated foreign namesakes are rejected.
- Freshness rule: search the latest 14 days first and extend to 30 days only when needed to fill the 12-story target. The refresh never widens geography to satisfy the existing minimum of 10.
- Validation added: unit coverage for accepted and rejected places, filtering before newest-first limiting, and a protected publication assertion that every Local News story remains in scope.
- QA repair: the responsive check now validates the active bin cycle correctly, requiring `Recycling collection` on recycling weeks and the protected `General & garden waste` / `Put out both bins` wording on general-bin weeks. This fixes a date-sensitive test assertion without changing the reminder itself.
- QA repair: wider fact locations are validated by the required non-empty `place/area · country/region` structure rather than a fixed continent-name list, so valid lines such as `Arabian Peninsula · Saudi Arabia, Oman and United Arab Emirates` pass without weakening the location requirement.
- QA repair: the Arsenal browser check now validates the current completed match's visible score, competition, kickoff, stadium, scorers and summary rather than requiring the superseded Coventry fixture after a new match has been played. The existing fail-closed structured-data validation remains unchanged.
- QA repair: optional previous-meeting subcopy is colour-checked only when that metadata exists, matching the protected rule that those details are shown when available. Primary next-fixture facts remain mandatory and always receive the white-on-navy check.
- QA repair: the upcoming-fixture browser assertion now requires a current opponent plus visible stadium, kickoff, competition, TV and previous-meeting rows instead of hard-coding the completed Aston Villa fixture. Missing mandatory fields still fail; unavailable TV or previous-meeting values may use their explicit `TBC` / `No previous meeting found` states.
- Scope protected: no UK News, profile, route, section order, styling, imagery, weather, calendar, Arsenal, AI, Career, Dida, Birthday, TV Picks, fact, or 6am scheduling behaviour changed.

## 30 August 2026: Remove duplicate top-of-brief strip

Status: implemented; publication follows the normal CI and Pages gates

- Requested change: remove the duplicate date and the additional weather/profile text that appeared above the real brief date.
- Header change: removed the entire utility top bar, including its repeated refresh date, compact weather status and profile badge.
- Preserved: the main date remains directly above `Hey Pete` or `Hey Sofia`; the Pete/Sofia switch still works on the shared root and remains hidden with zero geometry on locked profile routes.
- Validation: responsive QA now requires the removed header fields to be absent and the main date to begin within the first compact page row.
- Scope protected: no data, content, weather panel, navigation, profile routing, greeting, section order or bookmark identity changed.


## 30 August 2026: Editorial curation and complete Arsenal results

Status: implemented; publication follows the normal CI, refresh, and Pages gates

- Garden Waste: normal-bin weeks now use the shorter `General & garden waste` title and `Put out both bins` instruction while preserving the rule that garden waste is collected with general rubbish.
- Fact of the Day: replaced the rejected Vanuatu sand item with the unused Baltic mass song-and-dance festival fact, permanently retired Vanuatu from future selection, and added a useful country/region context line to every catalogue item and current card.
- TV Picks: reality programmes and Gary Barlow are hard exclusions. Dark murder, scandal, fraud, corruption, cult and prison documentaries, `Silo`, science fiction, and new Apple TV+ premieres receive stronger ranking; BBC iPlayer, Channel 4 and Netflix are the preferred services.
- Arsenal: the latest result now renders score, scorers, competition, quick factual summary, kickoff time and stadium. Structured ESPN venue/scoring-play enrichment supports future matches; the refresh fails closed when any required result detail is missing.
- Current verified result: Arsenal 3–0 Coventry City at Emirates Stadium in the Premier League, 8pm kickoff; Kai Havertz 15', Bukayo Saka 23' and Martin Ødegaard 49'. The quick summary and source link use Arsenal.com's match report.
- Validation added: unit coverage for retired facts, location context, reality exclusion, platform/content weighting, ESPN result parsing and incomplete-result failure; protected workflow and responsive checks cover the published fields.
- Scope protected: no section order, profile, route, navigation, source-link policy, calendar, weather, Birthday, Dida, AI, Career or unrelated News behaviour changed.


## 29 August 2026: Bookmark identity v2 and AI company marks

Status: validated and published; Samsung bookmark re-save pending

- Requested change: stop Samsung Internet saving Daily Briefs with the Bomberfan icon and replace generic AI symbols with recognisable company logos where available.
- Bookmark diagnosis: the live page already declared only Open Horizon project-level assets, while `https://postworkculture.github.io/favicon.ico` returns a GitHub Pages 404. The wrong Bomberfan mark is consistent with a stale shared-origin browser association, not an asset rendered by Daily Briefs.
- Bookmark repair: generated a bolder opaque Open Horizon v2 master for tiny-icon legibility, derived immutable ICO, 32, 180, 192, 512, and maskable files, updated link-preview and fallback assets, added explicit tile metadata, scoped the install manifest to `/daily-briefs/`, and made both the root and profile entry routes apply an `icon=v2` cache key before bookmarks are saved.
- AI identity: OpenAI or ChatGPT, Google, Google Gemini or DeepMind, and Anthropic or Claude stories now use their local company marks on a neutral white icon surface. Unrecognised AI stories retain the existing generic code-native symbol, and AI still uses no article photography.
- Protected scope: no story, source, link, ordering, refresh logic, profile behaviour, navigation, or non-AI section content changed.
- Validation added: bookmark files, manifest scope, profile cache keys, company-logo mappings, logo decoding, generic fallback coverage, and the existing responsive icon and no-photography rules.
- Unexpected changes: none intended.
- Master brief update: version 3.9 records the company-mark exception to AI's generic icon rule.
- Validation result: all 33 unit tests pass; static icon, manifest, route-cache, SVG, JavaScript, Python, JSON, and diff-hygiene checks pass; PR #19's remote Chromium suite passes its mobile and desktop assertions, including company-logo decoding and AI's no-photography rule.
- Publication: PR #19 was squash-merged as `5f81959`. GitHub Pages serves every Open Horizon v2 metadata path, and Pete and Sofia profile routes resolve to their locked URLs with `icon=v2`.
- Live verification: Pete's 10 AI cards render six OpenAI marks, three Google Gemini marks, and one Anthropic mark, all decoded successfully. AI contains zero article-photography blocks. Device-level replacement of Samsung's stored old bookmark remains pending Pete deleting and re-adding that bookmark once.

## 29 August 2026: Reliable 6am refresh and flatter editorial stream

Status: validated and published

- Requested change: continue the Sky-standard refinement loop and make sure the brief refreshes at 6:00am every day.
- Refresh diagnosis: the live brief was still dated 28 August near 8:00am on 29 August. The workflow targeted 04:30 UTC, which is 05:30 during British Summer Time, and no 29 August scheduled run appeared, leaving no recovery path.
- Refresh schedule: target 06:00 `Europe/London` under both GMT and BST with half-hour UTC opportunities from 05:00 through 08:30. A London-aware freshness gate blocks pre-06:00 execution, retries while either profile is stale, and skips all later attempts after both profiles carry today's fact date. Manual, workflow-file, and script-triggered runs remain immediate.
- Editorial rhythm: keep the lead and two supporting stories prominent, then place desktop stream stories on one square-edged, one-pixel divided paper rail instead of a field of floating rounded tiles. Mobile retains its single flat divided feed.
- Headline priority: text-only News cards show the headline and summary before the date/source line visually, matching the stronger headline-first scan while preserving the original DOM content and source order.
- Validation added: refresh-gate unit coverage checks manual execution, the pre-06:00 block, the 06:00 stale run, post-publication skipping, and one-profile recovery. Responsive checks require the shared stream surface, zero stream rounding and shadow on desktop, the mobile contents flow, headline-before-metadata geometry, and the existing hierarchy and order.
- Validation result: all 33 unit tests pass; Python and JavaScript syntax, workflow YAML parsing, and diff hygiene pass; the responsive Chromium suite passes at 390 × 844 and 1,366 × 900; mobile and desktop News plus desktop AI and Career screenshots were visually inspected.
- Scope protected: no profile, route, story, link, source, group order, image-provenance rule, section colour, navigation behaviour, or data-selection logic changed.
- Unexpected changes: none intended.
- Master brief update: version 3.8 records the permanent 06:00 London refresh and shared desktop stream rail.
- Publication: PR #17 passed its remote responsive workflow and was squash-merged as `071ff3e`. The merge-triggered Morning refresh passed the 6am freshness gate, all refresh and protected-rule checks, and committed the 29 August edition as `63801da`; the resulting Pages deployment succeeded.
- Live verification: Pete and Sofia both show `Saturday, 29 August 2026 · refreshed 8:06am`; locked switches occupy zero space, profile-specific Arsenal visibility is correct, Pete retains 12 Local and 12 UK stories, Sofia retains Sweden above the same 12-story groups, and the new stream rail is live with a one-pixel grid, zero item rounding, and no item shadow.
- Remote QA note: the first post-merge responsive attempt timed out while waiting for the initial profile route to render. Its immediate retry passed every step without a code change; the identical pull-request run and local mobile/desktop suite had already passed.

## 28 August 2026: Accessible newsroom contrast and resilient story media

Status: validated and published

- Approved contrast change: the Home greeting, page titles, section titles, News group headings, Dida page title, and Birthday month headings now use dark `#142A3D` ink directly on the protected `#78B7E0` canvas. Contrast rises from 2.18:1 to 6.76:1 while the solid blue canvas, dark navigation, cards, imagery, and section identities remain unchanged.
- Editorial rules: title dividers now use the existing navy rule colour instead of a low-contrast white line, strengthening the same lead/support/stream hierarchy without changing content order.
- Mobile density: reduced the gap between News groups and tightened group-heading spacing while preserving the divided paper feed, compact thumbnails, and fixed navigation.
- Story-media resilience: News and Arsenal add media geometry only after the exact publisher image loads, decodes, and confirms the existing 1,200 × 675 minimum. Failed or slow images remain text-only instead of showing an empty dark slab.
- Validation: all 27 unit tests pass; JavaScript syntax, Python compilation and diff hygiene pass; the responsive Chromium suite passes at 390 × 844 and 1,366 × 900; reduced motion, locked routes, media readiness, contrast, section ordering, and protected layouts are covered. Pete and Sofia Home, News, Career, Birthday, Dida, AI, and Arsenal screenshots were generated, and the changed mobile/desktop Home, News, and Birthday views were visually inspected.
- Scope protected: no route, profile, section, control, source, content item, ordering rule, card colour, navigation behaviour, or data refresh logic changes.
- Publication: PR #15 passed the remote Responsive UI check and was squash-merged as `91654e3`.
- Master brief update: version 3.7 records the approved accessible canvas-title treatment and browser image-readiness guard.

## 28 August 2026: Sky-grade editorial refinement loop

Status: validated and published

- Editorial rail: tightened the Chromebook/desktop reading width to 1,120 px and turned the empty top bar into a useful date, refresh-time, weather, and profile utility masthead without restoring a wordmark.
- News: image-verified leads now use an image-left, copy-right desktop package; text-only leads use a deliberate 7/5 lead-and-support rail; stream cards are flatter and mobile feeds use a single divided paper surface.
- Home: Calendar now uses a concise four-box summary row above a natural-height event list, Around the world vertically centres short facts, and the five-card TV layout no longer creates an orphan at intermediate widths. Weather and all four Coming up cards retain their protected full-width order and single-row Chromebook layout.
- AI and Career: repaired the 900–1,099 px orphan layout and balanced the final four desktop stream cards when ten items are present. AI and Career still use code-native icons and no photography.
- Arsenal, Dida, and Birthday: added lead/support/stream roles to all five club-news cards, gave Dida a consistent page title while preserving exactly three white age-six zones, and made Birthday months use one, two, or three balanced columns according to their item count.
- Correctness and accessibility: direct `profile` query parameters are now authoritative over stale local storage, locked routes occupy no switch space, reduced-motion preferences disable scripted smooth scrolling and visual transitions, and keyboard focus retains a real outline fallback alongside destination glows.
- Career curation: removed a duplicate GDS role attributed to the wrong employer and added a refresh guard against the same employer/title mismatch.
- Validation: the responsive Playwright suite now verifies isolated Pete and Sofia routes, direct locked queries, zero switch geometry, profile-specific Arsenal visibility, reduced motion, News and Arsenal hierarchy roles, and the revised editorial geometry at 390 × 844 and 1,366 × 900.
- Protected contrast: the specified white canvas headings on `#78B7E0` remain unchanged. Raising those headings to WCAG AAA would require Pete to approve a colour or title-backing change.
- Publication: PR #13 passed the responsive workflow and was squash-merged as `aac83e7`.
- Master brief update: version 3.6 records the refined editorial geometry, utility masthead, authoritative locked-profile behaviour, adaptive Birthday grid, and reduced-motion requirement.

## 28 August 2026: Open Horizon newsroom structural overhaul

Status: validated and published

- Structural direction: adopted a premium editorial hierarchy inspired by Sky News UK while retaining Daily Briefs' Open Horizon identity, blue canvas, protected ordering, data rules, and bespoke profile sections.
- Home: replaced the long flat desktop stack with intentional full-width newsroom modules, a concise Calendar treatment, a horizontal fact-and-place package, and a lead-plus-four TV grid. All five TV Picks remain visible.
- News, AI, and Career: added explicit lead, supporting, and stream roles. Text-only leads now adapt without empty media-scale slabs; mobile supporting imagery uses compact right thumbnails; AI and Career retain code-native icons and no photography.
- Navigation: repaired locked profile routes so the switch is genuinely hidden, added active-page accessibility state, and reserved an opaque mobile bottom band behind the fixed navigation.
- Protected areas: preserved Arsenal's identity, strengthened five-card club-news rendering, kept Dida's three white age-six zones, and made Birthday single-entry months retain compact desktop card density.
- Data integrity: replaced the incorrect West Malling weather image with Mark Percy's exact-place Northolt clock tower photograph, cached locally at 1,600 × 900 with Commons source and CC BY-SA 2.0 credit. The refresh now has a verified Northolt fallback.
- Arsenal scope: removed a marketing vacancy and an academy signing from trusted Transfer watch. Future Arsenal.com items without explicit first-team context require separate approved-source player corroboration; job and commercial titles are rejected.
- Validation: 25 unit tests, JavaScript syntax checks, Python compilation, diff hygiene, and the Playwright responsive suite pass. Screenshots cover Pete and Sofia Home, News, and Career plus Pete Arsenal, AI, Dida, and Birthday at 390 × 844 and 1,366 × 900.
- Rollback: preserved pre-overhaul main as `backup/pre-sky-news-overhaul-2026-08-28`.
- Publication: PR #11 was merged and the post-release morning refresh completed successfully.
- Master brief update: version 3.5 records the permanent editorial hierarchy and transfer-scope rules; QA wording now matches the fact-first Around the world order.

## 28 August 2026: Open Horizon Daily Brief identity

Status: selected by Pete for immediate publication; deployment validation required

- Selected concept: minimalist yellow sunrise emerging from layered blue open pages.
- Identity coverage: use the same selected mark for the Home navigation, browser favicon, Apple touch icon, Android saved-page icon, installable-app icons, maskable icon, manifest, and link-preview image.
- Cache protection: every browser-facing icon and manifest uses a new immutable Open Horizon filename, while the origin-level `favicon.ico` and Apple touch fallback are also replaced.
- Scope protected: no content, data, profile, layout, section, Arsenal branding, or navigation behaviour changes.

## 28 August 2026: Newest-first Local News, major-event-only sport and supplied cannon

Status: implemented in draft, not published

- Local News rule: merge the current Molesey, Elmbridge and Kingston-area sources before selecting the 12 newest stories, then render them newest to oldest for both profiles.
- TV sport rule: reject routine sports programmes and coverage. The only sports exceptions are World Cup, UEFA Euros and Wimbledon programmes that otherwise satisfy the existing seven-day episode, artwork and destination rules.
- Arsenal identity: extract the exact supplied white cannon from Pete's red artwork as a transparent asset and use that same file for the Arsenal masthead and navigation mask, preventing the two silhouettes from diverging.
- Validation: 20 unit tests pass, including Local News ordering and allowed/blocked sport cases. Responsive mobile and Chromebook validation remains pending on the draft workflow.
- Scope protected: all other sections, profiles, routes, data rules and Daily Brief favicon branding remain unchanged.

## 27 August 2026: Official-site-inspired Arsenal match centre

Status: implemented in draft, not published

- Requested change: use the official Arsenal site's red-led identity and supporting colours to make the brief's Arsenal view more professional, and replace the Premier League table card with the club's current position only.
- Visual system: bright Arsenal red `#E30613`, deep navy `#071D49`, white, and restrained yellow `#FFD51F`. The view now uses a red cannon masthead, white last-result card, navy next-fixture card, compact red position card, clearer club-news hierarchy, and a navy transfer area.
- Position rule: retain the live league-table feed but display only Arsenal's ordinal position. Points and matches played are no longer rendered. The 27 August source refresh returns Arsenal in 2nd.
- Content protected: last result, full next-fixture details, trusted-transfer rules, separate unconfirmed reporter watch, source links, men's-first-team scope, all competitions, and the gambling ban remain unchanged.
- Accessibility: white on red has a 4.88:1 contrast ratio, white on navy 16.39:1, and yellow on navy 11.55:1. All pass WCAG AA for their use.
- Validation: the live data refresh confirmed Arsenal 3–0 Coventry City, Aston Villa away next, and 2nd in the Premier League. Responsive Chromium and visual screenshot checks remain pending on the draft workflow.
- Scope protected: no Home, Weather, Calendar, Around the world, TV Picks, News, AI, Career, Dida, Birthday, navigation, profile, or route change is intended.
- Master brief update: version 3.2 records the permanent Arsenal presentation and position rules.

## 27 August 2026: Dynamic two-week TV Picks

Status: implemented in draft, not published

- Reported defect: the morning TV enrichment rewrote the same five hard-coded programmes, while the browser artwork guard accepted only those same titles. The count-only validator therefore passed even though no new content could appear.
- Eligibility rule: a programme qualifies when any new episode was released during the previous seven days or is scheduled during the next seven days. New episodes count even when the series itself is established.
- Discovery rule: query current UK broadcast schedules and major streaming schedules every morning, rank Pete's existing crime, investigation, documentary, thriller, mystery, science-fiction, football, sport, and history preferences, and exclude news, talk shows, game shows, daily soaps, generic articles, invalid destinations, and programmes without exact artwork.
- Freshness rule: prefer titles not selected during the previous three refresh days, limit over-concentration by service and category, and store 30 days of selection history. Fail before publication if five valid picks cannot be produced.
- Card rule: every pick carries the programme title, episode-specific summary where available, channel or streaming service, available-since or upcoming date, a real programme destination, and exact programme artwork supplied by TVMaze. The old fixed-title browser catalogue is removed.
- Current draft: five picks were generated from 88 eligible programmes for 27 August 2026. Every current destination and artwork URL returned HTTP 200.
- Validation: 17 unit tests pass, including both edges of the previous/next-week window, exact-artwork enforcement, soap/generic-image rejection, rotation before reuse, and the hard stop for too few picks. Responsive browser validation remains pending on the draft workflow.
- Scope protected: no layout, navigation, Weather, Calendar, Around the world, News, Arsenal, AI, Career, Dida, Birthday, profile, or route change is intended.
- Master brief update: version 3.2 records the permanent TV freshness and exact-artwork rules.

## 26 August 2026: Guaranteed weather images and human-first rare facts

Status: validated and published

- Requested changes: never leave the hottest or coldest England card without an image, and replace dull geological facts with much more surprising, little-known facts about people, communities, population, languages, traditions, records, music, and bands around the world.
- Weather image rule: every extreme now receives a locally cached 1,600 × 900 exact-place WebP. Search order is landmark, council or civic building, town centre, then another clearly identifiable exact-place view. The refresh fails before publication if it cannot verify, download, cache, credit, and source both images.
- Current weather repair: Wiggonholt now uses a verified Pulborough Brooks image and Kielder now uses a verified Kielder Water image. Pete and Sofia use the same local, cache-keyed files so a remote image failure cannot leave either card blank.
- Fact rule: new-day selection now chooses an unused `human-first` fact before any general catalogue item. Eight source-verified facts were added across extraordinary people, population and language records, living traditions, record-breaking music culture, indigenous music, and human-animal communication.
- Current fact: the Eye of the Sahara item is replaced by Jeju's haenyeo, women breath-hold divers who continue the tradition into their 80s.
- Validation passed: all 12 unit tests cover known exact-place image fallbacks, human-first selection, and the existing Arsenal guards. The responsive Chromium workflow passed at 390 × 844 and 1,366 × 900, requiring two visible sourced weather images, a human-first current fact, stable mobile navigation, and all protected layouts. Both Home screenshots were visually inspected.
- Scope protected: no layout, navigation, Calendar, News, Arsenal, AI, Career, Dida, Birthday, TV Picks, profile, route, or unrelated content change is intended.
- Publication: Pete approved the preview and PR #7 was published on 26 August 2026. The post-merge morning refresh succeeded. Both profile routes and both local weather-image files returned HTTP 200, and the live Pete and Sofia data retained the Jeju haenyeo fact plus the cached Wiggonholt and Kielder images.
- Master brief update: version 3.1 records both permanent rules.

## 25 August 2026: Dark-navy navigation and separated Coming up text

Status: validated and published

- Requested changes: replace the dark-grey navigation surface with dark navy, and keep all Coming up text on the coloured left side of each artwork card so it never runs over the picture.
- Approved scope: navigation surface and shadow, Coming up text and artwork geometry, CSS cache keys, responsive validation, master brief, QA checklist, and changelog only.
- Navigation rule: use solid dark navy `#102A43` on mobile and desktop while retaining white resting labels and icons, the active treatment, brighter per-destination hover and focus colours, the aurora edge, and fixed mobile stability.
- Coming up rule: reserve a 55% left text column and a 42% right artwork column, leaving separation between their layout boxes. Keep the pastel card identities, dark text, dynamic dates and countdowns, current supplied artwork, crops, hover feedback, mobile stacking, and compact four-card Chromebook row.
- Validation passed: all eight unit tests and the full responsive Chromium workflow verified the exact dark-navy surface, white resting navigation, destination hover colours, stable mobile switching, left-only Coming up text geometry, right-side artwork, mobile stacking, and the compact four-card Chromebook row. Mobile and Chromebook screenshots were visually inspected.
- Publication: Pete approved the preview and PR #6 was published on 25 August 2026.
- Master brief update: version 3.0 records both requested rules.

## 25 August 2026: Supplied artwork for Coming up cards

Status: validated and published

- Requested change: publish Pete's newly uploaded recycling, normal-bin, clocks, Halloween, and Christmas images on their matching Home `Coming up` cards.
- Approved scope: those five supplied source images, optimised display crops, Coming up rendering and layout, cache keys, responsive validation, master brief, QA checklist, and changelog only.
- Artwork rule: show the supplied subject artwork on the right side of its matching card while keeping the existing solid pastel surface and current dynamic text on the left. The display crops omit the obsolete 2025 dates, fixed countdown numbers, and decorative `View calendar` controls embedded in the source compositions.
- Performance rule: use compact WebP display crops totalling less than 210 KB rather than loading the five source files, which total more than 6 MB.
- Requirements protected: four cards on one Chromebook row, mobile stacking and navigation visibility, dark readable text, existing pastel card identities, live countdown calculations, stationary cyan hover, Birthday card treatment, both profiles, all routes, and every unrelated section.
- Validation passed: all eight unit tests and the full responsive browser workflow verified the correct live mapping, decoded image dimensions, full-height crop, no overflow, pastel backgrounds, dark text, compact Chromebook row, mobile stacking, navigation visibility, and all existing protected behaviour. Mobile and Chromebook screenshots were visually inspected.
- Unexpected changes: none intended.
- Publication: published after Pete's approval on 25 August 2026. Pete, Sofia, the cache-keyed renderer, and all five display images returned HTTP 200 from the live GitHub Pages site.
- Master brief update: version 2.9 records the approved supplied-artwork rule.

## 24 August 2026: Dark-grey navigation with white resting labels

Status: validated and approved for publication

- Requested change: make the primary navigation dark grey with white text so it stands out more.
- Approved scope: navigation surface, resting text and icon colours, brighter destination hover colours, cache key, responsive regression coverage, master brief, and changelog only.
- Navigation rule: use solid dark grey `#343A40` on mobile and desktop. Every label and code-native icon is white at rest, including the active destination; the existing destination identities appear only through brighter, readable hover and keyboard-focus colours.
- Requirements protected: mobile fixed-bar stability, desktop vertical rail, 44 px controls, active-state clarity, aurora outline, Birthday balloon, Arsenal cannon, hover-only destination colour behaviour, Pete and Sofia profiles, all content, data, sources, routes, and unrelated styling.
- Validation passed: all eight unit tests and the responsive Chromium workflow require the exact dark-grey surface, white resting labels and icons, every brighter destination hover colour, stable repeated mobile navigation switching, and all existing protected responsive behaviour. Mobile and Chromebook screenshots were visually inspected.
- Unexpected changes: none intended.
- Master brief update: version 2.8 replaces the previous light navigation and dark resting-text rule.
- Publication: Pete approved publication on 24 August 2026.

## 24 August 2026: Compact reminders, stronger hover feedback, simplified Dida, and month-grouped Birthday cards

Status: validated and approved for publication

- Requested changes: remove the visible `Daily Briefs` text; use consistent dark ink for main copy; make the Home greeting and blue-canvas titles white; remove the Around the world subtitle; keep navigation neutral until hover and prevent it disappearing temporarily on mobile; give Home `Coming up` cards solid pastel surfaces with Halloween in orange; fit all four reminders on one Chromebook row; strengthen hover feedback consistently; remove Dida's top section and extra header copy; and simplify Birthday into white cards grouped by month.
- Wordmark rule: the visible hero wordmark is removed. Browser titles, bookmark metadata, manifest identity, icons, and sharing metadata retain the Daily Briefs name.
- Text rule: readable copy on light surfaces uses `#142A3D`. The Home greeting and titles sitting directly on the blue canvas use white; titles inside light cards retain a contrasting dark or purposeful accent. Text over dark photographic media remains light to preserve contrast. The old `Rare facts · wild places` subtitle is removed.
- Navigation rule: all navigation text and code-native icons use `#142A3D` at rest, including the active destination. The existing per-destination colours appear only on hover or keyboard focus.
- Mobile navigation stability: destination changes scroll to the new view immediately on mobile instead of starting a smooth-scroll compositor transition. The fixed bar uses an opaque surface, safe-area-aware bottom position, forced visibility, and a higher stable stacking level.
- Coming up rule: bin day uses pastel mint, clocks use pastel lavender, birthdays use pastel pink, and seasonal reminders use a dedicated solid pastel palette. Halloween uses pastel orange `#FFC27A`. At Chromebook widths, the four cards use a shorter four-column row.
- Hover rule: Calendar, News, AI, Career, Coming up, Birthday, Dida, Weather, and Around the world cards use one stronger stationary cyan glow. Arsenal retains an equally visible red treatment, TV artwork retains gold, and navigation keeps its destination colour.
- Dida rule: the hero and duplicate mini-navigation are removed. The three independent boxes remain, and each header now contains only `This week`, `Seasonal missions`, or `Reference library`. The age-six source moves into Reference library without removing any ideas or guides.
- Birthday rule: the destination is labelled `Birthday` once, the static-family subtitle and repeated generic heading are removed, cards are de-duplicated, grouped beneath white month headings, arranged on the same row per month when space allows, and use solid white surfaces. Bright pink remains for outlines, highlights, and navigation hover; the Home reminder remains pastel pink.
- Validation passed: all eight unit tests and the responsive browser workflow cover the compact four-card reminder row, stronger hover parity, repeated mobile navigation switching and viewport visibility, simplified three-zone Dida structure, month grouping, solid-white Birthday cards, unique entries, responsive layouts, contrast, and all previously protected content.
- Requirements protected: solid blue canvas, Pete and Sofia profiles, Daily Brief bookmark identity, colourful Birthday balloons, Dida green titles and outlines, image-overlay contrast, navigation geometry, links, content, and data sources.
- Unexpected changes: none intended.
- Master brief update: version 2.7 records the wordmark, text, navigation, compact Coming up, hover, Dida, and Birthday rules.
- Publication: Pete approved publication on 24 August 2026.

## 24 August 2026: Solid blue canvas, white Dida cards, bright Birthday pink, and current Arsenal fixture

Status: implemented, awaiting preview approval

- Requested changes: keep UK News directly below Local News; correct the stale upcoming Arsenal match; replace the pale gradient canvas with a solid blue that is not too dark; make every Dida card and icon surface white with a brighter green only for titles and outlines; and replace the muted Birthday colour and navigation treatment with bright pink.
- News status: the existing draft already stacks UK News directly beneath Local News for Pete and Sofia, with Sweden retained above Local News for Sofia.
- Arsenal correction: the next men’s first-team fixture is Aston Villa away at Villa Park on Monday 31 August 2026 at 8:00pm, live on Sky Sports. The previous meeting is Arsenal 4–1 Aston Villa on 30 December 2025. The fixture now links to the updated Premier League schedule.
- Arsenal refresh repair: the official fallback now reads the Premier League’s maintained all-380-fixtures page before the original club-release page, captures broadcaster data, and replaces a stale same-opponent league fixture without displacing an earlier fixture from another competition.
- Canvas: the root, body, and top bar now use one solid medium-light blue, `#78B7E0`, with no gradient or decorative wash.
- Dida: the hero, three independent zones, inner cards, navigation boxes, and icon surfaces are white. Fresh green `#00823B` is restricted to titles and outlines; body text and icons remain neutral. The approved cyan hover/focus glow is retained.
- Birthdays: the section heading, card outlines, cards, Home reminder, milestone card, and navigation state now use a vivid pink treatment. Darker ink is used for card details so text contrast remains at least 4.5:1.
- Validation: fixture parser and stale-schedule regression tests added; responsive checks now require the exact solid canvas, updated fixture details, bright Birthday treatment, white Dida surfaces, fresh green titles/outlines, existing hover effects, News order, and mobile/desktop layout. The preview workflow now exports screenshots for review before publication.
- Requirements protected: Pete and Sofia profiles, real links and sources, all sections and content, Dida age-six copy and three-box spacing, colourful birthday balloons, responsive behaviour, and unrelated card treatments.
- Unexpected changes: none intended.
- Master brief update: version 2.5 records the approved canvas, Dida, and Birthday colour rules.
- Publication: draft only. Do not merge or publish until Pete approves the screenshots.

## 23 August 2026: Bookmark icon cache repair

Status: implemented, awaiting preview approval

- Requested change: Stop newly saved Daily Brief bookmarks from showing the obsolete Bomberfan logo.
- Root cause: the committed artwork is the approved Daily Brief rising-sun and layered-news-card design, but bookmark metadata still reused the original origin-level icon filenames. Chrome can retain that earlier Bomberfan association in its favicon database despite query-string cache keys.
- Fix: publish the approved artwork under entirely new immutable filenames for shortcut icon, ICO favicon, 32 px favicon, Apple touch icon, 192 px icon, 512 px icon, and maskable icon. Root, Pete, Sofia, Open Graph, and manifest metadata now use those new paths.
- Requirements protected: the approved Daily Brief artwork is reused without alteration; no page layout, profile, content, navigation, data source, or unrelated branding changes.
- Validation prepared: static checks require the new filenames in root and both profile routes, verify the new manifest identity and icon set, and retain mobile and desktop browser coverage.
- Unexpected changes: none intended.
- Master brief update: none. This repairs the existing dedicated-icon requirement without changing the specification.
- Follow-up: after publication, remove any existing Bomberfan bookmark once and save the Daily Brief again so Chrome creates a new bookmark record from the new icon URLs.

## 23 August 2026: Tidier News, corrected Arsenal result, independent Dida boxes, and Birthday glow

Status: implemented, awaiting preview approval

- Requested change: Put UK News underneath Local News, correct the Arsenal result, restyle Dida as three independent blue/neutral boxes, and give Birthday, Career, and Dida cards the same hover treatment as Calendar Today/Tomorrow.
- Approved scope: News group layout, Arsenal first-team result validation and current data, Dida surfaces and separation, Birthday hover/focus states, cache keys, responsive and refresh regression coverage, safe preview-branch workflow routing, master brief, and changelog.
- Arsenal correction: the under-21 Crystal Palace report is no longer eligible for the men’s first-team result. The latest result is Arsenal 3–0 Coventry City, Premier League, Friday 21 August 2026. Academy, youth, women’s-team, and girls’ stories are now excluded from first-team Arsenal news and result parsing at collection, enrichment, and finalisation.
- News layout: News groups stack vertically in profile order, placing UK News directly below Local News while retaining Sweden above Local News for Sofia. Article cards keep their existing responsive grid.
- Dida layout: the shared green outer container is removed. This week, Seasonal missions, and Reference library are independent blue/neutral cards with their existing 28 px mobile and 36 px desktop gaps. Lime is reserved for occasional icons, labels, badges, links, and interactive highlights.
- Birthday interaction: every Birthday card and the Home birthday reminder uses the Calendar cyan edge-glow on mouse hover and keyboard focus, with no movement and no replacement of the existing pastel card backgrounds.
- Career and Dida interaction: Career story cards and Dida’s hero and three zone cards use the same Calendar cyan edge-glow, with no movement. Career also retains keyboard-focus parity, while a Dida zone glows when its interactive content receives keyboard focus.
- Requirements protected: Pete/Sofia profiles, news content and links, age-six Dida copy and source, all existing Dida ideas and collapsed reference groups, birthday artwork and contrast, and unrelated views.
- Release safety: script changes on a preview branch can no longer start a refresh job that resets to and writes into main; the refresh push trigger is explicitly main-only.
- Validation prepared: Python regression tests reject youth result stories and prefer the correct first-team report; morning validation rejects ineligible Arsenal news; responsive checks compare Birthday and Calendar computed hover shadows, verify no movement, assert News order, and verify the independent neutral Dida surfaces.
- Unexpected changes: none intended.
- Master brief update: version 2.4 records the approved News ordering, Dida surface rules, and Birthday, Career, and Dida interaction treatments.
- Follow-up: complete local QA, stage the preview, and publish only after Pete approves it.

## 23 August 2026: Clearer Dida zones and age-six content

Status: validated

- Requested change: Separate the three Dida sections more clearly, use neutral readable text with green reserved for boxes and highlights, and change the content for a six-year-old.
- Approved scope: Dida spacing, Dida light-theme text colour, age-specific Dida copy and source, cache keys, responsive regression coverage, master brief, and changelog.
- Files changed: js/tabs-dida.js, css/tabs-dida.css, css/light-theme.css, index.html, scripts/responsive_ui_check.py, docs/MASTER-BRIEF-CURRENT.md, and docs/CHANGELOG.md.
- Spacing rule: keep the three existing zones and add 28 px between them on mobile and 36 px on Chromebook/desktop.
- Colour rule: use neutral dark ink and blue-grey body text; keep lime green for containers, borders, icons, badges, links, and interactive highlights.
- Age rule: update the hero, development guide, teaching ideas, games, seasonal quantities, and birthday runway from age five to age six. Replace the old age-five CDC link with the real CDC ages 6–8 guide.
- Requirements protected: the approved light sky-blue and lavender app background, all three Dida zones, every Dida idea and guide, four collapsed reference groups, both profiles, all routes, and every unrelated view and feed.
- Validation prepared: mobile and desktop checks require three zones, 28/36 px gaps, neutral Dida body text, age-six wording, the real age-six source, lime accents, and the existing collapsed reference library.
- Publication: published after Pete's approval on 23 August 2026.
- Unexpected changes: none intended.
- Master brief update: version 2.2 records the approved age-six, spacing, and neutral-text rules.
- Validation result: Responsive UI check, Morning refresh, and Pages deployment passed. Pete and Sofia returned HTTP 200; the deployed Dida assets contain the age-six copy, 28/36 px zone gaps, neutral body text, new cache keys, and no preview-only redirect.

## 23 August 2026: Light-theme Birthday cards

Status: validated

- Requested change: Reject option D, retain the current approved light background, and improve the Birthday card backgrounds so they match it.
- Approved scope: Birthday and anniversary list cards, the Home Birthday reminder card, Birthday balloon-card enhancement styles, cache keys, responsive regression coverage, master brief, and changelog.
- Files changed: js/home-reminders.js, js/hq-birthday-balloons.js, js/calendar-cleanup.js, index.html, scripts/responsive_ui_check.py, docs/MASTER-BRIEF-CURRENT.md, and docs/CHANGELOG.md.
- Card rule: replace the inherited dark purple Birthday surfaces with pale pink, blue, lavender, mint, and gold-tinted gradients while preserving the existing individual balloon palettes.
- Readability rule: Birthday names, dates, countdowns, and reminder text must retain at least 4.5:1 contrast against every gradient stop.
- Requirements protected: the approved light sky-blue and lavender app background, both profiles and greetings, Birthday navigation balloon, all Birthday data, every route, every unrelated view, and all content feeds.
- Validation prepared: mobile and desktop checks now inspect Birthday cards for both Pete and Sofia, require light surfaces, require balloon artwork, and calculate text contrast against every rendered gradient stop.
- Publication: published after Pete's approval on 23 August 2026.
- Unexpected changes: none intended.
- Master brief update: version 2.1 records the approved light Birthday-card rule.
- QA discovery: the first responsive run exposed an over-broad Pete profile selector in the new test, which matched both the profile button and navigation container. The selector was narrowed to the profile switch without changing the interface.
- Validation result: the corrected responsive workflow passed at 390 × 844 and 1,366 × 900 for Pete and Sofia. Morning refresh and Pages deployment passed, both live profile routes returned HTTP 200, and the deployed Birthday asset and cache keys match the approved light-card build.

## 22 August 2026: Lighter theme and permanent rare-fact history

Status: validated

- Requested change: Make the dark-blue interface much lighter and easier to read; remove navigation stars and sparkles; move the Pete/Sofia greeting down slightly; and make Fact of the Day genuinely rare, fact-first, image-second, and permanently non-repeating.
- Theme rule: use a light sky-blue and soft-lavender canvas with dark ink text, pale cards, restrained coloured accents, and deliberate dark overlays only on image-led media.
- Navigation rule: preserve the clean aurora edge but remove every star field, twinkle layer, sparkle pseudo-element, and sparkle glyph. Dida now uses an open-book mark.
- Wordmark rule: move `Daily Briefs` out of the sticky top bar and place it directly above the date without duplication.
- Greeting rule: retain `Hey Pete` and `Hey Sofia` at the smaller approved scale, with extra spacing below the date so the greeting sits more naturally before Weather.
- Fact rule: the verified fact card now appears before its matched image. The first fact explains how Antarctica’s Blood Falls turns red only after clear iron-rich brine meets air.
- No-repeat rule: a committed fact history records each published ID forever. Duplicate catalogue text, duplicate IDs, duplicate history IDs, or two facts on one date fail validation. Catalogue exhaustion fails the refresh instead of recycling.
- Editorial range: the curated catalogue prioritises wild places and also covers extreme life, human origins, population-scale planet facts, impossible landscapes, and unique travel.
- Image rule: each fact includes a matching, attributed image of at least 2,200 × 1,000; no low-resolution or generic fallback is displayed.
- Requirements protected: profile routes, calendar, Met Office weather, Arsenal content rules, Career/AI icon treatment, three-zone Dida structure, birthday balloon, cannon mark, navigation geometry, links, and all unrelated data feeds.
- Validation added: mobile and desktop checks cover light-theme brightness, fact-before-image order, verified fact loading, greeting spacing, and complete navigation sparkle removal; Morning refresh validates the permanent fact ledger.
- QA discoveries resolved: a legacy birthday-card enhancement was replacing the requested single nav balloon with a three-balloon graphic, so its nav override was removed while preserving its card artwork. The responsive workflow now runs automatically for every HTML, CSS, JavaScript, profile-page, or test change, and the Calendar assertion returns to the visible Home view before checking hover behaviour.
- Validation result: the final responsive workflow passed at 390 × 844 and 1,366 × 900, including both greetings, the single balloon, Arsenal cannon, light theme, fact-first layout, navigation geometry, Career/AI icons, three-zone Dida structure, Calendar glow, and Arsenal content.
- Unexpected changes: none intended.

## 22 August 2026: Cleaner content icons, Dida zones, and navigation marks

Status: implemented

- Requested change: Remove Career and AI pictures in favour of stylish generic icons; reorganise the overloaded Dida view; use a single balloon for Birthdays; and replace the Arsenal navigation mark with a proper cannon.
- Approved scope: AI/Career presentation only, Dida information layout only, the two requested navigation icons, responsive regression coverage, cache keys, master brief, and changelog.
- Files changed: index.html, js/story-images-enhance.js, js/tabs-dida.js, css/tabs-dida.css, js/home-reminders.js, css/home-reminders.css, css/nav-cannon.css, scripts/responsive_ui_check.py, docs/MASTER-BRIEF-CURRENT.md, and docs/CHANGELOG.md.
- AI/Career rule: suppress article photography and use decorative code-native icon sets while preserving every item, metadata field, and real destination link.
- Dida rule: preserve all content but divide it into This week, Seasonal missions, and Reference library; keep the four detailed reference groups collapsed until opened.
- Navigation rule: Birthdays uses one balloon; Arsenal uses a clean side-on cannon with a filled barrel and spoked wheel.
- Requirements protected: Pete/Sofia profile behaviour, mobile horizontal and desktop vertical navigation, 44 px targets, Dida lime styling, Arsenal red treatment and content rules, all data sources, and every unrelated view.
- Validation prepared: mobile and desktop checks assert the icon-only AI/Career cards, balloon/cannon marks, three Dida zones, collapsed reference library, navigation geometry, and existing protected rules.
- Unexpected changes: none intended.
- Master brief update: version 1.9 records the approved image, Dida structure, and navigation-icon rules.
- Follow-up: run responsive, refresh, Pages, and live-route verification.

## 22 August 2026: Shorter Hey greetings

Status: implemented

- Requested change: Replace the morning greeting with `Hey Pete`, make it smaller, and apply the same treatment to Sofia.
- Approved scope: shared greeting copy, responsive greeting typography, cache keys, Pete/Sofia responsive regression coverage, master brief, and changelog.
- Files changed: index.html, js/app.js, css/app.css, scripts/responsive_ui_check.py, docs/MASTER-BRIEF-CURRENT.md, and docs/CHANGELOG.md.
- Greeting rule: show `Hey Pete` and `Hey Sofia` without trailing punctuation.
- Typography rule: use a 36–52 px responsive range below 900 px and a 52–68 px range from 900 px upwards.
- Validation prepared: both names and both viewport size ceilings are asserted by the responsive UI check; JavaScript syntax and exact bounded replacements were checked before publication.
- QA discovery: the existing Birthdays destination made the old six-button Pete navigation assertion stale. The check now protects all seven existing destinations in order without changing the UI.
- Unexpected changes: none intended; profiles, routes, sections, controls, data, colours, links, content feeds, and unrelated responsive behaviour remain unchanged.
- Master brief update: version 1.8 records the approved greeting wording and smaller responsive scale.
- Follow-up: run the responsive workflow and verify both live profile routes after deployment.

## 19 August 2026: Repair England weather-extremes county resolution

Status: validated

- Failure: the scheduled morning refresh generated valid data but publication was blocked because the county resolver could not verify the Met Office station `Albemarle`.
- Root cause: the extremes parser discarded the official Met Office station link and relied on a small manual mapping plus a third-party geocoder for unknown stations.
- Fix: add the verified `Albemarle, Northumberland` mapping and resolve future unknown linked stations from the county in their official Met Office observation-page heading before using the existing fallback.
- Safety: accept only HTTPS links on `weather.metoffice.gov.uk`, require the linked station name to match the extremes-table location, and retain the hard failure when town, county, or England status cannot be verified.
- Tests: three regression tests pass; a live Met Office extremes parse returned `Hurn, Bournemouth, Christchurch and Poole` and `Albemarle, Northumberland`, both marked England with no resolver error. The fresh Morning refresh passed and committed `21907a5`; GitHub Pages serves both 19 August profiles with identical 21-event calendars, 12 Local News items, 12 UK News items, and the verified England extreme locations.
- Scope: weather-extremes enrichment and its regression tests only. No layout, profile, calendar, news, Arsenal, Career, AI, TV Picks, Dida, or image behaviour changed.

## 18 August 2026: Dedicated Daily Brief icon

Status: validated

- Requested change: Replace the incorrectly shared Bomberfan image with Pete's approved colourful Daily Brief icon, showing the concept before publication.
- Approved scope: derived favicon, Apple touch, installable-app and maskable icon files; explicit root/Pete/Sofia metadata; web app manifest; cache-busting URLs; responsive checks; master brief; and changelog.
- Files changed: favicon.ico, assets/icons/apple-touch-icon.png, assets/icons/daily-brief-192.png, assets/icons/daily-brief-512.png, assets/icons/daily-brief-maskable-512.png, assets/icons/favicon-32.png, site.webmanifest, index.html, pete/index.html, sofia/index.html, scripts/responsive_ui_check.py, docs/MASTER-BRIEF-CURRENT.md, and docs/CHANGELOG.md.
- Branding rule: use the approved colourful rising-sun and layered-news-card design for Daily Brief favicon, touch, installable-app, and preview metadata; never reuse Bomberfan imagery.
- Validation performed: PNG and multi-size ICO dimensions, manifest JSON and file references, explicit root/Pete/Sofia metadata, Python syntax, successful mobile/desktop Responsive UI workflow, successful Morning refresh, successful Pages deployments, exact Git blob hashes for both full-quality 512px assets, cache-busted live URLs, and live Chrome decoding of 32px, 512px, and maskable 512px images.
- Unexpected changes: none intended; Bomberfan and all Daily Brief content, routes, profiles, sections, data, sources, and interactions remain unchanged.
- Master brief update: version 1.7 records the dedicated Daily Brief icon and separation from Bomberfan branding.
- Follow-up: none.

## 18 August 2026: Newest-first transfers and X reporter watch

Status: validated

- Requested change: Order Arsenal transfers newest first and add useful speculative transfer signals from Twitter/X.
- Approved scope: transfer timestamps and sorting, allowlisted public X reporter discovery, separate unconfirmed presentation, preservation through Arsenal enrichment, protected workflow checks, cache versions, master brief, and changelog.
- Files changed: scripts/refresh.py, scripts/enrich_arsenal.py, scripts/finalize_arsenal.py, scripts/responsive_ui_check.py, .github/workflows/morning-refresh.yml, js/app.js, css/features.css, index.html, docs/MASTER-BRIEF-CURRENT.md, and docs/CHANGELOG.md.
- Trusted-list rule: official and established-media transfers remain separate and are ordered by machine-readable publication time, newest first.
- Speculation rule: Reporter watch accepts only public X posts from David Ornstein, Fabrizio Romano, Charles Watts, and James Benge, marks every item unconfirmed, orders them newest first, and excludes betting, gambling, women's-team, academy, U21, U18, youth, and girls' content.
- Reliability decision: use Google News indexing of the four verified X profiles. Direct X recent-search access requires authenticated, pay-per-use API access, which conflicts with the brief's no-paid-API boundary.
- Validation performed: Python and JavaScript syntax, workflow validation code, synthetic filters, live source discovery, responsive Chrome at mobile and desktop widths, successful Morning refresh, successful Pages deployment, generated-feed ordering and allowlist checks, and live Chrome rendering of both lists.
- Unexpected changes: none intended; fixtures, trusted-source rules, the gambling ban, profiles, Calendar, News, AI, Career, Dida, Weather, Around the World, and TV Picks remain unchanged.
- Master brief update: version 1.6 records newest-first ordering and the separate unconfirmed X Reporter watch.
- Follow-up: monitor indexing coverage; an empty Reporter watch is valid when no qualifying recent post is indexed.

## 18 August 2026: News depth, trusted Arsenal transfers, exact imagery, and lime Dida

Status: validated

- Requested change: Add Calendar edge glow; keep at least 10 UK and 10 Local stories; add a trusted Arsenal transfer section; extend Arsenal's red hover to every box; remove generic AI and brief imagery; and make Dida lime, colourful, and icon-led.
- Approved scope: Calendar and Arsenal interaction styling, news collection and protected counts, Arsenal transfer sourcing and filtering, article-image provenance, Dida presentation, cache versions, responsive checks, master brief, and changelog.
- Files changed: scripts/refresh.py, scripts/enrich_arsenal.py, scripts/finalize_arsenal.py, scripts/refresh_story_images.py, scripts/responsive_ui_check.py, .github/workflows/morning-refresh.yml, js/app.js, js/tabs-dida.js, js/story-images-enhance.js, css/app.css, css/features.css, css/tabs-dida.css, css/aurora-nav.css, data/story-images.json, index.html, docs/MASTER-BRIEF-CURRENT.md, and docs/CHANGELOG.md.
- News rule: collect and de-duplicate broader local and national sources, with workflow failure if either profile has fewer than 10 Local News or 10 UK News items.
- Arsenal rule: show Transfer watch at the bottom; accept only approved first-team transfer updates from Arsenal.com, BBC Sport, Sky Sports, The Athletic, The Guardian, Reuters, or ESPN; reject rumour, gossip, paper-talk, betting, academy, and women's-team items.
- Image rule: remove every generic fallback and legacy generic mapping. Use only a high-resolution image selected by the exact matching publisher article page; otherwise keep the card text-only.
- Dida rule: lime-green treatment with playful, relevant code-native icons. No Dida photograph was added because Dida photos must come from Pete and remain exactly as supplied.
- Validation performed: Python and JavaScript syntax, synthetic source and transfer filters, live source breadth, local Chrome at 390px and 1366px, Calendar and Arsenal hover-state checks, Dida visual inspection, successful Responsive UI and Morning refresh workflows, successful Pages deployment, and live Pete/Sofia data and layout inspection.
- Unexpected changes: none intended; existing profiles, shared Calendar content, weather, careers, TV Picks, and Around the World behaviour remain protected.
- Master brief update: version 1.5 records the protected hover, news-count, trusted-transfer, exact-image, and Dida rules.
- Follow-up: monitor the scheduled 5:30am BST refresh; its protected validation will stop publication if either 10-item news threshold or any exact-image/trusted-transfer rule is breached.

## 18 August 2026: England extremes, Chrome navigation, and image coverage

Status: validated

- Requested change: Restrict the warmest and coldest cards to England, always show town and county, repair the Chrome navigation, replace the low-quality Death Valley scenery image, and add more pictures to every article tab without exceeding one picture per article.
- Approved scope: Met Office extremes selection and validation, navigation layout and responsive regression checks, curated Around the World imagery, article-image sourcing and coverage, cache versions, master brief, and changelog.
- Files changed: scripts/enrich_weather_v2.py, scripts/responsive_ui_check.py, scripts/refresh_story_images.py, .github/workflows/morning-refresh.yml, css/tabs-dida.css, js/weather-extremes.js, js/scenery-facts.js, js/story-images-enhance.js, data/story-images.json, index.html, docs/MASTER-BRIEF-CURRENT.md, docs/CHANGELOG.md.
- Weather rule: aggregate only the eight Met Office England regional tables, then choose England's highest maximum and lowest minimum. Reject output unless both locations resolve to an English town and county.
- Navigation fix: restore the intended vertical six-item rail on desktop while preserving the single-row mobile navigation; add minimum button-size and orientation assertions.
- Image rule: replace uncontrolled Wikipedia summary images with curated 2,400px Wikimedia Commons images and reject any loaded source below 2,200 × 1,000 pixels.
- Article-image rule: target five unique images in every populated News, Arsenal, AI, and Career tab for both profiles, keep no more than one per article, require at least 1,200 × 675 pixels, and use relevant Wikimedia Commons fallbacks with API-verified dimensions when a story page has no verifiable high-resolution image.
- Validation performed: live Met Office parsing, synthetic country/county checks, JavaScript and Python syntax, local route checks, Chrome desktop/mobile layout checks, protected workflow validation, production refresh, deployment, and live-page verification.
- Unexpected changes: none intended; profiles, calendars, careers, news, Arsenal, AI, Dida, and TV Picks remain unchanged except for their normal morning data refresh.
- Master brief update: version 1.4 protects the England-only, town/county, high-resolution scenery, and per-tab article-image rules.
- Follow-up: none.

## 17 August 2026: Expanded UK and Sweden career search

Status: validated

- Requested change: Search harder across LinkedIn and other job sites, favour UK or Sweden roles for Sofia, and add more UK roles to Pete's Career section from the same sources.
- Approved scope: Career source collection, profile-specific filtering and ranking, Career validation, generated profile data, master brief, and changelog only.
- Files changed: scripts/refresh.py, data/pete.json, data/sofia.json, .github/workflows/morning-refresh.yml, docs/MASTER-BRIEF-CURRENT.md, docs/CHANGELOG.md.
- Requirements affected: Sofia's senior non-software product and work-pattern rules; Pete's UK Civil Service, public-sector, AI, digital, data, and automation focus; real links; morning reliability.
- Sources: LinkedIn public job listings, Arbeitnow, Remote OK, Remotive, Jobicy, and Sweden's official JobTech feed.
- Reliability: added shared fetching, UK/Sweden preference scoring, 30-day freshness checks, inactive-listing checks, de-duplication, and last-good Career fallback when all live sources fail temporarily.
- Validation performed: filter unit checks, live multi-source integration, full profile refresh, protected workflow assertions, JSON and JavaScript syntax checks, local route checks, and live deployment checks.
- Unexpected changes: none intended; calendar and all non-Career sections remain unchanged except for their normal live refresh.
- Master brief update: version 1.2 records the approved multi-site Career behaviour for both profiles.
- Follow-up: review the first deployed morning refresh and refine Pete's target role profile if he supplies narrower seniority, function, or salary criteria.

## 17 August 2026: Sofia career job matching

Status: validated

- Requested change: Focus Sofia's Career section on posted remote roles or roles with at least three work-from-home days.
- Approved scope: Sofia's Career refresh logic and its protected validation only.
- Files changed: scripts/refresh.py, data/sofia.json, .github/workflows/morning-refresh.yml, docs/MASTER-BRIEF-CURRENT.md, docs/CHANGELOG.md.
- Requirements affected: Sofia profile personalisation, current Career content, real job links, and morning validation.
- Matching profile: senior non-software product development; 17 years at Strategic Insight in B2B financial data.
- Work-pattern rule: fully remote, or explicit evidence of three or more WFH days; generic hybrid wording is rejected.
- Sources: current listings from the public Arbeitnow and Remote OK feeds, with no paid API dependency.
- Validation performed: filter unit checks, live source integration, full profile build, protected workflow assertions, JSON and JavaScript syntax checks, local route checks, and a live-link response check for the current match.
- Unexpected changes: none intended; Pete's Career feed and all unrelated sections remain unchanged.
- Master brief update: added the approved Sofia Career specification.
- Follow-up: validate the first deployed refresh and adjust title coverage only if genuine relevant roles are being missed.

## 17 August 2026

### Master brief v1.0 created

Status: complete

- Consolidated retrievable Brief project decisions into MASTER-BRIEF-CURRENT.md.
- Separated approved intent from the verified implementation baseline.
- Added PROJECT-INSTRUCTIONS.md and QA-CHECKLIST.md.
- Confirmed that /pete/ and /sofia/ routes exist.
- Confirmed that the root profile switch contains Pete and Sofia only.
- Corrected the README reference to the obsolete shared Us view.
- No feature code, layout, content logic, or refresh logic changed.

### Evidence used

- Retrievable Brief project conversation decisions.
- Four Fable Daily Brief UI Concepts.png.
- Four Smartphone UI Concepts Compared.png.
- Current default branch and GitHub Actions workflows.

### Remaining uncertainty

Some older requirements may remain in unretrieved conversation history. Items marked Needs confirmation must not be guessed.

## Entry template

### YYYY-MM-DD: Short change title

Status: proposed | approved | implemented | validated | reverted

- Requested change:
- Approved scope:
- Files changed:
- Requirements affected:
- Validation performed:
- Unexpected changes:
- Master brief update:
- Follow-up:
# 10 September 2026: Verified Napoli result recovery

Status: repair prepared after the protected catch-up identified incomplete result metadata.

- The refresh correctly detected Napoli 0–1 Arsenal on 9 September but stopped before publication because the incoming report lacked scorers, summary, kickoff and stadium.
- Added the verified complete result: Martin Ødegaard 75', UEFA Champions League, 8pm kickoff, Stadio Diego Armando Maradona, with a concise match summary and Guardian result source.
- The verified result is used only after the match completed and reconciles the partial Arsenal.com result rather than weakening the required-field guard.
- Scope is limited to Arsenal result completion; no current profile data, News, Career, fact catalogue, selected fact or unrelated section changes are included.
