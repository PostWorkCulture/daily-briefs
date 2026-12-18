# DESIGN.md: Daily Briefs design system

The visual and interaction reference for the Daily Briefs. Read it with `CLAUDE.md` and the master brief before any visual work, and update it (including the history at the end) in the same commit as any visual or interaction change. The master brief defines *what* must exist; this file defines *how it looks and behaves*. Implementation lives in `css/living-sky.css` and `js/living-sky.js` unless noted.

## 1. Principles

- **Living sky**: the page is a sky that matches the real time of day and the written Met Office condition at KT8 2LE. Content floats on it as frosted glass.
- **One single page**: Home is the brief. You navigate by tapping what you see (tiles → detail sheets → destination pages). The menu is a well-hidden fallback.
- **Calm, light type**: Geist; huge light greeting, quiet uppercase labels, readable body sizes.
- **Honest data**: if a value is missing the design leaves that part out or says so. Nothing is interpolated or invented (for example, no temperature curve without Met Office hourly values).
- **Motion with meaning, never required**: everything still works, and nothing animates, under `prefers-reduced-motion`.

## 2. Tokens

### Sky palettes (`PALETTES` in `js/living-sky.js` → CSS variables)

| Phase | When (sunrise/sunset computed for 51.401 N, −0.364 E) | `--sky-top` | `--sky-mid` | `--sky-bottom` | `--tile-tint` |
| --- | --- | --- | --- | --- | --- |
| `night` | before sunrise −90 min or after sunset +75 min | `#04050a` | `#0a0f1f` | `#151b30` | `rgba(120,140,210,.10)` |
| `predawn` | sunrise −90 to −15 min | `#0b0d2e` | `#231e5a` | `#4a3b7c` | `rgba(140,120,230,.12)` |
| `sunrise` | sunrise −15 to +60 min | `#26285c` | `#9a5a63` | `#f0a25a` | `rgba(255,170,100,.12)` |
| `dayGrey` | daytime, cloud/overcast/rain/fog/snow | `#3c4b5f` | `#62748a` | `#8d9db0` | `rgba(170,195,220,.12)` |
| `dayClear` | daytime, sunny / sunny intervals / partly cloudy | `#1f5596` | `#3f7fc0` | `#86b5e0` | `rgba(150,200,255,.12)` |
| `dusk` | sunset −60 to +75 min | `#1b1636` | `#5e3557` | `#d77b55` | `rgba(255,150,110,.12)` |

The condition comes from today's daily forecast (`weather.daily[today].condition`), else `weather.condition`. `html[data-sky]` and `html[data-weather]` expose the phase and kind, and `<meta name="theme-color">` updates to `--sky-top` (v7.27). The sky re-evaluates every 5 minutes. The gradient is painted on a fixed `body::before` layer (works on iOS, where `background-attachment: fixed` is ignored).

### Colour

| Token | Value | Use |
| --- | --- | --- |
| `--sky-ink` | `#f6f8fb` | Greeting, date, tile titles, primary copy on the sky |
| `--sky-soft` | `rgba(246,248,251,.72)` | Summary, secondary copy |
| `--sky-faint` | `rgba(246,248,251,.5)` | Labels, kickers, metadata |
| `--glass` | `rgba(10,14,26,.42)` | Tile base under the tint |
| `--glass-edge` | `rgba(255,255,255,.14)` | The only tile "border": a 1 px inset shadow |
| Menu ink | `#0b1020` | Menu text, close button background |
| Menu surface | white with a faint radial wash of `--sky-bottom` | Menu background |
| Destination colours | home `rgb(108,232,255)`, calendar `rgb(124,244,106)`, fun `rgb(212,216,213)`, news `rgb(140,185,255)`, arsenal `rgb(255,155,160)`, ai `rgb(235,170,255)`, dida `rgb(155,224,83)`, birthday `rgb(255,150,205)` | Menu hover/focus/active dot |

Protected component colours are unchanged inside sheets and destinations: Arsenal red/navy/white, TV gold glow `rgb(255,212,119)`, calendar and birthday edge-glow `rgb(124,244,106)`, Coming up graphite `#0b0e0c` cards with supplied artwork, Fun poster themes.

### Type

- Family: **Geist** (Google Fonts, weights 200–700) via `--sky-font`, with system-ui fallback. Applied to the whole app.
- Greeting: weight 200, `clamp(34px, 6vw, 64px)`, line-height 1.02, tracking −0.035em.
- Dateline: 14 px/500; the edition name only (`Morning edition`, `Afternoon edition`, `Evening edition`; no time since v7.12) in `--sky-faint`.
- Summary: `clamp(16px, 1.6vw, 20px)`/1.5, max 62ch.
- Tile title: 13 px/600 uppercase, tracking .12em. Kicker: 12 px.
- Big numbers (weather, league position): weight 200, tabular figures.
- Menu items: weight 300, `clamp(22px, 3vw, 34px)`, tracking −0.02em; the active item is weight 400.

### Shape and depth

Tiles have a 24 px radius, the translucent `--glass` fill with no backdrop blur (removed 30 Nov 2026: it made tiles paint in halves while scrolling), a 1 px inset edge and a soft drop shadow. Sheets have a 28 px radius (a bottom sheet with top corners only at ≤560 px). Inner chips (forecast days, fact cards) have 16–18 px radii. The menu button is a 46 px circle.

## 3. Layout

- Shell: the existing `.app-shell` widths (compact ≤1180 px on Chromebook, fluid to 1,920 px on widescreen). No side rail and no bottom bar since v7.1.
- **Bento grid** `#skyBento`: 4 columns (gap 16 px) above 820 px; 2 columns at ≤820 px; 1 column (gap 12 px) at ≤560 px. `grid-auto-flow: row dense`.
- Spans (4-column): Weather 2×2 · Today 2×1 · Arsenal 1×1 · Coming up 1×1 (2×1 when Arsenal is hidden, `.tile-pair`) · Local news full · TV Picks full · Dida full row (one activity: picture beside steps; stacked at ≤820 px) · v7.20: Sweden full (Sofia only) then AI full · Geography full (the Birthday tile was removed in v7.14). At 2 columns every 2-wide tile becomes full width; at 1 column everything is full width.
- **Home order**: header → Your day → bento (Weather, Today, Coming up, Arsenal, Local news, Geography, Sweden (Sofia), AI, TV Picks, Dida; v7.21: for Sofia AI moves to the end, after Dida; v7.20: Sweden above AI; v7.16: Geography above AI; v7.14: Birthday tile removed; v7.9, 29 Nov 2026: Coming up before Arsenal, AI above TV Picks) → footer (Fact of the day only; the refresh time was removed in v7.24).

## 4. Components

### Header (`.sky-hero`) & Quick-jump bar (`#skyJump`)
The dateline (`#briefDate` and the edition name only, e.g. `Afternoon edition`, since v7.12), then the greeting `#greeting` (Pete: `Good morning|afternoon|evening, Pete`: 05–12 morning, 12–18 afternoon, otherwise evening; Sofia: always `Hi Sofia`, v7.19), then the summary `#skySummary`, a template of `{condition}, up to {high}°.` + `First up: {event} at {time}.` / `Today: {all-day event}.` / `Nothing in the calendar today.` + (Pete only) `Arsenal host|visit {opponent}, {date} {kickoff}.`. Below `#skySummary`, `#skyJump` provides one-tap frosted pills (`Calendar`, `Fun`, `News`, `Arsenal` for Pete, `AI`, `Dida`, `Birthdays`) wrapping on desktop and scrolling horizontally without scrollbars on narrow mobile screens (v7.27). The hero uses the full width on every screen (the 58 px kept for the menu button at ≤899 px was removed on 9 Dec 2026).

### Your day (`#skyDayChart`)
Drawn at the container's **real pixel width** (re-rendered on resize, with the draw-in animation only on first render), so type and strokes stay constant on every screen.
- Height: 222 px desktop / 170 px at <560 px, plus 26 px only when today has timed calendar events. Side padding 16 px (10 px narrow); labels are clamped inside the edges.
- x axis 06:00–24:00; grid and labels every 3 h (every 6 h at <560 px). Night before sunrise and after sunset is a soft rounded gradient panel.
- Temperature: Met Office `weather.hourly` only, and only when `weather.hourlyDate` is today's London date (otherwise no line or rain band, and the note "Today’s hourly Met Office temperatures are not in this edition yet."), a Catmull-Rom white line (2.5 px) with a soft fill; the y range is padded by 1.5° (at least 4° span) so flat days stay calm. Max labelled above, min below.
- Sunrise/Sunset: yellow 3.5 px dots with `Sunrise HH:MM` (just `HH:MM` when narrow).
- **Heaviest rain**: only hours with a written rain/shower/drizzle/thunder condition whose chance is within 10 points of the day's peak (minimum 50%), contiguous around the peak. Shown as a fine 45° hatch with an `Heaviest rain` label at the top of the band.
- Calendar bands (14 px pills), bin/birthday markers and the pulsing now dot (with interpolated current temperature `.day-now-temp` when clear of max/min labels, v7.27). Multi-day timed events clamp to `06:00–24:00` relative to today's start of day.
- **Scrubber**: hover (desktop), tap (phone) or ←/→ keys show a white guide line, a dot on the curve and a white pill tooltip `HH:MM · T° · Condition · R% rain` (+ event titles; `earlier forecast` for kept past hours), in 5-minute steps; Esc, blur or tapping elsewhere hides it. Type: hours 12 px, sun 12 px, temperatures 15 px/600, tags 11 px.

### Tile (`.tile`)
A header row (`.tile-head` with a title `<button class="tile-open">` and a kicker), a face (`.tile-face`), and a hidden `.tile-detail` whose children move into the sheet on open and back on close (event listeners survive). Clicking anywhere on the tile that is not a link, button or form control opens the sheet. Bento tiles never carry margins (legacy classes such as `.calendar-priority` are neutralised), so Weather's 2×2 edges line up exactly with Today above and Arsenal/Coming up below.

| Tile | Face | Sheet |
| --- | --- | --- |
| Weather | Big rolled temperature, icon (written condition), condition, High/Low, rain chance, next 3 days; motion layer | 7-day forecast `#forecastStrip`, Yesterday in England extremes, Met Office link |
| Today | Today (up to 4) and Tomorrow (up to 3) with colour dots; past events dimmed | Month view button, two summary filters, event list |
| Arsenal (Pete) | Last result if the match was within 2 days, followed by the next fixture (`.ars-next`, 16 px gap); else the next fixture alone. Subtle crimson top rim, corner wash and `Matchday`/`Tomorrow` badge (v7.27). No league position on the tile (v7.13) | Last result (score, scorers, summary, source), next fixture (stadium, TV, last meeting, source), position, `Open match centre` |
| Coming up | Bin type, next birthday (`Name’s birthday (turning N)`), next festive date, each with a compact right-aligned countdown pill (`Today`, `Tmw`, `Nd`, v7.27), in date order | Supplied-artwork reminder cards, `Days out nearby` (Fun), `All birthdays` |
| Local news | 6 headlines (2 columns) | Up to 12, `Open News` |
| TV Picks | Exact-artwork cards (3), Hide | Picks with blurbs and links, hidden-picks restore panel |
| Coming up (surface) | v7.22: normal card (light ink) on `linear-gradient(140deg, rgba(255,190,120,.30), rgba(255,128,170,.22) 55%, rgba(190,120,255,.16))`, inset edge `rgba(255,210,170,.5)`, glow `0 12px 32px rgba(255,140,120,.20)` (v7.21 writing pad rolled back) | Unchanged sheet (bins, birthdays, festive cards) |
| Geography (Spotlight, v7.22) | 1.5 px conic gradient edge (`#6ee7b7` → `#60a5fa`) circling every 9 s via `@property --qa`; 3 px progress bar on each card (`--p` = 33/67/100%); answers lettered A–D (24 px rounded squares, blue tint); question numbers green tint; kicker `.qz-chip` `Mini quiz · n / 3` | Yesterday's answers |
| Dida | v7.19: today's one activity (`.dida-solo`): 16:9 illustration framed in the activity colour with a colour glow and the `Today's adventure` badge, beside the title (24 px desktop, 19 px mobile) and three steps with glowing numbered colour discs; picture left 1fr / text 1fr on desktop (v7.21: picture 92% of its column, 10 px margin), stacked at ≤820 px. v7.20: canvas layer `.dida-fx` (`js/dida-fx.js`) behind the whole tile: iridescent bubbles (conic thin-film rim, specular highlight, squash; pop into dashed ring + droplets), twinkling four-point glints, drifting bokeh in the activity hue; bubbles repel from the pointer, tap pops; picture tilts in 3D (v7.21: ±3°/±4°) with a pointer sheen and a 7.5 s light sweep; picture drifts 16 s | The activity card with steps, `Open Dida` |
| AI / Sweden | 4 headlines, newest first; AI always Claude/Anthropic first (stock items last in that group), then Google/DeepMind, other labs, Chinese labs, each newest first; non-article pages hidden | Up to 10, `Open AI` / `Open News` |
| Today’s Around the World Quiz (`#geoTile`, both profiles, full row) | 3 multiple-choice questions side by side (stacked at ≤820 px): numbered question, 2×2 answer buttons (44 px min). A tap locks the question: the right answer turns green, a wrong pick red, then a one-line explanation and `Wikipedia ↗` fade in. Kicker reads `3 questions a day`, then `2/3 today · 4-day streak`. After a round: `2/3 today · Another round?` + Yes (white pill) / No (glass pill); extra rounds show a `ROUND N` label; No collapses the tile to `Done for today · score` + `Play another round` | Yesterday's answers with explanations and sources |

### Detail sheet (`#skySheet`, `<dialog>`) & Unified sub-pages (v7.27)
Modal; `min(760px, 100% − 32px)` wide, ≤86 vh, centred; a bottom sheet at ≤560 px. Header with a 28 px light title and a 40 px round close button. Closes on Esc, the close button, a backdrop click, a destination button or the browser back button. Focus returns to the opener. Inside the Weather sheet, `.forecast-strip` renders 7 frosted-glass columns on desktop (horizontal scroll-snap strip at ≤680 px). Destination panels (`.tab-panel`, `.calendar-page`, `.birthday-panel`) use matching frosted glass surfaces on the Living Sky gradient while Home hides (`#view-home.sky-home.active`).

### Footer (`#skyFooter`)
**Fact of the day card** (`figure.sky-fact`): a glass card (24 px radius, same glass as tiles). On desktop it is a 7/5 grid, with the photo on the left filling its cell (`object-fit: cover`, centred, min-height 320 px) and the copy on the right, vertically centred. Copy: a 12 px uppercase `Fact of the day` label, the fact as a link to its verified source (weight 300, `clamp(18px, 1.7vw, 24px)`, line-height 1.4), and a 12 px faint place line with the photo credit. At ≤820 px the photo sits above the copy at 16:10. The picture fades in (.8 s) from scale 1.04 to 1 once it has loaded at ≥1,600 × 900, and zooms gently (1.025) on hover; otherwise the card is text-only. The source is the cached `assets/scenery/world-fact.webp` (published at ≥1,920 × 900 since 7 Dec 2026, enforced by the refresh and validator; the Commons original must still be ≥2,200 × 1,000). Nothing follows the card: the `Refreshed {time} · {date}` line was removed in v7.24.

### Weather motion (`js/sky-weather-fx.js`)
A canvas inside `.wx-motion`, behind the Weather face, sized with device-pixel-ratio scaling (capped at 2). The profile comes from the written condition only:
- **Rain**: three depth layers. Drops are gradient streaks 6–32 px long, 520–1,280 px/s, falling 0.2 rad from vertical and drifting left like the icon's drops. Front drops splash as elliptical ripples with two droplets. 4–7 glass beads trickle with pauses and faint trails. Drop counts: drizzle 120, light 130, rain/showers 200, heavy 280, thunder 300 plus a soft blue-white glow at most about once every 7 s.
- **Snow**: soft radial flakes with sway (60/100/150 for light/normal/heavy).
- **Fog**: 7 large drifting, breathing elliptical blobs. **Cloud**: 5 slow blobs near the top.
- **Sun**: a warm corner glow, 9 slowly rotating soft rays and floating dust; sunny intervals add 3 slow clouds.
Counts scale with tile area. The effect pauses off-screen (IntersectionObserver) and in hidden tabs; it never starts, and the canvas is hidden, under reduced motion.

### Hidden white menu (`#skyMenuButton` + `#primaryNav`): not shown since v7.23
- Former trigger (button hidden since v7.23; its scroll/tuck listeners still run): a 46 px frosted circle (two white lines), fixed top right (safe-area aware). While scrolling down it tucks to 78% size at 40% opacity; scrolling up, hover or focus restores it. Open, it turns into a navy circle with a white ×.
- Menu: **removed from view in v7.23** (no button). Former spec, v7.17: a compact translucent panel, `min(264px, 100vw − 28px)` wide, right-aligned 56 px below the button, 24 px radius, white at 50–74% opacity with `blur(26px) saturate(170%)`, a 1 px white inner edge and a deep soft shadow. It springs open from the button (scale .9 → 1, `cubic-bezier(.2,1.25,.3,1)`); items (17 px/400, 46 px rows) slide in from the right with a 32 ms stagger. Hover/focus: a frosted **glide** pill (`.nav-glide`) springs between rows (.55 s overshoot) and carries a soft glow in the destination colour that follows the pointer; the row eases 5 px right with slightly opened letter-spacing; the 9 px destination dot pops in with an overshoot and a coloured halo. The active row keeps its dot and weight 500. Icons hidden; Sofia's menu omits Arsenal; Inbox stays hidden.
- Behaviour: choosing a destination, Esc or a click/tap outside the panel closes it; the page behind is `inert` while open. Reduced motion: no springs, slides or glide movement.

### Back link (`.sky-back`)
`← Today's brief` frosted pill at the top of every destination page (not Home or Inbox). Destination changes push browser history (`#calendar`, `#news`, …), so the back button returns to the single page. Since 9 Dec 2026 the pill goes back to the Home history entry (each entry carries an `idx`) rather than pushing a new one.

## 5. Motion catalogue

| Motion | Spec | Reduced motion |
| --- | --- | --- |
| Tile rise | translateY 18 px → 0 and fade, .7 s, 70 ms stagger + 150 ms | off |
| Number roll | 0 → value, 900 ms ease-out cubic (`[data-roll]`) | value set immediately |
| Day line draw | stroke-dashoffset 1 → 0, 1.8 s | drawn |
| Now pulse | scale 1 → 3.2 and fade, 2.2 s infinite | hidden |
| Weather motion | canvas particles (see Weather motion); chosen from the written condition | off |
| Sheet | fade/scale .32 s; slides up on mobile | off |
| Dida | v7.20: canvas bubbles rise 16–46 px/s, live 5–14 s then pop (.35 s ring); glints twinkle; picture drift 16 s; light sweep 7.5 s; tilt follows pointer (.14 s), settles .7 s | off (canvas hidden) |
| Menu | fade .35 s; items slide 22 px with stagger; dot scale .25 s | instant |

## 6. Accessibility

- Every tile has a real title button; sheets are modal dialogs with labelled titles; focus returns to the opener.
- Keyboard focus shows a visible white outline (navy in the menu, plus an underline).
- Text on the sky stays light on dark glass; tile copy uses `--sky-ink`/`--sky-soft`. Contrast is checked by `responsive_ui_check.py`.
- Tap targets are at least 44 px (menu items 48 px tall and 96 px minimum wide).
- No essential information is conveyed by motion or colour alone.

## 7. Files

- `css/living-sky.css`: tokens, sky layer, header, Your day, bento, tiles, sheet, footer, menu, back link, motion, breakpoints.
- `js/living-sky.js`: sun times, sky phase, summary, Your day SVG, tile faces, sheets, footer fact, menu, history.
- `js/sky-weather-fx.js`: canvas weather motion.
- `js/geo-quiz.js` + `css/geo-quiz.css`: Geography quiz tile (questions from `data/geo-quiz.json`).
- `index.html`: Home markup (tiles, sheet dialog, menu button). Legacy containers keep their IDs so existing renderers still work.
- Legacy stylesheets (`signal-grid.css`, `editorial-system.css`, …) still style destination pages and components inside sheets; `living-sky.css` loads last and overrides Home, the canvas and the navigation.

## 8. Design history

- **v7.27, 18 Dec 2026**: Fixed `#view-home` staying visible behind sub-pages; added `#skyJump` quick-jump frosted pill bar; unified Weather sheet 7-day forecast into a 7-column frosted strip (scroll-snap on mobile) and sub-page containers into Living Sky glass; added Coming up countdown pills, subtle Arsenal crimson top accent/badge, `.tile` top glass highlight, `.day-now-temp` readout, dynamic `theme-color`, and hid empty `Hidden TV picks (0)`.

- **9 Dec 2026 (fixes, no spec change)**: mobile hero reclaims the menu-button padding; Your day hides yesterday's hours; the Coming up clocks card shows "Clocks go forward" in spring; the back pill returns through history; Home news tiles share the News/AI page lists.

- **v7.24, 4 Dec 2026**: footer refresh line (`.sky-refresh`) removed; the footer is just the Fact of the day.
- **v7.23, 4 Dec 2026**: burger menu button removed from both briefs (`.sky-menu-button` hidden); navigation is tiles → sheets → destinations and back links. The hidden `#primaryNav` stays in the page for internal use (`window.skyMenu`).
- **v7.22, 4 Dec 2026**: Geography becomes the Spotlight mini quiz (circling gradient edge, per-card progress bar, lettered answers, Mini quiz chip); Coming up writing pad rolled back to the normal card with a warm amber-to-rose tint and glow.
- **v7.21, 4 Dec 2026**: Coming up becomes a white ruled writing pad (blue rules, red margin, tick boxes, Caveat handwriting, pink dates); Dida picture at 92% of a half-width column with a gentler ±3°/±4° tilt; AI is the last tile for Sofia.
- **v7.20, 4 Dec 2026**: Dida motion rebuilt on canvas to Weather-rain quality (iridescent bubbles, glints, glows, pointer tilt and sheen); Sofia's Sweden is a full-width row above AI.
- **v7.19, 3 Dec 2026**: Dida shows one activity a day (picture beside title and numbered steps) instead of the four-picture mosaic; Sofia's greeting reads `Hi Sofia`.
- **v7.17, 1 Dec 2026**: menu becomes a small translucent right-aligned panel with a fluid glide highlight, pointer-following colour glow and springy dots (was a full-screen white menu).

- **v7.16, 1 Dec 2026**: Geography moves above AI; after a round an `Another round?` line with a white Yes pill and a glass No pill; No collapses the tile to a one-line bar with `Play another round`.

- **v7.14, 30 Nov 2026**: Coming up rows are bin, next birthday and festive date (clock change dropped); the Home Birthday tile is removed.

- **30 Nov 2026**: tiles and the Fact of the day card lose their backdrop blur (it caused half-painted tiles while scrolling; the glass colour is unchanged).

- **v7.13, 30 Nov 2026**: Arsenal tile drops the big league-position number; the next fixture (any competition) takes its place.

- **v7.12, 29 Nov 2026**: the dateline shows the edition name without its publish time.

- **v7.10, 29 Nov 2026**: Geography quiz tile (full row after Dida): three questions with glass answer buttons, green/red reveal and explanation.

- **v7.9, 29 Nov 2026**: Home order changed: Coming up before Arsenal, AI (and Sweden) above TV Picks.

- **v7.7, 28 Nov 2026**: edition label in the dateline; greeting reduced to max 64 px and menu items to max 34 px; Your day gains a hover/tap/keyboard time scrubber.

- **v7.6, 28 Nov 2026**: Around the world tile removed (it duplicated the footer Fact of the day); Dida takes the full row with four pictures across on desktop.

- **v7.5, 28 Nov 2026**: Dida becomes a playful four-picture mosaic with bobbing cards, drifting pictures and rising confetti; Around the world centres its fact vertically when the row is taller.

- **v7.4, 28 Nov 2026**: Your day is redrawn at real pixel size (desktop no longer scales the type and lines up), the rain hatching marks only the heaviest hours, and calendar-band space appears only when there are timed events.

- **v7.3, 28 Nov 2026**: the Fact of the day becomes a framed photo card (7/5 desktop, stacked mobile) with a guaranteed high-resolution picture; the AI tile always lists Claude/Anthropic first and hides non-article pages.

- **v7.2, 28 Nov 2026**: Did you know? removed; the footer shows the Fact of the day again. The CSS stripe weather motion (slanted against the icon) is replaced by a canvas particle system.

- **v7.1, 28 Nov 2026**: the hidden white menu replaces the Signal Grid black rail and mobile bottom bar; navigation is now by the page (sheet buttons, back links, browser history); Did you know? replaces the footer fact; the dynamic greeting is confirmed.
- **v7.0, 27 Nov 2026**: Living sky replaces the Signal Grid Home: sky gradient, Geist, Your day line, bento tiles and detail sheets.
- **v6.x, Sep–Nov 2026**: Signal Grid: near-black `#030504` canvas, graphite modules, warm-white `#F4F7F2` copy, signal-green date, a labelled black navigation rail and bottom bar, `Hey Pete` greeting at 36–68 px. Superseded on Home and in navigation by v7/v7.1; still the basis of destination-page components.
