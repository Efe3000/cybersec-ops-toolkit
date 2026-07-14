import unittest
from unittest.mock import patch, MagicMock
from ops.scrape import WebScraper


class TestWebScraper(unittest.TestCase):

    def test_email_extraction(self):
        scraper = WebScraper("http://example.com")
        fake_html = "<p>Contact us at test@example.com or admin@site.org</p>"
        scraper._extract_emails(fake_html)
        self.assertIn("test@example.com", scraper.emails)
        self.assertIn("admin@site.org", scraper.emails)

    def test_no_emails(self):
        scraper = WebScraper("http://example.com")
        fake_html = "<p>No emails here</p>"
        scraper._extract_emails(fake_html)
        self.assertEqual(len(scraper.emails), 0)

    def test_content_extraction(self):
        scraper = WebScraper("http://example.com", selector="p")
        fake_html = "<p>Hello</p><p>World</p>"
        scraper._extract_content(fake_html)
        self.assertEqual(len(scraper.results), 2)

    @patch("requests.get")
    def test_failed_fetch(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        scraper = WebScraper("http://invalid.url")
        result = scraper._fetch_page()
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()