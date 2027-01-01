"""Публичная сборка проекта «Сайт и поиск»."""

import argparse
import json
import re
import shutil
from html import escape, unescape
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import privacy
from blog import render_blog
from build import ROOT, SECTIONS, publish, read_entry, render_section
from company import navigation, render_company
from lead_pages import page_path, publish_landings, register_lead_page
from llms import build_llms
from services import TEMPLATES, render_service, structured_data

SITE = "https://saitipoisk.ru/"
ORIGINAL = "https://sait-i-poisk-seo.ivigorko.chatgpt.site/"
LEAD_API = ORIGINAL + "api/leads"
ROUTES = tuple(TEMPLATES)
WINTER = True  # False исключает праздничное оформление и его файлы из сборки.
PRICE_META_DESCRIPTION = (
    "SEO готового сайта — 65 000 ₽ за месяц. При заказе на 3 месяца (195 000 ₽) "
    "дарим лендинг или визитку, на полгода (390 000 ₽) — многостраничный сайт без интернет-магазина."
)


def seasonal_html(html):
    if not WINTER:
        return html
    script = """<script>
    if (Date.now() >= Date.parse('2026-12-01T00:00:00+03:00') &&
        Date.now() < Date.parse('2027-01-11T00:00:00+03:00')) {
      const winter = document.createElement('script');
      winter.src = '/winter/holiday.js?v=2';
      winter.fetchPriority = 'low';
      document.head.appendChild(winter);
    }
    </script>"""
    return html.replace("</body>", script + "</body>")


def page_head(html, route, extra=None):
    url = SITE + route
    title = unescape(re.search(r"<title>(.*?)</title>", html)[1])
    description = unescape(
        re.search(r'<meta name="description" content="([^"]*)"', html)[1]
    )
    graph = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "url": url,
        "name": title,
        "description": description,
        "inLanguage": "ru",
        "isPartOf": {
            "@type": "WebSite",
            "@id": SITE + "#website",
            "name": "Сайт и поиск",
            "url": SITE,
        },
    }
    if extra:
        graph.update(extra)
        kind = "article" if graph["@type"] == "BlogPosting" else "website"
        tags = {
            "type": kind,
            "title": title,
            "description": description,
            "url": url,
            "image": graph["image"],
            "locale": "ru_RU",
            "site_name": "Сайт и поиск",
        }
        html = html.replace(
            "</head>",
            "".join(
                f'<meta property="og:{k}" content="{escape(v)}">\n'
                for k, v in tags.items()
            )
            + "</head>",
        )
    meta = json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")
    if route == "ceny/":
        html = html.replace(
            f'<meta name="description" content="{escape(description)}">',
            f'<meta name="description" content="{escape(PRICE_META_DESCRIPTION)}">',
            1,
        )
    html = (
        html.replace(ORIGINAL + "assets/", SITE + "assets/")
        .replace(
            'property="og:url" content="' + ORIGINAL,
            'property="og:url" content="' + SITE,
        )
        .replace("noindex,nofollow", "index,follow,max-image-preview:large")
    )
    html = re.sub(r'href="([^"?#]*/)index\.html', r'href="\1', html)
    verification = (
        '<meta name="yandex-verification" content="1b113aea3d9ff181">'
        if not route
        else ""
    )
    return html.replace(
        "</head>",
        f'''<link rel="canonical" href="{url}">
  <link rel="describedby" type="text/plain" href="/llms.txt">
  {verification}
  {privacy.METRIKA_TAG}
  <script type="application/ld+json">{meta}</script>
  <script type="application/ld+json">{structured_data(html, route, SITE)}</script>
</head>''',
    )


def service_page(html, slug, sections):
    home = "../" if slug else "./"
    html = html.replace("studio.css?v=d9b9a41686", "studio.css?v=blog1")
    html = html.replace('action="/api/leads"', f'action="{LEAD_API}"')
    if slug in ("pilot", "tri-mesyatsa"):
        html = re.sub(
            r'<a class="button accent" href="#request">[^<]+</a>',
            '<a class="button accent" href="#terms">Условия и цены</a>',
            html,
            count=1,
        )
    if "blog" in sections:
        html = html.replace(
            '<a href="#faq">Вопросы</a>',
            f'<a href="#faq">Вопросы</a><a href="{home}blog/">Блог</a>',
            1,
        )
    for kind in sections:
        html = html.replace(
            '<a class="text-link" href="#offer">',
            f'<a class="text-link" href="{home}{kind}/">{SECTIONS[kind]}</a><a class="text-link" href="#offer">',
        )
    if html.count(f'action="{LEAD_API}"') != 1 or "data-preview" in html:
        raise ValueError("Проверьте подключение формы")
    return html


def protect_preview(out):
    policy = (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        "connect-src 'self'; form-action 'none'; base-uri 'none'; "
        "object-src 'none'; frame-src 'none'; worker-src 'none'"
    )
    for path in out.rglob("*.html"):
        html = path.read_text(encoding="utf-8")
        html = re.sub(r"<html(?=\s|>)", "<html data-preview", html, count=1)
        robots = '<meta name="robots" content="noindex,nofollow,noarchive">'
        html, robots_count = re.subn(
            r'<meta name="robots" content="[^"]*">',
            robots,
            html,
        )
        html = html.replace(f'action="{LEAD_API}"', 'action="about:blank"')
        html = html.replace(
            '<meta charset="utf-8">',
            f'<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="{policy}">',
            1,
        )
        if not robots_count:
            html = html.replace("</head>", robots + "</head>")
        path.write_text(html, encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    ET.ElementTree(
        ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    ).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)


def build_pages(out, root=ROOT, *, preview=False):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Нужен пустой каталог")
    if preview:
        with TemporaryDirectory(prefix="saitipoisk-preview-") as tmp:
            stage = Path(tmp)
            build_pages(stage, root)
            protect_preview(stage)
            shutil.copytree(stage, out, dirs_exist_ok=True)
        return
    shutil.copytree(root / "base/assets", out / "assets")
    if WINTER:
        shutil.copytree(root / "base/winter", out / "winter")
    sections = []
    schemas = {}
    for kind in SECTIONS:
        entries = [read_entry(p) for p in (root / "content" / kind).glob("*.md")]
        entries = [entry for entry in entries if entry is not None]
        if not entries:
            continue
        sections.append(kind)
        if kind == "blog":
            schemas = render_blog(out, root, entries, SITE)
        else:
            render_section(out, root, kind, entries)
    for slug in ROUTES:
        html = (root / "base" / TEMPLATES[slug] / "index.html").read_text(
            encoding="utf-8"
        )
        publish(
            out,
            slug,
            render_service(service_page(html, slug, sections), slug, out, SITE),
        )
    schemas.update(render_company(out, root, SITE, LEAD_API))
    landings = publish_landings(out, root / "base/landings")
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in sorted(out.rglob("index.html")):
        route = path.relative_to(out).as_posix().removesuffix("index.html")
        html = path.read_text(encoding="utf-8")
        for missing in SECTIONS.keys() - set(sections):
            html = re.sub(
                r'<a href="(?:\.\./)+' + missing + r'/index\.html">[^<]*</a>', "", html
            )
        landing = route in landings
        html = navigation(html, route, sections, landing=landing)
        public_route = page_path(route)[1:] if landing else route
        html = page_head(html, public_route, schemas.get(route))
        html = register_lead_page(html, route, out, LEAD_API, required=landing)
        path.write_text(seasonal_html(privacy.controls(html)), encoding="utf-8")
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = SITE + public_route
    ET.ElementTree(sitemap).write(
        out / "sitemap.xml", encoding="utf-8", xml_declaration=True
    )
    (out / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8"
    )
    build_llms(out, SITE, ROUTES, SECTIONS, landings=landings)
    error = (root / "base/404.html").read_text("utf8")
    if "blog" not in sections:
        error = error.replace('<a href="/blog/">Блог</a>', "")
    (out / "404.html").write_text(
        seasonal_html(privacy.controls(error, True)), encoding="utf8"
    )
    privacy.render(out, root, SITE, navigation, sections)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--preview", action="store_true", help="Локальная копия без отправок и индексации")
    args = parser.parse_args()
    build_pages(args.out, preview=args.preview)
