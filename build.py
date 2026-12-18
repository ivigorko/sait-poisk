"""Сборка переносимой статической демонстрации. Никаких внешних отправок."""

import argparse
import re
import shutil
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import yaml
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
SECTIONS = {"blog": "Блог", "raboty": "Работы"}
TARGETS = {"SEO": "pilot/", "Первый месяц": "pilot/", "Разработка": ""}
SAMPLES = {"blog/net-zayavok", "raboty/sait-i-poisk"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def read_entry(path, samples=False):
    section = path.parent.name
    raw = path.read_text(encoding="utf-8-sig")
    if not raw.startswith("---\n"):
        raise ValueError(f"Нет данных страницы в {path.name}")
    meta, body = raw[4:].split("\n---\n", 1)
    data = yaml.safe_load(meta)
    if not isinstance(data, dict) or data.get("status") not in (
        "published",
        "draft",
        "review",
    ):
        raise ValueError(f"Не определён статус {path.name}")
    sample = (
        samples and section + "/" + path.stem in SAMPLES and data["status"] == "review"
    )
    if data["status"] != "published" and not sample:
        return None
    if (
        not SLUG.fullmatch(path.stem)
        or path.stem != data.get("slug")
        or not body.strip()
    ):
        raise ValueError(f"Проверьте адрес и тело {path.name}")
    required = ["title", "description", "author", "service", "answer"]
    if section == "blog":
        required.append("basis")
    data["checked"] = date.fromisoformat(str(data.get("checked"))).isoformat()
    if section == "raboty":
        required += ["scope", "result", "evidence"]
        if not sample and data.get("approved") is not True:
            raise ValueError(f"Нет разрешения на кейс {path.name}")
    if data.get("cover"):
        required += ["alt"]
    if not all(isinstance(data.get(k), str) and data[k].strip() for k in required):
        raise ValueError(f"Не заполнены обязательные поля {path.name}")
    if data["service"] not in TARGETS:
        raise ValueError(f"Проверьте услугу {path.name}")
    data["date"] = date.fromisoformat(str(data["date"])).isoformat()
    data["body"] = body
    return data


def media_url(source, out, root):
    if not re.fullmatch(
        r"/media/[A-Za-z0-9_-]+\.(?:png|webp|jpe?g)", source, re.IGNORECASE
    ):
        raise ValueError("Нужен файл из /media/ в формате PNG, JPEG или WebP")
    name = source.split("/")[-1]
    src = root / "media" / name
    if not src.is_file() or src.is_symlink():
        raise ValueError(f"Нет файла {name}")
    (out / "media").mkdir(exist_ok=True)
    shutil.copyfile(src, out / "media" / name)
    return "../../media/" + name


def rich(body, out, root):
    tokens = MD.parse(body)
    for t in tokens:
        if t.tag == "h1":
            raise ValueError("Главный заголовок берётся из поля title")
        for child in t.children or []:
            if child.type == "image":
                child.attrSet("src", media_url(child.attrGet("src"), out, root))
            if child.type == "link_open":
                link = child.attrGet("href")
                u = urlsplit(link)
                if (
                    link.startswith("/")
                    and not u.netloc
                    and ".." not in link
                    and not link.startswith("//")
                ):
                    child.attrSet("href", "../.." + link)
                elif u.scheme != "https" and not link.startswith("#"):
                    raise ValueError("Для ссылки нужен путь от корня сайта или HTTPS")
    return MD.renderer.render(tokens, MD.options, {})


def publish(out, slug, html):
    file = out / slug / "index.html"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(html, encoding="utf-8", newline="\n")


def shell(section, title, description, content, depth, answer=None):
    prefix = "../" * depth
    return f"""<!doctype html>
<html lang="ru" data-preview><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{escape(title)} | Сайт и поиск</title>
<meta name="description" content="{escape(description)}">
<link rel="stylesheet" href="{prefix}assets/studio.css">
<link rel="stylesheet" href="{prefix}assets/reading.css"></head>
<body class="reading"><header class="wrap mast">
<a class="brand" href="{prefix}index.html"><span class="mark" aria-hidden="true"></span>Сайт и поиск</a>
<nav aria-label="Студия"><a href="{prefix}raboty/index.html">Работы</a><a href="{prefix}blog/index.html">Блог</a></nav>
</header><main class="wrap"><article>
<a class="label" href="{prefix}{section}/index.html">{SECTIONS[section]}</a>
<h1>{escape(title)}</h1><p class="lead">{escape(answer or description)}</p>
{content}</article></main>
<footer><div class="wrap bottom"><a href="{prefix}index.html">Сайт и поиск</a><span>Тестовая версия</span></div></footer>
</body></html>"""


def render_section(out, root, kind, entries):
    items = []
    for data in sorted(entries, key=lambda x: x["date"], reverse=True):
        safe = {k: escape(str(v)) for k, v in data.items()}
        label = "Образец · " if data["status"] == "review" else ""
        items.append(f"""<a class="item" href="{safe["slug"]}/index.html">
<small>{label}{safe["date"]} · {safe["service"]}</small>
<h2>{safe["title"]}</h2><p>{safe["description"]}</p></a>""")
        content = f"<p class='meta'>{label}{safe['author']} · {safe['date']} · Проверено {safe['checked']}</p>"
        if data.get("cover"):
            img = media_url(data["cover"], out, root)
            content += f"""<img src="{img}" alt="{safe["alt"]}">"""
        if kind == "raboty":
            content += f"<p><strong>{safe['scope']}</strong></p>"
        content += rich(data["body"], out, root)
        if kind == "raboty":
            content += f"""<aside><h2>Что получилось</h2><p>{safe["result"]}</p><p>{safe["evidence"]}</p></aside>"""
        else:
            content += (
                f"""<aside><h2>Как проверить вывод</h2><p>{safe["basis"]}</p></aside>"""
            )
        target = TARGETS[data["service"]]
        action = "Обсудить первый месяц" if target else "Сайт с продвижением"
        content += f'<a class="button accent" href="../../{target}index.html#terms">{action}</a>'
        publish(
            out,
            kind + "/" + data["slug"],
            shell(kind, data["title"], data["description"], content, 2, data["answer"]),
        )
    intro = (
        "Как проверять работу сайта и выбирать подрядчика"
        if kind == "blog"
        else "Разборы проектов студии"
    )
    publish(
        out,
        kind,
        shell(
            kind,
            SECTIONS[kind],
            intro,
            "".join(items) or "<p>Пока нет опубликованных материалов.</p>",
            1,
        ),
    )


def build(out, samples=False, root=ROOT):
    if out.exists() and any(out.iterdir()):
        raise ValueError("Выберите новую или пустую папку сборки")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(root / "base" / "assets", out / "assets")
    for slug in ["", "pilot", "tri-mesyatsa"]:
        html = (root / "base" / slug / "index.html").read_text(encoding="utf-8")
        home = "../" if slug else "./"
        html = html.replace('<html lang="ru">', '<html lang="ru" data-preview>')
        html = html.replace('action="/api/leads"', 'action="about:blank"')
        html = html.replace(
            '<a href="#examples">Примеры</a>',
            f'<a href="{home}raboty/index.html">Работы</a>',
        )
        html = html.replace(
            '<a href="#faq">Вопросы</a>', f'<a href="{home}blog/index.html">Блог</a>'
        )
        html = html.replace(
            '<a class="text-link" href="#offer">',
            '<a class="text-link" href="#examples">Примеры</a><a class="text-link" href="#faq">Вопросы</a><a class="text-link" href="#offer">',
        )
        html = "\n".join(
            line for line in html.splitlines() if 'property="og:' not in line
        )
        if "data-preview" not in html or "/api/leads" in html:
            raise ValueError("Проверить тестовую форму")
        publish(out, slug, html)
    for kind in SECTIONS:
        sources = sorted((root / "content" / kind).glob("*.md"))
        posts = [read_entry(p, samples) for p in sources]
        render_section(out, root, kind, [p for p in posts if p])
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--samples",
        action="store_true",
        help="Только локальный просмотр двух редакционных образцов",
    )
    args = parser.parse_args()
    build(args.out, args.samples)
