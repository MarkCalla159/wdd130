"""Lightweight checks for the WDD 130 GitHub Pages home page."""

from html.parser import HTMLParser
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.ids = set()
        self.links = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.tags.append((tag, attributes))
        if "id" in attributes:
            self.ids.add(attributes["id"])
        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"])
        if tag == "img":
            self.images.append(attributes)


class StaticHomePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "styles" / "styles.css").read_text(encoding="utf-8")
        cls.page = PageParser()
        cls.page.feed(cls.html)

    def test_page_has_accessible_landmarks_and_skip_link(self):
        tags = [tag for tag, _ in self.page.tags]
        self.assertIn("header", tags)
        self.assertIn("main", tags)
        self.assertIn("footer", tags)
        self.assertTrue(any(tag == "nav" and attrs.get("aria-label") for tag, attrs in self.page.tags))
        self.assertIn('href="#main-content"', self.html)

    def test_every_internal_anchor_has_a_destination(self):
        for href in self.page.links:
            if href.startswith("#"):
                self.assertIn(href[1:], self.page.ids, f"Missing anchor destination: {href}")

    def test_existing_course_pages_and_assets_are_referenced(self):
        self.assertIn("quiz.html", self.page.links)
        self.assertIn("wwr/", self.page.links)
        image_sources = {image.get("src") for image in self.page.images}
        self.assertEqual(
            image_sources,
            {"images/pictur'merollin'.jpg", "images/alto-de-la-alianza.jpg"},
        )
        self.assertTrue(all(image.get("alt") for image in self.page.images))

    def test_styles_include_responsive_and_accessibility_support(self):
        self.assertIn("@media (max-width: 760px)", self.css)
        self.assertIn("@media (max-width: 540px)", self.css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.css)
        self.assertIn(":focus-visible", self.css)

    def test_project_links_are_relative_for_github_pages(self):
        self.assertNotIn("/wwr/", self.page.links)
        self.assertNotIn("/quiz.html", self.page.links)


if __name__ == "__main__":
    unittest.main()
