

import re
import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from ops.utils import (
    save_report, get_timestamp, print_success,
    print_error, print_warning, print_info
)


class WebScraper:

    def __init__(self, url, selector="p"):
        self.url = url
        self.selector = selector
        self.results = []
        self.emails = []

    def _fetch_page(self):
        print_info(f"Fetching: {self.url}")
        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print_error(f"Failed to fetch page: {e}")
            return None

    def _extract_content(self, html):
        #Use BeautifulSoup to extract elements matching the CSS selector.
        soup = BeautifulSoup(html, "html.parser")
        elements = soup.select(self.selector)

        self.results = [
            {"index": i, "text": element.get_text(strip=True)}
            for i, element in enumerate(elements, 1)
            if element.get_text(strip=True)
        ]

        print_success(f"Extracted {len(self.results)} element(s) with selector '{self.selector}'")

    def _extract_emails(self, html):
        pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
        self.emails = list(set(re.findall(pattern, html)))

        if self.emails:
            print_warning(f"Found {len(self.emails)} email address(es):")
            for i, email in enumerate(self.emails, 1):
                print_warning(f"  {i}. {email}")
        else:
            print_info("No email addresses found.")

    def run(self):
        html = self._fetch_page()

        if not html:
            return

        self._extract_content(html)
        self._extract_emails(html)
        self._save_results()

    def _save_results(self):
        report = {
            "tool": "web_scraper",
            "timestamp": get_timestamp(),
            "url": self.url,
            "selector": self.selector,
            "emails_found": self.emails,
            "total_elements": len(self.results),
            "content": self.results
        }
        save_report(report, "reports/scrape_report.json")
        print_success("Scrape complete.")