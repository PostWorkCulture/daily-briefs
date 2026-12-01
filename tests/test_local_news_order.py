from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


def load_refresh():
    spec = importlib.util.spec_from_file_location("refresh_news_order", ROOT / "scripts" / "refresh.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


refresh = load_refresh()


class LocalNewsOrderTests(unittest.TestCase):
    def test_newest_articles_are_first_and_limit_is_applied(self) -> None:
        items = [
            {"title": "Old", "publishedAt": "2026-08-25T09:00:00+01:00"},
            {"title": "Undated", "publishedAt": ""},
            {"title": "Newest", "publishedAt": "2026-08-28T08:00:00+01:00"},
            {"title": "Middle", "publishedAt": "2026-08-27T12:00:00+01:00"},
        ]

        result = refresh.newest_news(items, 3)

        self.assertEqual([item["title"] for item in result], ["Newest", "Middle", "Old"])

    def test_scope_accepts_only_named_or_genuinely_nearby_places(self) -> None:
        accepted = (
            "Hurst Pool refurbishment update",
            "East Molesey residents back riverside plan",
            "Who runs Kingston upon Thames?",
            "Council regrets Hampton Wick parking error",
            "Hampton, Surrey residents oppose high street closure",
            "Newts in danger at Teddington park pond",
            "Concours of Elegance Hampton Court returns",
            "Walton & Hersham FC fans stage bar boycott",
            "CCTV installed at Thames Ditton open space",
            "Plans revealed for homes beside Esher bypass",
            "New seating area proposed for Surbiton cafe",
            "Hinchley Wood school announces expansion",
            "River warning issued in Sunbury-on-Thames",
        )
        rejected = (
            "Zendaya celebrates her best year yet",
            "Elmbridge publishes borough-wide spending plan",
            "Surrey house prices ranked from highest to lowest",
            "Kingston, Jamaica prepares for tropical storm",
            "New student centre opens at Hampton University",
            "East Hampton mansion sells for record price",
            "Who should I draft: Omarion Hampton or Drake London?",
            "Walton County approves new highway",
            "Kingston upon Hull unveils waterfront plans",
        )

        for title in accepted:
            with self.subTest(title=title):
                self.assertTrue(refresh.local_news_item_is_in_scope({"title": title, "summary": ""}))
        for title in rejected:
            with self.subTest(title=title):
                self.assertFalse(refresh.local_news_item_is_in_scope({"title": title, "summary": ""}))

    def test_local_news_filters_before_sorting_and_limiting(self) -> None:
        accepted = [
            {
                "title": f"Teddington local update {index}",
                "summary": "",
                "publishedAt": f"2026-08-{20 + index // 4:02d}T{8 + index % 4:02d}:00:00+01:00",
                "url": f"https://example.com/local-{index}",
            }
            for index in range(16)
        ]
        rejected = {
            "title": "National celebrity story with no local place",
            "summary": "",
            "publishedAt": "2026-09-01T10:00:00+01:00",
            "url": "https://example.com/not-local",
        }

        now = refresh.datetime(2026, 8, 25, 12, tzinfo=refresh.TZ)
        with patch.object(refresh, "google_news", return_value=[rejected, *accepted]), patch.object(refresh, "NOW", now), \
                patch.object(refresh, "publisher_news", return_value=[]):
            result = refresh.local_news()

        self.assertEqual(len(result), 12)
        self.assertNotIn(rejected["title"], {item["title"] for item in result})
        dates = [item["publishedAt"] for item in result]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_news_window_helper_drops_old_undated_and_future_items(self) -> None:
        now = refresh.datetime(2026, 11, 27, 12, tzinfo=refresh.TZ)
        items = [
            {"title": "fresh", "publishedAt": "2026-11-26T09:00:00+00:00"},
            {"title": "edge", "publishedAt": "2026-11-20T12:30:00+00:00"},
            {"title": "old", "publishedAt": "2026-11-20T09:00:00+00:00"},
            {"title": "undated", "publishedAt": ""},
            {"title": "future", "publishedAt": "2026-12-01T09:00:00+00:00"},
        ]
        kept = refresh.within_news_window(items, now=now)
        self.assertEqual([item["title"] for item in kept], ["fresh", "edge"])

    def test_hampton_court_counts_as_home_area_and_is_kept(self) -> None:
        items = [
            {"title": "Teddington market reopens", "summary": "", "source": "Teddington Nub News", "url": "https://teddington.nub.news/m", "publishedAt": "2026-11-27T10:00:00+00:00"},
            {"title": "Hampton Court Palace ice rink opens for the season", "summary": "", "source": "Surrey Comet", "url": "https://www.surreycomet.co.uk/hc", "publishedAt": "2026-11-25T10:00:00+00:00"},
        ]
        result = refresh.select_local_news(items, 12)
        # 1 Dec 2026 (Pete): shown newest first; the home-area story is kept and flagged.
        self.assertEqual([item["title"] for item in result], ["Teddington market reopens", "Hampton Court Palace ice rink opens for the season"])
        self.assertTrue(result[1]["homeArea"])

    def test_home_area_wins_a_place_but_display_is_newest_first(self) -> None:
        others = [{"title": f"Teddington story {i}", "summary": "", "url": f"https://example.com/t{i}",
                   "publishedAt": f"2026-11-{20 + i:02d}T10:00:00+00:00"} for i in range(3)]
        home = {"title": "East Molesey fair returns", "summary": "", "url": "https://example.com/m", "publishedAt": "2026-11-18T10:00:00+00:00"}
        result = refresh.local_display(others + [home], 2)
        self.assertEqual([item["title"] for item in result], ["Teddington story 2", "East Molesey fair returns"])

    def test_local_news_is_seven_days_only_and_never_widened(self) -> None:
        now = refresh.datetime(2026, 8, 25, 12, tzinfo=refresh.TZ)
        stale = [
            {"title": f"Teddington archive story {i}", "summary": "", "url": f"https://example.com/old-{i}",
             "publishedAt": f"2026-08-{10 + i:02d}T09:00:00+01:00"}
            for i in range(8)
        ]
        fresh = [{"title": "Teddington library reopens", "summary": "", "url": "https://example.com/new",
                  "publishedAt": "2026-08-24T09:00:00+01:00"}]
        queries = []
        def fake_google_news(query, limit=6, max_age_days=4):
            queries.append((query, max_age_days))
            return [*stale, *fresh]
        with patch.object(refresh, "google_news", side_effect=fake_google_news), patch.object(refresh, "NOW", now), \
                patch.object(refresh, "publisher_news", return_value=[]):
            result = refresh.local_news()
        self.assertEqual([item["title"] for item in result], ["Teddington library reopens"])
        self.assertTrue(queries and all(days == 7 and "when:7d" in query for query, days in queries))

    def test_routine_sports_results_are_rejected_but_significant_sports_news_is_kept(self) -> None:
        rejected = (
            "Walton & Hersham FC lose 2-1 in league result",
            "Kingston rugby match report: hosts beaten by 12 points",
        )
        accepted = (
            "New community sports centre opens in Kingston upon Thames",
            "Teddington hockey club unveils new community pitch",
            "Hampton Court hosts major family cycling festival",
        )

        for title in rejected:
            with self.subTest(title=title):
                self.assertFalse(refresh.local_news_item_is_in_scope({"title": title, "summary": ""}))
        for title in accepted:
            with self.subTest(title=title):
                self.assertTrue(refresh.local_news_item_is_in_scope({"title": title, "summary": ""}))

    def test_selection_prioritises_family_activities_and_local_publications(self) -> None:
        ordinary = [
            {
                "title": f"Kingston planning update {index}",
                "summary": "",
                "source": "National News",
                "url": f"https://example.com/{index}",
                "publishedAt": f"2026-09-{index + 1:02d}T09:00:00+01:00",
            }
            for index in range(6)
        ]
        family = {
            "title": "Teddington family Halloween trail announced",
            "summary": "",
            "source": "National News",
            "url": "https://example.com/family",
            "publishedAt": "2026-08-20T09:00:00+01:00",
        }
        local_paper = {
            "title": "Surbiton library programme expands",
            "summary": "",
            "source": "Surrey Comet",
            "url": "https://www.surreycomet.co.uk/example",
            "publishedAt": "2026-08-21T09:00:00+01:00",
        }

        result = refresh.select_local_news([*ordinary, family, local_paper], 4)

        self.assertIn(family, result)
        self.assertIn(local_paper, result)
        self.assertEqual(
            [item["publishedAt"] for item in result],
            sorted((item["publishedAt"] for item in result), reverse=True),
        )
        self.assertTrue(next(item for item in result if item["title"] == family["title"])["familyActivity"])
        self.assertTrue(next(item for item in result if item["title"] == local_paper["title"])["localPublication"])

    def test_selection_prioritises_home_area_molesey_news(self) -> None:
        kingston_items = [
            {
                "title": f"Kingston shopping update {index}",
                "summary": "",
                "source": "Kingston Nub News",
                "url": f"https://kingston.nub.news/{index}",
                "publishedAt": f"2026-10-{index + 1:02d}T10:00:00+01:00",
            }
            for index in range(8)
        ]
        teddington_items = [
            {
                "title": f"Teddington traffic notice {index}",
                "summary": "",
                "source": "Teddington Nub News",
                "url": f"https://teddington.nub.news/{index}",
                "publishedAt": f"2026-10-{index + 1:02d}T11:00:00+01:00",
            }
            for index in range(5)
        ]
        molesey_home = {
            "title": "East Molesey riverside repair work completed",
            "summary": "Thames Water concludes emergency repair work along East Molesey reach.",
            "source": "BBC",
            "url": "https://www.bbc.co.uk/news/molesey-water",
            "publishedAt": "2026-09-30T08:00:00+01:00",
        }
        hurst_pool = {
            "title": "Hurst Pool refurbishment update",
            "summary": "Elmbridge Borough Council shares progress on West Molesey pool.",
            "source": "Elmbridge Borough Council",
            "url": "https://www.elmbridge.gov.uk/hurst-pool-update",
            "publishedAt": "2026-09-17T09:00:00+01:00",
        }

        candidates = [*kingston_items, *teddington_items, molesey_home, hurst_pool]
        result = refresh.select_local_news(candidates, 16)

        # Both home area items are selected
        titles = [item["title"] for item in result]
        self.assertIn(molesey_home["title"], titles)
        self.assertIn(hurst_pool["title"], titles)
        # Home area items are flagged
        self.assertTrue(next(item for item in result if item["title"] == molesey_home["title"])["homeArea"])
        self.assertTrue(next(item for item in result if item["title"] == hurst_pool["title"])["homeArea"])
        # 1 Dec 2026 (Pete): home-area stories win a place, the whole list is newest first
        stamps = [item["publishedAt"] for item in result]
        self.assertEqual(stamps, sorted(stamps, reverse=True))
        # Home area story is visible in the top 10 displayed stories
        top_10_titles = titles[:10]
        self.assertIn(molesey_home["title"], top_10_titles)


if __name__ == "__main__":
    unittest.main()
