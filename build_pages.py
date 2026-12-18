"""Публичная сборка проекта «Сайт и поиск»."""

import json
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path
from xml.etree import ElementTree as ET

import privacy
from blog import render_blog
from build import ROOT, SECTIONS, publish, read_entry, render_section
from company import navigation, render_company
from llms import build_llms
from services import TEMPLATES, render_service, structured_data

SITE = "https://saitipoisk.ru/"
ORIGINAL = "https://sait-i-poisk-seo.ivigorko.chatgpt.site/"
LEAD_API = ORIGINAL + "api/leads"
ROUTES = tuple(TEMPLATES)
WINTER = True  # False исключает праздничное оформление и его файлы из сборки.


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
  <script defer src="/assets/metrika.js?v=privacy1"></script>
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


def build_pages(out, root=ROOT):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Нужен пустой каталог")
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
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in sorted(out.rglob("index.html")):
        route = path.relative_to(out).as_posix().removesuffix("index.html")
        html = path.read_text(encoding="utf-8")
        for missing in SECTIONS.keys() - set(sections):
            html = re.sub(
                r'<a href="(?:\.\./)+' + missing + r'/index\.html">[^<]*</a>', "", html
            )
        html = navigation(html, route, sections)
        html = page_head(html, route, schemas.get(route))
        path.write_text(seasonal_html(privacy.controls(html)), encoding="utf-8")
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = SITE + route
    ET.ElementTree(sitemap).write(
        out / "sitemap.xml", encoding="utf-8", xml_declaration=True
    )
    (out / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8"
    )
    build_llms(out, SITE, ROUTES, SECTIONS)
    error = (root / "base/404.html").read_text("utf8")
    if "blog" not in sections:
        error = error.replace('<a href="/blog/">Блог</a>', "")
    (out / "404.html").write_text(
        seasonal_html(privacy.controls(error, True)), encoding="utf8"
    )
    privacy.render(out, root, SITE, navigation, sections)


if __name__ == "__main__":
    build_pages(Path(sys.argv[1]))
