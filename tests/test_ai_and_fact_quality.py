from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import refresh  # noqa: E402
from PIL import Image  # noqa: E402


def story(title, source, url=None, day="2026-11-27"):
    url = url or "https://example.com/" + "".join(c for c in title.lower() if c.isalnum())[:40]
    return {"title": title, "source": source, "url": url, "publishedAt": f"{day}T09:00:00+00:00", "contentType": "article"}


class AiPreferenceTests(unittest.TestCase):
    def test_non_article_pages_are_rejected(self):
        self.assertFalse(refresh.ai_item_is_article(story("Co-Founders & Executives", "Anthropic", "https://www.anthropic.com/company")))
        self.assertFalse(refresh.ai_item_is_article(story("MiniMax Group Inc. (0100.HK) stock price, news, quote", "Yahoo Finance")))
        self.assertTrue(refresh.ai_item_is_article(story("Introducing Claude Opus 5.5", "Anthropic", "https://www.anthropic.com/news/claude-opus-5-5")))
        self.assertTrue(refresh.ai_item_is_article(story("Anthropic denies training Claude to sabotage users", "Unite.AI")))
        self.assertFalse(refresh.ai_item_is_article(story("- Anthropic", "")))

    def test_claude_and_anthropic_lead_newest_first(self):
        items = [
            story("OpenAI launches a new model", "OpenAI", day="2026-11-27"),
            story("Here's why Anthropic stock rallied on Friday", "Yahoo Finance", day="2026-11-27"),
            story("Claude Code gets background agents", "The Verge", day="2026-11-25"),
            story("Introducing Claude Opus 5.5", "Anthropic", "https://www.anthropic.com/news/claude-opus-5-5", day="2026-11-20"),
        ]
        ordered = [x["title"] for x in refresh.anthropic_first(items)]
        # Claude/Anthropic lead, newest first; stock chatter last within the group.
        self.assertEqual(ordered[0], "Claude Code gets background agents")
        self.assertEqual(ordered[1], "Introducing Claude Opus 5.5")
        self.assertEqual(ordered[2], "Here's why Anthropic stock rallied on Friday")
        self.assertEqual(ordered[-1], "OpenAI launches a new model")


def fact(fid, priority="human-first"):
    return {"id": fid, "category": "people", "country": "X", "locationContext": "A · B", "place": "P", "source": "S",
            "sourceUrl": "https://example.com/s", "image": f"https://commons.wikimedia.org/{fid}.jpg", "imagePage": "https://commons.wikimedia.org/wiki/File:x",
            "photoCredit": "c", "fact": f"fact {fid}", "editorialPriority": priority}


class FactImageTests(unittest.TestCase):
    def run_select(self, catalog, used, check):
        with tempfile.TemporaryDirectory() as tmp:
            cat, hist = Path(tmp) / "c.json", Path(tmp) / "h.json"
            cat.write_text(json.dumps(catalog)); hist.write_text(json.dumps({"version": 1, "used": used}))
            with patch.object(refresh, "FACT_CATALOG", cat), patch.object(refresh, "FACT_HISTORY", hist), \
                    patch.object(refresh, "NOW", datetime(2026, 11, 28, 7, tzinfo=ZoneInfo("Europe/London"))):
                chosen = refresh.world_fact_for_today(check)
                return chosen, json.loads(hist.read_text())["used"]

    def test_facts_without_a_high_res_picture_are_skipped(self):
        chosen, used = self.run_select([fact("tiny"), fact("great")], [], lambda f: f["id"] == "great")
        self.assertEqual(chosen["id"], "great")
        self.assertEqual(used[-1], {"date": "2026-11-28", "id": "great"})

    def test_todays_low_res_fact_is_replaced(self):
        chosen, used = self.run_select([fact("tiny"), fact("great")], [{"date": "2026-11-28", "id": "tiny"}], lambda f: f["id"] == "great")
        self.assertEqual(chosen["id"], "great")
        self.assertEqual([row["id"] for row in used], ["great"])

    def test_no_high_res_candidate_fails_instead_of_publishing_low_res(self):
        with self.assertRaises(RuntimeError):
            self.run_select([fact("tiny")], [], lambda f: False)

    def test_cache_refuses_a_small_picture(self):
        buf = BytesIO(); Image.new("RGB", (429, 189)).save(buf, "JPEG")
        class R:
            content = buf.getvalue()
            def raise_for_status(self): pass
        with tempfile.TemporaryDirectory() as tmp, patch.object(refresh, "SCENERY_IMAGE_DIR", Path(tmp)), \
                patch.object(refresh.requests, "get", lambda *a, **k: R()), patch.object(refresh, "warn", lambda *a, **k: None):
            item = fact("tiny")
            refresh.cache_world_fact_image(item)
            self.assertNotIn("localImage", item)
            self.assertFalse((Path(tmp) / "world-fact.webp").exists())

    def test_check_fact_image_measures_the_download(self):
        def make(w, h):
            buf = BytesIO(); Image.new("RGB", (w, h)).save(buf, "JPEG")
            class R:
                content = buf.getvalue()
                def raise_for_status(self): pass
            return R()
        refresh._FACT_IMAGES.clear()
        with patch.object(refresh, "warn", lambda *a, **k: None):
            with patch.object(refresh.requests, "get", lambda *a, **k: make(429, 189)):
                self.assertFalse(refresh.check_fact_image(fact("small")))
            with patch.object(refresh.requests, "get", lambda *a, **k: make(2400, 1600)):
                self.assertTrue(refresh.check_fact_image(fact("big")))
        refresh._FACT_IMAGES.clear()


if __name__ == "__main__":
    unittest.main()
