import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from build_pages import LEAD_API, SITE, build_pages


class CompanyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.out = Path(temp.name)
        build_pages(cls.out)
        cls.docs = {
            path.relative_to(cls.out)
            .as_posix()
            .removesuffix("index.html"): BeautifulSoup(
                path.read_text("utf8"), "html.parser"
            )
            for path in cls.out.rglob("index.html")
        }

    def test_company_pages(self):
        for route, kind in [
            ("o-studii/", "AboutPage"),
            ("kontakty/", "ContactPage"),
            ("ceny/", "WebPage"),
        ]:
            doc = self.docs[route]
            data = json.loads(
                doc.select_one('script[type="application/ld+json"]').string
            )
            self.assertEqual(data["@type"], kind)
            self.assertEqual(
                data["breadcrumb"]["itemListElement"][-1]["item"], SITE + route
            )
            for filename in ("llms.txt", "llms-full.txt", "sitemap.xml"):
                self.assertIn(SITE + route, (self.out / filename).read_text("utf8"))
            self.assertEqual(
                doc.select_one(".menu [aria-current]")["href"], "/" + route
            )
            self.assertNotRegex(str(doc), r"@gmail\.com|mailto:|tel:|t\.me/")

    def test_navigation(self):
        for route, doc in self.docs.items():
            if route.startswith("raboty/"):
                continue
            self.assertEqual(len(doc.select(".mast .menu > *")), 5, route)
            self.assertEqual(doc.select_one(".service-toggle").text, "Услуги", route)
            self.assertEqual(len(doc.select(".service-options a")), 3, route)
            self.assertFalse(doc.select(".service-menu[open]"), route)
            self.assertEqual(len(doc.select("footer .site-end nav")), 2, route)
            self.assertFalse(doc.select("footer .text-link, footer .studio-end"), route)
            self.assertFalse(doc.select(".back-top, .skip-film"), route)
            self.assertNotIn("К форматам работы", doc.get_text(), route)
            self.assertIsNotNone(doc.select_one("body > header .mast"), route)
            targets = {
                urljoin(SITE + route, a["href"]) for a in doc.select(".mast .menu a")
            }
            for path in ("o-studii/", "kontakty/", "ceny/"):
                self.assertIn(SITE + path, targets, route)

    def test_contact(self):
        contact = self.docs["kontakty/"]
        self.assertEqual(len(contact.select("form")), 1)
        form = contact.select_one("#request .brief")
        self.assertEqual(form["action"], LEAD_API)
        self.assertEqual(form["data-offer"], "Обсудить проект")
        self.assertEqual(form.select_one("input")["id"], "contact")
        self.assertIsNotNone(
            contact.select_one(".lead-confirmation[hidden] #receipt-title")
        )

    def test_price(self):
        doc = self.docs["ceny/"]
        self.assertEqual(len(doc.select(".bill")), 3)
        bill = doc.select_one("#bill-0")

        def amount(selector):
            return int(re.sub(r"\D", "", bill.select_one(selector).get_text()))

        self.assertEqual(
            amount(".rate strong") * amount(".rate span"), amount(".sum b")
        )
        self.assertEqual(amount(".sum b"), 390000)
        for i, (slug, target) in enumerate(
            [
                ("sozdanie-sayta-s-seo", "sozdanie-sayta-s-seo"),
                ("tri-mesyatsa", "tri-mesyatsa"),
                ("seo-prodvizhenie", "seo-prodvizhenie"),
            ]
        ):
            self.assertIsNotNone(
                doc.select_one(f'.pick button[aria-controls="bill-{i}"]')
            )
            bill = doc.select_one(f"#bill-{i}")
            self.assertEqual(amount(".rate strong"), 65000)
            self.assertEqual(amount(".sum b"), [390000, 195000, 65000][i])
            self.assertEqual(
                amount(".rate strong") * amount(".rate span"), amount(".sum b")
            )
            self.assertEqual(
                bill.select_one(".text-link")["href"], f"/{slug}/#included"
            )
            self.assertEqual(bill.select_one("a.button")["href"], f"/{target}/#request")
