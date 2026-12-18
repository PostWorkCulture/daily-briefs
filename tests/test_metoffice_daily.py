from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "enrich_weather_metoffice", ROOT / "scripts" / "enrich_weather_metoffice.py"
)
metoffice = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(metoffice)

# Structure observed on the Met Office forecast page on 15 October 2026:
# short "Fri 16" tab labels, <time datetime>, condition only in the symbol alt
# text, and rain chance only in the per-day hourly precipitation rows.
DAYS = [
    ("Today", "2026-10-15", "Sunny intervals;", 21, 10, "20% 40% 30% 10% <5%"),
    ("Fri 16", "2026-10-16", "Sunny intervals;", 16, 7, "<5% 30% ≥95% 40% <5%"),
    ("Sat 17", "2026-10-17", "Sunny day;", 14, 7, "<5% 10% 40% 30% <5%"),
    ("Sun 18", "2026-10-18", "Sunny intervals;", 14, 9, "20% 50% 40% 30% 20%"),
    ("Mon 19", "2026-10-19", "Overcast;", 15, 9, "40% 30% 20% 10% <5%"),
    ("Tue 20", "2026-10-20", "Sunny intervals;", 15, 9, "<5% <5% 10% 10% <5%"),
    ("Wed 21", "2026-10-21", "Sunny intervals;", 16, 11, "<5% 10% 20% 10% <5%"),
    ("Thu 22", "2026-10-22", "Sunny intervals;", 15, 10, "<5% <5% <5% <5% <5%"),
]


def fixture_html() -> str:
    tabs = []
    hourly = []
    for label, date, alt, high, low, rain in DAYS:
        tabs.append(
            f'<li><div class="link-display heading-s">'
            f'<h3 class="tab-day" aria-label="{label}"><time datetime="{date}">'
            f'<span class="heading-s">{label}</span></time></h3>'
            f'<div class="weather-day-elements"><div class="weather-symbol">'
            f'<img alt="{alt}"></div>'
            f'<div class="tab-temp temperature-data">'
            f'<span class="tab-temp-high"><span aria-hidden="true">{high}°</span>'
            f'<span class="visually-hidden">Maximum daytime temperature: {high} degrees Celsius;</span></span>'
            f'<span class="tab-temp-low"><span aria-hidden="true">{low}°</span>'
            f'<span class="visually-hidden">Minimum nighttime temperature: {low} degrees Celsius;</span></span>'
            f'</div></div></div></li>'
        )
        cells = "".join(f"<td>{value}</td>" for value in rain.split())
        hourly.append(
            f'<div data-date="{date}"><table><tr class="precipitation-chance-row hourly-table">'
            f"<th>Chance of precipitation</th>{cells}</tr></table></div>"
        )
    return (
        "<html><body><h2>Forecast days</h2><ul>" + "".join(tabs) + "</ul>"
        + "".join(hourly) + "</body></html>"
    )


class MetOfficeDailyForecastTests(unittest.TestCase):

    def test_short_day_labels_produce_seven_days(self) -> None:
        daily = metoffice.daily_blocks(BeautifulSoup(fixture_html(), "html.parser"))
        self.assertEqual(len(daily), 7)
        self.assertEqual(
            [day["date"] for day in daily],
            [d[1] for d in DAYS[:7]],
        )

    def test_conditions_temperatures_and_peak_rain_are_read(self) -> None:
        daily = metoffice.daily_blocks(BeautifulSoup(fixture_html(), "html.parser"))
        self.assertEqual(daily[1]["condition"], "Sunny intervals")
        self.assertEqual(daily[2]["condition"], "Sunny")
        self.assertEqual(daily[4]["condition"], "Overcast")
        self.assertEqual((daily[1]["high"], daily[1]["low"]), (16, 7))
        self.assertEqual(daily[1]["rainChance"], 95)
        self.assertEqual(daily[5]["rainChance"], 10)
        self.assertNotIn("Forecast", [day["condition"] for day in daily])


    def test_hourly_today_reads_time_temperature_rain_and_condition(self) -> None:
        html = (
            '<div data-date="2026-10-15"><table>'
            '<tr class="step-time"><th>Time</th><td>06:00</td><td>09:00</td><td>12:00</td></tr>'
            '<tr class="weather-symbols"><th>Weather</th><td><img alt="Overcast"></td><td><img alt="Light rain"></td><td><img alt="Sunny intervals"></td></tr>'
            '<tr class="step-temp"><th>Temperature</th><td>9°</td><td>12°</td><td>15°</td></tr>'
            '<tr class="step-feels-like"><th>Feels like</th><td>6°</td><td>9°</td><td>13°</td></tr>'
            '<tr class="precipitation-chance-row"><th>Chance of precipitation</th><td>&lt;5%</td><td>70%</td><td>≥95%</td></tr>'
            '</table></div>'
        )
        hourly = metoffice.hourly_today(BeautifulSoup(html, "html.parser"), "2026-10-15")
        self.assertEqual([h["time"] for h in hourly], ["06:00", "09:00", "12:00"])
        self.assertEqual([h["temp"] for h in hourly], [9, 12, 15])
        self.assertEqual([h["rainChance"] for h in hourly], [4, 70, 95])
        self.assertEqual([h["condition"] for h in hourly], ["Overcast", "Light rain", "Sunny intervals"])

    def test_hourly_table_layout_seen_28_nov_is_read(self) -> None:
        html = (
            '<div class="snapshot next-day" data-date="2026-11-28">Saturday 11°C Light rain Rain 50% at 8am</div>'
            '<li class="day-tab active" data-date="2026-11-28">Today 11° 2°</li>'
            '<table class="forecast-table hourly-table" data-date="2026-11-28">'
            '<tr class="step-time"><th>Time</th><th>7am</th><th>8am</th><th>12pm</th><th>1pm</th></tr>'
            '<tr><th>Weather symbols and temperature</th><td><img alt="Overcast">6°</td><td><img alt="Light rain">6°</td><td><img alt="Light rain">9°</td><td><img alt="Cloudy">11°</td></tr>'
            '<tr><th>Feels like temperature</th><td>3°</td><td>3°</td><td>6°</td><td>8°</td></tr>'
            '<tr class="precipitation-chance-row"><th>Chance of precipitation</th><td>&lt;5%</td><td>50%</td><td>30%</td><td>10%</td></tr>'
            '</table>'
        )
        hourly = metoffice.hourly_today(BeautifulSoup(html, "html.parser"), "2026-11-28")
        self.assertEqual([h["time"] for h in hourly], ["07:00", "08:00", "12:00", "13:00"])
        self.assertEqual([h["temp"] for h in hourly], [6, 6, 9, 11])
        self.assertEqual([h["rainChance"] for h in hourly], [4, 50, 30, 10])
        self.assertEqual([h["condition"] for h in hourly], ["Overcast", "Light rain", "Light rain", "Cloudy"])

    def test_hourly_steps_layout_is_read(self) -> None:
        steps = "".join(
            f'<li class="step" data-date="2026-10-15T{h:02d}:00"><time>{h:02d}:00</time><img alt="Light rain"><span>{t}°</span><span>{r}%</span></li>'
            for h, t, r in ((6, 8, 10), (9, 10, 40), (12, 13, 80), (15, 12, 60), (18, 9, 20))
        )
        html = f'<div data-date="2026-10-15">06:00 09:00 12:00 15:00 18:00 8° 10°</div><ul>{steps}</ul>'
        hourly = metoffice.hourly_today(BeautifulSoup(html, "html.parser"), "2026-10-15")
        self.assertEqual([h["time"] for h in hourly], ["06:00", "09:00", "12:00", "15:00", "18:00"])
        self.assertEqual([h["temp"] for h in hourly], [8, 10, 13, 12, 9])
        self.assertEqual(hourly[2]["rainChance"], 80)
        self.assertEqual(hourly[0]["condition"], "Light rain")

    def test_hourly_today_returns_nothing_rather_than_guessing(self) -> None:
        self.assertEqual(metoffice.hourly_today(BeautifulSoup(fixture_html(), "html.parser"), "2026-10-15"), [])
        self.assertEqual(metoffice.hourly_today(BeautifulSoup("<html></html>", "html.parser"), "2026-10-15"), [])


    def test_earlier_hours_are_kept_for_the_same_day_only(self) -> None:
        old = {"hourlyDate": "2026-11-28", "hourly": [{"time": "07:00", "temp": 6}, {"time": "12:00", "temp": 9}, {"time": "16:00", "temp": 10}]}
        new = {"hourlyDate": "2026-11-28", "hourly": [{"time": "16:00", "temp": 11}, {"time": "17:00", "temp": 10}]}
        merged = metoffice.keep_earlier_hours(old, new)
        self.assertEqual([h["time"] for h in merged["hourly"]], ["07:00", "12:00", "16:00", "17:00"])
        self.assertTrue(merged["hourly"][0]["earlier"])
        self.assertEqual(merged["hourly"][2]["temp"], 11)
        other_day = metoffice.keep_earlier_hours(dict(old, hourlyDate="2026-11-27"), new)
        self.assertEqual([h["time"] for h in other_day["hourly"]], ["16:00", "17:00"])


    def test_refresh_carries_todays_hourly_for_the_merge(self) -> None:
        import json, tempfile
        from datetime import datetime
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / "scripts"))
        import refresh
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "pete.json").write_text(json.dumps({"weather": {"hourlyDate": "2026-11-28", "hourly": [{"time": "07:00", "temp": 6}]}}))
            with patch.object(refresh, "DATA", folder), patch.object(refresh, "NOW", datetime(2026, 11, 28, 17, tzinfo=refresh.TZ)):
                self.assertEqual(refresh.carry_todays_hourly({"temp": "9°"})["hourly"][0]["time"], "07:00")
            with patch.object(refresh, "DATA", folder), patch.object(refresh, "NOW", datetime(2026, 11, 29, 5, tzinfo=refresh.TZ)):
                self.assertNotIn("hourly", refresh.carry_todays_hourly({"temp": "9°"}))

    def test_singular_shower_and_cloud_alt_text_do_not_fall_back_to_forecast(self) -> None:
        self.assertEqual(metoffice.condition_from("Heavy shower (day)"), "Heavy showers")
        self.assertEqual(metoffice.condition_from("Light shower (night)"), "Light showers")
        self.assertEqual(metoffice.condition_from("Thick cloud"), "Overcast")
        self.assertEqual(metoffice.condition_from("Light cloud"), "Light cloud")


if __name__ == "__main__":
    unittest.main()
