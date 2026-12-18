# Daily Briefs QA Checklist

After every material change, report: Missing; Unexpectedly changed; Newly added; Conflicts; Passed. A pass requires code/data evidence, an automated test, or visual verification.

## Scope

- [ ] Requested scope only; unrelated sections unchanged.
- [ ] No route, view, control, field, link, colour treatment, or section disappeared.
- [ ] No duplication. Master brief and changelog updated when required.

## Profiles and responsive

- [ ] Pete and Sofia only; no Us.
- [ ] /pete/ and /sofia/ load the correct profile and data.
- [ ] Direct `profile=pete` and `profile=sofia` queries override stale local storage; locked routes hide the switch with zero occupied geometry and retain the correct Arsenal visibility.
- [ ] No utility top bar, duplicate date, compact weather text, or profile badge appears above the main date; on locked routes the main date is the first visible line.
- [ ] Mobile has no overflow, clipping, or unusable navigation.
- [ ] Chromebook/desktop has an intentional larger-screen layout.
- [ ] Responsive smoke test passes.
- [ ] Morning (05:00), afternoon (12:30) and evening (17:30) editions publish once each; the dateline names the edition only (`Evening edition`, no time, v7.12); the fact of the day and TV Picks are identical across a day's editions.
- [ ] Your day shows a precise time with temperature, condition and rain chance on hover/tap/arrow keys, and covers the whole day after later weather refreshes.
- [ ] v7.1: every destination is reachable by clicking the page (tile sheets' destination buttons) and has a visible `← Today's brief` link; the browser back button returns to the brief.
- [ ] v7.17: the menu opens as a small translucent panel aligned right under the corner button (not full-screen); hover/focus moves the glide highlight smoothly; a click outside closes it.
- [ ] v7.1: the white menu is hidden behind the corner button, opens with all destinations (no Arsenal for Sofia, no Inbox), shows each destination's colour dot on hover/focus, closes on selection and Esc, and the corner button never overlaps the date or greeting.
- [ ] The footer Fact of the day shows a high-resolution (≥2,200 × 1,000 cached) place picture framed beside the fact on desktop and above it on mobile, linked to its verified source; there is no Did you know? section.
- [ ] v7.16: after a Geography round, `Another round?` appears; Yes gives three new questions (not the next six weeks of daily ones); No minimises the tile for the rest of the day; `Play another round` reopens it.
- [ ] v7.14: Coming up shows bin, next birthday (with countdown) and festive date, no clock change; Home has no Birthday tile; the Birthday page still opens from the menu.
- [ ] v7.13: the Home Arsenal tile shows no league position; after a recent result it also shows the next fixture (any competition).
- [ ] v7.18: Local News is strictly newest first everywhere (Molesey/Hampton Court only win a place); the fact of the day is a culture, tradition, record or mind-blowing human fact unless none has a usable picture.
- [ ] v7.11: every news list (Home tiles, News, AI, Sweden, Arsenal Club news) is newest first within its groups (Claude/Anthropic first in AI).
- [ ] AI lists Anthropic/Claude stories first, newest first and contains no anthropic.com company/product pages or stock-quote pages.
- [ ] The Weather tile motion matches the written condition (rain angle matches the icon, no rain for probability alone), pauses off-screen and is absent under reduced motion.
- [ ] Refresh warnings name any Google News or publisher feed that returned nothing; no Bing source appears anywhere.
- [ ] The selected Signal Grid mark renders in the Home nav and decodes from immutable v3 favicon, Apple touch, Android, maskable, manifest, and link-preview paths.
- [ ] Supplied Coming up artwork matches recycling, general and garden waste, clocks, Halloween, and Christmas; embedded stale dates, countdowns, and fake controls are not visible.
- [ ] General-bin weeks read `General & garden waste` and `Put out both bins`, without repetitive collection wording.
- [ ] Coming up text remains wholly inside the left graphite column and does not overlap the right-side artwork.
- [ ] `prefers-reduced-motion` disables scripted smooth scrolling, navigation animation, and visible transition duration; keyboard focus retains a real outline.
- [ ] v7 Living sky: the full-page gradient follows time of day and the written Met Office condition (pre-dawn indigo, sunrise amber, overcast grey-blue, dusk warm, night near-black) and every tile picks up its tint; greeting, date and tile titles stay light and readable on every sky.
- [ ] Header shows the date and the edition name (e.g. `Morning edition`, no time), then the huge light Geist greeting (`Good morning/afternoon/evening, Pete`; v7.19: `Hi Sofia` for Sofia), then the template summary (weather + first calendar event + next Arsenal game for Pete only).
- [ ] Your day line runs 06:00–midnight: real Met Office hourly temperatures only (an honest note when absent), sunrise/sunset labels, timed calendar events as bands, wettest window hatched only from written rain/shower conditions, bin day and birthday markers, pulsing now dot.
- [ ] Home order (v7.10): header, Your day, Weather (2×2), Today (2×1), Coming up, Arsenal (Pete only), Local news (full), Geography (full), AI, Sweden (Sofia only), TV Picks (3, full), Dida, footer (fact of the day only, no refresh time since v7.24). Later order changes (v7.16 Geography above AI, v7.20 Sweden above AI, v7.21 AI last for Sofia) are in the master brief.
- [ ] Geography shows the same 3 questions for Pete and Sofia, a new set each London day; a tap reveals the right answer, an explanation and a working Wikipedia link; answers survive a reload; `python -m unittest tests.test_geo_quiz` passes. Markets and UK News do not appear.
- [ ] Bento grid: 4 columns desktop, 2 at ≤820 px, 1 at ≤560 px; frosted tiles with 24 px radius and a faint 1 px edge.
- [ ] Tapping a tile (or its title button) opens a detail sheet; Esc, the close button or the backdrop closes it and returns every moved control (calendar filters, Coming up cards, England extremes, TV feedback) to its tile.
- [ ] With `prefers-reduced-motion`, tile rise, line draw, number roll, now-dot pulse, weather motion and sheet animation are all off.

## Resilience

- [ ] `data/refresh-status.json` and `refreshStatus` in both profiles list every carried-forward component, topped-up section and failed step for today; nothing carried is older than the previous edition.
- [ ] Geography quiz (v7.26): questions are about population, wars, name changes, what countries are famous for and food; hardly any rivers, seas or lakes.
- [ ] TV Picks (v7.25): every pick is a crime/murder/scandal documentary, a police series, a new Apple TV+ series or season, or a new season of a top show; no sci-fi, sport or generic thrillers.
- [ ] A single failing component (Arsenal, TV Picks, weather, one news feed) does not stop publication; only the fact no-repeat rule or an unreadable previous edition may.

## Weather

- [ ] Met Office and KT8 2LE.
- [ ] Daily weather only; no advice or best-time content.
- [ ] Visual matches wording.
- [ ] Rain icon only for rain/showers.
- [ ] Cloud conditions remain distinguishable.
- [ ] No invented fallback data.
- [ ] Hottest and coldest cards each show a locally cached 1,600 × 900 exact-place image with a real source and credit.
- [ ] If no exact-place image can be verified and cached, the weather block is carried forward from the last edition (recorded in `refreshStatus`) instead of publishing a blank weather card.

## Calendar

- [ ] Real refreshed content and real links.
- [ ] No Soon, For you, or duplicated information.
- [ ] Exactly two numbered Home filters remain: `Today / tomorrow` and `This month`; the combined filter is selected by default and does not duplicate multi-day events.
- [ ] Calendar is immediately below Weather and above Coming up on Home.
- [ ] The dedicated Calendar destination has a Monday-first 42-cell month grid, previous/Today/next controls, event indicators, and a selected-day agenda.
- [ ] Month cells and the agenda use only events from the refreshed calendar feed; no synthetic events appear.
- [ ] Mobile uses compact event indicators, desktop shows readable event titles, keyboard focus is visible, and neither width has horizontal overflow.
- [ ] Calendar stays above Arsenal.

## Editorial hierarchy and content

- [ ] No jobs directories, job-search pages, recruitment round-ups, vacancy adverts or contractor roles appear in editorial sections or previews, including cached and fallback items. Check content rather than trusting the article label.

- [ ] Desktop Home has no dead grid row between Calendar, Around the world, and TV Picks.
- [ ] Desktop Calendar uses two summary filters in one row above a natural-height event list; short event lists do not stretch.
- [ ] News groups use lead, supporting, and compact stream tiers without changing source order.
- [ ] A text-only News lead uses the 7/5 desktop lead-and-support rail; it never reserves an empty media area.
- [ ] Desktop stream stories share one flat divided paper rail with no individual tile rounding or shadow; mobile secondary stories remain one divided feed.
- [ ] An image-verified desktop lead places media left and copy right; mobile keeps lead media above its copy.
- [ ] News and Arsenal media blocks appear only after the exact publisher image loads and decodes at 1,200 × 675 or larger; failed or slow images leave a text-only story with no empty dark slab.
- [ ] On mobile, only an image-verified lead uses full-width media; later verified images use compact thumbnails.
- [ ] There is no Around the world tile; the daily fact appears once, as the footer Fact of the day card with its matched high-resolution picture.
- [ ] Around the world imagery and all three TV Pick artworks render in full colour with no grayscale filter.
- [ ] The current fact is human-first, genuinely unusual, source-verified, unused, not retired, and drawn from the people, population, traditions, records, or music range.
- [ ] Every current and catalogue fact shows a useful `place/area · country/region` location line.
- [ ] Three unique TV Picks per profile, each tied to a new episode from the previous or next seven days; at most six alternatives.
- [ ] All three primary TV Picks are initially visible on desktop/mobile; voluntary hidden picks refill only from current eligible alternatives (keeping 1–2 documentaries), and individual Restore works.
- [ ] Every TV Pick has an exact TVMaze programme image, service/channel, availability date, real destination, and today's generated date.
- [ ] TV Picks history matches the displayed list; recent titles are avoided when enough fresh programmes exist.
- [ ] TV Picks contain no routine sport; only World Cup, UEFA Euros or Wimbledon sport is permitted.
- [ ] Every TV Pick passes a hard interest gate: dark/investigative documentary, dark crime/thriller/mystery, `Silo`/science fiction, a new Apple TV+ premiere, or an allowed major-sport programme.
- [ ] The selection contains at least one and no more than two qualifying documentaries, and carries forward the previous day's picks instead of publishing a weaker mix.
- [ ] TV Picks contain no reality programme or Gary Barlow, and no nature, travel, gardening, medical, food, light crime-comedy, routine enforcement, lifestyle, or generic documentary filler.
- [ ] Recent-title avoidance is a soft freshness preference and never displaces a stronger on-profile programme.
- [ ] BBC iPlayer, Channel 4 and Netflix receive first platform preference when equally strong current picks are available.
- [ ] Local News shows West/East Molesey and Hampton Court stories first (newest first among them), then the rest newest first.
- [ ] Every Local News story has headline or summary evidence for the approved KT8 cluster; broad Surrey, Elmbridge, or London references and foreign/unrelated namesakes are rejected. Only stories from the last seven days are eligible; the window and geography are never widened to pad the section.
- [ ] Local News shows up to 12 stories (fewer when the seven-day window is short), prioritises named local publications and family or child activities, and excludes routine sports results unless the item covers an opening, major change, or major event.
- [ ] Local, AI and Sweden contain only stories published in the last seven days, at refresh, in carried top-ups and in the browser; the UK News section is gone.
- [ ] v7.27: opening any destination hides `#view-home` (`display: none`) so the sub-page starts at the top; `#skyJump` quick-jump pills open every destination (no Arsenal for Sofia); the Weather sheet displays 7 frosted-glass forecast columns on desktop (horizontal scroll on mobile); `#tvPreferences` stays hidden when zero picks are hidden; `<meta name="theme-color">` matches `--sky-top`.
- [ ] v7.24: no "Refreshed …" text anywhere on either brief; the footer ends with the Fact of the day.
- [ ] v7.23: no menu button on either brief; every destination opens from its Home tile's sheet and has a visible way back.
- [ ] v7.22: the Geography tile shows the circling gradient edge, a progress bar per card, lettered answers and the `Mini quiz` chip counting answers; Coming up has the warm amber-to-rose tint with light text, unlike the other tiles.
- [ ] v7.21: Sofia's last Home tile is AI; the Dida picture and its frame stay inside the tile when tilted; the fact of the day shows a picture of at least 1,920 × 900 whose Commons original is at least 2,200 × 1,000.
- [ ] v7.20: Sofia's Home shows Sweden directly above AI, both full width; the Dida tile shows the canvas bubbles/glints (no CSS confetti), bubbles move away from the pointer and pop on tap, the picture tilts and shines on hover, and all of it is off under reduced motion.
- [ ] v7.19: Dida shows exactly one activity a day (Home tile, sheet and Dida page), with its picture, title and three steps; it changes the next day.
- [ ] Dida has one page-level title followed by exactly three graphite age-six zones with bright green titles and outlines.
- [ ] Birthday months use a full-width single card, two balanced half-width cards, or three equal cards on one Chromebook row.
- [ ] All offered sources and destinations are real and clickable.

## Arsenal

- [ ] The supplied cannon asset renders in the red masthead and the nav uses the exact same silhouette at mobile and Chromebook widths.
- [ ] Navy/white match hierarchy, red position card, club-news cards, and navy transfer area render at mobile and Chromebook widths.
- [ ] Five Club news cards retain source order and receive one lead, two support, and two stream roles.
- [ ] Premier League card shows only the current ordinal position; no table, points, or played total.
- [ ] No betting, odds, gambling promotion, or gambling information.
- [ ] Men's first team and all competitions.
- [ ] Trusted transfers contain no academy, youth, women's-team, job-vacancy, marketing, or commercial-role items; ambiguous Arsenal.com items have separate approved-source player corroboration.
- [ ] Latest completed and nearest upcoming fixture are correct.
- [ ] Sky's embedded match data yields the current nearest men's first-team fixture even when its visible localisation wording changes; Arsenal Women is excluded.
- [ ] BBC Sport's embedded current-day and forward-month data independently covers the nearest men's first-team fixture; a later league-only fallback cannot displace a nearer cup or European match.
- [ ] When the next fixture is missing, stale or unverified, the last verified still-current card is carried forward and recorded in `refreshStatus`; the rest of the brief still publishes.
- [ ] Latest completed match visibly includes score, scorers, competition, quick factual summary, kickoff time and stadium; if any field cannot be verified the previous verified result is carried forward (recorded in `refreshStatus`) rather than an incomplete one published or the edition blocked.
- [ ] Required upcoming fixture details and real links remain.
- [ ] No invented scores or fixtures.

## Safety and release

- [ ] Correct repo only.
- [ ] No Anthropic/OpenAI dependency or paid API requirement.
- [ ] No private calendar URL committed.
- [ ] Morning workflow and protected validations pass.
- [ ] Before today's edition (or after a failed one), Your day shows no hourly line or rain band from yesterday, only the "not in this edition yet" note.
- [ ] Home Local news, Sweden and AI tiles list exactly what the News and AI pages list; no story appears twice in AI.
- [ ] `index.html` cache tags changed for every edited CSS/JS file.
- [ ] Full refresh targets 05:00 Europe/London across GMT and BST, retries only while the edition is stale, and skips once both profiles are current.
- [ ] Live site resolves after deployment.

## Sign-off

Scope:
Evidence:
Automated checks:
Visual checks:
Missing:
Unexpected:
New:
Conflicts:
Passed:
Recommendation: pass | pass with known issues | fail

## Dida activity release

- [ ] Exactly three clear new zones, three colour illustrations, 36 source-attributed ideas, complete three-step cards and year-neutral birthdays.
- [ ] Picker changes the activity; favourites, tried stickers, restoration and profile-local storage work without opening unrelated parent folds.
- [ ] TV feedback hides the named programme, survives rerender and restores it correctly.
- [ ] Low fact stock is a warning; exhaustion still blocks repeats. Weather merge preserves latest editorial fields and independent profile extremes.

## Fun replaces Career

- [ ] Neither profile contains Career navigation, job cards or Career profile data.
- [ ] Fun is available to both profiles and lists only sourced local family activities.
- [ ] No Fun filter controls remain; only current/next-month dated events appear. Dates, location, cost, age guidance and booking links remain readable.
- [ ] Expired events are removed; unavailable sources are skipped individually and cached check dates are not renewed.
- [ ] Mobile, Chromebook and widescreen have no clipping or horizontal overflow.

## Inbox temporarily paused

- [ ] Neither profile shows an Inbox entry on mobile, Chromebook or widescreen.
- [ ] Direct Inbox opening does not redirect or create an email frame.
- [ ] Existing sections and both profile routes remain usable.
