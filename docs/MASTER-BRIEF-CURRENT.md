# MASTER BRIEF - CURRENT

Version 7.27, 18 December 2026. Owner: Pete.
Repo: PostWorkCulture/daily-briefs
Live: https://postworkculture.github.io/daily-briefs/

This is the single source of truth. Preserve every requirement unless Pete explicitly supersedes it. Never change or remove an unrelated section, route, control, field, data source, link, colour treatment, or responsive behaviour. Flag conflicts before editing. Update this file and CHANGELOG.md after approved specification changes. Run QA-CHECKLIST.md after material work.

## Unified Living Sky sheets, quick-jump bar and reliability fixes (v7.27, 18 December 2026)

- Pete requested fixing all verified bugs plus implementing the recommended visual, setup and UX improvements:
  - **Sub-page visibility & quick-jump bar**: Non-active Home view hides (`display: none`) so opening any destination starts at the top of the page. A subtle frosted quick-jump pill bar (`#skyJump`: Calendar, Fun, News, Arsenal for Pete only, AI, Dida, Birthdays) sits under the Home summary for one-tap navigation while keeping tile sheets and `← Today's brief` unchanged.
  - **Unified Living Sky sheets & sub-pages**: The Weather detail sheet displays the 7-day forecast in a single 7-column frosted-glass row on desktop (horizontal scroll strip on mobile) instead of dark 5+2 boxes; sub-page panels (`.tab-panel`, `.calendar-page`, `.birthday-panel`) share the Living Sky frosted surface while preserving protected component colours (Arsenal white/red/navy, Calendar/Birthday glow, TV gold, Fun posters, Dida green).
  - **Home polish & dynamic browser chrome**: Dynamic `<meta name="theme-color">` tracks `--sky-top`; Coming up shows compact countdown pills (`Today`, `Tmw`, `Nd`); Arsenal adds a subtle crimson top accent and `Matchday`/`Tomorrow` badge; Your day clamps multi-day timed events cleanly and labels the current interpolated temperature beside the now dot; `Hidden TV picks (0)` stays hidden until a programme is hidden or restored.
  - **Pipeline & feed quality**: Local runner (`scripts/daily_refresh_runner.ps1`) clears interrupted rebase states automatically before syncing; Met Office parser maps singular/compound symbol alt labels (`Light showers`, `Heavy showers`, `Overcast`) without `"Forecast"` fallback; England extremes filter rejects indoor/ceiling detail photos; ESPN H2H lookup reads `competitions[0].status`; social-media posts (`Facebook`, `Instagram`, `TikTok`, `Reddit`) and corporate Sweden PR wires are excluded while free public-service Radio Sweden / SVT Nyheter feeds join Sofia's Sweden section.

## Geography quiz themes (v7.26, 7 December 2026)

- Pete: "There's too many questions about rivers/seas in the quiz and not that interested in them. I want population, wars, changes of name, countries famous for, cuisine – interesting things."
- From 7 December the quiz has almost no river, sea, lake, strait or ocean questions: 75 such questions (51 Europe, 24 world) were replaced in place by questions on population, wars, name changes, what countries are famous for and food. The daily pattern (mostly 2 Europe + 1 world) and the 267-question cycle are unchanged. New questions should follow these themes. Wikipedia source links are unverified from the sandbox.
- Fact of the day picture (7 December 2026): the published picture must be at least 1,920 × 900 (the standard 1,920 px Wikimedia rendition); the original no longer has to be 2,200 px wide.

## TV Picks: crime, scandal, police and big new seasons (v7.25, 4 December 2026)

- Pete: "TV picks should be: Crime Documentaries / New Apple Series or new season of existing top 10 announced / Any crime or scandal docs / Murder docs / Police series like 24 hours in custody or similar etc."
- Eligible lanes (hard rule): crime, murder or scandal documentaries (`dark-documentary`); police series, factual or scripted, such as `24 Hours in Custody` (`police-series`; police reality shows are allowed, other reality is not); a new Apple TV+ series or season (episode 1, `apple-premiere`); a new season of a top show on any eligible service (episode 1 and TVMaze popularity weight of at least 90 as the stand-in for "top 10", `top-season`; unverified as a match for real top-10 charts).
- No longer eligible: sci-fi/`Silo`, sport (including World Cup, Euros and Wimbledon), generic thrillers and mysteries, and war or history documentaries without a crime or scandal angle. Unchanged: 3 picks, 1–2 documentaries, 6 alternatives, preference for Netflix, BBC and Channel 4, then Apple TV+, and every other exclusion. Supersedes the eligibility list in the TV Picks section below.

## No refresh time in the footer (v7.24, 4 December 2026)

- Pete: "Remove the e.g. refreshed 8:41pm text from both too." The footer line under the Fact of the day (`Refreshed 8:41pm · date`) is removed from both briefs; the date and edition name stay in the header. Supersedes the footer refresh-time line in earlier Home order lists.

## No burger menu (v7.23, 4 December 2026)

- Pete: "Remove the burger menu from both, it's not needed." Neither brief shows a menu button. The page itself is the navigation: each Home tile opens its detail sheet, whose button leads to the destination (`Month view` → Calendar, `Days out nearby` → Fun, `All birthdays` → Birthdays, `Open match centre` → Arsenal (Pete), `Open News`, `Open AI`, `Open Dida`), and every destination has `← Today's brief` back to Home. Every destination remains reachable. Supersedes the v7.1 hidden menu and the v7.17 menu panel as user-facing navigation.

## Spotlight mini quiz; Coming up highlighted (v7.22, 4 December 2026)

- Pete chose **Spotlight** (option C of three previews) for the Geography tile, so it "stands out slightly in a subtle way and appears more like a mini quiz": a thin green-blue gradient edge slowly circles the tile; each question card has a progress bar for its place in the round (one third, two thirds, full); answers are lettered A–D; the kicker is a `Mini quiz · answered / 3` chip, showing today's score and streak once the daily round is done. Questions, rounds and behaviour are unchanged; the circling edge stops under reduced motion.
- Pete: "Roll back the Coming up and instead just give it a slightly different, more special background colour to show that it's different and more important than the other cards." The v7.21 writing pad is removed. Coming up is the normal card with light text on a warm amber-to-rose glass tint, a soft warm edge and a gentle warm glow. Supersedes the v7.21 Coming up section.

## AI last for Sofia; Coming up writing pad; smaller Dida picture; fact picture fix (v7.21, 4 December 2026)

- Pete: "Move AI to the bottom of Sofia's brief." In Sofia's Home, AI is the last tile (after Dida). Pete's order is unchanged (AI above TV Picks). Sweden stays above Local-news-side order (after Geography).
- Pete: "Change Coming up to be more of a writing pad/shopping list style", chosen from three previews: "Option A … but with a white background … use a pink instead of the red writing." Coming up is a white ruled writing pad: blue rules, a red margin line, a tick box per item, items handwritten (Caveat) in dark ink, dates in pink beneath each item. Content and order are unchanged.
- Pete: "Make the activity picture in Dida slightly smaller so it doesn't cross out of its frame box." The picture is 92% of its column with a margin, half the picture and half the text on desktop, and the tilt is gentler, so it stays inside the tile and its frame.
- Fact of the day picture (Pete: "fix the fact picture"): Wikimedia now serves only standard thumbnail widths, refusing the old 2,400 px links (HTTP 400) and rate-limiting original files (HTTP 429), and most of the next catalogue facts have small originals, so the 4 Dec fact was published text-only. Pictures are now checked by their original size through the Commons API (still at least 2,200 × 1,000) and the 1,920 px standard rendition is shown; the published picture must be at least 1,920 × 900 (was 2,200 × 1,000). Supersedes the cached-size part of the 28 Nov rule. The browser rule (shown only at ≥1,600 × 900) is unchanged.

## Sweden above AI; high-quality Dida motion (v7.20, 4 December 2026)

- Pete: "In Sofia's move Sweden above AI section." In Sofia's Home, Sweden comes directly above AI; both are full-width rows (two story columns on desktop) so Sweden is above AI on every screen size. Pete's Home is unchanged (AI full width, no Sweden). Supersedes the side-by-side AI/Sweden pair.
- Pete: "In both briefs change the Dida card effect to something much higher quality, same quality as the rain in weather." The Dida tile's CSS confetti and bobbing are replaced by a canvas effect built like the Weather rain: iridescent soap bubbles (turning thin-film rainbow rim, specular highlight, gentle squash) rise and wobble and pop into a ring and droplet spray; four-point glints twinkle and soft glows drift in the activity colour. Bubbles drift away from the pointer and pop when tapped. The picture tilts in 3D towards the pointer with a moving sheen and a slow light sweep. Pauses off-screen and in hidden tabs; all motion off under reduced motion.

## One Dida suggestion a day; Hi Sofia (v7.19, 3 December 2026)

- Pete: "Make it just 1 suggestion a day for Dida." Dida shows one activity a day, on the Home tile, its detail sheet and the Dida page. The rotation moves one activity per day through the 12-activity pool (repeats every 12 days). The Home tile shows the activity's illustration with the `Today's adventure` badge beside its title and three numbered steps (picture above on mobile). Supersedes the four-activity mosaic of v7.5/v7.6.
- Pete: "Make it so if my wife Sofia opens it on her phone it says Hi Sofia." Sofia's brief greets her with `Hi Sofia` on every device and at every time of day. Pete keeps `Good morning/afternoon/evening, Pete`.

## Local news strictly newest first; fact of the day on culture and records (v7.18, 1 December 2026)

- Pete: "Local news is still not in most recent order." Local News (Home tile, News page and published data) is now shown strictly newest first. West/East Molesey and Hampton Court stories still get first claim on the 12 places, but no longer jump the order. Supersedes the v7.4 "displayed first" rule and the v7.11 grouping for Local News.
- Pete: "Now that we have the geography quiz, make the fact of the day around cultures, traditions, Guinness world records or crazy mind-blowing facts." The daily fact is chosen from on-theme catalogue entries (traditions, rituals, festivals, music, dance, crafts, food, languages, people and tribes, world and human records, sacred and extraordinary human-made wonders) before anything else; place, landscape, border, remoteness and population-geography facts are only used if no on-theme fact has a usable high-resolution picture. All other fact rules (verified source, high-resolution picture, no repeats, same fact all day) are unchanged.

## Compact translucent menu (v7.17, 1 December 2026)

- Pete: "The burger menu should open as a smaller, more transparent menu that is aligned to the right and should also have some ultra modern, cool hover over effects that are very fluid." The menu is no longer full-screen: it opens as a small frosted, see-through panel right-aligned under the corner button, with a fluid sliding highlight, a pointer-following glow in each destination's colour and springy colour dots. Same destinations; a click outside, Esc or a choice closes it. Supersedes the v7.1 full-screen white menu layout (its destinations, colours and hidden behaviour stay).

## Geography above AI; another round or minimise (v7.16, 1 December 2026)

- Pete: "Geography should appear above AI section then when the quiz is done it should ask if you want another round, if no is chosen then the section minimises." Home order: … Local news, Geography, AI (and Sweden), TV Picks, Dida.
- Pete (same day): "and name it Todays Around the World Quizz." The tile and its sheet are titled **Today’s Around the World Quiz** (spelled "Quiz"); "Geography" remains the internal name (`#geoTile`, `geo-quiz.js`).
- When a round's three questions are answered, the tile asks `Another round?` with Yes/No. Yes shows `Round N` with three more questions; No shrinks the tile to one line (`Done for today · score`, with `Play another round`). The choice holds for the rest of the day on that device; the next day the tile opens with the new daily questions.
- Extra round k uses the daily set due 43 + k days ahead, so the next six weeks of daily questions are never spoiled and replayed sets return about six weeks later. Up to 40 extra rounds a day. The daily score and streak count only the daily round.

## Geography quiz: Europe first (v7.15, 1 December 2026)

- Pete: "Give a preference in the quiz questions for more Europe-based but still include other countries." Each question now has a `region` (`europe` or `world`). The bank grew from 174 to 267 questions (93 new European ones, same rules: stable facts, explanation, Wikipedia link), 168 European and 99 elsewhere. From 2 December nearly every day has 2 European questions and 1 from the rest of the world (78 of 86 days; every day has at least one European question). The sets already shown (29 Nov–1 Dec) are unchanged. The bank lasts 89 days (to 25 Feb 2027), then repeats.

## Coming up: next birthday instead of the clock change; Birthday tile removed (v7.14, 30 November 2026)

- Pete: "Instead of when clocks go back have a countdown to whoever's birthday is next, then remove the then duplicate birthday section at the bottom." The Coming up tile's three rows are now the next bin collection, the next birthday (`{Name}’s birthday (turning N)`, `Today`/`Tomorrow`/`In N days` and the date; people sharing that date are joined with `&`) and the next festive date, in date order. The clock-change row is gone from the tile (the Coming up sheet's cards are unchanged). The Home **Birthday** tile is removed; the Birthday page (menu and `All birthdays`) stays.

## Arsenal tile: next game instead of league position (v7.13, 30 November 2026)

- Pete: "Show the next Arsenal game (whichever competition) instead of the place in Premier League table." The Home Arsenal tile no longer shows the league position. Within two days of a match it shows the last result and, below it, the next fixture (any competition: opponent, home/away, date and kick-off); otherwise it shows the next fixture alone. The tile's sheet and the Arsenal match centre are unchanged (the sheet and match centre still show the league position).

## Edition label without time (v7.12, 29 November 2026)

- Pete: "Remove times from e.g. evening edition." The dateline shows only the edition name (`Morning edition`, `Afternoon edition`, `Evening edition`), not its publish time. The footer `Refreshed {time}` line is unchanged.

## Most recent articles first (v7.11, 29 November 2026)

- Pete: "Ensure that most recent articles are listed first." Every news list, on Home and on its page, is newest first: AI (every group), Sweden, Local News and Arsenal Club news (the five items are now ordered newest first instead of in source order; their lead/support/stream roles follow that order). Transfer watch and Reporter watch were already newest first.
- Pete's standing preferences still lead, newest first inside each group: Molesey/Hampton Court stories lead Local News (v7.4); Claude/Anthropic stories lead AI (v7.8), then Google/DeepMind, other labs, and Chinese labs last (the existing AI tiers, now also on the Home tile).

## Geography quiz (v7.10, 29 November 2026)

- Pete: "I want a section in both briefs to help learn geography, possibly 3 questions each day." Both briefs gain a full-width **Geography** tile on Home after Dida (before Birthday). It shows 3 multiple-choice questions (4 answers each), the same for Pete and Sofia, changing each London day.
- Questions come in a fixed order from the curated bank `data/geo-quiz.json` (174 questions, 58 days, then it repeats). Each has one right answer, three wrong ones, a one-line explanation and a Wikipedia source link. Only stable, uncontested facts (no disputed capitals, rivers or rankings). No AI or paid API.
- Tapping an answer locks that question, shows right/wrong, the explanation and the source. Answers, today's score and the daily streak are kept in the browser on that device only. The tile's sheet shows yesterday's questions with their answers.

## Home order: Coming up before Arsenal, AI above TV Picks (v7.9, 29 November 2026)

- Pete: "Move AI section above tv picks. Coming up before arsenal." Home bento order is now: Weather, Today, Coming up, Arsenal (Pete only), Local news, AI and Sweden (Sweden Sofia-only; Pete's AI spans the row), TV Picks, Dida, Birthday. Calendar (Today) stays above Arsenal and Coming up. Supersedes the order in the v7 Home order list below.

## AI freshness within Claude-first (v7.8, 28 November 2026)

- Claude/Anthropic stories still lead AI, but **newest first**: Anthropic's own posts are no longer pinned above fresher Claude/Anthropic coverage (Pete: "There is no way there is no AI news for 3 days" when the tile opened with 3–5-day-old official posts). Stock-market items stay at the end of the Claude group; other labs follow. Supersedes the v7.3 "official anthropic.com news first" ordering.

## Morning, afternoon and evening editions (v7.7, 28 November 2026)

- **Three full editions a day** (Europe/London): **Morning 05:00**, **Afternoon 12:30**, **Evening 17:30**. Each runs the whole pipeline (news, AI, Sweden, calendar, weather, Arsenal, story images, validation) with every rule unchanged; GMT/BST-safe UTC crons retry half-hourly, and the gate (`scripts/refresh_gate.py`) publishes each slot once. A failed edition leaves the previous one live (resilience rule). The **Fact of the day** and **TV Picks** stay the same all day: later editions reuse that day's fact (fact history) and that morning's picks and alternatives.
- Profiles record `edition` {date, slot, label, publishedAt}; the dateline shows `Morning edition · 9:18am` (etc.) instead of the fixed `05:00 edition`. A page left open checks for a newer edition every 15 minutes (and when the tab is shown again) and re-renders without a reload; the greeting and summary follow the time of day.
- Weather refreshes keep today's earlier hourly values (flagged `earlier`, labelled "earlier forecast") because the Met Office page drops past hours, so Your day always covers the whole day.
- **Your day is interactive**: hover on desktop, tap on phone, or use the arrow keys to see a precise time (5-minute steps) with the Met Office temperature, condition and rain chance for that hour, plus any calendar event then.
- Type: the greeting is `clamp(34px, 6vw, 64px)` (supersedes up to 112 px) and the menu items `clamp(22px, 3vw, 34px)`.

## Around the world tile removed (v7.6, 28 November 2026)

- The Home **Around the world** tile is removed because it duplicated the footer **Fact of the day** (same fact, same picture). The daily fact, its rules (human-first, wild-first, no-repeat history, verified source, high-resolution exact-place picture, `place · country/region` line) and its selection are unchanged; it now appears only as the Fact of the day card at the bottom of Home (picture beside the fact on desktop, above it on mobile). This supersedes the older Around the world layout rules (title, fact-first DOM order, 4/8 package). **Dida** now spans the full row, with its four pictures side by side on desktop (2×2 at ≤820 px).

## Playful Dida tile (v7.5, 28 November 2026)

- The Home **Dida** tile shows all four of today's activities as a 2×2 picture mosaic (the original clay/storybook illustrations at their native 16:9, each framed in its activity colour with its colourful title; the first badged `Today's adventure`). It is a super-fun section: cards float and bob gently on a stagger, pictures drift slowly, cards lift and tilt on hover, and soft confetti bubbles in the activity colours rise behind them. All motion is off under reduced motion. The sheet shows all four activities with their steps and `Open Dida`. Dida photographs supplied by Pete remain protected and are not used here.

## Molesey and Hampton Court first (v7.4, 28 November 2026)

- **Local News** gives preference to news and events in West Molesey, East Molesey and Hampton Court (and existing Molesey landmarks: Hurst Park/Pool, Molesey Heath/Lock/Boat Club, Apps Court Farm, Imber Court). They are selected first, and they are **displayed first** (newest first among them), followed by all other local stories newest first. This supersedes the older "final display order strictly newest to oldest" rule. A dedicated Hampton Court search was added. Enforced in `refresh.py` (`home_area_first`), `validate_brief.py`, the News view and the Home tile.

## Claude first and a stunning fact picture (v7.3, 28 November 2026)

- **AI**: Pete only uses Claude, so Anthropic/Claude stories always lead AI, in the refresh and again in the browser: official anthropic.com news/research/engineering first, then other Claude/Anthropic reporting, then Anthropic stock-market items, then everyone else (up to 7 Anthropic/Claude stories). Pages that are not articles are rejected: anthropic.com product/company/careers pages and finance quote pages (for example `stock price, news, quote`).
- **Fact of the day** (footer): always shown with a high-resolution, visually striking picture of the exact place, framed beside the fact on desktop (7/5 split, photo left) and above it on mobile (16:10), with a soft fade-in. Selection downloads and measures each candidate's picture and skips any fact whose picture is missing or below 2,200 × 1,000; if today's fact fails, it is replaced. `validate_brief.py` refuses an edition whose cached fact picture is below 2,200 × 1,000. If no candidate's picture can be verified (for example, Wikimedia is unreachable), the next fact publishes text-only with a workflow warning rather than stopping the edition (5 Nov resilience rule); a low-resolution picture is never shown. The browser shows the picture only once it has loaded at ≥1,600 × 900; otherwise the fact stays text-only.

## Fact of the day, news sources and weather motion (v7.2, 28 November 2026)

- **Did you know? removed** (Pete: not needed). The footer shows today's **Fact of the day** (the Around the world fact, linked to its verified source) above the refresh time. The v7.1 Did you know? bullet below is superseded.
- **News sources**: Google News is fetched with a browser user agent and retries, and failures are reported as workflow warnings. Publishers' own RSS feeds are merged into every news section every morning: Local (Surrey Comet, Richmond and Twickenham Times, Surrey Live, BBC Surrey, BBC London), AI (The Guardian AI, The Verge AI, TechCrunch AI), Arsenal news (BBC Sport Arsenal, The Guardian Arsenal), Sweden (The Guardian Sweden). All items still pass the section's scope, paywall, content-type and seven-day rules. **Bing is never used** (Pete).
- **Weather tile motion**: a high-quality canvas effect driven by the written Met Office condition: layered rain falling at the icon's angle with splashes and glass beads (intensity from drizzle/light/moderate/heavy; thunderstorms add a soft, infrequent glow), drifting snow, layered fog, slow clouds, and sun rays with dust. It pauses off-screen and in hidden tabs, and is off under reduced motion.

## Living sky navigation and facts (v7.1, 28 November 2026)

Pete's decisions on the v7 preview. These supersede the older navigation requirements below (Signal Grid black navigation, labelled desktop rail, fixed mobile bottom bar, navigation hover text colours, Home `Daily Briefs` nav mark visibility).

- **Greeting** stays dynamic: `Good morning` / `Good afternoon` / `Good evening`, then the name.
- **Navigation**: main navigation is by clicking the single page: tile title or tile → detail sheet → destination button (`Month view`, `Open match centre`, `Days out nearby`, `All birthdays`, `Open News`, `Open AI`, `Open Dida`), and a `← Today's brief` link at the top of every destination. Destination changes are recorded in browser history so the back button returns to the brief. The primary navigation becomes an ultra-cool, white, dynamic, well-hidden menu behind a small frosted corner button: a full-screen white surface, large light destination names that slide in, and each destination's existing colour kept as its hover/focus/active dot. It hides Arsenal for Sofia and keeps Inbox hidden. Every destination stays reachable.
- **Did you know?**: the footer fact of the day is replaced by a section of three simple, fascinating facts a day, each with a small round picture. Clicking one opens a sheet with the full fact, a slowly zooming picture, its place and a `Find out more` link to the verified source. Facts come only from verified Around the world catalogue entries already published (`fact-history.json`) more than 30 days ago and not retired, so the Around the world no-repeat queue is untouched. The footer keeps the refresh time.
- **Arsenal tile**: approved as built: the last result for two days after a match, otherwise the next fixture, plus league position only.
- **Knowledge bank**: `CLAUDE.md` (project knowledge, current state and decision log) and `DESIGN.md` (design system and design history) are read before answering and updated with every change, alongside this brief and the changelog.

## Living sky (v7, 27 November 2026)

Pete approved a front-end and content-rules redesign of both briefs. Where this section conflicts with older wording below (Signal Grid canvas, greeting text/size/colours, Home order, TV Picks counts, news windows), this section wins. The refresh pipeline and profile JSON shape are kept; Weather adds an additive `weather.hourly` list.

- **Background**: a full-page gradient driven by time of day (sunrise/sunset computed for KT8 2LE) and the written Met Office condition: pre-dawn indigo, sunrise amber, overcast grey-blue in the day (clear blue for sunny), dusk warm, night near-black. Every tile picks up the sky's tint. Other destinations keep their own component styling on the same sky.
- **Type**: Geist (Google Fonts). Huge light greeting `Good morning, Pete` (`Good afternoon` / `Good evening` by local time; same for Sofia), with the date and `05:00 edition` above it.
- **Summary**: one line under the greeting, built by template from today's written weather and high, the first calendar event today, and (Pete only) the next Arsenal fixture. No AI or paid API.
- **Your day**: a 06:00–midnight line: Met Office hourly temperatures drawn as a smooth line that draws itself in; sunrise/sunset labels; today's timed calendar events as soft bands; the heaviest-rain window hatched (written rain/shower/drizzle/thunder conditions; ≥60% chance only when the hourly table has no conditions); bin day and birthdays as markers; a pulsing now dot. When hourly temperatures are missing the line is omitted with an honest note, never interpolated or invented.
- **Bento grid** of frosted-glass tiles (backdrop blur, 24 px radius, no borders except a faint 1 px edge): 4 columns on desktop, 2 at ≤820 px, 1 at ≤560 px. Tapping a tile (or its title button) expands it into a detail sheet. Numbers roll in, tiles rise in sequence, and the Weather tile has subtle rain/sun/fog motion matching the written condition. All motion is off under `prefers-reduced-motion`. No build step: plain HTML/CSS/JS (`css/living-sky.css`, `js/living-sky.js`).
- **Home order**: 1 header + greeting + summary; 2 Your day; 3 Weather (2×2, Met Office KT8 2LE; sheet holds the 7-day forecast and Yesterday in England extremes); 4 Today (2×1, Google Calendar today + tomorrow; sheet holds the two summary filters and Month view); 5 Arsenal (Pete only; next fixture, or the last result within two days of the match, plus league position only; sheet links to the match centre); 6 Coming up (bins, clocks, seasonal; sheet holds the supplied-artwork cards); 7 Local news (full width); 8 TV Picks (3, full width); 9 Dida (2×1); 10 Around the world (2×1, fact first then image); 11 AI and Sweden (2×1 each; Sweden is Sofia-only, so Pete's AI spans the row); 12 Birthday (only in a month with a birthday); 13 footer with the refresh time (v7.1: the fact of the day became the Did you know? section above it).
- **Navigation and destinations**: every destination (Calendar, Fun, News, Arsenal, AI, Dida, Birthday) remains reachable. v7.1 moves the primary navigation into a hidden white menu and makes the page itself the main navigation.
- **Removed**: Markets (no Markets section existed in the build at v7; none may be added) and the UK-wide news section, including its refresh pipeline.
- **News window**: Local, AI and Sweden publish only stories from the last seven days, at refresh, in carried top-ups and again in the browser. The window is never widened to pad a section; fewer stories are shown instead.
- **Local news**: up to 12 stories (was 16 with a minimum of 10).
- **TV Picks**: 3 picks (was 5) with at least 1 and no more than 2 documentaries; alternatives pool 6 (was 12). The documentary cap is never relaxed to fill the list; a short list fails the TV component, which is then carried forward.

## Product

- Do not add branding, labels, taglines, sections or other unrequested interface elements without Pete’s explicit approval. Remove the previously specified Open Horizon / Live briefing navigation text. Keep every desktop navigation destination,  inside the navigation box; scroll within the box on short screens.

Daily Briefs is an exciting, futuristic daily-use morning brief. Combine FABLE OS structure, Morning Story speed and emotion, and Pete/Sofia family personalisation. Use the selected `Signal Grid` direction: a near-black `#030504` canvas, graphite modules, warm-white `#F4F7F2` copy, thin technical rules, clean neutral dividers with lime green horizontal accent lines removed under headings, bold legible type, and meaningful photography. Keep the grid extremely faint and functional rather than decorative. Around the world and TV Picks always retain full-colour source imagery. Preserve header styling during unrelated work.

- Use an `Open Horizon newsroom` hierarchy inspired by premium news homepages without copying their identity: firm section rules, a clear lead/supporting/stream rhythm, intentional desktop grids, and denser mobile scanning. Both News and AI share the same simple, softened typography and reading measure (medium headline weights, relaxed line heights). Prominence comes from width, position, type scale, and verified imagery, not fabricated labels or reordered source content. Keep bespoke systems for Arsenal, Dida, Birthday, Weather, Coming up, Calendar, Around the world, and TV Picks.
- Keep the Chromebook layout intentionally compact, then expand the main editorial rail fluidly on widescreen displays up to 1,920 px. Wider rails must use responsive editorial and card grids so content uses the available space without stretching readable copy into uncontrolled line lengths. Do not use a utility top bar. On locked profile routes, the main brief date must be the first visible line, followed by the greeting; never duplicate the date, weather status, or profile identity above it.
- Text-only news leads are valid and must use a purposeful 7/5 lead-and-support desktop rail rather than reserving an empty image-scale area. Image-verified desktop leads use a prominent image-left, copy-right package. Desktop stream stories share one flat divided paper rail instead of appearing as separate floating tiles. On mobile, only an image-verified lead uses full-width media; supporting and stream stories use compact thumbnails where exact publisher imagery exists, and secondary items form a flat divided paper feed rather than a wall of identical cards.

- (v7) On Home the greeting, date and tile titles use light sky ink `#F6F8FB` on the Living sky; other destination titles keep warm-white `#F4F7F2`. The signal-green date is superseded. Main copy on graphite surfaces remains warm white, with muted grey reserved for secondary metadata.

- Do not show a visible `Daily Briefs` wordmark in page content. Retain the Daily Briefs browser title, bookmark, manifest, icon, and sharing metadata.
- Primary navigation uses solid near-black `#070908` with clean white text only (all menu icons removed). Desktop uses the wider labelled rail with clean text buttons; mobile keeps the stable compact horizontal bar with text-only buttons. Each destination uses a brighter version of its existing colour only on hover or keyboard focus so the feedback remains readable against the dark surface.
- Respect `prefers-reduced-motion`: destination changes and in-page controls must not request smooth scrolling, navigation decoration must not animate, and hover/focus transitions must become effectively immediate. Keep a real visible keyboard-focus outline in addition to destination glows.
- On mobile, primary navigation remains fixed, fully visible, and clickable while switching destinations or interacting with content. Use immediate mobile view changes and a stable opaque navigation surface to avoid compositor flicker.
- Home `Coming up` cards use graphite surfaces with a slim section-specific colour signal and Pete-supplied artwork as a cropped right-side visual where a matched image exists. Keep all live card text inside a dedicated left-side text column with no overlap into the artwork. Recycling, general and garden waste, clocks, Halloween, and Christmas each use their matching supplied image. General-bin weeks must be titled `General & garden waste` with the concise instruction `Put out both bins`; garden waste remains collected on those weeks. Crop out the dates, countdown numbers, and fake controls embedded in the source compositions so the live dynamic card text remains authoritative. Halloween retains orange as its accent. From 700 px upwards, all four cards must fit on one compact row.
- Interactive card hover and keyboard-focus feedback must be clearly visible, stationary, and consistent in strength throughout the brief. General cards use cyan, Arsenal cards retain red, and image-led TV cards retain gold.

- Use Pete's selected icon artwork, an ultra-simple solid bright lime green background (`#7CF46A`) with bold white **DB** lettering, as the dedicated Daily Brief icon across favicon, Apple touch, Android saved-page, installable-app, link-preview, and Home navigation metadata. Use new immutable filenames when changing icon artwork so mobile favourites cannot reuse an old cached identity. Keep Daily Brief branding separate from Bomberfan and Arsenal.
- Primary navigation uses a single code-native balloon for Birthdays and the exact same supplied cannon silhouette used in the Arsenal masthead. Birthday navigation uses vivid bright pink on hover or keyboard focus. Keep the aurora edge restrained and do not use stars, sparkles, twinkles, or sparkle glyphs in the navigation.
- The Birthday destination and navigation label are both `Birthday`. Do not repeat a generic Birthdays subheading beneath the page title.
- Birthday and anniversary cards use clean, minimal dark Signal Grid surfaces (`#0b0e0c`) with no dividing lines or borders; all pink card backgrounds, pink borders, and decorative badges are eliminated. Each birthday card formats information on separate lines: Line 1 `Name`, Line 2 `Birthdate - Day` (e.g. `12th December - Saturday`), and Line 3 `Turns...` (e.g. `Turns 1!` or `X years!` for anniversaries). Balloons use high-definition glossy single-balloon artwork in Pete's selected 3D style (tied with curled ribbons) with gender-specific color palettes: girls receive single balloons in festive combinations of pink, yellow, and purple; boys receive single balloons in boy colours (blues, cyans, and greens). The Home birthday reminder uses the same clean dark surface and gender-matched single glossy balloon artwork.
- Birthday and anniversary cards, including the Home birthday reminder, use the same visible cyan edge-glow as Calendar summary boxes on hover and keyboard focus, without movement.

## Boundaries

- Use only PostWorkCulture/daily-briefs. The old Claude/API repo is obsolete.
- No Anthropic/OpenAI API dependency or paid API credits.
- Static responsive GitHub Pages app with JSON data and Python/GitHub Actions refresh.
- Target the full morning refresh for 05:00 `Europe/London` every day so today's edition is published and ready before 05:30. Use GMT/BST-safe UTC triggers (04:00 UTC in BST, 05:00 UTC in GMT), retry at 30-minute intervals through 06:30 UTC while today's edition is still stale, and skip the remaining retries as soon as both profiles carry today's publication date.
- Maintain the independent ChatGPT `Daily Brief Recovery` automation (ID `6a93c7cea924819198568ba6b0ca52cd`) enabled from 05:00 Europe/London. It checks both live publication dates, triggers a missing refresh if stale, inspects failures and verifies deployment. Never pause it after success, no-op or failure.
- GitHub cron and external scheduling are best-effort: do not promise zero failures or exact-time delivery. Recovery must preserve content validation, avoid duplicate active runs, and report unresolved blockers without relabelling stale data.
- Never commit private calendar credentials.
- Mobile first. Chromebook/desktop must have an intentional larger-screen layout.
- Always use real, clickable links. Never invent data, URLs, sources, or test results.

## Profiles

Pete and Sofia each have a personal brief. The Pete/Sofia toggle is removed from the interface: Pete and Sofia access their respective briefs directly via dedicated routes (`/pete/`, `/sofia/`) and cannot access or toggle between both. Keep /pete/ and /sofia/ routes and data/pete.json and data/sofia.json consistent. Never restore the obsolete Us profile.

- A valid `profile=pete` or `profile=sofia` query parameter is authoritative over local storage. Pete routes show Arsenal; Sofia routes do not.

- (v7) The Home greeting is `Good morning, Pete` / `Good morning, Sofia` (afternoon/evening by local time), without trailing punctuation. The horizontal dividing line under the greeting is removed.
- (v7) The greeting is huge and light (Geist 200, up to 112 px), superseding the earlier 36–68 px cap.
- Do not display the `Daily Briefs` wordmark in page content.
- Place the greeting slightly lower in the hero so it sits comfortably between the date and the Weather panel.

## Current structure

Primary views: Home, Calendar, Fun, News, Arsenal, AI, Dida, Birthday.
Home (v7.6): header, Your day, Weather, Today, Arsenal (Pete), Coming up, Local news, TV Picks, Dida, AI, Sweden (Sofia), Birthday (birthday month), footer Fact of the day. See Living sky.
Do not remove, duplicate, or silently reorder them. Calendar stays above Arsenal in any shared flow.

## Fun: local family activities

- 24 September 2026: Pete replaces Career in both briefs with Fun. This explicitly supersedes all earlier Career UI, job-display and job-discovery requirements. No Career view or job listings are published; jobs must not move to another section.
- Place Fun immediately before News in both profiles, with the existing dark styling, responsive grid and neutral navigation accent. Use '30 Minutes from home' as the section intro. Keep Dida separate.
- Use an approximate 30-minute driving catchment from KT8 2LE, including Surbiton, Twickenham, Teddington, Hanworth, Esher and Weybridge. Traffic varies; provide route checks, never guaranteed drive times. Prioritise dated beer festivals, community festivals, fairs, open days, creative events, seasonal Halloween/Christmas activities, major retail sales/clearance events, and park activities. Cap each venue at two listings. Show only dated events that are ongoing or upcoming this calendar month or within the next two calendar months, based on Europe/London. Exclude undated regular attractions and already-ended events. Beer events must state verified age restrictions.
- Sale cards are rendered with a subtle, transparent red background (`linear-gradient(135deg, rgba(220, 38, 38, 0.15), rgba(185, 28, 28, 0.08))`), thin transparent red border (`rgba(239, 68, 68, 0.28)`), white typography, soft rose discount badge, and streamlined direct store link (`Shop ↗`), ensuring they sit quietly without dominating the section.
- Regular activity cards stand out in an elegant poster layout (max 2 per row on desktop, single-column on mobile) featuring a deep dark background, 2px rounded border (`border-radius: 20px`), centered top strap, bold uppercase main title, elegant cursive/italic script secondary title, centered location, and a standout date/time pill badge. Custom event color themes are dynamically applied: Halloween in vibrant orange (`#ff7a00`), Christmas in festive red, white, and green (`#ef4444` / `#22c55e`), Autumn in golden yellow (`#f5b700`), Heritage in warm brass amber (`#f59e0b`), Festivals in rich beer gold (`#eab308`), Nature in emerald botanical green (`#10b981`), and Default in warm yellow-gold (`#ffd214`). Display cleanly without section icons or tag pills, containing title, description, location, when, age guidance, cost information, route check, and the official details/booking link. Do not infer prices or exact age restrictions. No Fun filter controls.
- Store sourced activities in `data/fun-catalog.json`. The morning refresh checks each source independently, validates activity type and event expiry, and enforces the three-month calendar window (current month plus next two months) for fresh and cached entries. Curated source evidence must still be present; changed pages are omitted for review. New outings are added through verified catalogue maintenance.
- An individual source failure must not block the brief. Retain last-checked entries for at most seven days with the original check date; never retain expired events. If none remain, show an honest empty state. The browser enforces the same date window between refreshes.

## Pete-only Inbox integration (temporarily paused)

- 24 September 2026: Pete requested removal of Inbox from the brief for now. Hide both desktop and mobile entries for every profile and disable direct opening, redirects and embedded email frames. The integration requirements below are retained for a future explicitly approved restoration. The standalone Inbox service is unchanged.

- Add Inbox after the existing primary destinations on desktop and as a Home button on mobile for Pete only. Keep the existing mobile navigation at eight usable destinations. Sofia must never see or enter this view, including after switching profiles or calling the view controller directly.
- The public brief's Inbox destination opens the owner-authenticated private brief at `https://inbox-command-centre.pyro-pete.chatgpt.site/brief/?profile=pete&locked=1&view=inbox` in the same tab.
- This private companion mirrors the current public brief, pins Pete's locked profile, and embeds the existing Inbox app on its own authenticated origin. It preserves Gmail controls, Needs Action defaults, protection/review state and the existing triage schedule. No email data or credentials enter the public repository, JSON, or public brief.
- Sofia's routes and public access stay unchanged. Pete's existing public brief remains available; the private companion does not retroactively make those public pages private.
- Keep an Open full inbox link available within the private Inbox view. Only load the email frame when Inbox is selected. Removing Pete's profile must remove any email frame.

## Protected requirements

- **5 November 2026 (Pete): one failing component never stops publication.** Every component listed below (Arsenal latest result, next fixture and league position; TV Picks; Met Office weather and extremes; each news, Sweden, AI and Arsenal Club news feed; story images) is refreshed independently by `scripts/run_refresh.py`. If a component's sources fail or its output cannot be verified, that component alone is carried forward from the last published edition, after first trying its alternative sources (BBC Sport/ESPN/Sky for results, the lightweight Met Office forecast when the extremes page fails, the previous edition's in-scope stories when a feed returns too few), and the rest of the brief publishes fresh. Carried components keep all content and safety rules (paywall, scope, content type, men's first team, no betting) and waive only their same-day freshness rule. Every carry-forward is recorded in `refreshStatus` in both profile files and in `data/refresh-status.json`, and surfaced as workflow warnings. Never invent data to fill a gap. The only remaining hard publication failures are the Around-the-world no-repeat fact rule and a missing or unreadable previous edition. Older "fail the refresh" wording below is read in this light: fail the component, carry it forward, publish the rest.

**Weather**
- Met Office only for home area, currently KT8 2LE.
- Daily weather only. No advice or best-time content.
- Visual must match wording. Rain icon only for actual rain/showers, not rain probability.
- Sunny intervals, partly cloudy, and light cloud must be distinguishable.
- Yesterday's warmest and coldest cards must use Met Office observations from England only. Never select Scotland, Wales, Northern Ireland, or another country.
- Both extreme cards must display the verified town and English county in `Town, County` form.
- Both extreme cards must always display a locally cached 1,600 × 900 image of the exact place. Source a landmark first, then a council or civic building, town centre, or another clearly identifiable exact-place view. Retain its source and credit. If no verified image can be found or cached, fail the morning refresh instead of publishing a blank card.

**Calendar**
- Real content refreshed every morning through GOOGLE_CALENDAR_ICS_URL.
- Real links, no duplication, no Soon or For you groups.
- Keep exactly two numbered Home summary filters: `Today / tomorrow` and `This month`. The first combines both days without duplicating multi-day events and is selected by default.
- Keep Calendar immediately below Weather and above Coming up on Home.
- Provide a dedicated Calendar destination with a real Monday-first month grid, previous/Today/next controls, event indicators, and a selected-day agenda. Build it exclusively from the same refreshed calendar feed; never add synthetic events.
- Keep the month view usable at mobile and Chromebook widths: compact event indicators on mobile, readable event titles on larger screens, no horizontal overflow, and visible keyboard focus.
- Both calendar summary filters use a visible cyan edge-glow on hover and keyboard focus, without moving the box.
- On Chromebook/desktop, show the two summary filters in one concise row above a natural-height event list; a short list must never stretch into a dead white slab.

**Around the world**
- Lead with one genuinely astonishing, obscure, source-verified fact each day, then show its precisely matched place image beneath it.
- Show only the `Around the world` title above the fact. Do not display the old `Rare facts · wild places` subtitle.
- Prioritise genuinely rare human stories, obscure facts, Guinness World Records, and remote geographies from different countries: extraordinary people and communities, isolated and indigenous tribes, population oddities and language records, far-away lands, unusual customs, record-breaking feats, and surprising cultural phenomena. Wild places and planet anomalies remain occasional variety, not the default.
- Keep a curated human-first queue large enough to prevent dull fallback. New-day selection must choose an unused human-first fact before any general catalogue item.
- 16 October 2026: Pete wants much wilder facts. Human-first facts marked `editorialBoost: "wild"` (extraordinary tribes and rituals, living-with-the-dead customs, Guinness and human records, extreme or bizarre settlements, wild population oddities, forbidden places and wild festivals) are always chosen before gentler crafts, music and dance traditions. Consecutive days avoid the same fact category whenever another wild fact is available. Every wild fact still needs a verified authoritative source and a place-matched Commons image of at least 2,200 × 1,000 pixels.
- Track every published fact ID in a committed permanent history. Never reuse an ID or duplicate fact text; if the catalogue is exhausted, fail the refresh instead of repeating.
- Every fact must display a useful wider location line in `place/area · country/region` form so an unfamiliar location is understandable without prior knowledge. Retire an item from future selection when Pete rejects it as dull; keep its ID only for permanent history integrity.
- Use curated, place-matched images at least 2,200 pixels wide and 1,000 pixels high. Never display a low-resolution fallback.
- On Chromebook/desktop, short fact copy may be vertically centred beside its image so the 4/8 package uses its whitespace intentionally; fact-first DOM order remains mandatory.

**TV Picks**
- (v7) Show three current, named programmes per profile. An eligible pick has released a new episode within the previous seven days or will release one within the next seven days; a new episode qualifies even when the series itself is not new.
- Refresh the selection every morning from current UK broadcast and major-streaming schedules. Relevance is a hard eligibility rule, not a scoring preference: every pick must be a dark or investigative documentary, a dark crime/thriller/mystery, `Silo` or other science fiction, a strong new Apple TV+ series or season premiere, or an allowed major-sport programme. (v7) Include at least one and no more than two dark or investigative documentaries; fail the TV component (it is carried forward) rather than publish a weaker mix. Give strong preference to crime and scandals on Netflix, BBC (BBC iPlayer, BBC One, BBC Two, BBC Three, BBC Four), and Channel 4, followed by Apple TV+, when equally strong current programmes are available. Exclude every reality programme, including misclassified Gary Barlow or celebrity-travel shows, plus nature, travel, gardening, medical, food, light crime-comedy and generic documentaries, routine enforcement factual shows, routine sport, news, talk shows, game shows, daily soaps, generic articles, and programmes without a real destination. The only sports exceptions are World Cup, UEFA Euros and Wimbledon programmes.
- Give every card the exact programme artwork supplied by the schedule source. Each card must visibly display the title and programme blurb above its channel or streaming service and availability date (positioned at the bottom of the card content). Ensure the channel or streaming service is always explicitly identified (e.g. Channel 5, Netflix, BBC One). Do not show category repeats or category badges on the cards, as the section scope already specifies the editorial mix. Never use generic streaming art, logos, screenshots, placeholders, or a fixed title allowlist.
- Prefer titles not used during the previous three refresh days without allowing that freshness preference to displace a more relevant programme. Keep source and category variety, and fail the TV component if three valid current picks cannot be produced. Keep a committed 30-day selection history so freshness is testable.

**Arsenal**
- Use an official-site-inspired Arsenal visual system: bright red `#E30613`, deep navy `#071D49`, and clean white surfaces. The section opens with a red masthead using Pete's supplied white cannon, and the nav uses that exact same silhouette. Both the latest score and nearest fixture cards share the clean white card theme with a red top border and deep navy typography, paired with the red league-position card. All content below match centre (Club news, Transfer watch, and Reporter watch) shares the exact same white/red colour format: clean white cards, deep navy headings, muted metadata, red hover glow, and a two-column desktop grid matching the News section with no emojis and no redundant 'Latest', 'TRUSTED SOURCES ONLY', or 'UNCONFIRMED' kickers. Keep it professional, high-contrast, stationary on hover, and responsive.
- Do not show a Premier League table, points total, or matches-played total. Show only Arsenal's current ordinal league position, refreshed from the live table source.
- No betting, odds, gambling promotion, or gambling information.
- Men's first team, all competitions.
- Latest completed and nearest upcoming fixtures.
- Treat Sky Sports and BBC Sport as independent authoritative sources for the nearest upcoming fixture. Check the current day plus forward month coverage so a nearer European or cup match cannot be displaced by a later Premier League-only fallback. Preserve a still-upcoming verified fixture during a partial outage, but fail publication once it expires if neither Sky nor BBC supplies a current replacement.
- The latest completed match must always show score, scorers, competition, a concise factual game summary, actual kickoff time, and stadium. If any required result field cannot be verified, fail the refresh instead of publishing an incomplete result.
- Preserve opponent, stadium, kickoff, competition, TV channel, and previous-meeting details for the upcoming fixture when available. Previous meetings must be checked across competitions and older seasons using reliable history sources, including AiScore H2H and official match reports. A missing result in one feed is not proof of no previous meeting; empty pinned metadata must never suppress the lookup. Use UK dates.
- Put Transfer watch at the bottom of the Arsenal view and always order it newest first. Its trusted list includes only official announcements or reports from Arsenal.com, BBC Sport, Sky Sports, The Guardian, or ESPN. (The Athletic/The New York Times and Reuters were removed on 28 October 2026 under the no-paywall rule; their reporters' free public X posts can still appear in Reporter watch.) Reject rumour roundups, gossip, paper talk, betting, odds, job vacancies, commercial roles, academy, and women's-team items from this trusted list. An Arsenal.com item without explicit first-team context must be corroborated by a separate approved source identifying the same player before it can appear.
- Beneath the trusted list, show a separate Reporter watch for early, speculative public X posts with publisher sources displayed cleanly (e.g. `X · Fabrizio Romano · Fri 9 Oct`), without 'Unconfirmed' labels or extra explainer text. Allow only David Ornstein, Fabrizio Romano, Charles Watts, and James Benge. Order it newest first and reject betting, gambling, women's-team, academy, U21, U18, youth, and girls' items.
- Discover allowlisted public X posts through Google News indexing so the brief does not require a paid X API, credentials, scraping proxy, or new morning-refresh secret.
- Apply the red edge-glow hover/focus treatment to every Arsenal card, including fixtures, league position, news, and transfer updates.
- Render the five Club news items with explicit lead, two-support, and two-stream roles while preserving source order and exact-image eligibility.

**News, AI, Fun, Dida**
- Keep each destination working and independent.
- Jobs and recruitment listings are excluded from every published section now that Career is removed. Do not move rejected vacancies into Fun or News.
- Enforce permanent content-type isolation: News, Sweden, AI and Arsenal Club news use `article`; Fun uses `activity`. No job listings are published.
- Use current content and real source links.
- 28 October 2026 (Pete): no article anywhere in the brief may be locked behind a paywall. `scripts/paywall.py` rejects subscription-paywalled publishers by name and domain (e.g. Financial Times, Reuters, The Times, The Telegraph, WSJ, Bloomberg, The Economist, The Information, The Athletic/New York Times, Breakingviews, Business Insider, SCMP, Dagens Nyheter, Svenska Dagbladet) and paywalled sections such as National Geographic magazine/premium pages. It applies to AI, Chinese-lab slots, Arsenal Club news, Transfer watch, Sweden, Local and UK news, the Home interest cards and new Around the world fact sources, with a final gate before publication and a mirrored gate in `js/app.js`. Encyclopedia and dictionary pages (Britannica, Wikipedia, Investopedia) are not news articles and are excluded from editorial sections. Show fewer stories rather than a paywalled one.
- (v7) Local News shows up to 12 stories from the last seven days. UK News is removed completely, including its refresh pipeline.
- Local News displays up to 12 local stories, single line each (`.tab-story.story-row`), with all top formatting (lead, support, stream grid) removed. Final display order remains strictly newest to oldest.
- Local News is restricted to East Molesey, West Molesey, Molesey, Kingston upon Thames, Hampton, Teddington, Hampton Court, Walton-on-Thames, and genuinely nearby KT8 places: Hampton Wick, Hampton Hill, Bushy Park, Thames Ditton, Long Ditton, Hinchley Wood, Esher, Hersham, Surbiton, and Sunbury-on-Thames. A headline or summary must contain an approved place or unmistakable local-landmark reference; a broad `Surrey`, `Elmbridge`, or `London` mention, the search query, or the publisher name alone is not sufficient evidence. Reject foreign or unrelated place-name matches. (v7) Only stories from the last seven days are eligible; never widen the window or the approved area to pad the section.
- Local News rejects routine sports scores, results, match reports, fixtures, tables, and round-ups. Sports coverage is allowed only for a venue or facility opening, a major change, or a significant participatory event. All "what's going on", "what's on", and "things to do" weekend listings or event roundups are excluded from Local News and appear exclusively in the Fun section. Prioritise local newspapers and publications, plus reporting on local community developments, parks, and seasonal celebrations.
- Merge Local News candidates across all configured broad, local-publication, and family-activity searches before selection. Prioritisation determines which stories make the expanded list; final display order must always remain strictly newest to oldest.
- Sofia keeps Sweden above Local News.
- Display expanded high-quality, well-framed article images in eligible sections (and up to five in Arsenal news), with no more than one image per article, but only when the exact matching publisher page supplies that image. Keep the article text-only when exact publisher provenance cannot be verified.
- Add an article media block in the browser only after its exact publisher image has loaded, decoded, and met the 1,200 × 675 minimum. A failed or slow image must leave the story text-only instead of reserving an empty dark media slab.
- AI displays the top 10 AI stories, single line each (`.tab-story.story-row`), with all top formatting removed. AI uses exact company marks or the existing code-native fallback. 15 October 2026: Pete makes Anthropic/Claude the favoured AI company. Anthropic and Claude stories are always placed at the top (tier 0, newest first, up to five), sourced from anthropic.com and Anthropic/Claude news coverage. Google, Google DeepMind, and Gemini items appear only for major announcements (new models or genuine launches/releases, at most two; tips, guides, safety write-ups, partnerships and other minor posts are excluded) and sit next (tier 1); other Western frontier labs such as OpenAI follow (tier 2); Chinese frontier labs (DeepSeek, Qwen, Moonshot) stay strictly at the bottom (tier 3). This supersedes the earlier Google-first rule. 16 October 2026: no story may appear twice in AI. Items reporting the same event (strong headline overlap, the same URL, the same named model and version, or the same company and business development such as valuation, funding, legal action, outage, layoffs or a deal within two days) are collapsed to the highest-priority one, both at refresh and in the browser. The Chinese-lab slots (up to three) are refreshed every morning from live DeepSeek, Qwen/Alibaba, Moonshot/Kimi, Zhipu/GLM, MiniMax, Baidu ERNIE, ByteDance Doubao and Tencent Hunyuan news in which that lab is the main subject, rotating one story per lab; (v7) recent live picks may be retained only while inside the seven-day news window. Hardcoded Chinese-lab stories are no longer published; show fewer rather than inventing items. Fun uses decorative activity icons; no unrelated article imagery.
<!-- Historical Career requirement, superseded 24 September 2026: - Career cards use the same cyan edge-glow as Calendar summary boxes on hover and keyboard focus, without movement. -->
<!-- Historical Career requirement, superseded 24 September 2026: - Career uses neutral light grey `#D4D8D5` for its field labels and navigation hover or keyboard focus. Do not use yellow in the Career treatment. -->
- Never use stock, topic-level, personality, search-library, Wikimedia, tab-level, generic, inferred, or guessed article-image fallbacks. This exact-relevance rule supersedes the earlier five-image minimum.
- Article images must be at least 1,200 × 675 pixels. Reject logos, icons, placeholders, low-resolution sources, duplicate sources, and near-duplicate publisher imagery.
- Do not change them as a side effect of other work.
<!-- Historical Career requirement, superseded 24 September 2026: - Both profiles use the same Career rule: show only current UK public-sector jobs with explicit AI relevance. A private-sector AI job and a public-sector role without explicit AI relevance are both ineligible. -->
<!-- Historical Career requirement, superseded 24 September 2026: - Always order Career newest first. Every card must show these seven fields in this exact order: `Job Title`, `Company`, `Description`, `Salary`, `Posted Date`, `Where it was posted`, `Location`. Use `Not stated`, `Date not stated`, or `Description not supplied by publisher` when a publisher omits a field; never infer it. -->
<!-- Historical Career requirement, superseded 24 September 2026: - Career discovery uses focused public LinkedIn searches for UK government, NHS, machine-learning, responsible-AI, AI-governance, and generative-AI vacancies. Reject duplicates, listings older than 30 days, detectable passed closing dates, inactive listings, and links that are not real HTTP(S) job pages. A last-good fallback may retain only jobs already carrying the same verified public-sector, AI-related, and seven-field contract. -->
- Reject job listings whose title names Government Digital Service but whose listed employer is a different organisation; this is treated as a mismatched aggregator duplicate.
- Dida is for a six-year-old. Use age-six development guidance, learning ideas, games, seasonal missions, and birthday activities, with a real age-appropriate source link.
- Dida has one page-level title and three independent graphite zones: Play together, Explore this season, and Parent guide. This approved September 5 update replaces the old This week, Seasonal missions, and Reference library labels. Keep bright green titles/outlines, neutral copy, and 28 px mobile / 36 px desktop zone gaps. Play together has one complete featured activity and two alternatives. Explore this season offers a season selector and real instructions; Parent guide preserves all four existing reference folds, closed by default. Preserve existing learning/game/seasonal ideas and the CDC source.
- Dida uses an original 36-activity rotation with materials, time, setting, adult role, three steps and a playful extension. Include English/Swedish, nature, making, movement and seasonal ideas. Birthday activities are year-neutral and must not infer a birth year.
- Dida includes three original full-colour clay/storybook illustrations. These are decorative artwork, not pictures of Dida. Existing supplied photographs remain protected. Pick another changes the adventure; Save favourite and We tried it persist per profile on this device, with removable stickers and accessible status feedback. Preserve disclosures during background refresh.
- Dida’s three independent zone cards use the strong Calendar cyan edge-glow on hover or when they contain keyboard focus, without movement.
- Dida photographs must be supplied by Pete and kept exactly as supplied. Never source, invent, crop, or substitute a Dida photo.

## September 5 quality and reliability improvements

- Ambiguous Kingston/Hampton headlines require an approved local publication or explicit UK-local context. Exclude foreign namesakes, expired weekend listings, duplicated local editions, standalone weather forecasts and routine results. General reporting about weather impacts may remain News. Bare “park” does not make a story a family activity; adult-only nightlife is not family-first content.
- Positive UK selection requires explicit positive evidence. Generic promising, benefit, win or reopened wording does not rescue disputes, benefit denials, boxing negotiations or closures.
<!-- Historical Career requirement, superseded 24 September 2026: - Career can use exact-vacancy primary metadata verified in `data/career-verified.json` for up to 14 days, never after a confirmed closing date. Record the evidence and preserve the publisher's actual listing-date identity. Show office choices/hybrid requirements, real employer links, and honest missing details. Do not claim a sub-one-hour commute from KT8 without verified journey evidence. -->
- (v7) TV publishes three qualifying primary picks and may retain up to 6 equally in-scope, current, programme-image-verified alternatives. Per-profile device feedback offers Already watched / Not interested and individual Restore. Hidden titles stay excluded on that device. Refill with eligible alternatives; show fewer picks honestly when none remain. Do not weaken interests or invent replacement programmes.
- Fact stock below seven emits a maintenance warning, never blocks an otherwise valid edition. The independent recovery task checks/replenishes the verified reserve toward 21. Actual exhaustion remains a hard no-repeat publication failure.
- Weather and morning writers share a non-cancelling concurrency group. Weather merges only fresh forecast fields into the latest profiles and preserves each profile's own extremes. Morning commits its actual changed files and rebases, failing on conflict rather than restoring stale copies of every JSON file.

## Morning Story target

A swipeable seven-beat story: greeting; Weather; Calendar/free time; family/local idea; viewing; important stories; closing link to full brief. Use current profile data and every protected rule. Pete still needs to choose whether it is default, optional, or inside Home.

## Required workflow

Read this file and CHANGELOG.md; inspect current code/data; bound the scope; identify requirements at risk; implement only that scope; test feature plus mobile and desktop; run QA-CHECKLIST.md; report missing, unexpected, new, conflicting, and passed items; update documentation.

If blocked, state why, what is complete, what remains, and the exact next step. Missing historical detail is never permission to remove current behaviour.
