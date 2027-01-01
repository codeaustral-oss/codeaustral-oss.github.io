import json
import http.server
import threading
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPO_ROOT), **kwargs)

    def log_message(self, format, *args):
        pass


class CatalogSearchRegressionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _QuietHandler)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}/index.html"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(
            headless=True,
            chromium_sandbox=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def _open(self, width=1440, height=900):
        context = self.browser.new_context(viewport={"width": width, "height": height})
        page = context.new_page()
        page.set_default_timeout(4000)
        console_errors = []
        page_errors = []
        page.on(
            "console",
            lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
        )
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.goto(self.base_url, wait_until="domcontentloaded")
        return context, page, console_errors, page_errors

    def test_canonical_and_initial_catalog_state(self):
        context, page, console_errors, page_errors = self._open()
        try:
            canonical_el = page.locator('link[rel="canonical"]')
            self.assertEqual(canonical_el.count(), 1, "Missing canonical link tag")
            self.assertEqual(
                canonical_el.get_attribute("href"),
                "https://codeaustral-oss.github.io/",
            )

            self.assertEqual(page.locator(".repo-card:visible").count(), 38)
            for section, count in [("tools", 16), ("datasets", 10), ("work", 12)]:
                self.assertEqual(page.locator(f"#{section} .repo-card:visible").count(), count)
            data = json.loads(page.locator('script[type="application/ld+json"]').text_content())
            org, catalog = data["@graph"]
            self.assertEqual(catalog["publisher"]["@id"], org["@id"])
            self.assertEqual(org["url"], "https://codeaustral.com/")
            self.assertEqual(catalog["url"], canonical_el.get_attribute("href"))
            self.assertIn("https://github.com/codeaustral-oss", org["sameAs"])
            search_input = page.locator("#catalog-search")
            self.assertTrue(search_input.is_visible())
            self.assertEqual(
                page.locator("#catalog-search-status").inner_text().strip(),
                "Showing all 38 items (16 tools, 10 datasets, 12 repositories).",
            )
            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            context.close()

    def test_keyboard_search_finds_single_calculator_and_focuses_result(self):
        context, page, console_errors, page_errors = self._open()
        try:
            # Global "/" shortcut focuses the search input.
            page.keyboard.press("/")
            self.assertEqual(page.evaluate("document.activeElement.id"), "catalog-search")

            # Multi-word task query narrows to the single electrical calculator.
            page.keyboard.type("wire gauge")
            visible_cards = page.locator(".repo-card:visible")
            self.assertEqual(visible_cards.count(), 1)
            self.assertEqual(
                visible_cards.first.locator("strong").inner_text().strip(),
                "electrical-load-calc",
            )
            self.assertTrue(page.locator("#tools").is_visible())
            self.assertFalse(page.locator("#datasets").is_visible())
            self.assertFalse(page.locator("#work").is_visible())
            self.assertEqual(
                page.locator("#catalog-search-status").inner_text().strip(),
                "1 match for \u201cwire gauge\u201d (1 tool).",
            )

            # Pressing Enter moves keyboard focus to the matching calculator link.
            page.keyboard.press("Enter")
            focused_href = page.evaluate("document.activeElement.getAttribute('href')")
            self.assertEqual(
                focused_href,
                "https://codeaustral-oss.github.io/electrical-load-calc/",
            )

            # Escape inside the search box clears the filter and restores all 38 items.
            page.keyboard.press("/")
            page.keyboard.press("Escape")
            self.assertEqual(page.locator("#catalog-search").input_value(), "")
            self.assertEqual(page.locator(".repo-card:visible").count(), 38)
            self.assertTrue(page.locator("#datasets").is_visible())
            self.assertTrue(page.locator("#work").is_visible())
            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            context.close()

    def test_diacritic_and_compound_term_matching(self):
        context, page, console_errors, page_errors = self._open()
        try:
            search_input = page.locator("#catalog-search")
            search_input.fill("cafe margin")
            visible_cards = page.locator(".repo-card:visible")
            self.assertEqual(visible_cards.count(), 1)
            self.assertEqual(
                visible_cards.first.locator("strong").inner_text().strip(),
                "brazil-crop-margin-calc",
            )

            search_input.fill("floor plan")
            titles = [
                el.strip()
                for el in page.locator(".repo-card:visible strong").all_inner_texts()
            ]
            self.assertIn("restaurant-floorplan-calc", titles)
            self.assertIn("restaurant-code-standards", titles)
            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            context.close()

    def test_zero_matches_and_reset_flow(self):
        context, page, console_errors, page_errors = self._open()
        try:
            search_input = page.locator("#catalog-search")
            search_input.fill("zzz-no-such-calculator")

            self.assertEqual(page.locator(".repo-card:visible").count(), 0)
            self.assertFalse(page.locator("#tools").is_visible())
            self.assertFalse(page.locator("#datasets").is_visible())
            self.assertFalse(page.locator("#work").is_visible())
            self.assertTrue(page.locator("#catalog-search-empty").is_visible())
            self.assertIn(
                "zzz-no-such-calculator",
                page.locator("#catalog-search-empty-title").inner_text(),
            )
            self.assertEqual(
                page.locator("#catalog-search-status").inner_text().strip(),
                "No matches for \u201czzz-no-such-calculator\u201d.",
            )

            # XSS check: special HTML characters render strictly as text.
            xss_probe = "<img src=x onerror=window.__xss=1>"
            search_input.fill(xss_probe)
            self.assertIsNone(page.evaluate("window.__xss || null"))
            self.assertIn(
                xss_probe,
                page.locator("#catalog-search-empty-title").inner_text(),
            )

            # Clicking Reset search restores the full catalog and returns focus.
            page.locator("#catalog-search-reset").click()
            self.assertEqual(search_input.input_value(), "")
            self.assertEqual(page.evaluate("document.activeElement.id"), "catalog-search")
            self.assertEqual(page.locator(".repo-card:visible").count(), 38)
            self.assertFalse(page.locator("#catalog-search-empty").is_visible())
            self.assertFalse(page.locator("#catalog-search-clear").is_visible())
            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            context.close()

    def test_clear_button_and_mobile_no_horizontal_overflow(self):
        context, page, console_errors, page_errors = self._open(width=390, height=844)
        try:
            # Verify mobile header nav wraps cleanly with zero horizontal overflow.
            overflow = page.evaluate(
                "document.documentElement.scrollWidth > window.innerWidth"
            )
            self.assertFalse(overflow, "Expected no horizontal overflow at 390px width")

            search_input = page.locator("#catalog-search")
            search_input.fill("menu")
            self.assertEqual(page.locator(".repo-card:visible").count(), 2)
            self.assertTrue(page.locator("#catalog-search-clear").is_visible())

            overflow_filtered = page.evaluate(
                "document.documentElement.scrollWidth > window.innerWidth"
            )
            self.assertFalse(overflow_filtered)

            # Verify touch target height >= 44px on input and clear button.
            input_height = search_input.bounding_box()["height"]
            clear_height = page.locator("#catalog-search-clear").bounding_box()["height"]
            self.assertGreaterEqual(input_height, 44)
            self.assertGreaterEqual(clear_height, 44)

            page.locator("#catalog-search-clear").click()
            self.assertEqual(page.locator(".repo-card:visible").count(), 38)
            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            context.close()

    def test_no_js_keeps_catalog_accessible_without_dead_controls(self):
        context = self.browser.new_context(
            viewport={"width": 1440, "height": 900},
            java_script_enabled=False,
        )
        page = context.new_page()
        try:
            page.goto(self.base_url, wait_until="domcontentloaded")
            self.assertEqual(page.locator(".repo-card:visible").count(), 38)
            # Search toolbar stays hidden when JS is disabled.
            self.assertFalse(page.locator("#catalog-search-form").is_visible())
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main()
