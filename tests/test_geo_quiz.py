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


if __name__ == "__main__":
    unittest.main()
