from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo


def safe_strftime(dt: date | datetime, fmt: str) -> str:
    if sys.platform == "win32":
        fmt = fmt.replace("%-d", "%#d").replace("%-I", "%#I")
    return dt.strftime(fmt)

import requests
from bs4 import BeautifulSoup
from dateutil import parser as dateparser

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DIAG: dict = {}


def published_arsenal(profile: str = "pete") -> dict:
    """Arsenal block of the last committed edition (refresh.py rebuilds the working copy)."""
    try:
        raw = subprocess.run(
            ["git", "show", f"HEAD:data/{profile}.json"],
            cwd=ROOT, capture_output=True, check=True, timeout=30,
        ).stdout
        return (json.loads(raw.decode("utf-8")) or {}).get("arsenal") or {}
    except Exception:
        return {}


def home_away_stadium(result: dict) -> str:
    """Ground for a completed match from the verified next-fixture ground table.

    Only when the feed says whether Arsenal were home or away, and never for a
    final or the Community Shield, which can be played at a neutral ground.
    Returns "" when the ground is not in the table.
    """
    if result.get("homeAway") not in {"home", "away"}:
        return ""
    if re.search(r"\b(final|shield)\b", str(result.get("competition") or ""), re.I):
        return ""
    try:
        from scripts.enrich_next_fixture import stadium_for
    except ImportError:
        from enrich_next_fixture import stadium_for
    ground = stadium_for({"homeAway": result["homeAway"]}, str(result.get("opponent") or ""))
    return "" if ground.strip().upper() in {"", "TBC"} else ground.strip()

TZ = ZoneInfo("Europe/London")
NOW = datetime.now(TZ)
UA = {"User-Agent": "Mozilla/5.0 DailyBriefs/3.2"}
ARSENAL_ID = "359"
SEASON = NOW.year
OFFICIAL_PL_FIXTURE_URLS = (
    "https://www.premierleague.com/en/news/4675097/all-380-fixtures-for-202627-premier-league-season/",
    "https://www.premierleague.com/en/news/4675132/all-of-arsenals-fixtures-for-202627-premier-league-season",
)
BBC_FIXTURES_URL = "https://www.bbc.co.uk/sport/football/teams/arsenal/scores-fixtures"

# Never surface gambling / betting material in Daily Briefs.
BETTING_TERMS = {
    "bet", "bets", "betting", "odds", "bookmaker", "bookmakers", "bookie", "bookies",
    "gambling", "wager", "wagers", "accumulator", "acca", "tipster", "tips", "best price",
    "free bet", "enhanced odds", "bet builder", "sportsbook", "casino",
}

MEN_COMPETITIONS = {
    "Premier League", "FA Community Shield", "Community Shield", "FA Cup", "Carabao Cup",
    "League Cup", "Champions League", "UEFA Champions League", "Europa League",
    "UEFA Europa League", "Friendly Match", "Friendly Matches", "Club Friendly",
}
NON_MENS_ARSENAL = re.compile(
    r"\b(?:u[-\s]?(?:18|19|21|23)s?|under[-\s]?(?:18|19|21|23)s?|academy|"
    r"youth|women(?:['’]?s)?|girls?)\b",
    re.I,
)


def get_json(url: str) -> dict:
    try:
        r = requests.get(url, headers=UA, timeout=20)
        r.raise_for_status()
        return r.json()
    except Exception:
        return {}


def get_html(url: str) -> tuple[str, str]:
    try:
        r = requests.get(url, headers=UA, timeout=25)
        r.raise_for_status()
        return r.text, r.url
    except Exception:
        return "", url


def contains_betting(text: str) -> bool:
    normalized = re.sub(r"[^a-z0-9+ ]+", " ", (text or "").lower())
    return any(term in normalized for term in BETTING_TERMS)


def clean_arsenal_news(items: list[dict]) -> list[dict]:
    clean = []
    for item in items:
        blob = " ".join([
            str(item.get("title", "")), str(item.get("summary", "")), str(item.get("source", ""))
        ])
        if contains_betting(blob) or NON_MENS_ARSENAL.search(blob):
            continue
        clean.append(item)
    return clean


def score_display(value) -> str:
    try:
        number = float(value)
        return str(int(number)) if number.is_integer() else str(number)
    except Exception:
        return str(value)


def scorer_rows(comp: dict) -> list[dict]:
    competitors = comp.get("competitors") or []
    team_names = {
        str(row.get("team", {}).get("id") or ""): row.get("team", {}).get("displayName", "")
        for row in competitors
    }
    rows: list[dict] = []
    for detail in comp.get("details") or []:
        if not detail.get("scoringPlay"):
            continue
        athlete = {}
        for participant in detail.get("participants") or []:
            athlete = participant.get("athlete") or participant.get("player") or {}
            if athlete:
                break
        if not athlete:
            involved = detail.get("athletesInvolved") or []
            athlete = involved[0] if involved else detail.get("athlete") or {}
        name = str(athlete.get("displayName") or athlete.get("shortName") or "").strip()
        if not name:
            continue
        team = detail.get("team") or {}
        team_name = str(team.get("displayName") or team_names.get(str(team.get("id") or ""), "")).strip()
        minute = str((detail.get("clock") or {}).get("displayValue") or "").strip()
        if minute and not minute.endswith("'"):
            minute = f"{minute}'"
        rows.append({
            "name": name,
            "team": team_name,
            "minute": minute,
            "penalty": bool(detail.get("penaltyKick")),
            "ownGoal": bool(detail.get("ownGoal")),
        })
    return rows


def scorers_label(rows: list[dict], arsenal_name: str, opponent_name: str, total_goals: int) -> str:
    if total_goals == 0:
        return "No scorers"
    if not rows:
        return ""
    grouped: dict[str, list[str]] = {}
    for row in rows:
        name = row["name"]
        if row.get("penalty"):
            name += " (pen)"
        if row.get("ownGoal"):
            name += " (og)"
        label = " ".join(part for part in (name, row.get("minute", "")) if part)
        grouped.setdefault(row.get("team") or "Scorers", []).append(label)
    if len(grouped) == 1 and next(iter(grouped)) in {arsenal_name, "Arsenal"}:
        return ", ".join(next(iter(grouped.values())))
    return " · ".join(f"{team}: {', '.join(names)}" for team, names in grouped.items())


def result_metadata(comp: dict, competition: str, arsenal: dict, opponent: dict, a_score, o_score) -> dict:
    venue = str((comp.get("venue") or {}).get("fullName") or "").strip()
    rows = scorer_rows(comp)
    try:
        total_goals = int(float(a_score)) + int(float(o_score))
    except Exception:
        total_goals = -1
    arsenal_name = str(arsenal.get("team", {}).get("displayName") or "Arsenal")
    opponent_name = str(opponent.get("team", {}).get("displayName") or "Opponent")
    score = f"{score_display(a_score)}–{score_display(o_score)}"
    summary = ""
    try:
        if float(a_score) > float(o_score):
            outcome = f"beat {opponent_name} {score}"
        elif float(a_score) < float(o_score):
            outcome = f"lost {score} to {opponent_name}"
        else:
            outcome = f"drew {score} with {opponent_name}"
        venue_clause = f" at {venue}" if venue else ""
        summary = f"Arsenal {outcome}{venue_clause} in the {competition}."
    except Exception:
        pass
    return {
        "stadium": venue,
        "scorers": rows,
        "scorersLabel": scorers_label(rows, arsenal_name, opponent_name, total_goals),
        "summary": summary,
    }


def parse_fixture(event: dict, competition: str, competition_code: str = "") -> dict | None:
    comps = event.get("competitions") or []
    if not comps:
        return None
    comp = comps[0]
    teams = comp.get("competitors") or []
    arsenal = next((x for x in teams if "arsenal" in x.get("team", {}).get("displayName", "").lower()), None)
    opponent = next((x for x in teams if x is not arsenal), None)
    if not arsenal or not opponent:
        return None
    try:
        dt = dateparser.parse(event.get("date", "")).astimezone(TZ)
    except Exception:
        return None
    completed = bool(event.get("status", {}).get("type", {}).get("completed"))
    a_score = arsenal.get("score", {}).get("value") if isinstance(arsenal.get("score"), dict) else arsenal.get("score")
    o_score = opponent.get("score", {}).get("value") if isinstance(opponent.get("score"), dict) else opponent.get("score")
    item = {
        "date": dt.isoformat(), "dateLabel": safe_strftime(dt, "%a %-d %b"),
        "kickoff": safe_strftime(dt, "%-I:%M%p").lower().replace(":00", ""),
        "opponent": opponent.get("team", {}).get("displayName", "Opponent"),
        "competition": competition, "homeAway": arsenal.get("homeAway", ""),
        "completed": completed, "arsenalScore": a_score, "opponentScore": o_score,
        "result": f"{score_display(a_score)}–{score_display(o_score)}" if completed and a_score is not None and o_score is not None else "",
        "url": next((l.get("href") for l in event.get("links", []) if l.get("href")), ""),
        "source": "ESPN",
        "_eventId": str(event.get("id") or ""),
        "_competitionCode": competition_code,
    }
    if completed and a_score is not None and o_score is not None:
        item.update(result_metadata(comp, competition, arsenal, opponent, a_score, o_score))
    return item


def strip_internal(item: dict | None) -> dict | None:
    if not item:
        return item
    return {key: value for key, value in item.items() if not key.startswith("_")}


def espn_key_event_goals(key_events: list[dict]) -> list[dict]:
    """Convert ESPN summary keyEvents into scoring-play details (shoot-outs excluded)."""
    out = []
    for event in key_events:
        if not event.get("scoringPlay"):
            continue
        kind = " ".join(
            str((event.get("type") or {}).get(key) or "") for key in ("text", "type")
        ).casefold()
        period = (event.get("period") or {}).get("number") or 0
        if "shootout" in kind or "shoot-out" in kind or (isinstance(period, int) and period >= 5):
            continue
        detail = dict(event)
        detail["penaltyKick"] = bool(event.get("penaltyKick")) or "penalty" in kind
        detail["ownGoal"] = bool(event.get("ownGoal")) or "own" in kind
        out.append(detail)
    return out


def scorers_match_score(item: dict) -> bool:
    try:
        total = int(float(item.get("arsenalScore"))) + int(float(item.get("opponentScore")))
    except (TypeError, ValueError):
        return False
    return len(item.get("scorers") or []) == total


def enrich_completed_result(item: dict) -> dict:
    enriched = dict(item)
    event_id = str(enriched.get("_eventId") or "")
    code = str(enriched.get("_competitionCode") or "")
    if event_id and code:
        summary = get_json(
            f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/summary?event={event_id}"
        )
        competitions = (summary.get("header") or {}).get("competitions") or []
        if competitions:
            # The summary header rarely carries scoring plays or the venue; ESPN
            # puts them in keyEvents and gameInfo. Merge them into the header copy.
            comp = dict(competitions[0])
            if not any(d.get("scoringPlay") for d in comp.get("details") or []):
                comp["details"] = espn_key_event_goals(summary.get("keyEvents") or [])
            DIAG["espnGoals"] = len(comp.get("details") or [])
            if not (comp.get("venue") or {}).get("fullName"):
                venue = (summary.get("gameInfo") or {}).get("venue") or {}
                if venue.get("fullName"):
                    comp["venue"] = {"fullName": venue["fullName"]}
            parsed = parse_fixture(
                {
                    "id": event_id,
                    "date": enriched.get("date"),
                    "status": {"type": {"completed": True}},
                    "competitions": [comp] + list(competitions[1:]),
                },
                str(enriched.get("competition") or "Football"),
                code,
            )
            if parsed:
                if not scorers_match_score(parsed):
                    # Never publish a scorer list that does not add up to the score.
                    for key in ("scorers", "scorersLabel", "summary"):
                        parsed.pop(key, None)
                for key in ("stadium", "scorers", "scorersLabel", "summary"):
                    if parsed.get(key):
                        enriched[key] = parsed[key]
    return strip_internal(enriched) or {}


def parse_sky_state_matches(html: str, final_url: str, month_date: datetime) -> list[dict]:
    """Parse Sky's embedded match data without relying on translated page copy."""
    soup = BeautifulSoup(html, "html.parser")
    out: list[dict] = []
    for node in soup.select('[data-component-name="ui-sport-match-score"][data-state]'):
        try:
            state = json.loads(node.get("data-state") or "{}")
        except (TypeError, json.JSONDecodeError):
            continue
        if any(state.get(key) for key in ("isCancelled", "isPostponed", "isAbandoned")):
            continue

        teams = state.get("teams") or {}
        home_row, away_row = teams.get("home") or {}, teams.get("away") or {}
        home = str((home_row.get("name") or {}).get("full") or "").strip()
        away = str((away_row.get("name") or {}).get("full") or "").strip()
        arsenal_home = home.casefold() == "arsenal"
        arsenal_away = away.casefold() == "arsenal"
        if not arsenal_home and not arsenal_away:
            continue

        start = state.get("start") or {}
        raw_date = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", str(start.get("date") or ""), flags=re.I)
        if not re.search(r"\b\d{4}\b", raw_date):
            raw_date = f"{raw_date} {month_date.year}".strip()
        try:
            dt = dateparser.parse(raw_date, dayfirst=True)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=TZ)
            else:
                dt = dt.astimezone(TZ)
            raw_time = str(start.get("time") or start.get("time12hr") or "").strip()
            if raw_time:
                parsed_time = dateparser.parse(raw_time)
                dt = dt.replace(hour=parsed_time.hour, minute=parsed_time.minute, second=0, microsecond=0)
        except Exception:
            continue

        completed = bool(state.get("isResult")) or str(state.get("matchState") or "").casefold() in {
            "post", "result", "full time", "ft"
        }

        def score(row: dict):
            raw = (row.get("score") or {}).get("current")
            try:
                value = float(raw)
                return int(value) if value.is_integer() else value
            except (TypeError, ValueError):
                return None

        home_score, away_score = score(home_row), score(away_row)
        arsenal_score = home_score if arsenal_home else away_score
        opponent_score = away_score if arsenal_home else home_score
        competition = str(
            ((state.get("competition") or {}).get("name") or {}).get("full") or "Football"
        ).strip()
        channel = str((state.get("channel") or {}).get("description") or "TBC").strip()
        match_url = str(state.get("matchURL") or "").strip()
        item = {
            "date": dt.isoformat(), "dateLabel": safe_strftime(dt, "%a %-d %b"),
            "kickoff": safe_strftime(dt, "%-I:%M%p").lower().replace(":00", ""),
            "opponent": away if arsenal_home else home, "competition": competition,
            "homeAway": "home" if arsenal_home else "away", "completed": completed,
            "arsenalScore": arsenal_score if completed else None,
            "opponentScore": opponent_score if completed else None,
            "result": (
                f"{score_display(arsenal_score)}–{score_display(opponent_score)}"
                if completed and arsenal_score is not None and opponent_score is not None else ""
            ),
            "url": urljoin(final_url, match_url) if match_url else final_url,
            "source": "Sky Sports", "tvChannel": channel,
        }
        venue = state.get("venue")
        if isinstance(venue, dict):
            venue = venue.get("fullName") or venue.get("name")
        if str(venue or "").strip():
            item["stadium"] = str(venue).strip()
        out.append(item)
    return out


def sky_month_matches(month_date: datetime | None = None) -> list[dict]:
    month_date = month_date or NOW
    month_url = f"https://www.skysports.com/arsenal-scores-fixtures/{month_date.year}-{month_date.month:02d}-01"
    html, final_url = get_html(month_url)
    if not html:
        return []

    structured = parse_sky_state_matches(html, final_url, month_date)
    if structured:
        return structured

    soup = BeautifulSoup(html, "html.parser")
    lines = [x.strip() for x in soup.stripped_strings if x.strip()]
    out: list[dict] = []
    current_date: datetime | None = None
    current_comp = "Football"

    date_re = re.compile(
        r"^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\s+(\d{1,2})(?:st|nd|rd|th)\s+([A-Za-z]+)$",
        re.I,
    )
    comp_re = re.compile(
        r"^(Premier League|FA Community Shield|Community Shield|Friendly Match(?:es)?|Champions League|UEFA Champions League|FA Cup|Carabao Cup|EFL Cup|League Cup|Europa League|UEFA Europa League)$",
        re.I,
    )
    # Sky text currently resembles: “Arsenal are scheduled to play Manchester City . 3.00pm Arsenal vs Manchester City. Kick-off at 3:00pm”
    scheduled_re = re.compile(
        r"(?P<home>[A-Za-z0-9& .'-]+?)\s+are scheduled to play\s+(?P<away>[A-Za-z0-9& .'-]+?)\s*\.\s*(?:\d{1,2}\.\d{2}(?:am|pm)\s*)?(?P=home)\s+vs\s+(?P=away)\.\s*Kick-off at\s+(?P<ko>\d{1,2}:\d{2}(?:am|pm))",
        re.I,
    )
    # Completed rows often include a compact “Arsenal 2 Manchester City 1” style score string.
    result_re = re.compile(
        r"(?P<home>[A-Za-z0-9& .'-]+?)\s+(?P<hscore>\d+)\s+(?P<away>[A-Za-z0-9& .'-]+?)\s+(?P<ascore>\d+)(?:\s+Full Time|\s+FT|$)",
        re.I,
    )

    for line in lines:
        dm = date_re.match(line)
        if dm:
            try:
                current_date = datetime.strptime(
                    f"{dm.group(2)} {dm.group(3)} {month_date.year}", "%d %B %Y"
                ).replace(tzinfo=TZ)
            except Exception:
                current_date = None
            continue

        cm = comp_re.match(line)
        if cm:
            current_comp = cm.group(1)
            continue

        if not current_date:
            continue

        fm = scheduled_re.search(line)
        if fm:
            home, away = fm.group("home").strip(), fm.group("away").strip()
            if home.casefold() != "arsenal" and away.casefold() != "arsenal":
                continue
            try:
                tm = datetime.strptime(fm.group("ko").upper(), "%I:%M%p").time()
                dt = current_date.replace(hour=tm.hour, minute=tm.minute)
            except Exception:
                dt = current_date
            opponent = away if home.casefold() == "arsenal" else home
            out.append({
                "date": dt.isoformat(), "dateLabel": safe_strftime(dt, "%a %-d %b"),
                "kickoff": safe_strftime(dt, "%-I:%M%p").lower().replace(":00", ""),
                "opponent": opponent, "competition": current_comp,
                "homeAway": "home" if home.casefold() == "arsenal" else "away",
                "completed": False, "arsenalScore": None, "opponentScore": None,
                "result": "", "url": final_url, "source": "Sky Sports",
            })
            continue

        rm = result_re.search(line)
        if rm:
            home, away = rm.group("home").strip(), rm.group("away").strip()
            if home.casefold() != "arsenal" and away.casefold() != "arsenal":
                continue
            h_score, a_score = int(rm.group("hscore")), int(rm.group("ascore"))
            arsenal_home = home.casefold() == "arsenal"
            opponent = away if arsenal_home else home
            out.append({
                "date": current_date.isoformat(), "dateLabel": safe_strftime(current_date, "%a %-d %b"),
                "kickoff": "", "opponent": opponent, "competition": current_comp,
                "homeAway": "home" if arsenal_home else "away", "completed": True,
                "arsenalScore": h_score if arsenal_home else a_score,
                "opponentScore": a_score if arsenal_home else h_score,
                "result": f"{h_score if arsenal_home else a_score}–{a_score if arsenal_home else h_score}",
                "url": final_url, "source": "Sky Sports",
            })

    return out


def all_sky_matches() -> list[dict]:
    # Pull previous, current and next month so last/next is never restricted by a calendar-month boundary.
    first = NOW.replace(day=1)
    previous = (first - timedelta(days=1)).replace(day=1)
    next_month = (first.replace(day=28) + timedelta(days=4)).replace(day=1)
    combined: list[dict] = []
    for month in (previous, first, next_month):
        combined.extend(sky_month_matches(month))
    return combined


def parse_bbc_state_matches(html: str, final_url: str) -> list[dict]:
    """Parse BBC Sport's embedded fixtures state without relying on page copy."""
    soup = BeautifulSoup(html, "html.parser")
    script = next(
        (
            node.string
            for node in soup.find_all("script")
            if node.string and "window.__INITIAL_DATA__=" in node.string
        ),
        "",
    )
    match = re.search(r'window\.__INITIAL_DATA__=(".*");?$', script, re.S)
    if not match:
        return []
    try:
        initial = json.loads(json.loads(match.group(1)))
    except (TypeError, json.JSONDecodeError):
        return []

    out: list[dict] = []
    for block in (initial.get("data") or {}).values():
        if not isinstance(block, dict) or block.get("name") != "sport-data-scores-fixtures":
            continue
        for group in ((block.get("data") or {}).get("eventGroups") or []):
            for secondary in group.get("secondaryGroups") or []:
                for event in secondary.get("events") or []:
                    status = str(event.get("status") or "").casefold()
                    period = str((event.get("periodLabel") or {}).get("value") or "").casefold()
                    if status not in {"preevent", "pre-event"} and period != "scheduled":
                        continue
                    home = str((event.get("home") or {}).get("fullName") or "").strip()
                    away = str((event.get("away") or {}).get("fullName") or "").strip()
                    arsenal_home = home.casefold() == "arsenal"
                    arsenal_away = away.casefold() == "arsenal"
                    if not arsenal_home and not arsenal_away:
                        continue
                    try:
                        dt = dateparser.parse(
                            str(event.get("startDateTime") or (event.get("date") or {}).get("iso") or "")
                        ).astimezone(TZ)
                    except Exception:
                        continue
                    tournament = event.get("tournament") or {}
                    competition = str(
                        tournament.get("disambiguatedName")
                        or tournament.get("name")
                        or secondary.get("displayLabel")
                        or "Football"
                    ).strip()
                    journey = str(event.get("onwardJourneyLink") or "").strip()
                    out.append({
                        "date": dt.isoformat(),
                        "dateLabel": safe_strftime(dt, "%a %-d %b"),
                        "kickoff": safe_strftime(dt, "%-I:%M%p").lower().replace(":00", ""),
                        "opponent": away if arsenal_home else home,
                        "competition": competition,
                        "homeAway": "home" if arsenal_home else "away",
                        "completed": False,
                        "arsenalScore": None,
                        "opponentScore": None,
                        "result": "",
                        "url": urljoin(final_url, journey) if journey else final_url,
                        "source": "BBC Sport",
                        "tvChannel": "TBC",
                    })
    return out


def bbc_initial_data(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    script = next(
        (node.string for node in soup.find_all("script")
         if node.string and "window.__INITIAL_DATA__=" in node.string),
        "",
    )
    match = re.search(r'window\.__INITIAL_DATA__=(".*");?$', script, re.S)
    if not match:
        return {}
    try:
        return json.loads(json.loads(match.group(1)))
    except (TypeError, json.JSONDecodeError):
        return {}


def parse_bbc_results(html: str, final_url: str) -> list[dict]:
    """Completed Arsenal matches with goal scorers from BBC Sport's embedded results state."""
    out: list[dict] = []
    for block in (bbc_initial_data(html).get("data") or {}).values():
        if not isinstance(block, dict) or block.get("name") != "sport-data-scores-fixtures":
            continue
        for group in ((block.get("data") or {}).get("eventGroups") or []):
            for secondary in group.get("secondaryGroups") or []:
                for event in secondary.get("events") or []:
                    if str(event.get("status") or "").casefold() not in {"postevent", "post-event"}:
                        continue
                    home, away = event.get("home") or {}, event.get("away") or {}
                    home_name = str(home.get("fullName") or "").strip()
                    away_name = str(away.get("fullName") or "").strip()
                    arsenal_home = home_name.casefold() == "arsenal"
                    if not arsenal_home and away_name.casefold() != "arsenal":
                        continue
                    try:
                        dt = dateparser.parse(
                            str(event.get("startDateTime") or (event.get("date") or {}).get("iso") or "")
                        ).astimezone(TZ)
                        home_score, away_score = int(home.get("score")), int(away.get("score"))
                    except Exception:
                        continue
                    rows: list[dict] = []
                    for side, side_name in ((home, home_name), (away, away_name)):
                        for player in side.get("actions") or []:
                            if str(player.get("actionType") or "").casefold() != "goal":
                                continue
                            name = str(player.get("playerName") or "").strip()
                            for action in player.get("actions") or []:
                                kind = str(action.get("type") or (action.get("typeLabel") or {}).get("value") or "").casefold()
                                if "shootout" in kind or "shoot-out" in kind:
                                    continue
                                minute = str((action.get("timeLabel") or {}).get("value") or "").strip()
                                rows.append({
                                    "name": name, "team": side_name, "minute": minute,
                                    "penalty": "pen" in kind, "ownGoal": "own" in kind,
                                })
                    tournament = event.get("tournament") or {}
                    journey = str(event.get("onwardJourneyLink") or "").strip()
                    a_score = home_score if arsenal_home else away_score
                    o_score = away_score if arsenal_home else home_score
                    out.append({
                        "date": dt.isoformat(),
                        "opponent": away_name if arsenal_home else home_name,
                        "competition": str(tournament.get("disambiguatedName") or tournament.get("name") or "").strip(),
                        "homeAway": "home" if arsenal_home else "away",
                        "arsenalScore": a_score, "opponentScore": o_score,
                        "scorers": rows,
                        "url": urljoin(final_url, journey) if journey else final_url,
                    })
    return out


def bbc_results() -> list[dict]:
    """BBC results for this month and last (a match early in the month may sit in either)."""
    first = NOW.replace(day=1)
    previous = (first - timedelta(days=1)).replace(day=1)
    out: list[dict] = []
    # The current month's page lists only upcoming fixtures by default once
    # one remains; finished matches need the results filter.
    urls = [
        f"{BBC_FIXTURES_URL}/{month.year}-{month.month:02d}{suffix}"
        for month in (first, previous)
        for suffix in ("?filter=results", "")
    ]
    for url in urls:
        try:
            r = requests.get(url, headers=UA, timeout=25)
            r.raise_for_status()
            out.extend(parse_bbc_results(r.content.decode("utf-8", "replace"), r.url))
        except Exception:
            continue
    unique: dict[tuple, dict] = {}
    for item in out:
        unique.setdefault((item["date"], item["opponent"]), item)
    return list(unique.values())


def same_club(a: str, b: str) -> bool:
    def norm(value: str) -> str:
        value = re.sub(r"\b(fc|afc)\b", "", str(value or "").casefold())
        return re.sub(r"[^a-z0-9]+", "", value.replace("&", "and"))
    na, nb = norm(a), norm(b)
    return bool(na and nb) and (na == nb or na.startswith(nb) or nb.startswith(na))


def bbc_scorers_for(result: dict, candidates: list[dict]) -> dict | None:
    """BBC scorer rows for the same match, only if they add up to the published score."""
    try:
        day = dateparser.parse(result["date"]).astimezone(TZ).date()
        a_score, o_score = int(float(result.get("arsenalScore"))), int(float(result.get("opponentScore")))
    except Exception:
        return None
    for item in candidates:
        if (
            dateparser.parse(item["date"]).date() == day
            and same_club(item.get("opponent", ""), result.get("opponent", ""))
            and item.get("arsenalScore") == a_score and item.get("opponentScore") == o_score
            and len(item.get("scorers") or []) == a_score + o_score
        ):
            return item
    return None


def all_bbc_matches() -> list[dict]:
    """Fetch BBC's current-day and forward month views across a month boundary."""
    first = NOW.replace(day=1)
    next_month = (first.replace(day=28) + timedelta(days=4)).replace(day=1)
    urls = [
        BBC_FIXTURES_URL,
        f"{BBC_FIXTURES_URL}/{first.year}-{first.month:02d}?filter=fixtures",
        f"{BBC_FIXTURES_URL}/{next_month.year}-{next_month.month:02d}?filter=fixtures",
    ]
    combined: list[dict] = []
    for url in urls:
        html, final_url = get_html(url)
        if html:
            combined.extend(parse_bbc_state_matches(html, final_url))
    unique: dict[tuple, dict] = {}
    for item in combined:
        key = (item.get("date"), item.get("opponent"), item.get("competition"))
        unique.setdefault(key, item)
    return list(unique.values())


def parse_official_pl_fixtures(
    html: str, url: str, now: datetime | None = None
) -> list[dict]:
    now = now or NOW
    text = BeautifulSoup(html, "html.parser").get_text("\n", strip=True)
    pat = re.compile(
        r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\s+"
        r"(\d{1,2})\s+([A-Za-z]+)(?:\s+(\d{4}))?\s*"
        r"(?:(\d{1,2}:\d{2})\s+)?"
        r"(Arsenal\s+v\s+[^\n(]+|[^\n(]+\s+v\s+Arsenal)"
        r"(?:\s+\(([^)\n]+)\))?",
        re.I,
    )
    months = {m.lower(): i for i, m in enumerate([
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ], 1)}
    candidates: list[dict] = []
    for m in pat.finditer(text):
        mon = months.get(m.group(3).lower())
        if not mon:
            continue
        year = int(m.group(4) or now.year)
        dt = datetime(year, mon, int(m.group(2)), tzinfo=TZ)
        if m.group(5):
            hh, mm = map(int, m.group(5).split(":")); dt = dt.replace(hour=hh, minute=mm)
        if dt < now - timedelta(hours=3):
            continue
        fixture = m.group(6).strip()
        parts = re.split(r"\s+v\s+", fixture, maxsplit=1, flags=re.I)
        if len(parts) != 2:
            continue
        home, away = parts
        opponent = away if home.lower() == "arsenal" else home
        candidates.append({
            "date": dt.isoformat(), "dateLabel": safe_strftime(dt, "%a %-d %b"),
            "kickoff": safe_strftime(dt, "%-I:%M%p").lower().replace(":00", "") if m.group(5) else "TBC",
            "opponent": opponent, "competition": "Premier League",
            "homeAway": "home" if home.lower() == "arsenal" else "away",
            "completed": False, "arsenalScore": None, "opponentScore": None,
            "result": "", "url": url, "source": "PremierLeague.com",
            "tvChannel": (m.group(7) or "TBC").strip(),
        })
    return candidates


def official_pl_next_fixture() -> dict | None:
    for source_url in OFFICIAL_PL_FIXTURE_URLS:
        html, final_url = get_html(source_url)
        if not html:
            continue
        candidates = parse_official_pl_fixtures(html, final_url)
        if candidates:
            return min(candidates, key=lambda x: x["date"])
    return None


def reconcile_official_fixture(fixtures: list[dict], official: dict | None) -> list[dict]:
    if not official:
        return fixtures
    official_opponent = re.sub(
        r"\s+", " ", str(official.get("opponent") or "")
    ).strip().lower()
    official_competition = str(official.get("competition") or "").strip().lower()
    try:
        official_day = dateparser.parse(str(official.get("date") or "")).date()
    except Exception:
        official_day = None
    trusted_confirmations = []
    for fixture in fixtures:
        source = str(fixture.get("source") or "")
        try:
            fixture_day = dateparser.parse(str(fixture.get("date") or "")).date()
        except Exception:
            fixture_day = None
        if (
            fixture_day == official_day
            and re.sub(r"\s+", " ", str(fixture.get("opponent") or "")).strip().lower()
            == official_opponent
            and str(fixture.get("competition") or "").strip().lower()
            == official_competition
            and ("Sky Sports" in source or "BBC Sport" in source)
        ):
            trusted_confirmations.append(fixture)

    confirmed_official = dict(official)
    if trusted_confirmations:
        source_names = [
            name for name in ("Sky Sports", "BBC Sport")
            if any(name in str(item.get("source") or "") for item in trusted_confirmations)
        ]
        confirmed_official["source"] = " / ".join(source_names)
        preferred = next(
            (item for item in trusted_confirmations if "Sky Sports" in str(item.get("source") or "")),
            trusted_confirmations[0],
        )
        if preferred.get("url"):
            confirmed_official["url"] = preferred["url"]
        if preferred.get("tvChannel") and preferred.get("tvChannel") != "TBC":
            confirmed_official["tvChannel"] = preferred["tvChannel"]
    reconciled = [
        fixture
        for fixture in fixtures
        if fixture.get("completed")
        or re.sub(r"\s+", " ", str(fixture.get("opponent") or "")).strip().lower()
        != official_opponent
        or str(fixture.get("competition") or "").strip().lower()
        != official_competition
    ]
    reconciled.append(confirmed_official)
    return reconciled


def espn_snapshot() -> tuple[list[dict], int | None, int | None, int | None]:
    competitions = {
        "eng.1": "Premier League", "eng.fa": "FA Cup", "eng.league_cup": "League Cup",
        "uefa.champions": "Champions League", "eng.charity": "FA Community Shield",
    }
    fixtures = []
    for code, name in competitions.items():
        for url in [
            f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/teams/{ARSENAL_ID}/schedule?season={SEASON}",
            f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/teams/arsenal/schedule?season={SEASON}",
        ]:
            data = get_json(url)
            parsed = [parse_fixture(e, name, code) for e in data.get("events", []) or []]
            parsed = [x for x in parsed if x]
            if parsed:
                fixtures.extend(parsed)
                break

    position = points = played = None
    table = get_json(f"https://site.api.espn.com/apis/v2/sports/soccer/eng.1/standings?season={SEASON}")
    entries = []
    for group in table.get("children", []) or []:
        entries.extend((group.get("standings", {}) or {}).get("entries", []) or [])
    for entry in entries:
        if "arsenal" not in entry.get("team", {}).get("displayName", "").lower():
            continue
        stats = {s.get("name"): s.get("value") for s in entry.get("stats", [])}
        position = int(stats["rank"]) if stats.get("rank") else None
        points = int(stats["points"]) if stats.get("points") is not None else None
        played = int(stats["gamesPlayed"]) if stats.get("gamesPlayed") is not None else None
        break
    return fixtures, position, points, played


def snapshot(existing_news: list[dict], existing_arsenal: dict | None = None) -> dict:
    clean_news = clean_arsenal_news(existing_news)
    existing_arsenal = existing_arsenal or {}
    espn_fixtures, position, points, played = espn_snapshot()
    sky_fixtures = all_sky_matches()
    bbc_fixtures = all_bbc_matches()

    official_fixture = official_pl_next_fixture()
    all_fixtures = reconcile_official_fixture(
        sky_fixtures + bbc_fixtures + espn_fixtures, official_fixture
    )
    sky_future = [
        item for item in sky_fixtures
        if not item.get("completed") and dateparser.parse(item["date"]) >= NOW - timedelta(hours=3)
    ]
    bbc_future = [
        item for item in bbc_fixtures
        if not item.get("completed") and dateparser.parse(item["date"]) >= NOW - timedelta(hours=3)
    ]
    existing_next = existing_arsenal.get("nextFixture") or {}
    try:
        existing_next_is_future = (
            not existing_next.get("completed")
            and dateparser.parse(existing_next.get("date", "")) >= NOW - timedelta(hours=3)
        )
    except Exception:
        existing_next_is_future = False
    if existing_next_is_future:
        # A partial or transient Sky/BBC response must not skip a still-upcoming
        # verified match and jump to a later fixture.
        all_fixtures.append(existing_next)
    unique = {}
    for item in all_fixtures:
        key = (item.get("date"), item.get("opponent"), item.get("competition"), item.get("completed"))
        # Sky is inserted first, so it wins duplicate fixture details over ESPN.
        unique.setdefault(key, item)
    fixtures = sorted(unique.values(), key=lambda x: dateparser.parse(x["date"]))

    # Men's first-team last completed match and next scheduled match across ALL competitions.
    past = [x for x in fixtures if x.get("completed") and dateparser.parse(x["date"]) <= NOW]
    future = [x for x in fixtures if not x.get("completed") and dateparser.parse(x["date"]) >= NOW - timedelta(hours=3)]

    # A match that already has a completed result is not the next fixture, even
    # inside the three-hour in-progress window.
    def already_played(item: dict) -> bool:
        try:
            day = dateparser.parse(item["date"]).date()
        except Exception:
            return False
        return any(
            dateparser.parse(done["date"]).date() == day
            and same_club(done.get("opponent", ""), item.get("opponent", ""))
            for done in past
        )

    future = [x for x in future if not already_played(x)]
    last_result = past[-1] if past else None
    next_fixture = future[0] if future else None

    if last_result:
        # Sky is the preferred destination, but ESPN normally carries the structured
        # venue and scoring-play data. Merge those fields for the same completed match.
        try:
            last_day = dateparser.parse(last_result["date"]).date()
        except Exception:
            last_day = None
        same_espn = [
            item for item in espn_fixtures
            if item.get("completed")
            and str(item.get("opponent") or "").casefold() == str(last_result.get("opponent") or "").casefold()
            and last_day
            and dateparser.parse(item["date"]).date() == last_day
        ]
        DIAG["espnMatched"] = bool(same_espn)
        DIAG["espnCompleted"] = sorted({f"{i.get('dateLabel')} {i.get('opponent')}" for i in espn_fixtures if i.get("completed")})[-3:]
        if same_espn:
            details = enrich_completed_result(max(same_espn, key=lambda item: item["date"]))
            last_result = dict(last_result)
            for key in ("stadium", "scorers", "scorersLabel", "summary"):
                if details.get(key):
                    last_result[key] = details[key]
        # The previous edition's nextFixture is this same match once it is played:
        # reuse its verified stadium when the result feeds omit it.
        prior_next = existing_arsenal.get("nextFixture") or {}
        try:
            prior_next_day = dateparser.parse(prior_next.get("date", "")).date()
        except Exception:
            prior_next_day = None
        if (
            prior_next_day
            and last_day == prior_next_day
            and str(prior_next.get("opponent", "")).casefold() == str(last_result.get("opponent", "")).casefold()
            and not last_result.get("stadium")
            and str(prior_next.get("stadium") or "").strip().upper() not in {"", "TBC"}
        ):
            last_result = dict(last_result)
            last_result["stadium"] = prior_next["stadium"]
        # Once a later edition has rolled the next-fixture card on, the reuse
        # above can no longer apply, so a result without ESPN venue data stayed
        # incomplete for good (Tottenham 1-1 Arsenal, 6 Dec 2026). Use the same
        # verified ground table as the next-fixture card when home/away is known.
        if not last_result.get("stadium"):
            ground = home_away_stadium(last_result)
            if ground:
                last_result = dict(last_result)
                last_result["stadium"] = ground
        existing_last = existing_arsenal.get("lastResult") or {}
        if existing_last:
            try:
                existing_day = dateparser.parse(existing_last.get("date", "")).date()
            except Exception:
                existing_day = None
            if (
                existing_day
                and last_day == existing_day
                and str(existing_last.get("opponent", "")).casefold() == str(last_result.get("opponent", "")).casefold()
            ):
                last_result = dict(last_result)
                for key in ("stadium", "scorers", "scorersLabel", "summary"):
                    if not last_result.get(key) and existing_last.get(key):
                        last_result[key] = existing_last[key]
        # BBC Sport's results state lists every goal; ESPN often returns nothing.
        if not last_result.get("scorers") and not str(last_result.get("scorersLabel") or "").strip():
            bbc = bbc_scorers_for(last_result, bbc_results())
            DIAG["bbcScorers"] = bool(bbc)
            if bbc:
                last_result = dict(last_result)
                rows = bbc["scorers"]
                last_result["scorers"] = rows
                last_result["scorersLabel"] = scorers_label(
                    rows, "Arsenal", str(last_result.get("opponent") or ""), len(rows)
                )
        last_result = strip_internal(last_result)
    next_fixture = strip_internal(next_fixture)

    # A Premier League-only fallback can miss a nearer cup or European match.
    # Fail closed once the last verified fixture has expired unless Sky or BBC
    # independently supplies an upcoming men's first-team fixture.
    if not sky_future and not bbc_future and not existing_next_is_future:
        next_fixture = None

    return {
        "lastResult": last_result,
        "nextFixture": next_fixture,
        "leaguePosition": position,
        "points": points,
        "played": played,
        "news": clean_news[:5],
        "sources": ["Sky Sports", "BBC Sport", "PremierLeague.com", "Arsenal.com", "ESPN"],
        "scope": "Arsenal men's first team · all competitions",
    }


def retain_verified_league_position(enriched: dict, existing: dict) -> dict:
    """Do not erase the last verified rank during a transient standings outage."""
    if enriched.get("leaguePosition") is not None:
        return enriched
    position = existing.get("leaguePosition")
    if isinstance(position, int) and 1 <= position <= 20:
        enriched["leaguePosition"] = position
    return enriched


def main() -> None:
    dry_run = "--dry-run" in sys.argv
    path = DATA / "pete.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    existing_arsenal = payload.get("arsenal") or {}
    # Prefer the last published edition for previously verified details
    # (stadium, scorers, upcoming fixture); refresh.py has just rebuilt this block.
    published = published_arsenal()
    for key in ("lastResult", "nextFixture"):
        if published.get(key):
            existing_arsenal = dict(existing_arsenal)
            existing_arsenal[key] = published[key]
    news = (payload.get("sections") or {}).get("Arsenal news", [])
    transfers = (payload.get("arsenal") or {}).get("transfers", [])
    transfer_rumours = (payload.get("arsenal") or {}).get("transferRumours", [])
    clean_news = clean_arsenal_news(news)
    if "sections" in payload and "Arsenal news" in payload["sections"]:
        payload["sections"]["Arsenal news"] = clean_news
    enriched = retain_verified_league_position(snapshot(clean_news, existing_arsenal), existing_arsenal)
    enriched["transfers"] = transfers
    enriched["transferRumours"] = transfer_rumours
    payload["arsenal"] = enriched
    if not dry_run:
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    last = enriched.get("lastResult") or {}
    print("::notice title=Arsenal lastResult::" + json.dumps(
        {**{key: last.get(key) for key in ("dateLabel", "opponent", "result", "stadium", "scorersLabel", "summary", "source")}, **DIAG},
        ensure_ascii=False,
    ))
    print("Arsenal enrichment complete" + (" (dry-run)" if dry_run else ""))


if __name__ == "__main__":
    main()
