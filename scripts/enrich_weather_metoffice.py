from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TZ = ZoneInfo("Europe/London")
NOW = datetime.now(TZ)

# Home weather must come from the Met Office only.
HOME_POSTCODE = "KT8 2LE"
HOME_LABEL = "West Molesey, KT8 2LE"
MET_LOCATION = "Hampton W Wks"
MET_URL = "https://weather.metoffice.gov.uk/forecast/gcpsrrk8m?nearestTo=West+Molesey+%28Surrey%29"
UA = {"User-Agent": "Mozilla/5.0 DailyBriefs/4.0 (+https://github.com/PostWorkCulture/daily-briefs)"}

CONDITIONS = [
    "Thunderstorms", "Thunderstorm", "Heavy snow", "Light snow", "Snow",
    "Heavy rain", "Light rain", "Rain", "Heavy showers", "Heavy shower",
    "Light showers", "Light shower", "Showers", "Shower",
    "Heavy drizzle", "Light drizzle", "Drizzle", "Sleet shower", "Sleet", "Hail",
    "Fog", "Mist", "Thick cloud", "Overcast", "Light cloud", "Cloudy",
    "Partly cloudy", "Sunny intervals", "Sunny day", "Sunny",
    "Clear night", "Clear",
]

CONDITION_ALIASES = {
    "Heavy shower": "Heavy showers",
    "Light shower": "Light showers",
    "Shower": "Showers",
    "Thick cloud": "Overcast",
    "Sunny day": "Sunny",
}


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def pct(value: str | None) -> int | None:
    if not value:
        return None
    if value.startswith("<"):
        return 4
    m = re.search(r"\d+", value)
    return int(m.group()) if m else None


def condition_from(text: str) -> str | None:
    lower = text.lower()
    for condition in CONDITIONS:
        if condition.lower() in lower:
            return CONDITION_ALIASES.get(condition, condition)
    return None


def parse_current(text: str) -> tuple[int | None, str | None, int | None]:
    # Met Office summary block: Next hour / 18°C / Cloudy / ... / Rain <5%
    m = re.search(
        r"Next hour\s+(-?\d+)°C(?:\s+\d+ degrees Celsius)?\s+(.+?)\s+Feels like.*?Rain\s+(<5%|\d+%)",
        text,
        re.I | re.S,
    )
    if m:
        block_condition = condition_from(m.group(2))
        return int(m.group(1)), block_condition, pct(m.group(3))
    return None, None, None


def symbol_condition(container) -> str | None:
    """Read the forecast condition from the day card's weather-symbol alt text."""
    if not container:
        return None
    for img in container.find_all("img", alt=True):
        condition = condition_from(img["alt"])
        if condition:
            return condition
    return None


def hourly_peak_rain(soup: BeautifulSoup) -> dict[str, int]:
    """Peak hourly chance of precipitation per date from the Met Office hourly tables."""
    peaks: dict[str, int] = {}
    for section in soup.find_all(attrs={"data-date": True}):
        date_key = str(section.get("data-date", ""))[:10]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_key):
            continue
        for row in section.select("tr.precipitation-chance-row"):
            values = []
            for cell in row.find_all(["td", "th"]):
                text = clean(cell.get_text(" ", strip=True))
                if text.startswith("<"):
                    values.append(4)
                    continue
                m = re.fullmatch(r"[≥>]?\s*(\d+)%", text)
                if m:
                    values.append(int(m.group(1)))
            if values:
                peaks[date_key] = max(peaks.get(date_key, 0), max(values))
    return peaks


def _row_cells(row) -> list:
    """Data cells of an hourly-table row, skipping the row's own heading cell."""
    cells = row.find_all(["td", "th"])
    if cells and cells[0].name == "th" and not re.search(r"\d", cells[0].get_text(" ", strip=True)):
        cells = cells[1:]
    return cells


def _clock(text: str) -> str:
    """'07:00', '7:00', '7am', '12pm' -> 'HH:MM'; '' when the text is not a time."""
    t = text.strip().lower().replace(" ", "")
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", t)
    if m:
        return f"{int(m.group(1)):02d}:{m.group(2)}"
    m = re.fullmatch(r"(\d{1,2})(am|pm)", t)
    if m:
        h = int(m.group(1)) % 12 + (12 if m.group(2) == "pm" else 0)
        return f"{h:02d}:00"
    return ""


def hourly_today(soup: BeautifulSoup, day: str | None = None) -> list[dict]:
    """Hour-by-hour Met Office values for one date: time, temperature, rain chance
    and written condition. Reads the date's hourly table (28 Nov 2026 page:
    <table class="forecast-table hourly-table" data-date=...>, times like '7am',
    a 'Weather symbols and temperature' row). Rows are recognised by class or by
    their header text. Returns [] rather than guessing."""
    day = day or NOW.date().isoformat()
    dated = [el for el in soup.find_all(attrs={"data-date": True}) if str(el.get("data-date", ""))[:10] == day]
    table = next((el for el in dated if el.name == "table"), None) or next((el for el in dated if el.find("tr")), None)
    if table is None:
        return hourly_from_steps(soup, day)
    times: list[str] = []
    temps: list[int | None] = []
    rain: list[int | None] = []
    conditions: list[str | None] = []
    for row in table.find_all("tr"):
        classes = " ".join(row.get("class") or []).lower()
        all_cells = row.find_all(["td", "th"])
        header = clean(all_cells[0].get_text(" ", strip=True)).lower() if all_cells else ""
        cells = _row_cells(row)
        texts = [clean(c.get_text(" ", strip=True)) for c in cells]
        clocks = [_clock(t) for t in texts]
        if not times and sum(bool(c) for c in clocks) >= 2:
            times = clocks
            continue
        if "precipitation" in classes or "chance of" in header or "precipitation" in header:
            rain = [4 if t.startswith("<") else (int(m.group(1)) if (m := re.search(r"(\d+)\s*%", t)) else None) for t in texts]
            continue
        is_temp = ("temp" in classes or "temperature" in header) and "feel" not in classes and "feel" not in header
        if is_temp and not temps:
            temps = [int(m.group(1)) if (m := re.search(r"(-?\d+)\s*°", t)) else None for t in texts]
        if (is_temp or "symbol" in classes or "weather" in header) and not conditions:
            found = [
                (condition_from(img["alt"]) if (img := c.find("img", alt=True)) else None) or condition_from(c.get_text(" ", strip=True))
                for c in cells
            ]
            if any(found):
                conditions = found
    if not times or not temps:
        return hourly_from_steps(soup, day)
    out = []
    for i, time in enumerate(times):
        temp = temps[i] if i < len(temps) else None
        if not time or temp is None:
            continue
        out.append({
            "time": time,
            "temp": temp,
            "rainChance": rain[i] if i < len(rain) else None,
            "condition": conditions[i] if i < len(conditions) else None,
        })
    return out


def hourly_from_steps(soup: BeautifulSoup, day: str) -> list[dict]:
    """Second layout (seen 28 Nov 2026): each hourly step is its own element
    carrying data-date, with the time, temperature, rain chance and a weather
    symbol inside it. Only steps that state both a time and a temperature are used."""
    out, seen = [], set()
    for el in soup.find_all(attrs={"data-date": True}):
        if str(el.get("data-date", ""))[:10] != day:
            continue
        text = clean(el.get_text(" ", strip=True))
        attr_time = next((str(el.get(k)) for k in ("data-time", "data-hour", "data-step-time") if el.get(k)), "")
        m_time = re.search(r"\b(\d{1,2}:\d{2})\b", attr_time) or re.search(r"\b(\d{1,2}:\d{2})\b", text)
        stamp = str(el.get("data-date", ""))
        if not m_time and re.search(r"T\d{2}:\d{2}", stamp):
            m_time = re.search(r"T(\d{2}:\d{2})", stamp)
        m_temp = re.search(r"(-?\d{1,2})\s*°", text)
        if not m_time or not m_temp:
            continue
        time = m_time.group(1).zfill(5)
        if time in seen or len(re.findall(r"\d{1,2}:\d{2}", text)) > 2:
            continue  # a whole-day container, not a single step
        seen.add(time)
        rain = None
        m_rain = re.search(r"(<\s*5|[≥>]?\s*\d{1,3})\s*%", text)
        if m_rain:
            rain = 4 if m_rain.group(1).startswith("<") else int(re.sub(r"\D", "", m_rain.group(1)))
        img = el.find("img", alt=True)
        condition = (condition_from(img["alt"]) if img else None) or condition_from(text)
        out.append({"time": time, "temp": int(m_temp.group(1)), "rainChance": rain, "condition": condition})
    return sorted(out, key=lambda h: h["time"]) if len(out) >= 4 else []


def hourly_diagnostic(soup: BeautifulSoup, day: str | None = None) -> str:
    """Short description of the hourly table structure, logged when parsing fails."""
    day = day or NOW.date().isoformat()
    sections = soup.find_all(attrs={"data-date": True})
    dates = sorted({str(s.get("data-date", ""))[:10] for s in sections})[:4]
    section = next((s for s in sections if str(s.get("data-date", ""))[:10] == day), None)
    rows = []
    for row in (section.find_all("tr") if section else [])[:14]:
        cells = [clean(c.get_text(" ", strip=True))[:10] for c in row.find_all(["td", "th"])[:4]]
        rows.append(f"{'.'.join(row.get('class') or []) or '-'}={cells}")
    todays = [s for s in sections if str(s.get("data-date", ""))[:10] == day][:3]
    samples = [f"<{el.name} {dict((k, (v if isinstance(v, str) else ' '.join(v))[:40]) for k, v in el.attrs.items())}> {clean(el.get_text(' ', strip=True))[:120]}" for el in todays]
    return f"data-date sections={len(sections)} dates={dates} today={'yes' if section else 'no'} rows={rows} samples={samples}"[:1500]


def daily_blocks(soup: BeautifulSoup) -> list[dict]:
    hourly_rain = hourly_peak_rain(soup)
    # Forecast-day cards have headings such as “Today” or “Mon 17 Aug”.
    headings = []
    for h in soup.find_all(["h2", "h3", "h4"]):
        label = clean(h.get_text(" ", strip=True))
        if label == "Today" or re.match(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun)(day)?(?:\s+\d{1,2}(?:\s+[A-Za-z]+)?)?$", label, re.I):
            headings.append(h)

    out = []
    seen_dates = set()
    sequence_date = NOW.date()
    for idx, h in enumerate(headings):
        container = h.parent
        block = clean(container.get_text(" ", strip=True)) if container else clean(h.get_text(" ", strip=True))
        block_container = container
        # Expand one level if the immediate wrapper does not contain temperatures.
        if "Maximum daytime temperature" not in block and container and container.parent:
            block_container = container.parent
            block = clean(block_container.get_text(" ", strip=True))

        temps = re.search(
            r"(-?\d+)°\s*Maximum daytime temperature:.*?(-?\d+)°\s*Minimum nighttime temperature",
            block,
            re.I | re.S,
        )
        if not temps:
            continue

        label = clean(h.get_text(" ", strip=True))
        time_tag = container.find("time", attrs={"datetime": True}) if container else None
        time_date = None
        if time_tag:
            try:
                time_date = datetime.strptime(time_tag["datetime"][:10], "%Y-%m-%d").date()
            except ValueError:
                time_date = None
        if time_date:
            day = time_date
        elif label.lower() == "today":
            day = NOW.date()
        else:
            dm = re.search(r"(\d{1,2})\s+([A-Za-z]+)", label)
            if dm:
                try:
                    candidate = datetime.strptime(f"{dm.group(1)} {dm.group(2)} {NOW.year}", "%d %B %Y").date()
                    if candidate < NOW.date() - timedelta(days=20):
                        candidate = candidate.replace(year=NOW.year + 1)
                    day = candidate
                except Exception:
                    day = sequence_date + timedelta(days=idx)
            else:
                day = sequence_date + timedelta(days=idx)

        if day.isoformat() in seen_dates:
            continue
        seen_dates.add(day.isoformat())

        condition = symbol_condition(container) or symbol_condition(block_container) or condition_from(block) or "Forecast"
        rain_match = re.search(r"Rain\s+(<5%|\d+%)", block, re.I)
        rain_chance = pct(rain_match.group(1)) if rain_match else hourly_rain.get(day.isoformat())
        out.append({
            "date": day.isoformat(),
            "high": int(temps.group(1)),
            "low": int(temps.group(2)),
            "summary": condition,
            "condition": condition,
            "rainChance": rain_chance,
            "source": "Met Office",
        })
        if len(out) >= 7:
            break
    return out


def summary_fallback(text: str) -> list[dict]:
    # Fallback for the compact server-rendered summary used by the Met Office page.
    pattern = re.compile(
        r"(?:^|\s)(Today|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\s+(-?\d+)°C.*?\s+(Sunny intervals|Sunny|Partly cloudy|Cloudy|Overcast|Light rain|Rain|Heavy rain|Light showers|Showers|Heavy showers|Drizzle|Fog|Thunderstorms).*?Rain\s+(<5%|\d+%)",
        re.I | re.S,
    )
    out = []
    for i, m in enumerate(pattern.finditer(text)):
        day = NOW.date() + timedelta(days=i)
        condition = clean(m.group(3)).title().replace("Sunny Intervals", "Sunny intervals").replace("Partly Cloudy", "Partly cloudy")
        out.append({
            "date": day.isoformat(), "high": int(m.group(2)), "low": None,
            "summary": condition, "condition": condition,
            "rainChance": pct(m.group(4)), "source": "Met Office",
        })
        if len(out) >= 7:
            break
    return out


def best_outdoor(daily: list[dict], current_rain: int | None, current_condition: str | None) -> dict:
    today = daily[0] if daily else {}
    condition = today.get("condition") or current_condition or "Forecast"
    rain = today.get("rainChance")
    if rain is None:
        rain = current_rain
    lower = condition.lower()
    wet = any(w in lower for w in ("rain", "shower", "drizzle", "thunder", "snow"))
    if wet:
        label = "Check hourly Met Office forecast"
        detail = f"{condition} expected" + (f" · rain chance around {rain}%" if rain is not None else "")
    elif rain is not None and rain >= 40:
        label = "Drier spells likely best"
        detail = f"{condition} · peak rain chance around {rain}%"
    else:
        label = "Good outdoor day"
        detail = f"{condition}" + (f" · rain chance around {rain}%" if rain is not None else "")
    return {"label": label, "detail": detail, "source": "Met Office"}


def keep_earlier_hours(previous: dict | None, fresh: dict) -> dict:
    """The Met Office page drops hours that have passed. Keep today's earlier
    hourly values from the previous refresh (flagged `earlier`) so the Your day
    line still covers the whole day; never mixes different dates."""
    previous = previous or {}
    new_hours = fresh.get("hourly") or []
    if not new_hours or previous.get("hourlyDate") != fresh.get("hourlyDate"):
        return fresh
    first = new_hours[0].get("time", "")
    earlier = [dict(h, earlier=True) for h in previous.get("hourly") or [] if str(h.get("time", "")) < first]
    if earlier:
        fresh = dict(fresh, hourly=earlier + new_hours)
    return fresh


def met_weather() -> dict:
    try:
        r = requests.get(MET_URL, headers=UA, timeout=30)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        text = clean(soup.get_text(" ", strip=True))
        temp, current_condition, current_rain = parse_current(text)
        daily = daily_blocks(soup) or summary_fallback(text)
        hourly = hourly_today(soup)
        if not hourly:
            print(f"::warning title=Met Office hourly not parsed::{hourly_diagnostic(soup)}")

        if not daily and current_condition is None:
            raise ValueError("Met Office forecast could not be parsed")

        if current_condition is None and daily:
            current_condition = daily[0].get("condition")
        if temp is None and daily:
            temp = daily[0].get("high")

        return {
            "temp": f"{temp}°" if temp is not None else "—",
            "summary": current_condition or "Met Office forecast",
            "condition": current_condition or "Forecast",
            "currentRainChance": current_rain,
            "daily": daily[:7],
            "hourly": hourly,
            "hourlyDate": NOW.date().isoformat(),
            "bestOutdoor": best_outdoor(daily, current_rain, current_condition),
            "source": "Met Office",
            "sourceUrl": MET_URL,
            "location": HOME_LABEL,
            "forecastPoint": MET_LOCATION,
        }
    except Exception as exc:
        # Do not fall back to a non-Met-Office provider: the user explicitly requires Met Office only.
        return {
            "temp": "—", "summary": "Met Office forecast unavailable", "condition": "Unavailable",
            "daily": [], "bestOutdoor": {}, "source": "Met Office", "sourceUrl": MET_URL,
            "location": HOME_LABEL, "forecastPoint": MET_LOCATION, "error": str(exc),
        }


def main() -> None:
    wx = met_weather()
    for name in ("pete", "sofia", "us"):
        path = DATA / f"{name}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["weather"] = wx
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Met Office weather applied for {HOME_POSTCODE}: {wx.get('summary')}")


if __name__ == "__main__":
    main()
