import re
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

import yaml

import build


class SiteTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.out = self.root / "public"
        for name in ["base", "content"]:
            shutil.copytree(build.ROOT / name, self.root / name)
        (self.root / "media").mkdir()
        self.post = self.root / "content/blog/net-zayavok.md"
        self.case = self.root / "content/raboty/sait-i-poisk.md"
        for section in ["blog", "raboty"]:
            for file in (self.root / "content" / section).glob("*.md"):
                if file not in (self.post, self.case):
                    file.write_text("---\nstatus: draft\n---\n", encoding="utf-8")
        for path in (self.post, self.case):
            data = (
                """---
title: Проверка
date: "2026-12-17"
author: Студия
description: Материал
answer: Краткий вывод
checked: "2026-12-17"
basis: Контрольная отправка
status: review
approved: false
scope: Тест
evidence: Источник
result: Проверено
service: SEO
slug: """
                + path.stem
                + "\n---\n\nТекст"
            )
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data, encoding="utf8")

    def edit(self, p, a, b):
        p.write_text(p.read_text(encoding="utf-8").replace(a, b), encoding="utf-8")

    def test_preview(self):
        build.build(self.out, True, self.root)
        htmls = list(self.out.rglob("*.html"))
        self.assertEqual(len(htmls), 7)
        for file in htmls:
            html = file.read_text(encoding="utf-8")
            self.assertIn("noindex,nofollow", html)
            self.assertIn("data-preview", html)
            self.assertNotIn("/api/leads", html)
            self.assertEqual(html.count("<h1"), 1)
            for attr in re.findall(r'(?:href|src|srcset)="([^"]+)"', html):
                url = urlsplit(attr)
                if url.scheme in ("data", "https"):
                    continue
                dest = (file.parent / url.path).resolve() if url.path else file
                self.assertTrue(dest.is_relative_to(self.out) and dest.is_file(), attr)
                if url.fragment:
                    self.assertIn(
                        f'id="{url.fragment}"', dest.read_text(encoding="utf8")
                    )

    def test_facts(self):
        for key in ["answer", "basis", "checked"]:
            self.edit(self.post, key + ":", "removed:")
            with self.assertRaises(ValueError):
                build.read_entry(self.post, True)
            self.edit(self.post, "removed:", key + ":")
        build.build(self.out, True, self.root)
        html = (self.out / "blog/net-zayavok/index.html").read_text(encoding="utf-8")
        for value in ["Краткий вывод", "Проверено 2026-12-17", "Контрольная отправка"]:
            self.assertIn(value, html)

    def test_no_drafts(self):
        self.edit(self.post, "status: review", "status: draft")
        build.build(self.out, False, self.root)
        self.assertEqual(len(list(self.out.rglob("*.html"))), 5)
        self.assertFalse((self.out / "content").exists())
        self.assertRaises(ValueError, build.build, self.out)

    def test_permission(self):
        self.edit(self.case, "status: review", "status: published")
        self.assertRaises(ValueError, build.read_entry, self.case)
        self.edit(self.case, "approved: false", "approved: true")
        self.assertIsNotNone(build.read_entry(self.case))

    def test_slug(self):
        self.edit(self.post, "slug: net-zayavok", "slug: ../x")
        self.assertRaises(ValueError, build.read_entry, self.post, True)

    def test_image(self):
        self.edit(
            self.post, "status: review", "status: published\ncover: /media/image.webp"
        )
        self.assertRaises(ValueError, build.read_entry, self.post)
        self.edit(self.post, "cover:", "alt: Тест\ncover:")
        shutil.copyfile(
            self.root / "base/assets/clinic.webp", self.root / "media/image.webp"
        )
        build.build(self.out, False, self.root)
        self.assertIn(
            "../../media/image.webp",
            (self.out / "blog/net-zayavok/index.html").read_text(encoding="utf8"),
        )
        self.assertRaises(
            ValueError, build.media_url, "/media/../file.png", self.out, self.root
        )

    def test_safe_text(self):
        self.assertNotIn(
            "<script>", build.rich("<script>alert(1)</script>", self.out, self.root)
        )
        self.assertRaises(ValueError, build.rich, "# Повтор", self.out, self.root)

    def test_fields(self):
        schema = yaml.safe_load((build.ROOT / ".pages.yml").read_text(encoding="utf-8"))
        self.assertEqual({x["name"] for x in schema["content"]}, set(build.SECTIONS))
        for section in schema["content"]:
            fields = {v["name"]: v for v in section["fields"]}
            self.assertEqual(fields["status"]["default"], "draft")
            self.assertEqual(
                set(fields["service"]["options"]["values"]), set(build.TARGETS)
            )
            self.assertEqual(section["path"], "content/" + section["name"])
