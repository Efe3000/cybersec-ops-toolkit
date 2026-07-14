
import base64
# import subprocess
from pathlib import Path
from datetime import datetime
from selenium import webdriver

from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from ops.utils import (
    save_report, get_timestamp, print_success,
    print_error, print_info, print_warning
)


class WebAutomation:

    def __init__(self, url, screenshot_path="data/screenshots/shot.png"):
        self.url = url
        self.screenshot_path = screenshot_path
        self.findings = {}

    def _build_driver(self):
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    def _take_screenshot(self, driver):
        Path(self.screenshot_path).parent.mkdir(parents=True, exist_ok=True)
        driver.save_screenshot(self.screenshot_path)
        print_success(f"Screenshot saved: {self.screenshot_path}")
        screenshot_bytes = Path(self.screenshot_path).read_bytes()
        return base64.b64encode(screenshot_bytes).decode()

    def _extract_page_info(self, driver):
        title = driver.title
        current_url = driver.current_url

        links = [
            a.get_attribute("href")
            for a in driver.find_elements(By.TAG_NAME, "a")
            if a.get_attribute("href")
        ]

        inputs = [
            inp.get_attribute("name") or inp.get_attribute("type") or "unknown"
            for inp in driver.find_elements(By.TAG_NAME, "input")
        ]

        print_info(f"Page title: {title}")
        print_info(f"Links found: {len(links)}")
        print_info(f"Input fields found: {len(inputs)}")

        if inputs:
            print_warning(f"Input fields detected: {inputs}")

        return title, current_url, links, inputs


    def run(self):
        print_info(f"Opening: {self.url}")
        driver = self._build_driver()

        try:
            driver.get(self.url)
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            title, current_url, links, inputs = self._extract_page_info(driver)
            screenshot_b64 = self._take_screenshot(driver)

            self.findings = {
                "title": title,
                "url": current_url,
                "links": links,
                "input_fields": inputs,
                "screenshot_b64": screenshot_b64
            }

        except Exception as e:
            print_error(f"Browser error: {e}")

        finally:
            driver.quit()
            print_info("Browser closed.")

        self._save_results()

    def _save_results(self):
        report = {
            "tool": "web_automation",
            "timestamp": get_timestamp(),
            "url": self.url,
            "findings": {
                "title": self.findings.get("title"),
                "url": self.findings.get("url"),
                "total_links": len(self.findings.get("links", [])),
                "input_fields": self.findings.get("input_fields"),
                "screenshot_path": self.screenshot_path
            }
        }
        save_report(report, "reports/web_auto_report.json")
        print_success("Web automation complete.")