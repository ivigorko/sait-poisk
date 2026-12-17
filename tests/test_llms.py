import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from build import ROOT
from build_pages import SITE, build_pages
from llms import validate_files


class LlmsTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "base", self.root / "base")
        for kind in ("blog", "raboty"):
            (self.root / "content" / kind).mkdir(parents=True)
        (self.root / "media").mkdir()
        (self.root / "media/test.webp").write_bytes(b"fixture")

    def entry(self, kind, slug, status="published", approved=False):
        fields = {
            "title": "Материал " + slug,
            "slug": slug,
            "date": "2026-01-02",
            "author": "Сайт и поиск",
            "description": "Описание " + slug,
            "answer": "Ответ " + slug,
            "service": "SEO",
            "checked": "2026-01-02",
            "status": status,
        }
        if kind == "blog":
            fields.update(
                topic="SEO",
                cover="/media/test.webp",
                alt="Кадр",
                basis="Метод проверки",
                checklist=["Сверить результат"],
                faq=[{"question": "Как проверить?", "answer": "Откройте отчёт."}],
            )
        else:
            fields.update(
                approved=approved,
                scope="Период",
                result="Результат проверки",
                evidence="Основание",
            )
        body = "## Содержание\n\nТекст " + slug + " и [условия](/#terms)."
        path = self.root / "content" / kind / (slug + ".md")
        path.write_text(
            "---\n" + yaml.safe_dump(fields, allow_unicode=True) + "---\n" + body,
            encoding="utf8",
        )

    def build(self, name):
        out = self.root / name
        build_pages(out, self.root)
        return tuple((out / f).read_text("utf8") for f in ("llms.txt", "llms-full.txt"))

    def test_publish_update_and_withdraw(self):
        self.entry("blog", "new-post", "draft")
        self.entry("raboty", "internal", "review", True)
        empty = self.build("before")
        for content in empty:
            for marker in [
                "new-post",
                "internal",
                "/raboty/",
                "/blog/",
                "api/leads",
                "Спасибо! Заявка принята.",
            ]:
                self.assertNotIn(marker, content)
        self.entry("blog", "new-post")
        self.entry("raboty", "public-case", approved=True)
        short, full = self.build("after")
        for content in [short, full]:
            for path in ["blog/", "blog/new-post/", "raboty/", "raboty/public-case/"]:
                self.assertIn(f"]({SITE}{path})", content)
            self.assertNotIn("internal", content)
        for word in [
            "Текст new-post",
            "Текст public-case",
            "Результат проверки",
            "Основание",
            "Откройте отчёт.",
            "Сверить результат",
            "Метод проверки",
            f"[условия]({SITE}#terms)",
        ]:
            self.assertIn(word, full)
            self.assertNotIn(word, short)
        for kind, slug in [("blog", "new-post"), ("raboty", "public-case")]:
            self.entry(kind, slug, "draft")
        self.assertEqual(self.build("withdrawn"), empty)

    def test_unapproved_case(self):
        self.entry("raboty", "private")
        with self.assertRaisesRegex(ValueError, "разрешения"):
            self.build("blocked")

    def test_broken_exports_rejected(self):
        short, full = self.build("public")
        out = self.root / "public"
        parts = full.split("\n## ")
        parts[1] = parts[1].splitlines()[0] + "\n"
        for name, value in [
            ("llms.txt", short.replace(SITE + "pilot/", SITE + "missing/")),
            ("llms.txt", short.replace(SITE + "pilot/", SITE)),
            ("llms.txt", short.replace(SITE + "llms-full.txt", "llms-full.txt")),
            ("llms-full.txt", full.rsplit("\n## ", 1)[0]),
            ("llms-full.txt", "\n## ".join(parts)),
            ("llms-full.txt", full + "\n[Ошибка](test/)"),
        ]:
            with self.subTest(name=name):
                f = out / name
                original = f.read_text("utf8")
                f.write_text(value, encoding="utf8")
                with self.assertRaises(ValueError):
                    validate_files(out, SITE)
                f.write_text(original, encoding="utf8")
