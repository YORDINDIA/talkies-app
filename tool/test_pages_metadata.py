"""Verify the published GitHub project-site URLs without contacting the network."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from xml.etree import ElementTree

DOCS = Path(__file__).resolve().parents[1] / "docs"
BASE = "https://yordindia.github.io/talkies-app/"


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        if tag in ("meta", "link"):
            self.tags.append(dict(attrs))


class PagesMetadata(unittest.TestCase):
    def test_sitemap_and_page_identity(self):
        expected = []
        for path in sorted(DOCS.glob("*.html")):
            with self.subTest(page=path.name):
                url = BASE + ("" if path.name == "index.html" else path.name)
                expected.append(url)
                parser = Metadata()
                parser.feed(path.read_text(encoding="utf-8"))
                tags = parser.tags
                self.assertEqual([t["href"] for t in tags if t.get("rel") == "canonical"], [url])
                self.assertEqual([t["content"] for t in tags if t.get("property") == "og:url"], [url])
                for field in ("og:image", "twitter:image"):
                    images = [t["content"] for t in tags if field in (t.get("property"), t.get("name"))]
                    self.assertEqual(len(images), 1)
                    self.assertTrue(images[0].startswith(BASE))
                    self.assertTrue((DOCS / images[0][len(BASE):]).is_file())
                if path.name == "index.html":
                    self.assertCountEqual([(t["hreflang"], t["href"]) for t in tags if "hreflang" in t],
                                          [("en", url), ("x-default", url)])
        sitemap = ElementTree.parse(DOCS / "sitemap.xml")
        self.assertCountEqual([node.text for node in sitemap.findall(".//{*}loc")], expected)


if __name__ == "__main__":
    unittest.main()
