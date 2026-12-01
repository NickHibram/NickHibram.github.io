import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1] / "docs"
PAGES = ["about", "publications", "projects", "news", "cv"]


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.ids = []
        self.nav_links = []
        self.in_nav = False
        self.headings = 0
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "nav":
            self.in_nav = True
        if tag == "h1":
            self.headings += 1
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if self.in_nav and tag == "a":
            self.nav_links.append(attrs)
        for key in ("href", "src", "data"):
            if key in attrs:
                self.links.append(attrs[key])

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_nav = False


class PagesTest(unittest.TestCase):
    def test_home_has_news_awards_and_the_full_publication_list(self):
        home = (ROOT / "index.html").read_text()
        publications = (ROOT / "publications/index.html").read_text()
        self.assertNotIn("Selected publications", home)
        self.assertLess(home.index('id="news"'), home.index('id="awards"'))
        self.assertLess(home.index('id="awards"'), home.index('id="publications"'))
        self.assertEqual(home.count('class="news-row"'), (ROOT / "news/index.html").read_text().count('class="news-row"'))
        for award in ("Google Tech Exchange", "Karsh STEM Scholar", "Splunk HBCU Scholar"):
            self.assertIn(award, home.split('id="awards"', 1)[1])
        for html in (home, publications):
            for paper in ("ai-data-technician", "augmented-reality", "personalized-learning"):
                self.assertIn(f'id="{paper}"', html)
            self.assertEqual(html.count("<summary>Abstract</summary>"), 3)
            self.assertNotIn("<summary>Summary</summary>", html)

    def test_cv_is_a_viewer_for_the_downloadable_pdf(self):
        page = (ROOT / "cv/index.html").read_text()
        self.assertIn('class="pdfViewer"', page)
        self.assertIn('id="pdf-viewport"', page)
        self.assertIn('download="Nicholas-Abram-CV.pdf"', page)
        self.assertNotIn('CV highlights', page)

    def test_five_navigable_pages(self):
        paths = [ROOT / "index.html"] + [ROOT / p / "index.html" for p in PAGES[1:]]
        self.assertEqual(set(ROOT.rglob("*.html")), set(paths))
        for path in paths:
            with self.subTest(page=path):
                doc = Document(path)
                self.assertEqual(doc.headings, 1)
                self.assertEqual(len(doc.ids), len(set(doc.ids)))
                nav = [(path.parent / a["href"]).resolve() for a in doc.nav_links]
                self.assertEqual(nav, paths)
                current = [a["href"] for a in doc.nav_links if a.get("aria-current") == "page"]
                self.assertEqual([(path.parent / h).resolve() for h in current], [path])
                for link in doc.links:
                    parsed = urlsplit(link)
                    if parsed.scheme or parsed.netloc:
                        continue
                    target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
                    if target.is_dir():
                        target /= "index.html"
                    self.assertTrue(target.is_file(), f"{path.name} links to missing {link}")
                    if parsed.fragment and target.suffix == ".html":
                        self.assertIn(unquote(parsed.fragment), Document(target).ids, link)


if __name__ == "__main__":
    unittest.main()
