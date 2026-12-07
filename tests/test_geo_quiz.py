import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "geo-quiz.json"


class GeoQuizCatalogueTests(unittest.TestCase):
    def setUp(self):
        self.bank = json.loads(DATA.read_text(encoding="utf-8"))
        self.questions = self.bank["questions"]

    def test_catalogue_shape(self):
        self.assertEqual(self.bank["perDay"], 3)
        self.assertRegex(self.bank["startDate"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertGreaterEqual(len(self.questions), 90, "at least a month of questions")
        self.assertEqual(len(self.questions) % 3, 0, "the cycle should end on a full day")

    def test_each_question_is_answerable_and_sourced(self):
        ids, texts = set(), set()
        for q in self.questions:
            with self.subTest(q=q.get("id")):
                self.assertNotIn(q["id"], ids)
                self.assertNotIn(q["question"], texts)
                ids.add(q["id"])
                texts.add(q["question"])
                self.assertTrue(q["question"].endswith("?"))
                self.assertEqual(len(q["wrong"]), 3)
                self.assertEqual(len({q["answer"], *q["wrong"]}), 4)
                self.assertTrue(q["explanation"].strip())
                self.assertTrue(q["sourceUrl"].startswith("https://en.wikipedia.org/wiki/"))
                self.assertIn(q["region"], {"europe", "world"})

    def test_europe_preferred_but_world_included(self):
        # Pete, 1 Dec 2026: prefer Europe, still include other countries.
        days = [self.questions[i:i + 3] for i in range(0, len(self.questions), 3)]
        europe = sum(q["region"] == "europe" for q in self.questions)
        self.assertGreaterEqual(europe / len(self.questions), 0.6)
        self.assertGreater(len(self.questions) - europe, 0)
        later = days[3:]  # 29 Nov-1 Dec were published before the change
        self.assertTrue(all(any(q["region"] == "europe" for q in d) for d in later))
        self.assertGreaterEqual(sum(sum(q["region"] == "europe" for q in d) >= 2 for d in later) / len(later), 0.85)
        for d in days:
            self.assertEqual(len({q["answer"] for q in d}), 3)

    def test_few_water_questions_from_7_december(self):
        # Pete, 7 Dec 2026: too many river/sea questions; prefer population, wars,
        # name changes, what countries are famous for and cuisine.
        import re
        water = re.compile(r"\b(?:rivers?|seas?|oceans?|lakes?|loch|straits?|gulf|bay|delta|fjords?|falls|canal|lagoon|flows?)\b", re.I)
        upcoming = self.questions[24:]  # day 8 (7 Dec) onwards
        self.assertLessEqual(sum(bool(water.search(q["question"])) for q in upcoming), 3)


if __name__ == "__main__":
    unittest.main()
