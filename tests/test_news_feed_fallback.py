from __future__ import annotations

import importlib.util
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("refresh_feed_fallback", ROOT / "scripts" / "refresh.py")
refresh = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(refresh)

GOOGLE_RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
<item><title>Teddington library reopens - Teddington Nub News</title><link>https://news.google.com/rss/articles/x1</link><pubDate>Thu, 26 Nov 2026 09:00:00 GMT</pubDate></item>
<item><title>Old story - Surrey Comet</title><link>https://news.google.com/rss/articles/x2</link><pubDate>Mon, 02 Nov 2026 09:00:00 GMT</pubDate></item>
</channel></rss>"""

PUBLISHER_RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
<item><title>Hampton Court Palace ice rink opens</title><link>https://www.surreycomet.co.uk/news/1/</link><description>The rink at Hampton Court Palace opens for the season.</description><pubDate>Fri, 27 Nov 2026 08:00:00 GMT</pubDate></item>
<item><title>Stale Surbiton story</title><link>https://www.surreycomet.co.uk/news/2/</link><pubDate>Mon, 02 Nov 2026 08:00:00 GMT</pubDate></item>
</channel></rss>"""


class Response:
    def __init__(self, status: int, content: bytes = b"") -> None:
        self.status_code = status
        self.content = content


class NewsFeedFallbackTests(unittest.TestCase):
    def setUp(self) -> None:
        for key in refresh.FEED_HEALTH:
            refresh.FEED_HEALTH[key].clear()
        self.now = patch.object(refresh, "NOW", datetime(2026, 11, 28, 7, tzinfo=refresh.TZ))
        self.now.start()
        self.sleep = patch("time.sleep", lambda *_: None)
        self.sleep.start()

    def tearDown(self) -> None:
        self.now.stop()
        self.sleep.stop()

    def test_google_news_uses_browser_headers_and_age_limit(self) -> None:
        calls = []
        def fake_get(url, headers=None, timeout=None):
            calls.append(headers)
            return Response(200, GOOGLE_RSS)
        with patch.object(refresh.requests, "get", side_effect=fake_get):
            items = refresh.google_news("Teddington when:7d", 6, 7)
        self.assertEqual([i["title"] for i in items], ["Teddington library reopens"])
        self.assertEqual(items[0]["source"], "Teddington Nub News")
        self.assertIn("Mozilla", calls[0]["User-Agent"])

    def test_google_failure_is_reported_and_returns_nothing(self) -> None:
        with patch.object(refresh.requests, "get", return_value=Response(503)):
            self.assertEqual(refresh.google_news("Kingston when:7d", 6, 7), [])
        self.assertTrue(refresh.FEED_HEALTH["google_failed"])

    def test_no_bing_requests_are_ever_made(self) -> None:
        urls = []
        def fake_get(url, headers=None, timeout=None):
            urls.append(url)
            return Response(503)
        with patch.object(refresh.requests, "get", side_effect=fake_get):
            refresh.google_news("Kingston when:7d", 6, 7)
            refresh.publisher_news("Local news", 6, 7)
        self.assertFalse(any("bing." in url for url in urls))

    def test_publisher_feeds_supply_stories_when_google_is_down(self) -> None:
        def fake_get(url, headers=None, timeout=None):
            if "news.google.com" in url:
                return Response(503)
            if "surreycomet" in url:
                return Response(200, PUBLISHER_RSS)
            return Response(404)
        with patch.object(refresh.requests, "get", side_effect=fake_get):
            result = refresh.local_news()
        self.assertEqual([i["title"] for i in result], ["Hampton Court Palace ice rink opens"])
        self.assertEqual(result[0]["source"], "Surrey Comet")
        self.assertTrue(refresh.FEED_HEALTH["publisher_failed"])

if __name__ == "__main__":
    unittest.main()
