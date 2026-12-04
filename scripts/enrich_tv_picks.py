from __future__ import annotations

import argparse
import html
import json
import os
import re
import time
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def safe_strftime(dt: date | datetime, fmt: str) -> str:
    if sys.platform == "win32":
        fmt = fmt.replace("%-d", "%#d").replace("%-I", "%#I")
    return dt.strftime(fmt)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HISTORY_PATH = DATA / "tv-picks-history.json"
TVMAZE_BROADCAST = "https://api.tvmaze.com/schedule"
TVMAZE_STREAMING = "https://api.tvmaze.com/schedule/web"
TZ = ZoneInfo("Europe/London")
PICK_COUNT = 3
PAST_DAYS = 7
FUTURE_DAYS = 7

STREAMING_SERVICES = {
    "Apple TV+",
    "BBC iPlayer",
    "Channel 4",
    "Disney+",
    "ITVX",
    "Netflix",
    "NOW",
    "Paramount+",
    "Prime Video",
    "Sky Go",
}

EXCLUDED_TYPES = {"Animation", "Game Show", "News", "Talk Show"}
EXCLUDED_TITLES = re.compile(
    r"\b(?:eastenders|emmerdale|hollyoaks|coronation street|loose women|good morning britain|"
    r"this morning|news at|squawk box|countdown|gary barlow|wine tour|love island|"\
    r"married at first sight|big brother|real housewives|the apprentice|the traitors)\b",
    re.I,
)
SPORTS_TERMS = re.compile(
    r"\b(?:sports?|football|soccer|premier league|champions league|fa cup|carabao cup|"
    r"rugby|cricket|tennis|golf|boxing|formula\s*(?:one|1)|f1|motorsport|grand prix|"
    r"athletics?|olympics?|basketball|nfl|super bowl|baseball|nhl|ice hockey|cycling|"
    r"darts|snooker|horse racing|wrestling|wwe|ufc)\b",
    re.I,
)
# v7.25 (4 Dec 2026): Pete's TV list: crime documentaries, crime or scandal docs,
# murder docs, police series (24 Hours in Custody and similar), new Apple TV+ series
# or seasons, and new seasons of top shows. Sci-fi and sport are no longer lanes.
INTEREST_WEIGHTS = {
    "true crime": 90,
    "murder": 78,
    "serial killer": 76,
    "homicide": 72,
    "killer": 62,
    "crime": 52,
    "custody": 50,
    "police": 48,
    "detective": 40,
    "documentary": 40,
    "docuseries": 40,
    "investigation": 46,
    "scandal": 54,
    "fraud": 48,
    "corruption": 48,
    "cult": 44,
    "abuse": 42,
    "prison": 34,
    "conspiracy": 32,
}

DARK_DOCUMENTARY_TERMS = re.compile(
    r"\b(?:true crimes?|murders?|murdered|murderers?|homicides?|killers?|crimes?|criminals?|"
    r"police|detectives?|investigat(?:e|es|ed|ing|ion|ions|ive)|scandals?|frauds?|corruption|"
    r"injustice|cults?|abuse|prisons?|missing persons?|disappear(?:s|ed|ance)?|"
    r"vanish(?:es|ed)?|conspirac(?:y|ies)|terrorism|terrorists?|heists?|trials?|unsolved|"
    r"custody|cops?|forensics?)\b",
    re.I,
)
POLICE_TERMS = re.compile(
    r"\b(?:police|policing|cops?|custody|detectives?|murder squad|homicide|forensics?|"
    r"crime scene|interrogat(?:e|es|ed|ion|ions))\b",
    re.I,
)
TOP_SHOW_WEIGHT = 90  # TVMaze popularity (0-100), the stand-in for "top 10"
LOW_FIT_DOCUMENTARY_GENRES = {"Nature", "Travel", "Medical", "Food", "Home and Garden"}
LOW_FIT_DOCUMENTARY_TERMS = re.compile(
    r"\b(?:wildlife|wild kingdom|nature|gardening|gardener|gardeners|travel|travelogue|"
    r"cook(?:ing)?|food|hospital|medical|a&e|veterinary|vet|celebrity travel|"
    r"bailiffs?|fare dodgers?|revenue protection)\b",
    re.I,
)
HISTORY_SCORE_PENALTY = 35
# v7 (27 Nov 2026): three picks, at least one and no more than two documentaries.
DOCUMENTARY_TARGET = 1
DOCUMENTARY_CAP = 2
ALTERNATIVES_COUNT = 6
PREFERRED_SERVICE_WEIGHTS = {
    "Netflix": 60,
    "BBC iPlayer": 60,
    "Channel 4": 60,
    "BBC One": 55,
    "BBC Two": 55,
    "BBC Three": 55,
    "BBC Four": 55,
    "Apple TV+": 34,
    "ITVX": 14,
    "ITV1": 12,
    "Sky Atlantic": 12,
    "Prime Video": 10,
    "Paramount+": 8,
}
PREFERRED_CRIME_SCANDAL_SERVICES = {
    "Netflix",
    "Channel 4",
    "BBC iPlayer",
    "BBC One",
    "BBC Two",
    "BBC Three",
    "BBC Four",
}
CRIME_SCANDAL_TERMS = re.compile(
    r"\b(?:crimes?|criminals?|true crime|murders?|murdered|murderers?|homicides?|"
    r"killers?|serial killers?|police|detectives?|investigat(?:e|es|ed|ing|ion|ions|ive)|"
    r"scandals?|scandalous|frauds?|fraudulent|corruption|injustice|cults?|abuse|prisons?|"
    r"conspirac(?:y|ies)|heists?|courtroom|trials?|unsolved)\b",
    re.I,
)
CRIME_SCANDAL_PREFERRED_BONUS = 160


DEEMPHASIS_WEIGHTS = {
    "celebrity travel": 70,
    "travelogue": 55,
    "gardening": 55,
    "garden": 45,
    "diy": 35,
    "nature": 30,
    "medical": 30,
    "cruising": 25,
}


def session() -> requests.Session:
    client = requests.Session()
    retry = Retry(total=3, backoff_factor=0.6, status_forcelist=(429, 500, 502, 503, 504))
    client.mount("https://", HTTPAdapter(max_retries=retry))
    client.headers.update({"User-Agent": "DailyBriefs/1.0 (+https://github.com/PostWorkCulture/daily-briefs)"})
    return client


def clean_text(value: str, limit: int = 190) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rsplit(" ", 1)[0] + "…"


def show_for(episode: dict[str, Any]) -> dict[str, Any]:
    return episode.get("show") or (episode.get("_embedded") or {}).get("show") or {}


def channel_for(show: dict[str, Any]) -> dict[str, Any]:
    return show.get("webChannel") or show.get("network") or {}


SHOW_IMAGES_CACHE: dict[int, list[dict[str, Any]]] = {}


def exact_artwork(episode: dict[str, Any], show: dict[str, Any], client: requests.Session | None = None) -> str:
    ep_img = str((episode.get("image") or {}).get("original") or "").strip()
    if ep_img.startswith("https://static.tvmaze.com/uploads/images/original_untouched/"):
        return ep_img

    show_id = show.get("id")
    if show_id and client:
        if show_id not in SHOW_IMAGES_CACHE:
            try:
                res = client.get(f"https://api.tvmaze.com/shows/{show_id}/images", timeout=8)
                if res.status_code == 200:
                    SHOW_IMAGES_CACHE[show_id] = res.json()
                else:
                    SHOW_IMAGES_CACHE[show_id] = []
            except Exception:
                SHOW_IMAGES_CACHE[show_id] = []
        gallery = SHOW_IMAGES_CACHE.get(show_id) or []
        backgrounds = [
            img for img in gallery
            if img.get("type") == "background"
            and str(img.get("resolutions", {}).get("original", {}).get("url") or "").startswith("https://static.tvmaze.com/uploads/images/original_untouched/")
        ]
        if backgrounds:
            backgrounds.sort(
                key=lambda x: (
                    x.get("resolutions", {}).get("original", {}).get("width", 0) *
                    x.get("resolutions", {}).get("original", {}).get("height", 0)
                ),
                reverse=True
            )
            return backgrounds[0]["resolutions"]["original"]["url"]

    show_img = str((show.get("image") or {}).get("original") or "").strip()
    if show_img.startswith("https://static.tvmaze.com/uploads/images/original_untouched/"):
        return show_img
    return ""


def availability_label(episode: dict[str, Any], day: date) -> str:
    airdate = date.fromisoformat(str(episode.get("airdate")))
    offset = (airdate - day).days
    if offset == 0:
        when = "Today"
    elif offset == 1:
        when = "Tomorrow"
    elif offset == -1:
        when = "Available since yesterday"
    elif offset < -1:
        when = f"Available since {safe_strftime(airdate, '%a %-d %b')}"
    else:
        when = safe_strftime(airdate, "%a %-d %b")
    airtime = str(episode.get("airtime") or "").strip()
    if offset < 0:
        return when
    if airtime:
        try:
            airtime = safe_strftime(datetime.strptime(airtime, "%H:%M"), "%-I:%M%p").lower().replace(":00", "")
        except ValueError:
            pass
        return f"{when}, {airtime}"
    return f"New {when.lower()}"


def category_label(show: dict[str, Any], haystack: str) -> str:
    show_type = str(show.get("type") or "").strip()
    if show_type == "Documentary" and re.search(r"\b(?:true crime|murder|homicide|serial killer)\b", haystack):
        return "True crime"
    genres = [str(item) for item in show.get("genres") or []]
    if show_type == "Documentary":
        return "Documentary"
    if show_type == "Reality" or "Reality" in genres:
        return "Police"
    for preferred in ("Crime", "Thriller", "Mystery", "Science-Fiction", "Sports", "Drama"):
        if preferred in genres or preferred == show_type:
            return "Sci-fi" if preferred == "Science-Fiction" else preferred
    return show_type or (genres[0] if genres else "TV pick")


def preference_lane(show: dict[str, Any], episode: dict[str, Any], haystack: str, source: str) -> str | None:
    show_type = str(show.get("type") or "").strip()
    genres = {str(item) for item in show.get("genres") or []}
    reality = show_type == "Reality" or "Reality" in genres

    if show_type == "Sports" or SPORTS_TERMS.search(haystack):
        return None

    # Police series such as 24 Hours in Custody: factual or reality police shows.
    if reality:
        return "police-series" if POLICE_TERMS.search(haystack) else None

    if show_type == "Documentary":
        if genres & LOW_FIT_DOCUMENTARY_GENRES or LOW_FIT_DOCUMENTARY_TERMS.search(f"{source} {haystack}"):
            return None
        if "Crime" in genres or DARK_DOCUMENTARY_TERMS.search(haystack):
            return "dark-documentary"
        return None

    premiere = episode.get("number") == 1
    if source == "Apple TV+" and premiere:
        return "apple-premiere"
    if premiere and int(show.get("weight") or 0) >= TOP_SHOW_WEIGHT and "Comedy" not in genres:
        return "top-season"

    if show_type == "Scripted" and "Crime" in genres and "Comedy" not in genres and POLICE_TERMS.search(haystack):
        return "police-series"

    return None


CHANNEL_NAME_OVERRIDES = {
    "5": "Channel 5",
    "4": "Channel 4",
    "ITV": "ITV1",
    "ITV 1": "ITV1",
    "Amazon": "Prime Video",
    "Amazon Prime": "Prime Video",
    "Amazon Prime Video": "Prime Video",
}


def normalize_channel_name(name: str) -> str:
    cleaned = clean_text(name or "", 50)
    return CHANNEL_NAME_OVERRIDES.get(cleaned, cleaned)


def candidate(episode: dict[str, Any], day: date, client: requests.Session | None = None) -> dict[str, Any] | None:
    show = show_for(episode)
    title = clean_text(show.get("name") or "", 90)
    if not title or EXCLUDED_TITLES.search(title):
        return None
    show_type = str(show.get("type") or "").strip()
    genres = [str(item) for item in show.get("genres") or []]
    if show_type in EXCLUDED_TYPES:
        return None
    language = str(show.get("language") or "").lower()
    if language and language != "english":
        return None

    channel = channel_for(show)
    source = normalize_channel_name(channel.get("name") or "")
    if not source or source.lower() in ("tv", "tvmaze", "unknown", "none"):
        return None
    web_channel = show.get("webChannel") or {}
    network = show.get("network") or {}
    network_country = (network.get("country") or {}).get("code")
    if web_channel and source not in STREAMING_SERVICES:
        return None
    if not web_channel and network_country != "GB":
        return None

    artwork = exact_artwork(episode, show, client=client)
    if not artwork:
        return None
    try:
        airdate = date.fromisoformat(str(episode.get("airdate") or ""))
    except ValueError:
        return None
    offset = (airdate - day).days
    if not -PAST_DAYS <= offset <= FUTURE_DAYS:
        return None

    episode_summary = clean_text(episode.get("summary") or "")
    show_summary = clean_text(show.get("summary") or "")
    summary = episode_summary or show_summary or f"A current {show_type.lower() or 'programme'} to consider."
    haystack = " ".join([title, episode_summary, show_summary, show_type, *genres]).lower()
    lane = preference_lane(show, episode, haystack, source)
    if not lane:
        return None
    score = max(12, 74 - abs(offset) * 8)
    if offset < 0:
        score -= 4
    for term, weight in INTEREST_WEIGHTS.items():
        if term in haystack:
            score += weight
    for term, weight in DEEMPHASIS_WEIGHTS.items():
        if term in haystack:
            score -= weight
    if show_type == "Documentary":
        score += 42
    score += {
        "dark-documentary": 72,
        "police-series": 52,
        "apple-premiere": 54,
        "top-season": 50,
    }[lane]
    score += PREFERRED_SERVICE_WEIGHTS.get(source, 0)
    if source in PREFERRED_CRIME_SCANDAL_SERVICES and (
        CRIME_SCANDAL_TERMS.search(haystack)
        or "Crime" in genres
        or lane in ("dark-documentary", "police-series")
    ):
        score += CRIME_SCANDAL_PREFERRED_BONUS
    if episode.get("number") == 1:
        score += 28
        if source == "Apple TV+":
            score += 18
    score += min(int(show.get("weight") or 0), 100) / 10

    official = str(show.get("officialSite") or channel.get("officialSite") or episode.get("url") or show.get("url") or "").strip()
    if not official.startswith(("https://", "http://")):
        return None
    availability = availability_label(episode, day)
    return {
        "title": title,
        "summary": summary,
        "meta": f"{source} · {availability}",
        "source": source,
        "channel": source,
        "releaseDate": airdate.isoformat(),
        "releaseDateLabel": availability,
        "url": official,
        "badge": category_label(show, haystack),
        "artwork": artwork,
        "artworkAlt": f"{title} programme artwork",
        "artworkSource": "TVMaze",
        "airdate": airdate.isoformat(),
        "showId": show.get("id"),
        "episodeId": episode.get("id"),
        "contentType": "tv-pick",
        "programmeType": show_type,
        "genres": genres,
        "interestLane": lane,
        "generatedDate": day.isoformat(),
        "preferenceScore": round(score, 1),
    }


def fetch_candidates(day: date, client: requests.Session | None = None) -> list[dict[str, Any]]:
    client = client or session()
    episodes: list[dict[str, Any]] = []
    batch_started = time.monotonic()
    batch_count = 0
    for offset in range(-PAST_DAYS, FUTURE_DAYS + 1):
        target = (day + timedelta(days=offset)).isoformat()
        for url, params in (
            (TVMAZE_BROADCAST, {"country": "GB", "date": target}),
            (TVMAZE_STREAMING, {"date": target}),
        ):
            if batch_count == 18:
                elapsed = time.monotonic() - batch_started
                if elapsed < 10.2:
                    time.sleep(10.2 - elapsed)
                batch_started = time.monotonic()
                batch_count = 0
            response = client.get(url, params=params, timeout=30)
            batch_count += 1
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, list):
                raise RuntimeError(f"TVMaze returned non-list data for {target}")
            episodes.extend(payload)

    by_show: dict[str, dict[str, Any]] = {}
    for episode in episodes:
        item = candidate(episode, day, client=client)
        if not item:
            continue
        key = str(item.get("showId") or item["title"]).lower()
        previous = by_show.get(key)
        if previous is None or (item["preferenceScore"], item["airdate"]) > (previous["preferenceScore"], previous["airdate"]):
            by_show[key] = item
    return sorted(by_show.values(), key=lambda item: (-item["preferenceScore"], item["airdate"], item["title"]))


def load_history() -> list[dict[str, Any]]:
    try:
        payload = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        return [entry for entry in payload.get("days") or [] if entry.get("date") and entry.get("titles")]
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def select_picks(candidates: list[dict[str, Any]], day: date, history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    recent = {
        str(title).casefold()
        for entry in history[-3:]
        if entry.get("date") != day.isoformat()
        for title in entry.get("titles") or []
    }
    def adjusted_score(item: dict[str, Any]) -> float:
        penalty = HISTORY_SCORE_PENALTY if item["title"].casefold() in recent else 0
        return float(item["preferenceScore"]) - penalty

    ranked = sorted(
        candidates,
        key=lambda item: (-adjusted_score(item), item["airdate"], item["title"]),
    )
    selected: list[dict[str, Any]] = []
    source_counts: dict[str, int] = {}
    category_counts: dict[str, int] = {}

    def add_with_variety(item: dict[str, Any]) -> bool:
        if item in selected:
            return False
        source = item["source"]
        category = item["badge"]
        if source_counts.get(source, 0) >= 2 or category_counts.get(category, 0) >= 3:
            return False
        selected.append(item)
        source_counts[source] = source_counts.get(source, 0) + 1
        category_counts[category] = category_counts.get(category, 0) + 1
        return True

    documentaries = [item for item in ranked if item.get("interestLane") == "dark-documentary"]
    if len(documentaries) < DOCUMENTARY_TARGET:
        raise RuntimeError(
            f"Only {len(documentaries)} dark or investigative documentaries passed the strict TV Picks rules"
        )
    for item in documentaries:
        add_with_variety(item)
        if len([pick for pick in selected if pick.get("interestLane") == "dark-documentary"]) == min(
            DOCUMENTARY_TARGET, len(documentaries)
        ):
            break

    def documentary_full(item: dict[str, Any]) -> bool:
        return (
            item.get("interestLane") == "dark-documentary"
            and len([pick for pick in selected if pick.get("interestLane") == "dark-documentary"]) >= DOCUMENTARY_CAP
        )

    for item in ranked:
        if documentary_full(item):
            continue
        add_with_variety(item)
        if len(selected) == PICK_COUNT:
            break

    if len(selected) < PICK_COUNT:
        # Relax source/category variety, never the documentary cap.
        for item in ranked:
            if item in selected or documentary_full(item):
                continue
            selected.append(item)
            if len(selected) == PICK_COUNT:
                break
    if len(selected) < PICK_COUNT:
        raise RuntimeError(f"Only {len(selected)} current TV Picks passed the programme, artwork and availability rules")
    return selected


def save(picks: list[dict[str, Any]], day: date, history: list[dict[str, Any]], alternatives: list[dict[str, Any]] | None = None) -> None:
    for profile in ("pete", "sofia"):
        path = DATA / f"{profile}.json"
        if not path.exists():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["watch"] = [dict(item) for item in picks]
        payload["watchAlternatives"] = [dict(item) for item in (alternatives or [])]
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    current = {"date": day.isoformat(), "titles": [item["title"] for item in picks]}
    history = [entry for entry in history if entry.get("date") != day.isoformat()]
    history.append(current)
    HISTORY_PATH.write_text(json.dumps({"days": history[-30:]}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate current programme-first TV Picks")
    parser.add_argument("--date", help="Europe/London date in YYYY-MM-DD format (for testing/backfills)")
    return parser.parse_args()


def todays_picks_already_published(day: date, history: list[dict[str, Any]]) -> bool:
    """28 Nov 2026 (Pete): TV Picks stay the same all day; afternoon and evening
    editions keep the morning's picks when they were generated today."""
    path = DATA / "pete.json"
    try:
        picks = json.loads(path.read_text(encoding="utf-8")).get("watch") or []
    except Exception:
        return False
    today = day.isoformat()
    return (
        len(picks) == PICK_COUNT
        and all(p.get("generatedDate") == today for p in picks)
        and bool(history) and history[-1].get("date") == today
    )


def main() -> None:
    args = parse_args()
    day = date.fromisoformat(args.date or os.getenv("TV_PICKS_DATE") or datetime.now(TZ).date().isoformat())
    history = load_history()
    if todays_picks_already_published(day, history):
        print(f"TV Picks: keeping today's ({day.isoformat()}) picks for this edition")
        return
    candidates = fetch_candidates(day)
    picks = select_picks(candidates, day, history)
    seen = {item['title'].casefold() for item in picks}
    alternatives = []
    for item in sorted(candidates, key=lambda item: item.get('preferenceScore', 0), reverse=True):
        if item['title'].casefold() not in seen:
            seen.add(item['title'].casefold())
            alternatives.append(item)
        if len(alternatives) == ALTERNATIVES_COUNT:
            break
    save(picks, day, history, alternatives)
    print(f"TV Picks: selected {len(picks)} current programmes for {day.isoformat()} from {len(candidates)} exact-artwork candidates")


if __name__ == "__main__":
    main()
