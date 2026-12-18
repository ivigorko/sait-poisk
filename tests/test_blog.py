import json
import re
import shutil
import unittest
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urljoin

import yaml
from bs4 import BeautifulSoup

from blog import categories
from blog_order import order_posts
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
        self.assertEqual(fields["featured"]["type"], "boolean")
        self.assertIs(fields["featured"]["default"], False)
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
        pages = [
            listing,
            *(
                f.read_text("utf8")
                for f in (self.out / "blog/page").glob("*/index.html")
            ),
        ]
        self.assertEqual(sum(p.count('data-topic="') for p in pages), len(entries))
        listed = [entry["@id"] for page in pages for entry in schema(page)["blogPost"]]
        self.assertEqual(len(listed), len(entries))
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
                self.assertIn(obj["@id"], listed)
                if e["author"] == "Сайт и поиск":
                    doc = BeautifulSoup(html, "html.parser")
                    self.assertEqual(
                        doc.select_one(".byline a[rel=author]")["href"], "/o-studii/"
                    )
                    self.assertEqual(obj["author"]["url"], SITE + "o-studii/")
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
        self.assertNotIn('rel="author"', html)
        self.assertIn('class="cases"', html)
        self.assertIn('class="check"', html)
        self.assertIn("&lt;/script&gt;", html)
        self.assertEqual(len(list((self.out / "blog").rglob("index.html"))), 2)
        for path in self.out.rglob("*.html"):
            self.assertNotIn("PRIVATE", path.read_text("utf8"))
        sitemap = (self.out / "sitemap.xml").read_text("utf8")
        self.assertNotIn("/draft/", sitemap)
        self.assertNotIn("/review/", sitemap)

    def test_latest_post_leads_once_even_after_old_post_is_edited(self):
        self.mock_project()
        for slug, day in [
            ("old", "2026-01-01"),
            ("early", "2026-01-02"),
            ("latest", "2026-01-02"),
        ]:
            data = dict(self.data, slug=slug, date=day)
            if slug == "old":
                data.update(featured=True, modified="2026-01-03")
            self.file.with_name(slug + ".md").write_text(
                "---\n" + yaml.safe_dump(data) + "---\n## Раздел\n\nТекст", "utf8"
            )
        history = [{"old": False}, {"early": False}, {"old": True}, {"latest": False}]
        with patch("blog.blog_history", return_value=history):
            build_pages(self.out, self.root)
        html = (self.out / "blog/index.html").read_text("utf8")
        doc = BeautifulSoup(html, "html.parser")
        expected = ["latest", "early", "old"]
        self.assertEqual(len(doc.select("a.spot")), 1)
        self.assertEqual(doc.select_one("a.spot")["href"], "../blog/latest/")
        self.assertEqual(
            [a["href"] for a in doc.select("#more a.teaser")],
            [f"../blog/{s}/" for s in expected[1:]],
        )
        self.assertEqual(
            [post["url"] for post in schema(html)["blogPost"]],
            [SITE + "blog/" + s + "/" for s in expected],
        )

    def test_manual_choice_expires_on_publication_only(self):
        history = [{"a": False}, {"b": False}]
        items = [{"slug": s, "date": "2026-01-02", "featured": s == "a"} for s in "ab"]
        order_posts(items, history)
        self.assertEqual([i["slug"] for i in items], ["a", "b"])
        history.extend([{"a": True}, {"c": None}, {"b": False}])
        order_posts(items, history)
        self.assertEqual(items[0]["slug"], "a")
        items[0]["featured"] = False
        order_posts(items, history)
        self.assertEqual(items[0]["slug"], "b")
        items[1]["featured"] = True
        items.append({"slug": "c", "date": "2026-01-02"})
        order_posts(items, history)
        self.assertEqual([i["slug"] for i in items], ["c", "b", "a"])
        history.extend([{"c": False}, {"a": False}, {"a": True}])
        order_posts(items, history)
        self.assertEqual([i["slug"] for i in items], ["a", "c", "b"])

    def test_archive_without_git_orders_by_publication_date(self):
        items = [
            {"slug": "old", "date": "2026-01-01", "featured": True},
            {"slug": "new", "date": "2026-01-02"},
        ]
        order_posts(items, [])
        self.assertEqual(items[0]["slug"], "new")

    def test_archive_boundaries_and_discovery(self):
        self.mock_project()
        for i in range(1, 19):
            slug = f"entry-{i:02}"
            data = dict(self.data, slug=slug, title=f"Статья {i}")
            self.file.with_name(slug + ".md").write_text(
                "---\n" + yaml.safe_dump(data) + "---\n## Глава\n\nТекст", "utf8"
            )
            if i not in (9, 10, 17, 18):
                continue
            with self.subTest(count=i):
                dest = self.out / str(i)
                build_pages(dest, self.root)
                sizes = {9: [9], 10: [9, 1], 17: [9, 8], 18: [9, 8, 1]}[i]
                found = []
                for n, size in enumerate(sizes, 1):
                    route = "blog/" if n == 1 else f"blog/page/{n}/"
                    raw = (dest / route / "index.html").read_text("utf8")
                    doc = BeautifulSoup(raw, "html.parser")
                    self.assertEqual(
                        doc.select_one("link[rel=canonical]")["href"], SITE + route
                    )
                    self.assertEqual(len(doc.select("a.spot")), int(n == 1))
                    links = [
                        urljoin(SITE + route, t["href"])
                        for t in doc.select("a[data-topic]")
                    ]
                    self.assertEqual(len(links), size)
                    self.assertEqual(links, [t["url"] for t in schema(raw)["blogPost"]])
                    self.assertEqual(
                        bool(doc.select(".pager a[rel=next]")), n < len(sizes)
                    )
                    self.assertEqual(bool(doc.select(".pager a[rel=prev]")), n > 1)
                    for filename in ["sitemap.xml", "llms.txt", "llms-full.txt"]:
                        self.assertIn(SITE + route, (dest / filename).read_text("utf8"))
                    found.extend(links)
                self.assertEqual(
                    found, [SITE + f"blog/entry-{j:02}/" for j in range(1, i + 1)]
                )
                files = list((dest / "assets").glob("blog-*.json"))
                self.assertEqual(len(files), int(i > 9))
                if files:
                    catalog = json.loads(files[0].read_text("utf8"))
                    self.assertEqual(
                        found, [SITE + "blog/" + v["slug"] + "/" for v in catalog]
                    )
                self.assertFalse((dest / "blog/page/1").exists())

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
