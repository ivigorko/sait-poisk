import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from bs4 import BeautifulSoup

from build_pages import LEAD_API
from lead_pages import page_path, publish_landings, register_lead_page


class LeadPageTest(unittest.TestCase):
    def test_only_the_form_configuration_defines_the_offer(self):
        markup = (
            '<form class="brief" method="post" action="/api/leads" '
            'data-offer="Новый аудит"></form>'
            '<script defer src="/assets/studio.js"></script>'
        )
        with TemporaryDirectory() as temp:
            out = Path(temp)
            route = "uslugi/audit/"
            html = register_lead_page(markup, route, out, LEAD_API, required=True)
            form = BeautifulSoup(html, "html.parser").form
            manifest = out / "assets/lead-pages" / route / "index.json"
            original = json.loads(manifest.read_text("utf-8"))
            self.assertEqual(original["page"], "/" + route)
            self.assertEqual(original["key"], form["data-lead-key"])
            self.assertEqual(original["offer"], "Новый аудит")
            self.assertNotIn("city", original)
            self.assertEqual(form["action"], LEAD_API)
            register_lead_page(
                markup.replace("Новый аудит", "Аудит сайта"), route, out, LEAD_API
            )
            updated = json.loads(manifest.read_text("utf-8"))
            self.assertNotEqual(updated["key"], original["key"])
            keys = {original["key"], updated["key"]}
            for city in ("Казань", "Пермь"):
                city_markup = markup.replace(
                    'data-offer="Новый аудит"',
                    f'data-offer="Аудит сайта" data-city="{city}"',
                )
                city_html = register_lead_page(city_markup, route, out, LEAD_API)
                config = json.loads(manifest.read_text("utf-8"))
                self.assertEqual(config["offer"], updated["offer"])
                self.assertEqual(config["city"], city)
                self.assertNotIn(config["key"], keys)
                city_form = BeautifulSoup(city_html, "html.parser").form
                self.assertEqual(city_form["data-lead-key"], config["key"])
                keys.add(config["key"])
                register_lead_page(city_markup, route, out, LEAD_API)
                self.assertEqual(config, json.loads(manifest.read_text("utf-8")))

    def test_invalid_page_configuration_stops_the_build(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            template = root / "base/landings/akcii/start/index.html"
            template.parent.mkdir(parents=True)
            template.write_text("<main>Акция</main>", encoding="utf-8")
            out = root / "out"
            self.assertEqual(
                publish_landings(out, root / "base/landings"), {"akcii/start/"}
            )
            with self.assertRaises(ValueError):
                publish_landings(out, root / "base/landings")
            with self.assertRaises(ValueError):
                register_lead_page(
                    "<main>Акция</main>", "akcii/start/", out, LEAD_API, required=True
                )
            with self.assertRaises(ValueError):
                page_path("akcii/../")
        self.assertEqual(page_path("город/"), "/%D0%B3%D0%BE%D1%80%D0%BE%D0%B4/")
