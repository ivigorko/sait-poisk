import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from build_pages import SITE, build_pages
from services import NEW, SEO


class StudioTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.out = Path(temp.name)
        build_pages(cls.out)
        cls.docs = {
            p.parent.relative_to(cls.out).as_posix().strip("."): BeautifulSoup(
                p.read_text("utf8"), "html.parser"
            )
            for p in cls.out.rglob("index.html")
        }

    def test_service_breadcrumbs(self):
        for slug, parent in [
            (NEW, None),
            (SEO, None),
            ("tri-mesyatsa", None),
            ("pilot", SEO),
        ]:
            doc = self.docs[slug]
            trail = doc.select_one(".opening > nav.pathline")
            self.assertIsNotNone(trail, slug)
            expected = ["/"] + ([f"/{parent}/"] if parent else [])
            self.assertEqual([a["href"] for a in trail.select("a")], expected)
            self.assertEqual(trail.a.get_text(), "Главная")
            self.assertEqual(len(trail.select('[aria-current="page"]')), 1)
            self.assertIsNotNone(doc.select_one(".hero-copy > .eyebrow"))
            self.assertIsNone(doc.select_one(".hero-copy a[href='/']"))
        self.assertIsNone(self.docs[""].select_one(".pathline"))

    def test_public_graph(self):
        titles = set()
        descriptions = set()
        for slug, doc in self.docs.items():
            url = SITE + (slug + "/" if slug else "")
            self.assertEqual(doc.select_one('meta[property="og:url"]')["content"], url)
            self.assertEqual(
                doc.select_one("link[rel=describedby]")["href"], "/llms.txt"
            )
            self.assertEqual(len(doc.select("link[rel=canonical]")), 1)
            ids = [node["id"] for node in doc.select("[id]")]
            self.assertEqual(len(ids), len(set(ids)), slug)
            titles.add(doc.title.text)
            descriptions.add(doc.select_one("meta[name=description]")["content"])
            for node in doc.select("a[href]"):
                target = urlsplit(urljoin(url, node["href"]))
                if target.hostname == "saitipoisk.ru":
                    self.assertNotIn("topic=", target.query)
            primary, graph = [
                json.loads(n.string)
                for n in doc.select('script[type="application/ld+json"]')
            ]
            self.assertEqual(primary["url"], url)
            objects = {i["@type"]: i for i in graph["@graph"]}
            self.assertEqual(
                objects["WebSite"]["publisher"]["@id"], objects["Organization"]["@id"]
            )
            if slug in (NEW, SEO, "tri-mesyatsa"):
                self.assertEqual(
                    objects["Service"]["provider"]["@id"], SITE + "#studio"
                )
                self.assertEqual(
                    objects["BreadcrumbList"]["itemListElement"][-1]["item"], url
                )
                self.assertEqual(
                    objects["Service"]["offers"]["price"],
                    {NEW: "390000", SEO: "65000", "tri-mesyatsa": "195000"}[slug],
                )
            if doc.select("#faq details"):
                markup = objects["FAQPage"]["mainEntity"]
                self.assertEqual(
                    [q["name"] for q in markup],
                    [q.get_text(" ", strip=True) for q in doc.select("#faq summary")],
                )
                self.assertEqual(
                    [q["acceptedAnswer"]["text"] for q in markup],
                    [p.get_text(" ", strip=True) for p in doc.select("#faq details p")],
                )
        self.assertEqual(len(titles), len(self.docs))
        self.assertEqual(len(descriptions), len(self.docs))

    def test_services_and_prices(self):
        home = self.docs[""]
        self.assertEqual(
            [link["href"] for link in home.select(".actions a")],
            ["/" + NEW + "/#included", "/" + SEO + "/"],
        )
        self.assertEqual(len(home.select(".price-options button")), 3)
        for option in home.select(".price-options button"):
            self.assertIsNotNone(home.find(id=option["aria-controls"]))
        self.assertNotIn("390", self.docs[SEO].select_one(".hero").text)
        for name in ("llms.txt", "llms-full.txt"):
            content = (self.out / name).read_text("utf8")
            for slug in [SEO, NEW]:
                self.assertIn(SITE + slug + "/", content)
            self.assertIn("390 000 ₽", content)
            self.assertIn("65 000 ₽", content)
        self.assertEqual(
            home.select_one(".hero .eyebrow").text, "Работаем во всей России"
        )
        intro = home.select_one(".hero .intro").text.lower()
        self.assertNotIn("студия", intro)
        self.assertNotIn("сайт и поиск", intro)
        for slug, doc in self.docs.items():
            # Archive pages under blog/page/ do not have an article service CTA.
            if slug.startswith("blog/") and slug.count("/") == 1:
                self.assertIn(
                    doc.select_one(".closing a")["href"],
                    ["../../" + v + "/#included" for v in [NEW, SEO, "pilot"]],
                )
                if len(self.docs) > 7:
                    self.assertTrue(doc.select(".teaser"))

    def test_offer_navigation(self):
        home = self.docs[""]
        self.assertEqual(home.select_one(".actions a").text, "Что входит в SEO")
        self.assertEqual(
            [x.text for x in home.select(".price-options button")],
            ["Полгода", "3 месяца", "Сайт уже есть"],
        )
        icons = {link["href"]: link.svg.path["d"] for link in home.select(".formats a")}
        icons["/pilot/"] = icons[f"/{SEO}/"]
        for path, icon in icons.items():
            doc = self.docs[path.strip("/")]
            self.assertEqual(doc.select_one(".selected svg path")["d"], icon)
            for link in doc.select("a.other"):
                target = urlsplit(link["href"]).path
                self.assertEqual(link.svg.path["d"], icons[target])

    def test_action_destinations(self):
        home = self.docs[""]
        self.assertEqual(
            [a["href"] for a in home.select(".plan a")],
            [f"/{NEW}/#included", "/tri-mesyatsa/#included", f"/{SEO}/#included"],
        )
        self.assertEqual(
            self.docs[NEW].select_one("#included h2").get_text(strip=True),
            "Что вы получите",
        )
        for slug in (NEW, SEO, "pilot", "tri-mesyatsa"):
            doc = self.docs[slug]
            self.assertEqual(
                [a["href"] for a in doc.select(".actions a")],
                ["#request", "#included"],
            )
            for link in doc.select(".header-cta, .fee a"):
                self.assertEqual(link["href"], "#request")
            for link in doc.select("a.other"):
                self.assertEqual(urlsplit(link["href"]).fragment, "terms")
        for slug, doc in self.docs.items():
            if slug.startswith("blog/"):
                for link in doc.select(".closing a,.copy section a"):
                    if "состав пакета" in link.get_text():
                        self.assertEqual(link["href"], f"../../{NEW}/#included")

    def test_seo_terms_across_pages(self):
        self.assertEqual(self.docs[""].h1.get_text(), "Сайт, который легко найти.")
        for slug in ("", NEW, "tri-mesyatsa", SEO, "pilot"):
            doc = self.docs[slug]
            consent = doc.select_one('form.brief input[type=checkbox][name=consent]')
            self.assertIsNotNone(consent, slug)
            self.assertTrue(consent.has_attr("required"))
            self.assertFalse(consent.has_attr("checked"))
            self.assertIsNotNone(doc.select_one("body > header .mast"), slug)
            hero = " ".join(doc.select_one(".hero-copy").stripped_strings).replace(
                "\xa0", " "
            )
            if slug:
                pricing = hero
            else:
                self.assertIsNone(doc.select_one(".hero .price"))
                self.assertNotIn("₽", hero)
                pricing = (
                    doc.select_one("#terms #plan-0")
                    .get_text(" ", strip=True)
                    .replace("\xa0", " ")
                )
            self.assertIn("65 000 ₽ в месяц", pricing)
            if slug in ("", NEW, "tri-mesyatsa"):
                self.assertIn("сайт в подарок", hero)
                self.assertIn(
                    "195 000 ₽" if slug == "tri-mesyatsa" else "390 000 ₽", pricing
                )
                self.assertIn("сразу за весь срок", doc.select_one("#faq").get_text())
            self.assertNotRegex(
                doc.get_text(),
                r"(?i)по смете|после оценки сайта|рассчитаем отдельно|стоимость зависит от объёма",
            )
        for slug, doc in self.docs.items():
            if slug.startswith("raboty"):
                continue
            for key in [NEW, "tri-mesyatsa", SEO]:
                self.assertTrue(doc.select_one(f'.mast .menu a[href$="/{key}/"]'), slug)
        for filename in ("llms.txt", "llms-full.txt"):
            content = (self.out / filename).read_text("utf8")
            self.assertIn("195 000 ₽", content)
            self.assertIn("лендинг", content.lower())
            self.assertNotIn("Первый месяц по смете", content)
