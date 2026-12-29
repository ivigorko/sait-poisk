import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup

from build_pages import LEAD_API, ROUTES, SITE, build_pages, protect_preview


class PagesTest(unittest.TestCase):
    def test_public(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            build_pages(out)
            xml = ET.parse(out / "sitemap.xml")
            urls = {node.text for node in xml.findall(".//{*}loc")}
            self.assertTrue(
                {SITE, SITE + "pilot/", SITE + "tri-mesyatsa/", SITE + "simferopol/"}
                <= urls
            )
            self.assertIn(SITE + "sitemap.xml", (out / "robots.txt").read_text("utf8"))
            self.assertEqual(len(urls), len(list(out.rglob("index.html"))))
            for path in out.rglob("index.html"):
                html = path.read_text("utf8")
                url = SITE + path.relative_to(out).as_posix().removesuffix("index.html")
                self.assertIn(url, urls)
                self.assertIn(f'<link rel="canonical" href="{url}">', html)
                # Текст статьи может объяснять, как снять запрет на индексацию.
                doc = BeautifulSoup(html, "html.parser")
                self.assertIsNotNone(doc.select_one('meta[name="robots" i]'))
                for tag in doc.select("meta[name][content]"):
                    if tag["name"].lower() in {
                        "robots",
                        "googlebot",
                        "yandex",
                        "bingbot",
                    }:
                        self.assertNotRegex(
                            tag["content"].lower(), r"\b(noindex|none)\b"
                        )
                head = html.split("</head>")[0]
                scripts = doc.select('script[src^="/assets/metrika.js?"]')
                self.assertEqual(len(scripts), 1)
                self.assertEqual(scripts[0].parent.name, "head")
                self.assertIn("defer", scripts[0].attrs)
                self.assertEqual(html.count('id="privacy-choice"'), 1)
                self.assertIn(
                    "Разрешить cookie Яндекс Метрики для анализа посещаемости?", html
                )
                self.assertEqual(
                    head.count(
                        '<meta name="yandex-verification" content="1b113aea3d9ff181">'
                    ),
                    int(url == SITE),
                )
                if path.parent.relative_to(out).as_posix().strip(".") in ROUTES:
                    self.assertNotIn("chatgpt.site", html.replace(LEAD_API, ""))
                    self.assertEqual(html.count(f'action="{LEAD_API}"'), 1)
                    self.assertIn('name="contact"', html)
                    self.assertNotIn('id="delivery"', html)
                    self.assertIn('aria-describedby="feedback"', html)
                    self.assertIn('<output id="feedback"', html)
                    self.assertEqual(html.count('class="lead-confirmation" hidden'), 1)
                    self.assertEqual(html.count('id="receipt-title"'), 1)
                    self.assertNotIn("data-preview", html)
                    self.assertIn('href="#request"', html)
                    self.assertIn("Оставить заявку", html)
                    for text in ["Демо", "Проверить форму", "demo@example.org"]:
                        self.assertNotIn(text, html)
                self.assertEqual(html.count("<h1"), 1)
                schema = re.search(
                    r'<script type="application/ld\+json">(.*?)</script>', html
                )[1]
                self.assertEqual(json.loads(schema)["url"], url)
                for link in re.findall(r'(?:href|src|srcset)="([^"]+)"', html):
                    target = urlsplit(urljoin(url, link))
                    if target.netloc != urlsplit(SITE).netloc:
                        continue
                    self.assertTrue(target.path.startswith(urlsplit(SITE).path), link)
                    dest = out / target.path.removeprefix(urlsplit(SITE).path)
                    if dest.is_dir():
                        dest = dest / "index.html"
                    self.assertTrue(dest.is_file(), link)
                    if target.fragment:
                        self.assertIn(f'id="{target.fragment}"', dest.read_text("utf8"))
            error = BeautifulSoup((out / "404.html").read_text("utf8"), "html.parser")
            self.assertEqual(
                error.select_one("meta[name=robots]")["content"], "noindex"
            )
            self.assertNotIn(SITE + "404.html", urls)
            self.assertIn("404", error.select_one(".error").text)
            self.assertEqual(
                error.select_one(".actions .accent")["href"],
                "/seo-prodvizhenie/#request",
            )
            for el in error.select("a[href],link[href],img[src],script[src]"):
                ref = el.get("href") or el["src"]
                self.assertTrue(ref.startswith("/"), ref)
                u = urlsplit(ref)
                dest = out / u.path.lstrip("/")
                if dest.is_dir():
                    dest = dest / "index.html"
                self.assertTrue(dest.is_file(), ref)
                if u.fragment:
                    self.assertIn(f'id="{u.fragment}"', dest.read_text("utf8"))
            self.check_simferopol(out)

            protect_preview(out)
            self.assertFalse(ET.parse(out / "sitemap.xml").findall(".//{*}loc"))
            self.assertIn("Disallow: /", (out / "robots.txt").read_text("utf8"))
            for path in out.rglob("*.html"):
                doc = BeautifulSoup(path.read_text("utf8"), "html.parser")
                self.assertIn("data-preview", doc.html.attrs)
                self.assertIn(
                    "noindex", doc.select_one('meta[name="robots"]')["content"]
                )
                csp = doc.select_one('meta[http-equiv="Content-Security-Policy"]')
                self.assertIn("form-action 'none'", csp["content"])
                self.assertIn("connect-src 'self'", csp["content"])
                for form in doc.select("form.brief"):
                    self.assertEqual(form["action"], "about:blank")

    def check_simferopol(self, out):
        city = BeautifulSoup(
            (out / "simferopol/index.html").read_text("utf8"), "html.parser"
        )
        seo = BeautifulSoup(
            (out / "seo-prodvizhenie/index.html").read_text("utf8"), "html.parser"
        )
        self.assertIn(
            "в Симферополе", city.h1.get_text(" ", strip=True).replace(" ", " ")
        )
        self.assertEqual(
            city.select_one("form.brief")["data-offer"],
            seo.select_one("form.brief")["data-offer"],
        )
        self.assertEqual(
            city.select_one('meta[property="og:url"]')["content"], SITE + "simferopol/"
        )
        self.assertEqual(city.select_one("article.example")["id"], "example-kitchen")
        self.assertFalse(
            city.select(".search-note, #included > .section-copy > a.text-link")
        )
        self.assertFalse(city.select(".wordstat .method, .wordstat a"))
        self.assertEqual(
            city.select_one(".wordstat h4").get_text(strip=True),
            "Спрос по данным Яндекс Вордстата",
        )
        self.assertEqual(
            [row.get_text(strip=True) for row in city.select(".wordstat dd strong")],
            ["336", "177"],
        )
        self.assertEqual(len(city.select(".wordstat dl > div")), 2)
        self.assertNotIn(
            "Что входит в продвижение",
            [
                link.get_text(" ", strip=True)
                for link in city.select("#request .two > .section-copy > a")
            ],
        )
        self.assertEqual(
            [
                link["href"]
                for link in city.select(".quote-copy .region-card-link, .bill-links .text-link")
            ],
            ["/pilot/", "/tri-mesyatsa/", "/sozdanie-sayta-s-seo/"],
        )
        self.assertEqual(
            seo.select_one('a[href="/simferopol/"]').find_parent("section")["id"],
            "examples",
        )
        self.assertEqual(
            [
                el.get_text(" ", strip=True).replace(" ", " ")
                for el in city.select("#plans .sum b")
            ],
            ["195 000 ₽", "390 000 ₽"],
        )
