import unittest
from pathlib import Path
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
SITE_ORIGIN = "https://www.sushrutthorat.com"


class SiteStructureTests(unittest.TestCase):
    def test_contact_fields_are_required(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('<input name="name" autocomplete="name" required>', page)
        self.assertIn(
            '<input name="email" type="email" autocomplete="email" required>',
            page,
        )
        self.assertIn('<textarea name="message" rows="4" required>', page)

    def test_jee_page_is_linked_from_writing(self):
        teaching = (ROOT / "portfolio/content/teaching.md").read_text(encoding="utf-8")
        writing = (ROOT / "portfolio/content/writing.md").read_text(encoding="utf-8")
        self.assertNotIn("Books for JEE preparation", teaching)
        self.assertIn("## Selected presentations and posts", writing)
        self.assertIn("[Page](./jee_prep/)", writing)
        self.assertTrue((ROOT / "portfolio/jee_prep/index.html").is_file())

    def test_jee_page_is_hidden_with_the_portfolio(self):
        page = (ROOT / "portfolio/jee_prep/index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex, nofollow">', page)
        self.assertIn(
            '<link rel="canonical" href="https://www.sushrutthorat.com/portfolio/jee_prep/">',
            page,
        )

        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Disallow: /portfolio/", robots)

    def test_public_pages_are_exposed_and_portfolio_is_hidden(self):
        homepage = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="index, follow">', homepage)
        self.assertNotIn('href="/portfolio', homepage)
        self.assertIn('href="/research/"', homepage)

        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *\nDisallow: /portfolio/", robots)

        portfolio_root = ROOT / "portfolio"
        for page_path in portfolio_root.rglob("*.html"):
            with self.subTest(page=page_path.relative_to(ROOT)):
                page = page_path.read_text(encoding="utf-8")
                self.assertIn(
                    '<meta name="robots" content="noindex, nofollow">',
                    page,
                )

        self.assertFalse((ROOT / "assets/cv.pdf").exists())
        self.assertTrue((portfolio_root / "assets/cv.pdf").is_file())
        portfolio = (portfolio_root / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="./assets/cv.pdf"', portfolio)

    def test_sitemap_covers_public_pages_and_is_advertised(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn(f"Sitemap: {SITE_ORIGIN}/sitemap.xml", robots)

        sitemap = ElementTree.parse(ROOT / "sitemap.xml")
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locations = {
            element.text for element in sitemap.findall("sm:url/sm:loc", namespace)
        }
        research_root = ROOT / "research"
        research_pages = list(research_root.rglob("index.html"))
        self.assertIn(research_root / "index.html", research_pages)
        self.assertGreater(len(research_pages), 1)
        crawler_rules = RobotFileParser()
        crawler_rules.parse(robots.splitlines())
        expected = {f"{SITE_ORIGIN}/"}
        for page_path in research_pages:
            route = page_path.parent.relative_to(ROOT).as_posix()
            url = f"{SITE_ORIGIN}/{route}/"
            expected.add(url)
            with self.subTest(url=url):
                page = page_path.read_text(encoding="utf-8")
                self.assertIn(f'<link rel="canonical" href="{url}">', page)
                self.assertIn('<meta name="robots" content="index, follow">', page)
                for crawler in ("Googlebot", "OAI-SearchBot"):
                    self.assertTrue(crawler_rules.can_fetch(crawler, url))
                    self.assertFalse(crawler_rules.can_fetch(crawler, f"{SITE_ORIGIN}/portfolio/"))

        self.assertEqual(locations, expected)


if __name__ == "__main__":
    unittest.main()
