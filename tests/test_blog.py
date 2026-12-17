import json
import re
import shutil
import unittest
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from blog import categories
from build import ROOT, read_entry
from build_pages import SITE, build_pages


def schema(html):
    return json.loads(
        re.search(r'<script type="application/ld\+json">(.*?)</script>', html)[1]
    )


class BlogTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "_site"

    def test_published_content_matches_cms_and_html(self):
        config = yaml.safe_load((ROOT / ".pages.yml").read_text("utf8"))
        collection = next(c for c in config["content"] if c["name"] == "blog")
        self.assertEqual(collection["filename"], "{fields.slug}.md")
        fields = {f["name"]: f for f in collection["fields"]}
        self.assertEqual(fields["topic"]["options"]["values"], categories[1:])
        self.assertEqual(fields["status"]["default"], "draft")
        entries = [
            e
            for path in (ROOT / collection["path"]).glob("*.md")
            if (e := read_entry(path))
        ]
        build_pages(self.out)
        if not entries:
            self.assertFalse((self.out / "blog").exists())
            return
        listing = (self.out / "blog/index.html").read_text("utf8")
        data = schema(listing)
        self.assertEqual(data["@type"], "Blog")
        self.assertEqual(listing.count('data-topic="'), len(entries))
        self.assertEqual(len(data["blogPost"]), len(entries))
        self.assertIn('href="./blog/"', (self.out / "index.html").read_text("utf8"))
        for e in entries:
            with self.subTest(slug=e["slug"]):
                self.assertFalse(e.keys() - fields.keys())
                html = (self.out / "blog" / e["slug"] / "index.html").read_text("utf8")
                obj = schema(html)
                self.assertNotIn(
                    r"\n",
                    html.split("<body")[0].split('<script type="application/ld+json">')[
                        0
                    ],
                )
                self.assertIn(escape(e["answer"]), html)
                self.assertIn(escape(e["basis"]), html)
                self.assertIn('href="#part0"', html)
                self.assertEqual(obj["@type"], "BlogPosting")
                self.assertEqual(obj["headline"], e["title"])
                self.assertEqual(obj["author"]["name"], e["author"])
                self.assertEqual(obj["datePublished"], e["date"])
                self.assertEqual(
                    obj["dateModified"], str(e.get("modified") or e["date"])
                )
                self.assertEqual(obj["image"], SITE + e["cover"].lstrip("/"))
                self.assertIn(obj["@id"], [entry["@id"] for entry in data["blogPost"]])
                page = obj["mainEntityOfPage"]
                self.assertEqual(page["lastReviewed"], e["checked"])
                self.assertEqual(
                    page["breadcrumb"]["itemListElement"][-1]["item"], obj["url"]
                )

    def mock_project(self):
        shutil.copytree(ROOT / "base", self.root / "base")
        (self.root / "media").mkdir()
        (self.root / "media/test.webp").write_bytes(b"fixture")
        folder = self.root / "content/blog"
        folder.mkdir(parents=True)
        for status in ("draft", "review"):
            (folder / f"{status}.md").write_text(
                f"---\nstatus: {status}\n---\nPRIVATE", encoding="utf8"
            )
        self.file = folder / "test.md"
        self.data = {
            "title": 'Тест "CMS" </script>',
            "slug": "test",
            "date": "2026-01-01",
            "modified": "2026-01-02",
            "checked": "2026-01-02",
            "status": "published",
            "author": "Автор",
            "topic": "SEO",
            "description": "Описание",
            "answer": "Ответ",
            "basis": "Метод",
            "service": "SEO",
            "cover": "/media/test.webp",
            "alt": "Кадр",
            "faq": [{"question": "Вопрос", "answer": "Подробный ответ"}],
            "checklist": ["Шаг"],
        }

    def write(self, body="## Тест\n\nАбзац"):
        self.file.write_text(
            "---\n" + yaml.safe_dump(self.data, allow_unicode=True) + "---\n" + body,
            encoding="utf8",
        )
        build_pages(self.out, self.root)

    def test_new_post_and_drafts(self):
        self.mock_project()
        self.write()
        html = (self.out / "blog/test/index.html").read_text("utf8")
        self.assertEqual(schema(html)["author"]["@type"], "Person")
        self.assertIn('class="cases"', html)
        self.assertIn('class="check"', html)
        self.assertIn("&lt;/script&gt;", html)
        self.assertEqual(len(list((self.out / "blog").rglob("index.html"))), 2)
        for path in self.out.rglob("*.html"):
            self.assertNotIn("PRIVATE", path.read_text("utf8"))
        sitemap = (self.out / "sitemap.xml").read_text("utf8")
        self.assertNotIn("/draft/", sitemap)
        self.assertNotIn("/review/", sitemap)

    def test_missing_cover(self):
        self.mock_project()
        self.data["cover"] = "/media/missing.jpg"
        with self.assertRaisesRegex(ValueError, "missing.jpg"):
            self.write()

    def test_missing_heading(self):
        self.mock_project()
        with self.assertRaisesRegex(ValueError, "второго уровня"):
            self.write("Обычный текст")

    def test_unmatched_faq(self):
        self.mock_project()
        self.data["faq_heading"] = "Другой раздел"
        with self.assertRaisesRegex(ValueError, "вопросов"):
            self.write()
