import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from enrich_weather_v2 import england_place, exact_commons_photo, met_office_heading_place


class EnglandPlaceTests(unittest.TestCase):
    def test_topcliffe_photo_uses_verified_original_and_source_page(self):
        photo = exact_commons_photo("Topcliffe", "Topcliffe", "North Yorkshire")
        self.assertEqual(
            photo["src"],
            "https://upload.wikimedia.org/wikipedia/commons/4/4c/Church_Street_from_above_-_geograph.org.uk_-_6179037.jpg",
        )
        self.assertEqual(
            photo["page"],
            "https://commons.wikimedia.org/wiki/File:Church_Street_from_above_-_geograph.org.uk_-_6179037.jpg",
        )
        self.assertIn("Gordon Hatton", photo["credit"])
        self.assertIn("Topcliffe", photo["alt"])

    def test_albemarle_has_verified_county(self):
        self.assertEqual(england_place("Albemarle"), ("Albemarle", "Northumberland"))

    def test_met_office_observation_heading_supplies_county(self):
        self.assertEqual(
            met_office_heading_place("Albemarle (Northumberland) last 24 hours weather"),
            ("Albemarle", "Northumberland"),
        )

    def test_heading_without_county_is_rejected(self):
        self.assertIsNone(met_office_heading_place("Albemarle last 24 hours weather"))

    def test_kielder_has_verified_exact_place_photo(self):
        photo = exact_commons_photo("Kielder Castle", "Kielder", "Northumberland")
        self.assertEqual(
            photo["page"],
            "https://commons.wikimedia.org/wiki/File:Kielder_water_uk_-_panoramio.jpg",
        )
        self.assertIn("Kielder", photo["alt"])

    def test_northolt_has_verified_exact_place_photo(self):
        photo = exact_commons_photo("Northolt", "Northolt", "Greater London")
        self.assertEqual(
            photo["page"],
            "https://commons.wikimedia.org/wiki/File:Northolt_clock_tower_-_geograph.org.uk_-_7246077.jpg",
        )
        self.assertIn("Northolt", photo["alt"])

    def test_warcop_range_has_verified_place_and_photo(self):
        self.assertEqual(england_place("Warcop Range"), ("Warcop", "Cumbria"))
        photo = exact_commons_photo("Warcop Range", "Warcop", "Cumbria")
        self.assertEqual(
            photo["page"],
            "https://commons.wikimedia.org/wiki/File:Warcop_-_geograph.org.uk_-_30200.jpg",
        )
        self.assertIn("Warcop", photo["alt"])

    def test_bridgefoot_is_the_cumbrian_village_with_exact_place_photo(self):
        self.assertEqual(england_place("Bridgefoot"), ("Bridgefoot", "Cumbria"))
        photo = exact_commons_photo("Bridgefoot", "Bridgefoot", "Cumbria")
        self.assertEqual(
            photo["page"],
            "https://commons.wikimedia.org/wiki/File:The_main_road_through_Bridgefoot_-_geograph.org.uk_-_4249358.jpg",
        )
        self.assertIn("Bridgefoot", photo["alt"])

    def test_spadeadam_has_verified_exact_place_photo(self):
        self.assertEqual(england_place("Spadeadam No 2"), ("Spadeadam", "Cumberland"))
        photo = exact_commons_photo("Spadeadam No 2", "Spadeadam", "Cumberland")
        self.assertEqual(
            photo["page"],
            "https://commons.wikimedia.org/wiki/File:Entrance_to_RAF_Spadeadam,_1989_-_geograph.org.uk_-_4292063.jpg",
        )
        self.assertIn("Spadeadam", photo["alt"])

    def test_wiggonholt_has_verified_exact_place_photo(self):
        photo = exact_commons_photo("Wiggonholt", "Wiggonholt", "West Sussex")
        self.assertEqual(
            photo["page"],
            "https://commons.wikimedia.org/wiki/File:Pulborough_Brooks.JPG",
        )
        self.assertIn("Wiggonholt", photo["alt"])


if __name__ == "__main__":
    unittest.main()


class CommonsRetryAndAltTests(unittest.TestCase):
    """9 Dec 2026: a throttled Commons request is retried; Wikidata boilerplate is not alt text."""

    def test_throttled_request_is_retried(self):
        from unittest.mock import MagicMock, patch
        import enrich_weather_v2 as w
        busy, ok = MagicMock(status_code=429, headers={"Retry-After": "0"}), MagicMock(status_code=200, headers={})
        with patch.object(w.requests, "get", side_effect=[busy, ok]) as get, patch.object(w.time, "sleep") as sleep:
            self.assertIs(w.commons_get({"action": "query"}), ok)
        self.assertEqual(get.call_count, 2)
        sleep.assert_called_once()

    def test_wikidata_boilerplate_is_dropped_from_alt(self):
        import enrich_weather_v2 as w
        desc = "Chillingham Castle Wikidata has entry Chillingham Castle (Q1072990) with data related to this item."
        self.assertEqual(w.photo_alt(desc, "Chillingham", "Northumberland"), "Chillingham Castle")
        self.assertEqual(w.photo_alt("", "Chillingham", "Northumberland"), "Chillingham, Northumberland")
