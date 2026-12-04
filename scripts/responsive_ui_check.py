from __future__ import annotations

import json
import sys
import os
import re
from pathlib import Path
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

PORT = os.environ.get("DAILY_BRIEFS_PORT", "4173")
BASE_URL = f"http://127.0.0.1:{PORT}/?profile=pete"
LOCKED_URL = f"http://127.0.0.1:{PORT}/?profile=pete&locked=1"
VIEWPORTS = {
    "mobile": {"width": 390, "height": 844},
    "desktop": {"width": 1366, "height": 900},
    "widescreen": {"width": 1920, "height": 1080},
}
ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
ICON_PATHS = {
    "shortcut": "assets/icons/daily-brief-signal-grid-favicon-v3.ico",
    "ico": "assets/icons/daily-brief-signal-grid-favicon-v3.ico",
    "small": "assets/icons/daily-brief-signal-grid-favicon-32-v3.png",
    "large": "assets/icons/daily-brief-signal-grid-192-v3.png",
    "touch": "assets/icons/daily-brief-signal-grid-touch-v3.png",
    "manifest": "daily-brief-signal-grid-v3.webmanifest",
}
HOME_LOGO_PATH = "assets/icons/daily-brief-signal-grid-master-v3.png"
COMPANY_LOGO_PATHS = {
    "OpenAI": "assets/company-logos/openai.svg",
    "Google": "assets/company-logos/google.svg",
    "Google Gemini": "assets/company-logos/google-gemini.svg",
    "Anthropic": "assets/company-logos/anthropic.svg",
}


def check_icon_metadata_files() -> None:
    expected_root = tuple(ICON_PATHS.values())
    root_html = (ROOT / "index.html").read_text(encoding="utf-8")
    if 'class="brand hero-brand"' in root_html:
        raise AssertionError("visible Daily Briefs wordmark remains in the hero")
    if "Rare facts · wild places" in root_html:
        raise AssertionError("Around the world still shows the removed Rare facts subtitle")
    for value in expected_root:
        if value not in root_html:
            raise AssertionError(f"root icon metadata is missing {value}")
    if "searchParams.set('icon','v3')" not in root_html:
        raise AssertionError("root page does not apply the v3 bookmark cache key")
    if HOME_LOGO_PATH not in root_html:
        raise AssertionError("Home navigation does not use the selected Open Horizon mark")
    if "daily-brief-signal-grid-512-v3.png" not in root_html:
        raise AssertionError("Open Graph metadata does not use the selected Signal Grid mark")
    fallback_touch = ROOT / "apple-touch-icon.png"
    explicit_touch = ROOT / ICON_PATHS["touch"]
    if not fallback_touch.is_file() or fallback_touch.read_bytes() != explicit_touch.read_bytes():
        raise AssertionError("origin-level Apple touch fallback does not match Open Horizon")
    fallback_favicon = ROOT / "favicon.ico"
    if not fallback_favicon.is_file() or fallback_favicon.stat().st_size < 5_000:
        raise AssertionError("origin-level favicon fallback is missing or empty")

    for profile in ("pete", "sofia"):
        profile_html = (ROOT / profile / "index.html").read_text(encoding="utf-8")
        for value in expected_root:
            if f"../{value}" not in profile_html:
                raise AssertionError(f"{profile} icon metadata is missing ../{value}")
        if f"profile={profile}&locked=1&icon=v3" not in profile_html:
            raise AssertionError(f"{profile} route does not use the v3 bookmark cache key")

        profile_data = json.loads((ROOT / "data" / f"{profile}.json").read_text(encoding="utf-8"))
        sections = profile_data.get('sections') or {}
        if 'Career' in sections:
            raise AssertionError(f'{profile}: Career must be removed')
        for item in sections.get('Fun', []):
            if item.get('contentType') != 'activity' or not item.get('url','').startswith('https://'):
                raise AssertionError(f'{profile}: invalid family activity')

        local_news = (profile_data.get("sections") or {}).get("Local news") or []
        sports_topic = __import__('re').compile(
            r"\b(?:football|rugby|cricket|hockey|tennis|netball|basketball|golf|cycling|match|league|fixture|FC|RFC|CC)\b",
            __import__('re').I,
        )
        sports_result = __import__('re').compile(
            r"\b(?:score|result|match report|beat|beaten|defeat|win|won|loss|lost|draw|victory|goals?|points?|wickets?|standings|round-up)\b|\b\d+\s*[-–]\s*\d+\b",
            __import__('re').I,
        )
        sports_exception = __import__('re').compile(
            r"\b(?:open|opening|unveil|launch|new\s+(?:manager|owner|facility|venue|pitch|ground|sports centre|clubhouse|investment|rules?)|refurbish|redevelop|expansion|closure|relocat|merger|takeover|community pitch|sports centre|major event|festival|sports day|open day|fun run|marathon|regatta|get involved|sign up)\w*\b",
            __import__('re').I,
        )
        for story in local_news:
            text = " ".join(str(story.get(key) or "") for key in ("title", "summary"))
            if sports_topic.search(text) and sports_result.search(text) and not sports_exception.search(text):
                raise AssertionError(f"{profile} Local News contains a routine sports result: {story}")
        current_fact = profile_data.get("worldFact") or {}
        if current_fact.get("editorialPriority") != "human-first":
            raise AssertionError(f"{profile} current world fact is not human-first")
        tv_picks = profile_data.get("watch") or []
        allowed_tv_lanes = {"dark-documentary", "dark-scripted", "sci-fi", "apple-premiere", "major-sport"}
        # v7 (27 Nov 2026): three picks. Editions generated before v7 carried five.
        legacy_edition = all(str(pick.get("generatedDate") or "") < "2026-11-27" for pick in tv_picks)
        if len(tv_picks) != 3 and not (legacy_edition and len(tv_picks) == 5):
            raise AssertionError(f"{profile} must contain exactly three TV Picks")
        if any(pick.get("interestLane") not in allowed_tv_lanes for pick in tv_picks):
            raise AssertionError(f"{profile} TV Picks contain an item outside Pete's strict interests: {tv_picks}")
        doc_count = sum(pick.get("interestLane") == "dark-documentary" for pick in tv_picks)
        if not (1 <= doc_count <= 2 or (legacy_edition and doc_count >= 3)):
            raise AssertionError(f"{profile} TV Picks must include 1-2 documentaries (v7): {doc_count}")
        extremes = (profile_data.get("weather") or {}).get("yesterdayExtremes") or {}
        for kind in ("hot", "cold"):
            photo = ((extremes.get(kind) or {}).get("photo") or {})
            source = str(photo.get("src") or "")
            expected_prefix = f"assets/weather-extremes/{kind}.webp?v="
            if not source.startswith(expected_prefix):
                raise AssertionError(f"{profile} {kind} weather card has no local image")
            image_path = ROOT / source.split("?", 1)[0]
            if not image_path.is_file() or image_path.stat().st_size < 20_000:
                raise AssertionError(f"{profile} {kind} weather image is missing or empty")
            if not str(photo.get("page") or "").startswith("https://commons.wikimedia.org/wiki/File:"):
                raise AssertionError(f"{profile} {kind} weather image lacks a verified source")

    manifest = json.loads((ROOT / ICON_PATHS["manifest"]).read_text(encoding="utf-8"))
    manifest_icons = {item.get("src") for item in manifest.get("icons", [])}
    expected_manifest_icons = {
        "assets/icons/daily-brief-signal-grid-192-v3.png",
        "assets/icons/daily-brief-signal-grid-512-v3.png",
        "assets/icons/daily-brief-signal-grid-maskable-512-v3.png",
    }
    if manifest.get("name") != "Daily Briefs" or manifest_icons != expected_manifest_icons:
        raise AssertionError(f"bookmark manifest metadata is incorrect: {manifest}")
    if any(manifest.get(key) != "/daily-briefs/" for key in ("id", "start_url", "scope")):
        raise AssertionError(f"bookmark manifest is not scoped to the Daily Briefs project: {manifest}")
    fallback_manifest = json.loads((ROOT / "site.webmanifest").read_text(encoding="utf-8"))
    if {item.get("src") for item in fallback_manifest.get("icons", [])} != expected_manifest_icons:
        raise AssertionError("origin-level manifest fallback does not use Open Horizon")

    tabs_script = (ROOT / "js" / "tabs-dida.js").read_text(encoding="utf-8")
    for company, relative_path in COMPANY_LOGO_PATHS.items():
        logo_path = ROOT / relative_path
        if not logo_path.is_file() or logo_path.stat().st_size < 250:
            raise AssertionError(f"AI company logo is missing or empty: {company}")
        if relative_path not in tabs_script:
            raise AssertionError(f"AI company logo is not mapped by the renderer: {company}")

    reminders = (ROOT / "js" / "home-reminders.js").read_text(encoding="utf-8")
    theme = (ROOT / "css" / "light-theme.css").read_text(encoding="utf-8")
    if "theme: 'halloween'" not in reminders or ".home-reminder-card.festive.halloween{background:#ffc27a}" not in theme:
        raise AssertionError("Halloween does not have its dedicated solid pastel orange treatment")
    reminder_art = {
        "clocks-card.webp",
        "halloween-card.webp",
        "normal-bins-card.webp",
        "recycling-card.webp",
        "xmas-card.webp",
    }
    for filename in reminder_art:
        path = ROOT / "assets" / "icons" / filename
        if not path.is_file() or path.stat().st_size < 10_000:
            raise AssertionError(f"Coming up artwork is missing or empty: {filename}")
        if filename not in reminders:
            raise AssertionError(f"Coming up renderer does not reference {filename}")


def open_sheet(page, tile_selector: str) -> None:
    """v7 Living sky: rich Home content lives in a tile's detail sheet."""
    if page.evaluate("document.querySelector('#skySheet')?.open"):
        close_sheet(page)
    page.locator(f"{tile_selector} .tile-open").click()
    page.wait_for_function("document.querySelector('#skySheet')?.open === true", timeout=5000)


def open_menu(page) -> None:
    """v7.1: primary navigation is a hidden white menu behind #skyMenuButton."""
    if not page.evaluate("document.documentElement.classList.contains('menu-open')"):
        page.locator('#skyMenuButton').click()
        page.wait_for_function("document.documentElement.classList.contains('menu-open')", timeout=5000)
        page.wait_for_timeout(450)


def close_menu(page) -> None:
    if page.evaluate("document.documentElement.classList.contains('menu-open')"):
        page.locator('#skyMenuButton').click()
        page.wait_for_function("!document.documentElement.classList.contains('menu-open')", timeout=5000)
        page.wait_for_function("getComputedStyle(document.querySelector('#primaryNav')).visibility === 'hidden'", timeout=5000)
        page.mouse.move(1, 1)


def nav_click(page, target: str) -> None:
    close_sheet(page)
    open_menu(page)
    page.locator(f'#primaryNav [data-view-target="{target}"]').click()
    page.wait_for_function("!document.documentElement.classList.contains('menu-open')", timeout=5000)
    page.wait_for_function("getComputedStyle(document.querySelector('#primaryNav')).visibility === 'hidden'", timeout=5000)
    page.mouse.move(1, 1)  # do not leave the pointer resting on a card behind the menu


def close_sheet(page) -> None:
    if page.evaluate("document.querySelector('#skySheet')?.open"):
        page.locator('#skySheet [data-sheet-close]').click()
        page.wait_for_function("!document.querySelector('#skySheet')?.open", timeout=5000)


def check_profile_routes(browser) -> None:
    cases = (
        (f"http://127.0.0.1:{PORT}/pete/", "pete"),
        (f"http://127.0.0.1:{PORT}/sofia/", "sofia"),
        (f"http://127.0.0.1:{PORT}/?profile=pete&locked=1", "pete"),
        (f"http://127.0.0.1:{PORT}/?profile=sofia&locked=1", "sofia"),
    )
    for url, profile in cases:
        context = browser.new_context(viewport={"width": 390, "height": 844})
        page = context.new_page()
        page.on('pageerror', lambda error: print(f'Browser script error: {error}'))
        page.on('console', lambda message: print(f'Browser {message.type}: {message.text}') if message.type == 'error' else None)
        page.on('requestfailed', lambda request: print(f'Request failed: {request.url}: {request.failure}'))
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=15000)
            for attempt in range(2):
                try:
                    page.wait_for_function(
                        (f"/^Hi Sofia$/.test(" if profile == 'sofia' else f"/^Good (?:morning|afternoon|evening), {profile.title()}$/.test(") + f"document.querySelector('#greeting')?.textContent?.trim() || '') && "
                        f"document.querySelector('#primaryNav')?.dataset.profile === '{profile}'",
                        timeout=15000,
                    )
                    break
                except PlaywrightTimeoutError:
                    if attempt:
                        print('Profile readiness:', page.url, page.evaluate("({greeting:document.querySelector('#greeting')?.textContent,navExists:!!document.querySelector('#primaryNav'),navProfile:document.querySelector('#primaryNav')?.dataset.profile,ready:document.readyState,renderType:typeof render,viewType:typeof window.showBriefView,state:typeof state==='undefined'?null:{profile:state.profile,hasData:!!state.data},scripts:[...document.scripts].map(s=>s.src)})"))
                        raise
                    page.reload(wait_until="domcontentloaded", timeout=15000)
            route_state = page.evaluate(
                """
                () => {
                  const switcher=document.querySelector('#profileSwitch');
                  const rect=switcher ? switcher.getBoundingClientRect() : { width: 0, height: 0 };
                  const arsenal=document.querySelector('[data-view-target="arsenal"]');
                  return {
                    profile: state.profile,
                    navProfile: document.querySelector('#primaryNav')?.dataset.profile,
                    switchHidden: !switcher || switcher.hidden || getComputedStyle(switcher).display === 'none',
                    switchWidth: rect.width,
                    switchHeight: rect.height,
                    arsenalVisible: getComputedStyle(arsenal).display !== 'none'
                  };
                }
                """
            )
            if route_state["profile"] != profile or route_state["navProfile"] != profile:
                raise AssertionError(f"{url}: loaded the wrong profile identity: {route_state}")
            if "icon=v3" not in page.url:
                raise AssertionError(f"{url}: did not apply the v3 bookmark cache key")
            if not route_state["switchHidden"] or route_state["switchWidth"] or route_state["switchHeight"]:
                raise AssertionError(f"{url}: locked switch still occupies space: {route_state}")
            if route_state["arsenalVisible"] != (profile == "pete"):
                raise AssertionError(f"{url}: Arsenal visibility does not match profile: {route_state}")
            if page.locator('[data-open-inbox]').is_visible() or page.locator('[data-view-target="inbox"]').is_visible():
                raise AssertionError(f"{url}: Paused Inbox entry is visible")
            if page.locator('#view-inbox iframe').count():
                raise AssertionError(f"{url}: public brief must never embed private email")
            if profile == "sofia":
                page.evaluate("window.showBriefView('inbox')")
                if not page.locator('#view-home').is_visible():
                    raise AssertionError(f"{url}: Sofia can enter Pete's Inbox view")
        finally:
            context.close()


def check_reduced_motion(browser) -> None:
    context = browser.new_context(
        viewport={"width": 1366, "height": 900}, reduced_motion="reduce"
    )
    page = context.new_page()
    try:
        page.goto(BASE_URL, wait_until="domcontentloaded", timeout=15000)
        for attempt in range(3):
            try:
                page.locator("#greeting").wait_for(state="visible", timeout=15000)
                page.wait_for_function(
                    "/^Good (?:morning|afternoon|evening), Pete$/.test(document.querySelector('#greeting')?.textContent?.trim() || '')",
                    timeout=15000,
                )
                page.locator("#view-news .tab-story").first.wait_for(
                    state="attached", timeout=15000
                )
                break
            except PlaywrightTimeoutError:
                if attempt == 2:
                    raise
                page.reload(wait_until="domcontentloaded", timeout=15000)
        page.evaluate("window.scrollTo(0, 900)")
        page.wait_for_function("window.scrollY > 100", timeout=2000)
        nav_click(page, "news")
        page.locator("#view-news .tab-story").first.wait_for(state="visible", timeout=10000)
        page.wait_for_function("window.scrollY <= 1", timeout=2000)
        motion = page.evaluate(
            """
            () => ({
              scrollY: window.scrollY,
              navAnimation: getComputedStyle(document.querySelector('.bottom-nav'),'::before').animationName,
              cardTransition: getComputedStyle(document.querySelector('#view-news .tab-story')).transitionDuration
            })
            """
        )
        if motion["scrollY"] != 0 or motion["navAnimation"] != "none":
            raise AssertionError(f"reduced motion still animates navigation: {motion}")
        durations = [float(value.rstrip("s")) for value in motion["cardTransition"].split(", ")]
        if any(value > 0.001 for value in durations):
            raise AssertionError(f"reduced motion retains long transitions: {motion}")
    finally:
        context.close()


def check_viewport(browser, name: str) -> None:
    page = browser.new_context(viewport=VIEWPORTS[name]).new_page()
    page.set_default_timeout(10000)
    try:
        page.goto(BASE_URL, wait_until="domcontentloaded", timeout=15000)
        page.locator("#greeting").wait_for(state="visible", timeout=10000)
        greeting = page.locator("#greeting")
        if not re.fullmatch(r"Good (?:morning|afternoon|evening), Pete", greeting.inner_text().strip()):
            raise AssertionError(f"{name}: Pete greeting is not the v7 time-of-day greeting")
        # v7 Living sky: huge light greeting (supersedes the 52/68 px cap).
        max_greeting_px = 120
        greeting_size = float(greeting.evaluate("el => parseFloat(getComputedStyle(el).fontSize)"))
        if greeting_size > max_greeting_px:
            raise AssertionError(
                f"{name}: greeting is too large ({greeting_size}px > {max_greeting_px}px)"
            )
        page.evaluate("() => window.loadProfile('sofia')")
        page.wait_for_function(
            "/^Hi Sofia$/.test(document.querySelector('#greeting')?.textContent?.trim() || '')"
        )
        page.evaluate("() => window.loadProfile('pete')")
        page.wait_for_function(
            "/^Good (?:morning|afternoon|evening), Pete$/.test(document.querySelector('#greeting')?.textContent?.trim() || '')"
        )
        page.wait_for_timeout(1200)
        expected_links = {
            'link[rel="shortcut icon"]': ICON_PATHS["shortcut"],
            'link[rel="icon"][type="image/x-icon"]': ICON_PATHS["ico"],
            'link[rel="icon"][sizes="32x32"]': ICON_PATHS["small"],
            'link[rel="icon"][sizes="192x192"]': ICON_PATHS["large"],
            'link[rel="apple-touch-icon"]': ICON_PATHS["touch"],
            'link[rel="manifest"]': ICON_PATHS["manifest"],
        }
        for selector, expected_href in expected_links.items():
            link = page.locator(selector)
            if link.count() != 1 or link.get_attribute("href") != expected_href:
                raise AssertionError(
                    f"{name}: bookmark metadata {selector} does not use {expected_href}"
                )
            asset_url = page.evaluate(
                "path => new URL(path, document.baseURI).href", expected_href
            )
            response = page.request.get(asset_url)
            if not response.ok or not response.body():
                raise AssertionError(
                    f"{name}: bookmark asset did not load from {expected_href}"
                )

        decoded_icons = page.evaluate(
            """
            paths => Promise.all(paths.map(path => new Promise(resolve => {
              const image = new Image();
              image.onload = () => resolve({
                path,
                width: image.naturalWidth,
                height: image.naturalHeight,
              });
              image.onerror = () => resolve({path, width: 0, height: 0});
              image.src = path;
            })))
            """,
            [ICON_PATHS["small"], ICON_PATHS["large"], ICON_PATHS["touch"]],
        )
        expected_dimensions = {
            ICON_PATHS["small"]: (32, 32),
            ICON_PATHS["large"]: (192, 192),
            ICON_PATHS["touch"]: (180, 180),
        }
        for icon in decoded_icons:
            if (icon["width"], icon["height"]) != expected_dimensions[icon["path"]]:
                raise AssertionError(f"{name}: bookmark icon failed to decode: {icon}")
        icon_links = page.locator('link[rel="icon"]')
        if icon_links.count() < 3:
            raise AssertionError(f"{name}: expected ICO, 32px and 192px Daily Brief icons")
        if page.locator('link[rel="apple-touch-icon"][sizes="180x180"]').count() != 1:
            raise AssertionError(f"{name}: Daily Brief Apple touch icon is missing")
        if page.locator('link[rel="manifest"]').count() != 1:
            raise AssertionError(f"{name}: Daily Brief web app manifest is missing")
        home_logo = page.locator('[data-view-target="home"] .nav-home-logo')
        if home_logo.count() != 1 or home_logo.get_attribute("src") != HOME_LOGO_PATH:
            raise AssertionError(f"{name}: Home nav does not use the Open Horizon logo")
        home_logo_size = home_logo.evaluate(
            "el => ({width: el.naturalWidth, height: el.naturalHeight})"
        )
        if home_logo_size != {"width": 1024, "height": 1024}:
            raise AssertionError(f"{name}: Home nav logo failed to decode: {home_logo_size}")
        birthday_balloon = page.locator('[data-view-target="birthdays"] .nav-balloon')
        balloon_count = birthday_balloon.count()
        if balloon_count != 1:
            nav_html = page.locator('#primaryNav').evaluate('el => el.outerHTML')
            raise AssertionError(
                f"{name}: Birthdays nav does not use one balloon icon "
                f"(found {balloon_count}); nav DOM: {nav_html}"
            )
        arsenal_cannon = page.locator('[data-view-target="arsenal"] .nav-cannon')
        if arsenal_cannon.count() != 1:
            raise AssertionError(f"{name}: Arsenal nav cannon is missing")
        nav_cannon_mask = arsenal_cannon.evaluate(
            "el => getComputedStyle(el).maskImage || getComputedStyle(el).webkitMaskImage || ''"
        )
        if "arsenal-cannon-white-v1.png" not in nav_cannon_mask:
            raise AssertionError(f"{name}: Arsenal nav cannon does not use the supplied silhouette")

        nav_click(page, "news")
        page.wait_for_timeout(500)
        unsafe_story_media = page.evaluate(
            """
            () => [...document.querySelectorAll('#view-news .story-media')]
              .filter(media =>
                media.dataset.imageReady !== '1'
                || Number(media.dataset.imageWidth) < 1200
                || Number(media.dataset.imageHeight) < 675
              )
              .map(media => ({
                ready: media.dataset.imageReady || '',
                width: media.dataset.imageWidth || '',
                height: media.dataset.imageHeight || '',
                background: getComputedStyle(media).backgroundImage
              }))
            """
        )
        if unsafe_story_media:
            raise AssertionError(
                f"{name}: News contains an undecoded or undersized media slab: {unsafe_story_media}"
            )
        local_news_order = page.evaluate(
            r"""
            () => {
              const whatsOnRegex=/\b(?:what['’]?s\s+(?:going\s+)?on|what\s+is\s+(?:going\s+)?on|things\s+to\s+do)\b/i;
              const cutoff = Date.now() - 7 * 86400000;
              const expected = [...(state.data?.sections?.['Local news'] || [])]
                .filter(item => !whatsOnRegex.test(`${item.title||''} ${item.summary||''}`))
                .filter(item => (Date.parse(item.publishedAt || '') || 0) >= cutoff)
                .sort((a,b) => {
                  const home = x => /\b(?:west\s+molesey|east\s+molesey|molesey|hurst\s+(?:park|pool)|molesey\s+(?:heath|lock|boat\s+club)|apps\s+court\s+farm|imber\s+court|hampton\s+court)\b/i.test(`${x.title||''} ${x.summary||''}`) ? 0 : 1;
                  return home(a) - home(b) || (Date.parse(b.publishedAt || '') || 0) - (Date.parse(a.publishedAt || '') || 0);
                })
                .slice(0, 12)
                .sort((a,b) => (Date.parse(b.publishedAt || '') || 0) - (Date.parse(a.publishedAt || '') || 0))
                .map(item => item.title);
              const group = [...document.querySelectorAll('#newsTabGroups .tab-group')]
                .find(section => section.querySelector('h3')?.textContent.trim() === 'Local News');
              const actual = [...(group?.querySelectorAll('h4') || [])].map(node => node.textContent.trim());
              return {expected, actual};
            }
            """
        )
        if local_news_order["actual"] != local_news_order["expected"]:
            raise AssertionError(f"{name}: Local News is not newest first (after Molesey/Hampton Court selection): {local_news_order}")
        # v7: up to 12 stories from the last seven days; fewer is correct, never padded.
        if len(local_news_order["actual"]) > 12:
            raise AssertionError(f"{name}: Local News must show at most 12 stories: {len(local_news_order['actual'])}")

        news_cards = page.locator('#newsTabGroups .tab-group .tab-story.news-card')
        if news_cards.count() > 12:
            raise AssertionError(f"{name}: Local News stories must show at most 12 news cards: {news_cards.count()}")

        fire_stories = [t for t in local_news_order["actual"] if re.search(r"\b(?:fire|blaze)\b", t, re.IGNORECASE)]
        # Two fire stories are duplicates only when they cover the same place;
        # separate incidents in different towns are distinct local news.
        fire_places = (
            "Kingston", "Surbiton", "Teddington", "Molesey", "Hampton", "Esher",
            "Twickenham", "Walton", "Thames Ditton", "Long Ditton", "Hinchley Wood",
            "Hersham", "Sunbury", "Bushy Park", "Hampton Wick", "Hampton Hill",
        )
        def fire_place(title: str) -> str | None:
            for place in fire_places:
                if re.search(rf"\b{re.escape(place)}\b", title, re.IGNORECASE):
                    return place.lower()
            return None
        seen_fire_places: dict[str, str] = {}
        for title in fire_stories:
            place = fire_place(title)
            if place and place in seen_fire_places:
                raise AssertionError(
                    f"{name}: Local News contains duplicate fire stories: "
                    f"{[seen_fire_places[place], title]}"
                )
            if place:
                seen_fire_places[place] = title

        news_media_count = page.locator('#newsTabGroups .tab-group .story-media').count()
        if news_media_count < 1:
            raise AssertionError(f"{name}: Local News stories must display verified publisher pictures (found {news_media_count})")


        nav_click(page, "ai")
        ai_cards = page.locator('#view-ai .tab-story')
        ai_icons = page.locator('#view-ai .section-story-icon')
        if ai_cards.count() < 1 or ai_icons.count() != ai_cards.count():
            raise AssertionError(f"{name}: ai cards do not consistently use section icons")
        if page.locator('#view-ai .story-media').count() != 0:
            raise AssertionError(f"{name}: ai still shows article photography")
        company_icons = page.locator('#view-ai .section-story-icon-company')
        if company_icons.count() < 1:
            raise AssertionError(f"{name}: AI has no recognised company logos")
        if company_icons.count() != page.locator('#view-ai .section-company-logo').count():
            raise AssertionError(f"{name}: an AI company icon is missing its logo image")
        failed_logos = page.locator('#view-ai .section-company-logo').evaluate_all(
            "els => els.filter(el => !el.complete || !el.naturalWidth).map(el => el.src)"
        )
        if failed_logos:
            raise AssertionError(f"{name}: AI company logos failed to decode: {failed_logos}")
        ai_companies = page.locator('#view-ai .section-story-icon-company').evaluate_all(
            "els => els.map(el => el.getAttribute('data-company'))"
        )
        chinese_companies = {'DeepSeek', 'Qwen', 'Moonshot'}
        chinese_found = [c for c in ai_companies if c in chinese_companies]
        # Chinese-lab stories are optional (show fewer rather than invent); when
        # present they must sit at the bottom (checked below).
        non_chinese = [c for c in ai_companies if c not in chinese_companies]
        if ai_companies != non_chinese + chinese_found:
            raise AssertionError(f"{name}: Chinese AI providers must be at the bottom: {ai_companies}")

        nav_click(page, "fun")
        if page.locator('#view-fun .story-media').count() != 0:
            raise AssertionError(f"{name}: fun still shows article photography")
        if page.locator('#view-fun .section-story-icon').count() != 0:
            raise AssertionError(f"{name}: Fun cards must not have icons")
        if page.locator('#view-fun .fun-tag').count() != 0:
            raise AssertionError(f"{name}: Fun cards must not have tags")
        # An empty in-window Fun catalogue is an honest empty state (master brief).
        fun_published = page.evaluate("(state.data?.sections?.Fun || []).length")
        if fun_published and page.locator('#view-fun .fun-sale-card').count() < 1 and page.evaluate("(state.data?.sections?.Fun || []).some(i => i.isSale || (i.tags || []).some(t => /^sales?$/i.test(t)))"):
            raise AssertionError(f"{name}: Fun has no sale cards at top")
        if not fun_published and page.locator('#view-fun .empty').count() < 1:
            raise AssertionError(f"{name}: empty Fun section shows no honest empty state")

        nav_click(page, "home")
        home_order = page.evaluate(
            """
            () => {
              const calendar = document.querySelector('#calendarSection');
              const reminders = document.querySelector('#homeRemindersSection');
              return Boolean(calendar.compareDocumentPosition(reminders) & Node.DOCUMENT_POSITION_FOLLOWING);
            }
            """
        )
        if not home_order:
            raise AssertionError(f"{name}: Calendar is not above Coming up on Home")
        open_sheet(page, '#homeRemindersSection')
        bin_reminder_text = page.locator('#homeReminders .home-reminder-card.bin').inner_text()
        close_sheet(page)
        bin_reminder_copy = bin_reminder_text.casefold()
        recycling_week = 'recycling' in bin_reminder_copy
        valid_bin_copy = (
            'recycling collection' in bin_reminder_copy
            if recycling_week
            else 'general & garden waste' in bin_reminder_copy and 'put out both bins' in bin_reminder_copy
        )
        if not valid_bin_copy:
            raise AssertionError(f"{name}: Bin Day reminder copy is unclear: {bin_reminder_text}")
        # v7.6: Around the world tile removed; the footer Fact of the day carries the place line.
        location_text = page.locator('.sky-fact-copy small').inner_text()
        location_place, separator, location_region = location_text.partition('·')
        if not separator or not location_place.strip() or not location_region.strip():
            raise AssertionError(f"{name}: Fact location lacks wider country/region context: {location_text}")
        open_sheet(page, '#calendarSection')
        calendar_cards = page.locator('#calendarSummaryCards button')
        if calendar_cards.count() != 2:
            raise AssertionError(f"{name}: expected two Calendar summary filters")
        calendar_filter_state = page.evaluate(
            """
            () => [...document.querySelectorAll('#calendarSummaryCards button')].map(button => ({
              label: button.querySelector('span')?.textContent.trim() || '',
              range: button.dataset.quickRange || '',
              pressed: button.getAttribute('aria-pressed')
            }))
            """
        )
        if calendar_filter_state != [
            {"label": "Today / tomorrow", "range": "todayTomorrow", "pressed": "true"},
            {"label": "This month", "range": "month", "pressed": "false"},
        ]:
            raise AssertionError(f"{name}: Calendar filters are incorrect: {calendar_filter_state}")
        calendar_cards.nth(1).click()
        if calendar_cards.nth(1).get_attribute("aria-pressed") != "true":
            raise AssertionError(f"{name}: This month Calendar filter did not activate")
        calendar_cards.first.click()
        if calendar_cards.first.get_attribute("aria-pressed") != "true":
            raise AssertionError(f"{name}: Today / tomorrow Calendar filter did not reactivate")
        calendar_cards.first.hover()
        page.wait_for_timeout(250)
        calendar_shadow = calendar_cards.first.evaluate("el => getComputedStyle(el).boxShadow")
        if calendar_shadow == "none" or "124, 244, 106" not in calendar_shadow:
            raise AssertionError(f"{name}: Calendar card has no Signal Grid edge-glow hover: {calendar_shadow}")

        page.locator('[data-open-calendar]').click()
        month_grid = page.locator('#calendarMonthGrid')
        month_grid.wait_for(state="visible", timeout=10000)
        calendar_view = page.evaluate(
            """
            () => ({
              activeView: document.querySelector('.brief-view.active')?.dataset.view || '',
              activeNav: document.querySelector('#primaryNav button.active')?.dataset.viewTarget || '',
              title: document.querySelector('#calendarMonthTitle')?.textContent.trim() || '',
              weekdays: document.querySelectorAll('.calendar-weekdays span').length,
              days: document.querySelectorAll('.calendar-month-day').length,
              selectedDays: document.querySelectorAll('.calendar-month-day.selected').length,
              gridRight: document.querySelector('#calendarMonthGrid').getBoundingClientRect().right,
              titleTop: document.querySelector('#calendarMonthTitle').getBoundingClientRect().top,
              profileBottom: document.querySelector('#profileSwitch')?.getBoundingClientRect().bottom || 0,
              viewportWidth: window.innerWidth
            })
            """
        )
        if (
            calendar_view["activeView"] != "calendar"
            or calendar_view["activeNav"] != "calendar"
            or not calendar_view["title"]
            or calendar_view["weekdays"] != 7
            or calendar_view["days"] != 42
            or calendar_view["selectedDays"] != 1
            or calendar_view["gridRight"] > calendar_view["viewportWidth"] + 1
            or (calendar_view["profileBottom"] > 0 and calendar_view["titleTop"] < calendar_view["profileBottom"])
        ):
            raise AssertionError(f"{name}: dedicated month Calendar is incomplete: {calendar_view}")
        event_day = page.locator('.calendar-month-day:has(.calendar-event-chip)').first
        if event_day.count() != 1:
            raise AssertionError(f"{name}: refreshed events are missing from the month grid")
        expected_event_title = event_day.locator('.calendar-event-chip span').first.text_content().strip()
        event_day.click()
        if expected_event_title not in page.locator('#calendarDayAgenda').inner_text():
            raise AssertionError(f"{name}: selecting a calendar day does not reveal its agenda")
        page.locator('[data-calendar-month="today"]').click()
        month_before = page.locator('#calendarMonthTitle').inner_text()
        page.locator('[data-calendar-month="next"]').click()
        if page.locator('#calendarMonthTitle').inner_text() == month_before:
            raise AssertionError(f"{name}: next-month control does not change the calendar")
        page.locator('[data-calendar-month="today"]').click()
        if page.locator('#calendarMonthTitle').inner_text() != month_before:
            raise AssertionError(f"{name}: Today does not return to the current calendar month")
        nav_click(page, "home")

        sheet_for = {'#homeReminders .home-reminder-card': '#homeRemindersSection', '.uk-extreme': '#weatherPanel'}
        for selector in ('#homeReminders .home-reminder-card', '.uk-extreme'):
            if selector in sheet_for:
                open_sheet(page, sheet_for[selector])
            else:
                close_sheet(page)
            card = page.locator(selector).first
            card.hover()
            page.wait_for_timeout(250)
            # Scrolling/lazy media can move the card after the pointer arrives.
            # Reacquire it once if the pointer is no longer over the target.
            if not card.evaluate("el => el.matches(':hover')"):
                card.hover()
                page.wait_for_timeout(250)
            shadow = card.evaluate("el => getComputedStyle(el).boxShadow")
            transform = card.evaluate("el => getComputedStyle(el).transform")
            if "124, 244, 106" not in shadow or transform != "none":
                raise AssertionError(
                    f"{name}: {selector} hover does not match the visible Calendar glow or moves: "
                    f"shadow={shadow}, transform={transform}"
                )

        close_sheet(page)
        tv_cards = page.locator('#watchStrip .watch-card.artwork')
        if tv_cards.count() != 3:
            raise AssertionError(f"{name}: expected three exact-artwork TV Picks, found {tv_cards.count()}")
        for index in range(tv_cards.count()):
            card = tv_cards.nth(index)
            artwork = card.get_attribute('data-artwork') or ''
            background = card.evaluate("el => getComputedStyle(el).backgroundImage")
            if not artwork.startswith('https://static.tvmaze.com/uploads/images/original_untouched/') or 'static.tvmaze.com' not in background:
                raise AssertionError(f"{name}: TV Pick {index + 1} does not render exact programme artwork")
            text = card.inner_text().casefold()
            if not any(marker in text for marker in ('available since', 'today', 'tomorrow', 'mon ', 'tue ', 'wed ', 'thu ', 'fri ', 'sat ', 'sun ')):
                raise AssertionError(f"{name}: TV Pick {index + 1} has no availability date")
            sports = __import__('re').search(
                r'\b(?:sports?|football|soccer|premier league|champions league|fa cup|carabao cup|rugby|cricket|tennis|golf|boxing|formula\s*(?:one|1)|f1|motorsport|grand prix|athletics?|olympics?|basketball|nfl|super bowl|baseball|nhl|ice hockey|cycling|darts|snooker|horse racing|wrestling|wwe|ufc)\b',
                text,
                __import__('re').I,
            )
            allowed_sport = __import__('re').search(
                r'\b(?:world cup|uefa euro(?:s|\s*20\d{2})?|uefa european championship|wimbledon)\b',
                text,
                __import__('re').I,
            )
            if sports and not allowed_sport:
                raise AssertionError(f"{name}: routine sport appeared in TV Picks: {text}")

        tv_card = tv_cards.first
        if tv_card.count():
            tv_card.hover()
            page.wait_for_timeout(250)
            tv_shadow = tv_card.evaluate("el => getComputedStyle(el).boxShadow")
            tv_transform = tv_card.evaluate("el => getComputedStyle(el).transform")
            if "255, 212, 119" not in tv_shadow or tv_transform != "none":
                raise AssertionError(
                    f"{name}: TV hover is not a strong stationary gold glow: "
                    f"shadow={tv_shadow}, transform={tv_transform}"
                )

        first_tv_title = tv_cards.first.locator('b').inner_text()
        tv_cards.first.locator('.watch-feedback-toggle').click()
        if page.locator('#tvFeedbackTitle').inner_text() != first_tv_title:
            raise AssertionError(f"{name}: TV feedback selected the wrong programme")
        page.locator('[data-tv-reason="Not interested"]').click()
        if first_tv_title in page.locator('#watchStrip .watch-card b').all_text_contents():
            raise AssertionError(f"{name}: unwanted TV pick remained visible")
        page.evaluate("renderWatch(state.data.watch)")
        if first_tv_title in page.locator('#watchStrip .watch-card b').all_text_contents():
            raise AssertionError(f"{name}: TV feedback was lost on rerender")
        open_sheet(page, '#tvTile')
        page.locator('#tvPreferences summary').click()
        page.get_by_role('button', name=f'Restore {first_tv_title}', exact=True).click()
        if first_tv_title not in page.locator('#watchStrip .watch-card b').all_text_contents():
            raise AssertionError(f"{name}: restoring TV pick failed")
        page.locator('#tvPreferences summary').click()
        close_sheet(page)

        nav_click(page, "fun")
        page.wait_for_function("window.scrollY < 2")
        if page.locator('[data-view-target="career"]').count():
            raise AssertionError(f"{name}: Career navigation remains")
        cards = page.locator('#view-fun .fun-story')
        if cards.count() < 1 and page.evaluate("(state.data?.sections?.Fun || []).length") > 0:
            raise AssertionError(f"{name}: Fun has no activities")
        sales = page.locator('#view-fun .fun-sale-card')
        if sales.count() > 0 and cards.count() > 0:
            if sales.first.bounding_box()['y'] >= cards.first.bounding_box()['y']:
                raise AssertionError(f"{name}: Fun sale cards must precede regular activity cards")
        if cards.evaluate_all("els => els.some(el => el.querySelector('h4').getBoundingClientRect().top >= el.querySelector('dl').getBoundingClientRect().top)"):
            raise AssertionError(f"{name}: Fun title must precede practical details")
        if page.locator('[data-fun-filter], #view-fun .fun-filters').count():
            raise AssertionError(f"{name}: removed Fun filters remain")
        if page.locator('#view-fun .fun-link').count() != cards.count():
            raise AssertionError(f"{name}: Fun booking links missing")

        nav_click(page, "arsenal")
        page.locator('#nextFixtureCard.fixture-detail-card').wait_for(state="visible", timeout=10000)
        last_result = page.locator('#lastResultCard').evaluate(
            r"""
            card => {
              const label = card.querySelector(':scope > span')?.textContent.trim() || '';
              const scoreLine = card.querySelector(':scope > strong')?.textContent.trim() || '';
              const meta = card.querySelector(':scope > small')?.textContent.trim() || '';
              const scorers = card.querySelector('.match-scorers span')?.textContent.trim() || '';
              const summary = card.querySelector('.match-summary')?.textContent.trim() || '';
              return {
                label,
                scoreLine,
                metaParts: meta.split('·').map(part => part.trim()).filter(Boolean),
                scorers,
                summary,
                hasScore: /^Arsenal\s+\d+\s*[–-]\s*\d+\s+\S/.test(scoreLine)
              };
            }
            """
        )
        if not last_result["label"].startswith("Last result · ") or not last_result["label"].removeprefix("Last result · ").strip():
            raise AssertionError(f"{name}: Arsenal last result has no visible competition: {last_result}")
        if not last_result["hasScore"] or len(last_result["metaParts"]) < 3:
            raise AssertionError(f"{name}: Arsenal last result lacks score, kickoff or stadium: {last_result}")
        if not last_result["scorers"] or last_result["scorers"] == "No scorers listed":
            raise AssertionError(f"{name}: Arsenal last result has no visible scorers: {last_result}")
        if len(last_result["summary"]) < 40 or last_result["summary"] == "Match summary unavailable.":
            raise AssertionError(f"{name}: Arsenal quick game summary is missing or too thin: {last_result}")
        page.locator('#arsenalTransfers').wait_for(state="visible", timeout=10000)
        page.locator('.arsenal-rumour-head').wait_for(state="visible", timeout=10000)
        page.locator('#arsenalTransferRumours').wait_for(state="visible", timeout=10000)
        arsenal_roles = page.evaluate(
            """
            () => [...document.querySelectorAll('#arsenalNews .arsenal-news-item')].map(card => ({
              lead:card.classList.contains('arsenal-news-lead'),
              support:card.classList.contains('arsenal-news-support'),
              stream:card.classList.contains('arsenal-news-stream')
            }))
            """
        )
        for index, role in enumerate(arsenal_roles):
            expected = "lead" if index == 0 else "support" if index < 3 else "stream"
            if not role[expected] or sum(role.values()) != 1:
                raise AssertionError(f"{name}: invalid Arsenal news hierarchy at {index}: {role}")
        arsenal_hero = page.locator('.arsenal-hero')
        hero_background = arsenal_hero.evaluate("el => getComputedStyle(el).backgroundImage")
        if 'rgb(227, 6, 19)' not in hero_background:
            raise AssertionError(f"{name}: Arsenal masthead does not use the approved official-site red: {hero_background}")
        if arsenal_hero.locator('.arsenal-hero-cannon').count() != 1:
            raise AssertionError(f"{name}: Arsenal masthead cannon is missing")
        cannon_asset = page.evaluate(
            """
            () => {
              const hero = document.querySelector('.arsenal-hero-cannon');
              const nav = document.querySelector('.nav-cannon');
              const navStyle = getComputedStyle(nav);
              return {
                heroTag: hero?.tagName || '',
                heroSrc: hero?.getAttribute('src') || '',
                heroWidth: hero?.naturalWidth || 0,
                heroHeight: hero?.naturalHeight || 0,
                navMask: navStyle.maskImage || navStyle.webkitMaskImage || ''
              };
            }
            """
        )
        if (
            cannon_asset["heroTag"] != "IMG"
            or cannon_asset["heroSrc"] != "assets/icons/arsenal-cannon-white-v1.png"
            or cannon_asset["heroWidth"] < 800
            or cannon_asset["heroHeight"] < 300
            or "arsenal-cannon-white-v1.png" not in cannon_asset["navMask"]
        ):
            raise AssertionError(
                f"{name}: supplied cannon is not shared by the Arsenal masthead and nav: {cannon_asset}"
            )
        transfer_card_info = page.evaluate(
            """
            () => {
              const card = document.querySelector('.arsenal-transfer-item');
              const title = document.querySelector('.arsenal-transfer-item .story-title, .arsenal-transfer-item b');
              return {
                bg: card ? getComputedStyle(card).backgroundColor : '',
                titleColor: title ? getComputedStyle(title).color : ''
              };
            }
            """
        )
        if transfer_card_info["bg"] != "rgb(255, 255, 255)":
            raise AssertionError(f"{name}: Arsenal transfer cards do not match Club news white theme: {transfer_card_info}")
        if transfer_card_info["titleColor"] != "rgb(7, 29, 73)":
            raise AssertionError(f"{name}: Arsenal transfer titles are not navy on white: {transfer_card_info}")
        fixture_card_info = page.evaluate(
            """
            () => {
              const card = document.querySelector('#nextFixtureCard');
              const primary = document.querySelector('#nextFixtureCard .fixture-fact>b');
              const supporting = document.querySelector('#nextFixtureCard .fixture-fact>small');
              return {
                bg: card ? getComputedStyle(card).backgroundColor : '',
                primary: primary ? getComputedStyle(primary).color : '',
                supporting: supporting ? getComputedStyle(supporting).color : null
              };
            }
            """
        )
        if fixture_card_info["bg"] != "rgb(255, 255, 255)":
            raise AssertionError(
                f"{name}: Arsenal next fixture card does not match latest score white theme: {fixture_card_info}"
            )
        if fixture_card_info["primary"] != "rgb(7, 29, 73)":
            raise AssertionError(
                f"{name}: Arsenal fixture copy is not navy on white: {fixture_card_info}"
            )
        league_text = page.locator('#leagueCard').inner_text()
        if not __import__('re').search(r'\b(?:1st|2nd|3rd|(?:[4-9]|1[0-9]|20)th)\b', league_text):
            raise AssertionError(f"{name}: Arsenal current league position is missing: {league_text}")
        if __import__('re').search(r'\b(?:pts?|points?|played|matches)\b', league_text, __import__('re').I):
            raise AssertionError(f"{name}: Arsenal position card still shows table details: {league_text}")
        for selector in ('#lastResultCard', '#nextFixtureCard', '#leagueCard', '.arsenal-news-item', '.arsenal-transfer-item'):
            locator = page.locator(selector).first
            if locator.count():
                locator.hover()
                if locator.evaluate("el => getComputedStyle(el).boxShadow") == "none":
                    raise AssertionError(f"{name}: {selector} has no Arsenal red edge glow")

        open_menu(page)
        result = page.evaluate(
            """
            () => {
              const card = document.querySelector('#nextFixtureCard.fixture-detail-card');
              const cardRect = card.getBoundingClientRect();
              const nav = document.querySelector('#primaryNav');
              const navRect = nav.getBoundingClientRect();
              const navButtons = [...nav.querySelectorAll('button')]
                .map(button => ({
                  text: button.innerText.trim(),
                  target: button.dataset.viewTarget || null,
                  rect: button.getBoundingClientRect()
                }))
                .filter(item => item.rect.width > 0 && item.rect.height > 0);
              const selectors = [
                '#nextFixtureCard.fixture-detail-card > strong',
                '#nextFixtureCard .fixture-fact',
                '#nextFixtureCard .fixture-fact > span',
                '#nextFixtureCard .fixture-fact > b',
                '#nextFixtureCard .fixture-fact > small'
              ];
              const offenders = [];
              for (const selector of selectors) {
                for (const el of document.querySelectorAll(selector)) {
                  const r = el.getBoundingClientRect();
                  if (r.right > cardRect.right + 1 || r.left < cardRect.left - 1) {
                    offenders.push({selector, text: el.textContent.trim(), left: r.left, right: r.right});
                  }
                }
              }
              return {
                viewportWidth: window.innerWidth,
                pageScrollWidth: document.documentElement.scrollWidth,
                cardClientWidth: card.clientWidth,
                cardScrollWidth: card.scrollWidth,
                fixtureText: card.innerText,
                fixtureOpponent: card.querySelector(':scope > strong')?.textContent.trim() || '',
                fixtureFacts: [...card.querySelectorAll('.fixture-fact')].map(row => ({
                  label: row.querySelector(':scope > span')?.textContent.trim() || '',
                  value: row.querySelector(':scope > b')?.textContent.trim() || '',
                  supporting: row.querySelector(':scope > small')?.textContent.trim() || ''
                })),
                offenders,
                nav: {
                  top: navRect.top,
                  bottom: navRect.bottom,
                  width: navRect.width,
                  height: navRect.height,
                  buttons: navButtons.map(item => ({
                    text: item.text,
                    left: item.rect.left,
                    right: item.rect.right,
                    top: item.rect.top,
                    bottom: item.rect.bottom,
                    width: item.rect.width,
                    target: item.target
                  }))
                }
              };
            }
            """
        )

        close_menu(page)
        nav_click(page, "home")
        # Clear interaction state before checking the resting-state colour.
        # Desktop retains :hover and touch emulation can retain focus.
        page.evaluate("document.activeElement?.blur()")
        page.mouse.move(1, 1)
        page.wait_for_timeout(250)
        page.wait_for_function(
            "() => document.querySelector('.sky-fact.pic-ready .sky-fact-media img')?.naturalWidth > 0",
            timeout=5000,
        )
        failures = []
        shell_width = page.locator(".app-shell").evaluate(
            "el => el.getBoundingClientRect().width"
        )
        # v7.1: no navigation rail, so the compact Chromebook column may use up to 1180px.
        if name == "desktop" and shell_width > 1180:
            failures.append(
                f"Chromebook/desktop rail unexpectedly changed width: {shell_width}px"
            )
        if name == "widescreen" and shell_width < 1450:
            failures.append(
                f"widescreen rail does not use the available space: {shell_width}px"
            )
        open_sheet(page, '#homeRemindersSection')
        visual = page.evaluate(
            r"""
            () => {
              const htmlStyle = getComputedStyle(document.documentElement);
              const bodyStyle = getComputedStyle(document.body);
              const rgb = htmlStyle.backgroundColor.match(/\d+(?:\.\d+)?/g)?.slice(0, 3).map(Number) || [0, 0, 0];
              const fact = document.querySelector('.sky-fact-copy');
              const image = document.querySelector('.sky-fact-media');
              const greeting = document.querySelector('#greeting');
              const date = document.querySelector('#briefDate');
              const nav = document.querySelector('#primaryNav');
              const buttons = [...nav.querySelectorAll('button')];
              const reminderCards = [...document.querySelectorAll('#homeReminders .home-reminder-card')];
              const weatherCards = [...document.querySelectorAll('#yesterdayExtremes .uk-extreme')];
              const parseRgb = value => value.match(/\d+(?:\.\d+)?/g)?.slice(0,3).map(Number) || [0,0,0];
              const luminance = values => {
                const rgbValues = values.map(value => value / 255).map(
                  value => value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4
                );
                return 0.2126 * rgbValues[0] + 0.7152 * rgbValues[1] + 0.0722 * rgbValues[2];
              };
              const contrast = (left, right) => {
                const values = [luminance(left), luminance(right)].sort((a, b) => b - a);
                return (values[0] + 0.05) / (values[1] + 0.05);
              };
              const canvasTitleSelectors = [
                '#greeting',
                '#calendarSection .tile-head h2',
                '#tvTile .tile-head h2',
                '#view-news > .tab-panel > .section-head h2',
                '#view-news .tab-group > h3',
                '#view-ai .section-head h2',
                '#view-fun .section-head h2',
                '#view-dida > .tab-panel > .section-head h2',
                '#view-calendar .calendar-page-head h2',
                '.birthday-panel .section-head h2',
                '.occasion-month h3'
              ];
              const canvasTitles = canvasTitleSelectors
                .map(selector => document.querySelector(selector))
                .filter(Boolean);
              return {
                bodyRgb: rgb,
                bodyBackgroundImage: bodyStyle.backgroundImage,
                skyLayer: getComputedStyle(document.body, '::before').backgroundImage,
                skyPhase: document.documentElement.dataset.sky || '',
                bodyBackgroundColor: bodyStyle.backgroundColor,
                factAndImage: Boolean(fact && image),
                factText: document.querySelector('.sky-fact-copy a')?.textContent?.trim() || '',
                factHref: fact?.querySelector('a')?.getAttribute('href') || '',
                factLabel: document.querySelector('.sky-fact-copy span')?.textContent?.trim() || '',
                weatherCards: weatherCards.map(card => ({
                  classes: card.className,
                  backgroundImage: getComputedStyle(card.querySelector('.uk-extreme-photo')).backgroundImage,
                  sourceHref: card.querySelector('.uk-extreme-photo-credit a')?.href || '',
                  text: card.textContent.trim()
                })),
                greetingMarginTop: parseFloat(getComputedStyle(greeting).marginTop),
                greetingColour: getComputedStyle(greeting).color,
                dateColour: getComputedStyle(date).color,
                canvasTitleColours: canvasTitles.map(node => getComputedStyle(node).color),
                canvasTitleContrasts: canvasTitles.map(node => contrast(parseRgb(getComputedStyle(node).color), rgb)),
                weatherTitleColour: getComputedStyle(document.querySelector('#weatherPanel .tile-head h2 .tile-open')).color,
                sceneryImageFilter: getComputedStyle(document.querySelector('.sky-fact-media img')).filter,
                sceneryImageVisible: !!document.querySelector('.sky-fact.pic-ready'),
                sceneryImageNaturalWidth: document.querySelector('.sky-fact-media img')?.naturalWidth || 0,
                sceneryImageQuality: document.querySelector('.sky-fact')?.className || '',
                tvArtworkFilters: [...document.querySelectorAll('#watchStrip .watch-card.artwork')]
                  .map(card => getComputedStyle(card).filter),
                heroBrandCount: document.querySelectorAll('.hero .hero-brand').length,
                topbarCount: document.querySelectorAll('.topbar, #topbarDate, #topbarWeather, #profileAvatar').length,
                dateTop: date.getBoundingClientRect().top,
                navBackgroundColour: getComputedStyle(nav).backgroundColor,
                navBackgroundImage: getComputedStyle(nav).backgroundImage,
                navHidden: getComputedStyle(nav).visibility === 'hidden',
                navDefaultColours: buttons.map(button => getComputedStyle(button).color),
                mainCopyColours: [
                  '.section-kicker',
                  '.forecast-day small',
                  '.calendar-row p',
                  '.sky-fact-copy a'
                ].map(selector => ({
                  selector,
                  colour: document.querySelector(selector)
                    ? getComputedStyle(document.querySelector(selector)).color
                    : null
                })),
                reminderCards: reminderCards.map(card => ({
                  classes: card.className,
                  text: card.textContent.trim(),
                  backgroundImage: getComputedStyle(card).backgroundImage,
                  backgroundColour: getComputedStyle(card).backgroundColor,
                  top: card.getBoundingClientRect().top,
                  left: card.getBoundingClientRect().left,
                  right: card.getBoundingClientRect().right,
                  height: card.getBoundingClientRect().height,
                  clientWidth: card.clientWidth,
                  scrollWidth: card.scrollWidth,
                  copyRight: card.querySelector('.home-reminder-copy')?.getBoundingClientRect().right || null,
                  artwork: [...card.querySelectorAll('.home-reminder-art')].map(image => ({
                    src: image.getAttribute('src'),
                    naturalWidth: image.naturalWidth,
                    naturalHeight: image.naturalHeight,
                    left: image.getBoundingClientRect().left,
                    width: image.getBoundingClientRect().width,
                    height: image.getBoundingClientRect().height
                  })),
                  textColours: [...card.querySelectorAll('.home-reminder-top,strong,b,small')]
                    .map(node => getComputedStyle(node).color)
                })),
                navAfter: getComputedStyle(nav, '::after').content,
                buttonAfter: buttons.map(button => getComputedStyle(button, '::after').content),
                navText: nav.textContent
              };
            }
            """
        )
        # v7 Living sky supersedes the Signal Grid black canvas.
        if "linear-gradient" not in visual["skyLayer"]:
            failures.append(f"Living sky gradient is missing: {visual['skyLayer']}")
        if visual["skyPhase"] not in {"night", "predawn", "sunrise", "dayGrey", "dayClear", "dusk"}:
            failures.append(f"Living sky phase is not set: {visual['skyPhase']}")
        if visual["topbarCount"] != 0:
            failures.append("duplicate topbar date, weather or profile text remains")
        if visual["dateTop"] > 48:
            failures.append(f"main date is not the first compact line: top={visual['dateTop']}")
        if not visual["factAndImage"]:
            failures.append("Fact of the day card lacks its text or picture")
        if not visual["factText"] or visual["factText"].startswith("Loading"):
            failures.append("daily world fact did not render")
        if not visual["factHref"].startswith("https://"):
            failures.append("daily world fact has no verified source link")
        if visual["factLabel"] != "Fact of the day":
            failures.append(f"fact lead label changed: {visual['factLabel']}")
        if len(visual["weatherCards"]) != 2:
            failures.append(f"hottest and coldest weather image cards are not both present: {visual['weatherCards']}")
        for card in visual["weatherCards"]:
            if "no-photo" in card["classes"].split():
                failures.append(f"weather card fell back to a blank image: {card}")
            if "assets/weather-extremes/" not in card["backgroundImage"]:
                failures.append(f"weather card does not use its cached exact-place image: {card}")
            if not card["sourceHref"].startswith("https://commons.wikimedia.org/wiki/File:"):
                failures.append(f"weather card image credit is not linked to its source: {card}")

        if visual["heroBrandCount"] != 0:
            failures.append("visible Daily Briefs wordmark remains")
        approved_ink = "rgb(244, 247, 242)"
        sky_ink = "rgb(246, 248, 251)"
        approved_muted_ink = "rgb(168, 176, 169)"
        approved_copy_colours = {approved_ink, approved_muted_ink, sky_ink, "rgba(246, 248, 251, 0.5)", "rgba(246, 248, 251, 0.72)"}
        if visual["greetingColour"] != sky_ink or visual["dateColour"] != sky_ink:
            failures.append(
                f"greeting or date does not use the Living sky ink: {visual['greetingColour']} / {visual['dateColour']}"
            )
        if any(colour not in {approved_ink, sky_ink} for colour in visual["canvasTitleColours"]):
            failures.append(f"titles on the black canvas do not use the approved light ink: {visual['canvasTitleColours']}")
        # v7.21: Coming up is a white writing pad (dark ink, pink dates, handwriting).
        pad = page.evaluate(
            """() => {
              const t = document.querySelector('#homeRemindersSection');
              const b = t?.querySelector('.sky-coming b'), d = t?.querySelector('.sky-coming span');
              return t && b ? {bg: getComputedStyle(t).backgroundColor, item: getComputedStyle(b).color,
                font: getComputedStyle(b).fontFamily, date: d ? getComputedStyle(d).color : ''} : null;
            }"""
        )
        if pad and (pad["bg"] != "rgb(255, 254, 250)" or "Caveat" not in pad["font"] or pad["date"] != "rgb(224, 80, 143)"):
            failures.append(f"Coming up is not the white writing pad with pink dates: {pad}")
        if any(ratio < 4.5 for ratio in visual["canvasTitleContrasts"]):
            failures.append(f"titles on the black canvas fall below 4.5:1 contrast: {visual['canvasTitleContrasts']}")
        if visual["weatherTitleColour"] not in {approved_ink, sky_ink}:
            failures.append(f"Weather title is not readable on its dark card: {visual['weatherTitleColour']}")
        if visual["sceneryImageFilter"] != "none" or any(value != "none" for value in visual["tvArtworkFilters"]):
            failures.append(
                "Around the world or TV Picks artwork is not rendered in full colour: "
                f"scenery={visual['sceneryImageFilter']}, tv={visual['tvArtworkFilters']}"
            )
        if not visual.get("sceneryImageVisible") or visual.get("sceneryImageNaturalWidth", 0) <= 0:
            failures.append(
                "Around the world scenery image is not visible or not loaded: "
                f"visible={visual.get('sceneryImageVisible')}, width={visual.get('sceneryImageNaturalWidth')}, "
                f"quality={visual.get('sceneryImageQuality')}"
            )
        if "radial-gradient" not in visual["navBackgroundImage"] or not visual["navHidden"]:
            failures.append(f"menu is not the hidden white menu: {visual['navBackgroundImage']} hidden={visual['navHidden']}")
        if any(colour != "rgb(11, 16, 32)" for colour in visual["navDefaultColours"]):
            failures.append(f"menu text is not dark ink on white: {visual['navDefaultColours']}")
        wrong_main_copy = [
            item for item in visual["mainCopyColours"]
            if item["colour"] is not None and item["colour"] not in approved_copy_colours
        ]
        if wrong_main_copy:
            failures.append(f"main copy is outside the approved Signal Grid ink palette: {wrong_main_copy}")
        if len(visual["reminderCards"]) < 4:
            failures.append(f"Coming up cards are missing: {visual['reminderCards']}")
        expected_reminder_colours = {
            "bin": "rgb(11, 14, 12)",
            "clocks": "rgb(11, 14, 12)",
            "new-year": "rgb(11, 14, 12)",
            "midsummer": "rgb(11, 14, 12)",
            "halloween": "rgb(11, 14, 12)",
            "bonfire": "rgb(11, 14, 12)",
            "christmas": "rgb(11, 14, 12)",
            "birthday": "rgb(11, 14, 12)",
        }
        for required_theme in ("bin", "clocks", "birthday"):
            if not any(required_theme in card["classes"].split() for card in visual["reminderCards"]):
                failures.append(f"Coming up {required_theme} card is missing: {visual['reminderCards']}")
        for card in visual["reminderCards"]:
            classes = card["classes"].split()
            expected_art = None
            if "bin" in classes:
                expected_art = "recycling-card.webp" if "recycling" in card["text"].lower() else "normal-bins-card.webp"
            elif "clocks" in classes:
                expected_art = "clocks-card.webp"
            elif "halloween" in classes:
                expected_art = "halloween-card.webp"
            elif "christmas" in classes:
                expected_art = "xmas-card.webp"
            if expected_art:
                if len(card["artwork"]) != 1 or not card["artwork"][0]["src"].endswith(expected_art):
                    failures.append(f"Coming up {expected_art} artwork is not mapped correctly: {card}")
                elif (
                    card["artwork"][0]["naturalWidth"] < 500
                    or card["artwork"][0]["naturalHeight"] < 600
                    or abs(card["artwork"][0]["height"] - card["height"]) > 3
                ):
                    failures.append(f"Coming up {expected_art} artwork did not load or fill its card: {card}")
                elif card["copyRight"] > card["artwork"][0]["left"] + 1:
                    failures.append(f"Coming up text overlaps {expected_art} artwork: {card}")
            elif card["artwork"]:
                failures.append(f"Coming up card has unexpected artwork: {card}")
            if expected_art and card["scrollWidth"] > card["clientWidth"] + 1:
                failures.append(f"Coming up artwork causes horizontal overflow: {card}")
        festive_cards = [card for card in visual["reminderCards"] if "festive" in card["classes"].split()]
        if len(festive_cards) != 1:
            failures.append(f"Coming up festive card is missing or duplicated: {visual['reminderCards']}")
        for theme, expected_colour in expected_reminder_colours.items():
            matching = [card for card in visual["reminderCards"] if theme in card["classes"].split()]
            if not matching:
                continue
            if len(matching) != 1:
                failures.append(f"Coming up {theme} card is duplicated: {visual['reminderCards']}")
                continue
            card = matching[0]
            if card["backgroundImage"] != "none" or card["backgroundColour"] != expected_colour:
                failures.append(f"Coming up {theme} card is not on its dark Signal Grid surface {expected_colour}: {card}")
            if any(colour not in {approved_ink, sky_ink} for colour in card["textColours"]):
                failures.append(f"Coming up {theme} text does not use the approved light ink: {card}")
        reminder_tops = {round(card["top"]) for card in visual["reminderCards"]}
        if name != "mobile":
            if len(reminder_tops) != 1:
                failures.append(f"Coming up cards do not fit on one Chromebook row: {visual['reminderCards']}")
            if any(card["height"] > 150 for card in visual["reminderCards"]):
                failures.append(f"Coming up cards remain too tall for the compact row: {visual['reminderCards']}")
        elif len(reminder_tops) != len(visual["reminderCards"]):
            failures.append(f"Coming up cards overlap on mobile: {visual['reminderCards']}")
        close_sheet(page)
        if visual["navAfter"] not in {"none", '""'}:
            failures.append(f"navigation star layer remains: {visual['navAfter']}")
        if any(content not in {"none", '""'} for content in visual["buttonAfter"]):
            failures.append(f"navigation button sparkle remains: {visual['buttonAfter']}")
        if any(mark in visual["navText"] for mark in ("✦", "★", "☆", "✨")):
            failures.append("navigation still contains a star or sparkle glyph")

        expected_nav_hover_colours = {
            "home": "rgb(108, 232, 255)",
            "calendar": "rgb(124, 244, 106)",
            "news": "rgb(140, 185, 255)",
            "arsenal": "rgb(255, 155, 160)",
            "ai": "rgb(235, 170, 255)",
            "fun": "rgb(212, 216, 213)",
            "dida": "rgb(155, 224, 83)",
            "birthdays": "rgb(255, 150, 205)",
        }
        # v7.1: each destination keeps its colour as the menu's hover/focus dot.
        open_menu(page)
        for target, expected_colour in expected_nav_hover_colours.items():
            nav_button = page.locator(f'#primaryNav [data-view-target="{target}"]')
            nav_button.hover()
            dot = {}
            for _settle in range(12):
                dot = nav_button.evaluate("el => ({colour: getComputedStyle(el, '::before').backgroundColor, transform: getComputedStyle(el, '::before').transform})")
                if dot["colour"] == expected_colour and dot["transform"] in ("none", "matrix(1, 0, 0, 1, 0, 0)"):
                    break
                page.wait_for_timeout(100)
            if dot.get("colour") != expected_colour or dot.get("transform") not in ("none", "matrix(1, 0, 0, 1, 0, 0)"):
                failures.append(f"{target} menu colour does not appear on hover: {dot} != {expected_colour}")
        close_menu(page)

        if result["pageScrollWidth"] > result["viewportWidth"] + 1:
            failures.append(
                f"page horizontal overflow: {result['pageScrollWidth']} > {result['viewportWidth']}"
            )
        if result["cardScrollWidth"] > result["cardClientWidth"] + 1:
            failures.append(
                f"next fixture card overflow: {result['cardScrollWidth']} > {result['cardClientWidth']}"
            )
        if result["offenders"]:
            failures.append(f"fixture descendants escape card: {result['offenders']}")
        fixture_facts = {
            row["label"]: row["value"] for row in result["fixtureFacts"]
        }
        required_fixture_labels = (
            "Stadium",
            "Actual kick-off",
            "Competition",
            "TV channel",
            "Score last time they played",
        )
        if (
            not result["fixtureOpponent"]
            or result["fixtureOpponent"] == "Opponent TBC"
            or any(not fixture_facts.get(label) for label in required_fixture_labels)
        ):
            failures.append(
                f"upcoming Arsenal fixture is stale or incomplete: {result['fixtureText']}"
            )

        if page.locator(".nav-brand").count():
            failures.append("unrequested navigation branding remains")

        nav = result["nav"]
        buttons = nav["buttons"]
        expected_nav_targets = [
            "home",
            "calendar",
            "fun",
            "news",
            "arsenal",
            "ai",
            "dida",
            "birthdays",
        ]
        actual_nav_targets = [button["target"] for button in buttons]
        if actual_nav_targets != expected_nav_targets:
            failures.append(
                f"Pete nav targets changed: {actual_nav_targets} != {expected_nav_targets}"
            )
        if any(button["width"] < 44 for button in buttons):
            failures.append(f"nav buttons squeezed below 44px: {buttons}")
        # v7.1: the open menu is one vertical column of destinations on every viewport.
        if len({round(button["left"]) for button in buttons}) != 1:
            failures.append(f"menu is not a single vertical column: {buttons}")
        if len({round(button["top"]) for button in buttons}) != len(buttons):
            failures.append(f"menu destinations overlap vertically: {buttons}")
        if any(button["bottom"] > nav["bottom"] + 1 for button in buttons) and nav["height"] < 300:
            failures.append(f"menu destination spills outside the menu: {buttons}")
        for target_name in ("calendar", "news", "dida", "birthdays", "fun", "home"):
            nav_click(page, target_name)
            page.wait_for_timeout(60)
            menu_state = page.evaluate(
                """
                () => {
                  const b = document.querySelector('#skyMenuButton').getBoundingClientRect();
                  const nav = getComputedStyle(document.querySelector('#primaryNav'));
                  return {active: document.querySelector('.brief-view.active')?.dataset.view, hidden: nav.visibility === 'hidden',
                          buttonTop: b.top, buttonWidth: b.width, viewportHeight: innerHeight};
                }
                """
            )
            if (
                menu_state["active"] != target_name
                or not menu_state["hidden"]
                or menu_state["buttonTop"] < 0
                or menu_state["buttonWidth"] < 44
            ):
                failures.append(f"hidden menu did not navigate and tuck away after {target_name}: {menu_state}")
            if target_name != "home" and not page.locator(f'#view-{target_name} .sky-back').is_visible():
                failures.append(f"{target_name} has no visible way back to the single page")

        for profile in ("pete", "sofia"):
            page.evaluate(f"() => window.loadProfile('{profile}')")
            page.wait_for_function(
                (f"/^Hi Sofia$/.test(" if profile == 'sofia' else f"/^Good (?:morning|afternoon|evening), {profile.title()}$/.test(") + f"document.querySelector('#greeting')?.textContent?.trim() || '')"
            )
            nav_click(page, "news")
            news_groups = page.evaluate(
                """
                () => [...document.querySelectorAll('#newsTabGroups .tab-group')].map(group => ({
                  title: group.querySelector('h3')?.textContent.trim() || '',
                  top: group.getBoundingClientRect().top,
                  bottom: group.getBoundingClientRect().bottom
                }))
                """
            )
            news_titles = [group["title"] for group in news_groups]
            news_copy_colours = page.evaluate(
                """
                () => [...document.querySelectorAll('#newsTabGroups .tab-story h4,#newsTabGroups .tab-story p,#newsTabGroups .tab-story .meta')]
                  .map(node => getComputedStyle(node).color)
                """
            )
            if any(colour not in approved_copy_colours for colour in news_copy_colours):
                failures.append(f"{profile} News copy is outside the approved Signal Grid ink palette: {news_copy_colours}")
            news_card = page.locator('#newsTabGroups .tab-story').first
            for _attempt in range(4):
                news_card.scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                news_card.hover()
                page.wait_for_timeout(250)
                if news_card.evaluate("el => el.matches(':hover')"):
                    break
            news_shadow = news_card.evaluate("el => getComputedStyle(el).boxShadow")
            news_transform = news_card.evaluate("el => getComputedStyle(el).transform")
            if "124, 244, 106" not in news_shadow or news_transform != "none":
                failures.append(
                    f"{profile} News hover does not match the visible Calendar glow or moves: "
                    f"shadow={news_shadow}, transform={news_transform}"
                )
            if "Local News" not in news_titles:
                failures.append(f"{profile} News is missing Local News: {news_titles}")
            if "UK News" in news_titles:
                failures.append(f"{profile} UK News must be removed completely: {news_titles}")
            nav_click(page, "birthdays")
            page.locator('.birthday-card').first.wait_for(state="visible", timeout=10000)
            birthday = page.evaluate(
                r"""
                () => {
                  const parseRgb = value => value.match(/\d+(?:\.\d+)?/g)?.slice(0,3).map(Number) || [0,0,0];
                  const stops = value => [...value.matchAll(/rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)/g)]
                    .map(match => match.slice(1,4).map(Number));
                  const luminance = rgb => {
                    const values = rgb.map(value => value / 255).map(
                      value => value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4
                    );
                    return 0.2126 * values[0] + 0.7152 * values[1] + 0.0722 * values[2];
                  };
                  const contrast = (a, b) => {
                    const values = [luminance(a), luminance(b)].sort((x, y) => y - x);
                    return (values[0] + 0.05) / (values[1] + 0.05);
                  };
                  const lineCount = node => {
                    if (!node) return 0;
                    const style = getComputedStyle(node);
                    const parsedLineHeight = parseFloat(style.lineHeight);
                    const fallbackLineHeight = parseFloat(style.fontSize) * 1.2;
                    const lineHeight = Number.isFinite(parsedLineHeight) ? parsedLineHeight : fallbackLineHeight;
                    return Math.round(node.getBoundingClientRect().height / lineHeight);
                  };
                  const inspect = card => {
                    const backgroundStops = stops(getComputedStyle(card).backgroundImage);
                    const backgroundColour = parseRgb(getComputedStyle(card).backgroundColor);
                    const surfaces = backgroundStops.length ? backgroundStops : [backgroundColour];
                    const textNodes = [card.querySelector('strong'), card.querySelector('small'), card.querySelector('b')].filter(Boolean);
                    const ratios = textNodes.flatMap(node => surfaces.map(stop => contrast(parseRgb(getComputedStyle(node).color), stop)));
                    return {
                      backgroundStops,
                      backgroundColour,
                      minimumContrast: ratios.length ? Math.min(...ratios) : 0,
                      nameLines: lineCount(card.querySelector('strong')),
                      detailLines: lineCount(card.querySelector('small'))
                    };
                  };
                  const cards = [...document.querySelectorAll('.birthday-card')];
                  const homeCard = document.querySelector('.home-reminder-card.birthday');
                  return {
                    cards: cards.map(inspect),
                    homeCard: homeCard ? inspect(homeCard) : null,
                    title: document.querySelector('.birthday-panel .section-head h2')?.textContent.trim() || '',
                    kickerCount: document.querySelectorAll('.birthday-panel .section-head .section-kicker').length,
                    navLabel: document.querySelector('[data-view-target="birthdays"]')?.textContent.trim() || '',
                    names: cards.map(card => card.querySelector('strong')?.textContent.trim() || ''),
                    monthGroups: [...document.querySelectorAll('.occasion-month')].map(group => ({
                      month: group.querySelector('h3')?.textContent.trim() || '',
                      cardCount: group.querySelectorAll('.birthday-card').length,
                      tops: [...group.querySelectorAll('.birthday-card')].map(card => Math.round(card.getBoundingClientRect().top))
                    })),
                    balloonCards: document.querySelectorAll('.birthday-card.hq-colour .hq-balloon').length,
                    navPink: getComputedStyle(document.querySelector('[data-view-target="birthdays"]')).getPropertyValue('--nav-rgb').trim(),
                    headingColour: getComputedStyle(document.querySelector('.birthday-panel .section-head h2')).color
                  };
                }
                """
            )
            if not birthday["cards"] or birthday["homeCard"] is None:
                failures.append(f"{profile} birthday cards did not render")
                continue
            if any(
                surface["backgroundStops"]
                or surface["backgroundColour"] not in ([11, 14, 12], [20, 10, 16], [9, 12, 10], [0, 0, 0])
                for surface in birthday["cards"]
            ):
                failures.append(f"{profile} birthday cards are not on the approved clean dark surface: {birthday}")
            if birthday["homeCard"]["backgroundStops"] or birthday["homeCard"]["backgroundColour"] not in ([11, 14, 12], [20, 10, 16], [9, 12, 10], [0, 0, 0]):
                failures.append(f"{profile} Home birthday reminder is not on the approved clean dark surface: {birthday}")
            birthday_surfaces = birthday["cards"] + [birthday["homeCard"]]
            if any(surface["minimumContrast"] < 4.5 for surface in birthday_surfaces):
                failures.append(f"{profile} birthday card text contrast is below 4.5:1: {birthday}")
            if birthday["balloonCards"] < 1:
                failures.append(f"{profile} birthday cards lost their balloon artwork")
            if birthday["title"] != "Birthday" or birthday["kickerCount"] != 0 or birthday["navLabel"] != "Birthday":
                failures.append(f"{profile} Birthday heading remains duplicated or misnamed: {birthday}")
            if len(birthday["names"]) != len(set(birthday["names"])):
                failures.append(f"{profile} Birthday list contains duplicate cards: {birthday['names']}")
            grouped_count = sum(group["cardCount"] for group in birthday["monthGroups"])
            if grouped_count != len(birthday["cards"]) or not birthday["monthGroups"]:
                failures.append(f"{profile} Birthday cards are not grouped by month: {birthday}")
            if name != "mobile" and any(
                group["cardCount"] <= 3 and len(set(group["tops"])) != 1
                for group in birthday["monthGroups"]
            ):
                failures.append(f"{profile} same-month Birthday cards do not share a row: {birthday['monthGroups']}")
            if name != "mobile" and any(
                surface["nameLines"] > 2 or surface["detailLines"] > 2
                for surface in birthday["cards"]
            ):
                failures.append(f"{profile} desktop Birthday copy wraps too deeply: {birthday['cards']}")
            if birthday["navPink"] != "255,150,205" or birthday["headingColour"] != approved_ink:
                failures.append(f"{profile} Birthday heading is not readable light ink or navigation hover is not bright pink: {birthday}")
            birthday_card = page.locator('.birthday-card').first
            for _attempt in range(4):
                birthday_card.scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                birthday_card.hover()
                page.wait_for_timeout(250)
                if birthday_card.evaluate("el => el.matches(':hover')"):
                    break
            birthday_shadow = birthday_card.evaluate("el => getComputedStyle(el).boxShadow")
            birthday_transform = birthday_card.evaluate("el => getComputedStyle(el).transform")
            if "124, 244, 106" not in birthday_shadow or birthday_transform != "none":
                failures.append(
                    f"{profile} Birthday hover does not match Calendar glow or moves: "
                    f"shadow={birthday_shadow}, transform={birthday_transform}"
                )
            nav_click(page, "home")
            open_sheet(page, '#homeRemindersSection')
            home_birthday = page.locator('.home-reminder-card.birthday')
            home_birthday.hover()
            page.wait_for_timeout(250)
            home_birthday_shadow = home_birthday.evaluate("el => getComputedStyle(el).boxShadow")
            close_sheet(page)
            if "124, 244, 106" not in home_birthday_shadow:
                failures.append(f"{profile} Home Birthday hover does not match Calendar glow")

        page.evaluate("() => window.loadProfile('pete')")
        page.wait_for_function(
            "/^Good (?:morning|afternoon|evening), Pete$/.test(document.querySelector('#greeting')?.textContent?.trim() || '')"
        )
        nav_click(page, "dida")
        page.locator('#view-dida .dida-card').first.wait_for(state="visible", timeout=10000)
        dida = page.evaluate(
            r"""
            () => {
              const cards = [...document.querySelectorAll('#didaContent .dida-card')];
              const titles = cards.map(c => ({
                text: c.querySelector('.dida-card-title')?.textContent.trim() || '',
                color: c.querySelector('.dida-card-title')?.style.color || ''
              }));
              const steps = cards.map(c => [...c.querySelectorAll('.dida-steps li')].map(li => li.textContent.trim()));
              const hasSaveBtn = document.querySelectorAll('[data-dida-action="save"]').length;
              const hasTriedBtn = document.querySelectorAll('[data-dida-action="tried"]').length;
              const hasImages = cards.every(c => !!c.querySelector('.dida-card-img'));
              const autumnHunt = cards.find(c => (c.querySelector('.dida-card-title')?.textContent || '').toLowerCase().includes('autumn colour hunt'));
              const autumnSteps = autumnHunt ? [...autumnHunt.querySelectorAll('.dida-steps li')].map(li => li.textContent.trim()) : [];
              return {
                cardCount: cards.length,
                titles,
                steps,
                colors: [...new Set(titles.map(t => t.color))],
                hasSaveBtn,
                hasTriedBtn,
                hasImages,
                hasAutumnHunt: !!autumnHunt,
                autumnSteps
              };
            }
            """
        )
        # 3 Dec 2026 (v7.19): one Dida suggestion a day.
        if dida["cardCount"] != 1:
            failures.append(f"Dida does not show exactly 1 activity card: {dida['cardCount']}")
        if not dida["hasImages"]:
            failures.append("Dida activity cards are missing images")
        if not all(t["color"] for t in dida["titles"]):
            failures.append(f"Dida card title has no colour: {dida['titles']}")
        if dida["hasAutumnHunt"] and len(dida["autumnSteps"]) != 3:
            failures.append(f"Autumn Colour Hunt does not have 3 steps: {dida['autumnSteps']}")
        if any(len(s) != 3 for s in dida["steps"]):
            failures.append(f"Dida activities do not all have exactly 3 steps: {dida['steps']}")
        if dida["hasSaveBtn"] != 0 or dida["hasTriedBtn"] != 0:
            failures.append("Dida still has save favourite or tried buttons")

        dida_card = page.locator('#view-dida .dida-card').first
        dida_card.hover()
        page.wait_for_timeout(250)
        dida_card_transform = dida_card.evaluate("el => getComputedStyle(el).transform")
        if dida_card_transform != "none":
            failures.append(f"Dida card moves on hover: transform={dida_card_transform}")


        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        for target in ("home", "calendar", "news", "arsenal", "ai", "fun", "dida", "birthdays"):
            nav_click(page, target)
            page.wait_for_timeout(250)
            page.screenshot(
                path=str(ARTIFACTS / f"preview-{name}-{target}.png"),
                full_page=True,
            )

        page.evaluate("() => window.loadProfile('sofia')")
        page.wait_for_function(
            "/^Hi Sofia$/.test(document.querySelector('#greeting')?.textContent?.trim() || '')"
        )
        ordered = page.locator('#primaryNav button').evaluate_all("els => els.filter(e => getComputedStyle(e).display !== 'none').map(e => e.dataset.viewTarget)")
        if ordered.index('fun') + 1 != ordered.index('news'):
            failures.append('Sofia Fun must immediately precede News')
        for target in ("home", "calendar", "news", "fun"):
            nav_click(page, target)
            page.wait_for_timeout(250)
            page.screenshot(
                path=str(ARTIFACTS / f"preview-{name}-sofia-{target}.png"),
                full_page=True,
            )

        page.goto(LOCKED_URL, wait_until="domcontentloaded", timeout=15000)
        page.locator("#greeting").wait_for(state="visible", timeout=10000)
        if page.locator("#profileSwitch").is_visible():
            failures.append("locked profile route exposes the profile switch")

        if failures:
            raise AssertionError(f"{name}: " + " | ".join(failures))
        print(f"PASS {name}: sourced weather images, human-first fact, compact Coming up row, visible card glows, Birthday, Dida, navigation and protected content are usable")
    finally:
        page.close()


def edition_clock() -> str:
    """09:00 London on the published edition's date, or just after the edition was
    published if later (afternoon/evening editions hold stories from after 09:00,
    which the browser would treat as future-dated). v7 news is seven-day only in
    the browser, so the check views each edition as of its own publication day."""
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo
    data = json.loads((ROOT / "data" / "pete.json").read_text(encoding="utf-8"))
    day = (data.get("refreshStatus") or {}).get("date") or datetime.now(ZoneInfo("Europe/London")).date().isoformat()
    when = datetime.fromisoformat(f"{day}T09:00:00").replace(tzinfo=ZoneInfo("Europe/London"))
    published = (data.get("edition") or {}).get("publishedAt")
    if published:
        when = max(when, datetime.fromisoformat(published).astimezone(ZoneInfo("Europe/London")) + timedelta(minutes=1))
    return when.isoformat()


def pin_edition_clock(browser) -> None:
    from datetime import datetime
    when = datetime.fromisoformat(edition_clock())
    original = browser.new_context

    def new_context(*args, **kwargs):
        kwargs.setdefault("timezone_id", "Europe/London")
        context = original(*args, **kwargs)
        context.clock.install(time=when)
        return context

    browser.new_context = new_context


def main() -> int:
    check_icon_metadata_files()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pin_edition_clock(browser)
        try:
            check_profile_routes(browser)
            check_reduced_motion(browser)
            for name in VIEWPORTS:
                check_viewport(browser, name)
        finally:
            browser.close()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"RESPONSIVE CHECK FAILED: {exc}", file=sys.stderr)
        raise
