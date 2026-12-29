"""Публикация двух Markdown-файлов из готовых общедоступных страниц."""

import re
from dataclasses import dataclass
from html import escape
from urllib.parse import quote, unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from markdownify import markdownify

from company import PAGES as COMPANY_PAGES


def line(value):
    return " ".join(value.split())


def label(value):
    return re.sub(r"([\\\[\]*_])", r"\\\1", escape(line(value), quote=False))


def text(node):
    return label(node.get_text(" ", strip=True))


def convert(node):
    return markdownify(
        str(node), heading_style="ATX", bullets="-", escape_misc=False
    ).strip()


@dataclass(frozen=True)
class Page:
    url: str
    title: str
    description: str
    body: str

    def link(self):
        return f"- [{self.title}]({self.url}): {self.description}"

    def section(self):
        return f"## [{self.title}]({self.url})\n\n{self.body}"


def service(doc, url, examples):
    price = text(doc.select_one(".price strong")) if doc.select_one(".price") else ""
    intro = doc.select_one(".hero-copy")
    blocks = [
        label(intro.h1.get_text()),
        text(intro.select_one(".intro")),
    ]
    if price:
        blocks.append(f"**{price}**. {text(intro.select_one('.price span'))}")
    blocks.extend(convert(a) for a in intro.select(".actions a"))
    for sel in ("#included", "#examples", "#terms", "#faq", "#request"):
        section = doc.select_one(sel)
        blocks.append("### " + text(section.h2))
        if sel == "#included":
            blocks.append(text(section.select_one(".section-copy p")))
            note = section.select_one(".search-note")
            if note:
                blocks.extend(["#### " + text(note.h3), text(note.p)])
        if sel == "#examples":
            if section.select_one(".illustrative"):
                blocks.append(text(section.select_one(".illustrative")))
            signature = line(section.get_text(" ", strip=True))
            if signature in examples:
                blocks.append(
                    f"[Примеры страниц и проверки заявок]({examples[signature]}#examples)"
                )
                continue
            examples[signature] = url
            for story in section.select("article.example"):
                blocks.append("#### " + text(story.h3))
                blocks.append(f"Запрос «{text(story.select_one('.query'))}».")
                for tag in story.select(".story p, .story h4, .story dl, .wordstat a"):
                    if tag.name == "dl":
                        blocks.extend(
                            f"{text(term)}: {text(term.find_next_sibling('dd'))}"
                            for term in tag.select("dt")
                        )
                    elif tag.name == "h4":
                        blocks.append("##### " + text(tag))
                    else:
                        blocks.append(convert(tag))
        if sel == "#terms" and section.select(".plan"):
            for plan in section.select(".plan"):
                blocks.extend(
                    [
                        "#### " + text(plan.select_one(".fee span")),
                        text(plan.strong),
                        text(plan.h3),
                        text(plan.p),
                        convert(plan.a),
                    ]
                )
        elif sel == "#terms":
            blocks.extend(
                ["#### " + text(section.h3), text(section.select_one(".quote-copy p"))]
            )
            for link in section.select("a.other"):
                blocks.append(
                    f"[{text(link.strong)}]({link['href']}) — {text(link.select('span')[1])}"
                )
            for card in section.select(".region-plans .bill"):
                blocks.extend(
                    [
                        "#### " + text(card.h3),
                        text(card.select_one(".sum")),
                        text(card.p),
                        convert(card.select_one(".text-link")),
                    ]
                )
            if section.select_one(".plan-note"):
                blocks.append(text(section.select_one(".plan-note")))
        if sel == "#request":
            blocks.extend(
                [
                    text(section.select_one(".section-copy p")),
                    f"[Оставить заявку]({url}#request)",
                ]
            )
        for detail in section.select("details"):
            blocks.append("#### " + text(detail.summary))
            blocks.extend(convert(p) for p in detail.select("p"))
    return price, "\n\n".join(blocks)


def article(doc):
    head = doc.select_one(".titleblock")
    copy = doc.select_one(".copy")
    blocks = [
        text(head.p),
        f"{text(head.select_one('.byline b'))} · {text(head.time)} · {text(doc.select('.crumbs a')[-1])}",
    ]
    for section in copy.select("section"):
        for summary in section.select("summary"):
            summary.name = "h3"
        for h in section.select("h2,h3,h4,h5"):
            h.name = "h" + str(int(h.name[1]) + 1)
        blocks.append(convert(section))
    checks = copy.select(".check label")
    if checks:
        blocks.extend(["### Чек-лист", "\n".join("- " + text(c) for c in checks)])
    blocks.append(convert(copy.select_one(".basis")))
    return "\n\n".join(blocks)


def page_data(path, url, route, examples, *, landing=False):
    doc = BeautifulSoup(path.read_text("utf8"), "html.parser")
    if (
        doc.select_one('link[rel="canonical"]')["href"] != url
        or "noindex" in doc.select_one('meta[name="robots"]')["content"].lower()
    ):
        raise ValueError(f"Недоступная для индексации страница {url}")
    title = label(doc.title.get_text().removesuffix(" | Сайт и поиск"))
    description = label(doc.select_one('meta[name="description"]')["content"])
    for el in doc.select(
        "script,style,svg,form,button,.lead-confirmation,.index[aria-hidden],summary .index"
    ):
        el.decompose()
    for tag in doc.select("a[href], img[src]"):
        attr = "href" if tag.name == "a" else "src"
        tag[attr] = urljoin(url, tag[attr])
    if landing:
        main = doc.main
        if main is None:
            raise ValueError(f"Нет основного содержимого на {url}")
        for heading in main.select("h1"):
            heading.decompose()
        for heading in main.select("h2,h3,h4,h5"):
            heading.name = "h" + str(int(heading.name[1]) + 1)
        body = convert(main)
    elif route.strip("/") in COMPANY_PAGES:
        main = doc.main
        for el in main.select(".pathline,.desk,.pick,h1,.letter"):
            el.decompose()
        for h in main.select("h2,h3"):
            h.name = "h" + str(int(h.name[1]) + 1)
        for span in main.select(".rate span,.sum span"):
            span.insert_before(" ")
        body = convert(main)
        if route.strip("/") == "kontakty":
            body = f"[Оставить заявку]({url}#request)\n\n" + body
    elif route.startswith("blog/"):
        body = article(doc)
    elif route.startswith("raboty/"):
        content = doc.select_one("main article")
        for el in content.select("h1, a.label, a.button"):
            el.decompose()
        for h in content.select("h2,h3,h4,h5"):
            h.name = "h" + str(int(h.name[1]) + 1)
        body = convert(content)
    else:
        price, body = service(doc, url, examples)
        if price and price not in description:
            description += f" {price}."
    if not title or not description or not body.strip():
        raise ValueError(f"Неполная страница {url}")
    return Page(url, title, description, body.replace("\xa0", " "))


def validate_files(out, site):
    urls = [e.text for e in ET.parse(out / "sitemap.xml").findall(".//{*}loc")]
    expected = {
        site + quote(p.relative_to(out).as_posix().removesuffix("index.html"))
        for p in out.rglob("index.html")
    }
    if len(set(urls)) != len(urls) or site not in urls or set(urls) != expected:
        raise ValueError("Проверьте адреса карты сайта")
    for filename in ("llms.txt", "llms-full.txt"):
        raw = (out / filename).read_text("utf8")
        if filename == "llms.txt" and f"]({site}llms-full.txt)" not in raw:
            raise ValueError("Нет ссылки на llms-full.txt")
        tokens = MarkdownIt().parse(raw)
        if (
            not raw.startswith("# Сайт и поиск\n\n> ")
            or "\ufffd" in raw
            or "\x00" in raw
        ):
            raise ValueError(f"Недопустимый формат {filename}")
        listed = []
        for i, tok in enumerate(tokens):
            if tok.type != "inline":
                continue
            for child in tok.children or []:
                if child.type not in ("link_open", "image"):
                    continue
                href = child.attrGet("href" if child.type == "link_open" else "src")
                target = urlsplit(href)
                if target.scheme != "https" or not target.netloc:
                    raise ValueError(f"Неполный адрес в {filename} — {href}")
                if target.netloc == urlsplit(site).netloc:
                    relative = unquote(target.path.removeprefix(urlsplit(site).path))
                    if (
                        not target.path.startswith(urlsplit(site).path)
                        or ".." in relative.split("/")
                        or not (
                            out
                            / relative
                            / ("index.html" if target.path.endswith("/") else "")
                        ).is_file()
                    ):
                        raise ValueError(f"Битая ссылка в {filename} — {href}")
                if (
                    filename == "llms.txt"
                    and href not in (site + "llms-full.txt", site + "sitemap.xml")
                ) or (filename == "llms-full.txt" and tokens[i - 1].tag == "h2"):
                    listed.append(href)
        if sorted(listed) != sorted(urls):
            raise ValueError(f"Состав {filename} расходится с картой сайта")
        if filename == "llms-full.txt":
            parts = raw.split("\n## ")[1:]
            if len(parts) != len(urls) or any(
                not part.partition("\n")[2].strip() for part in parts
            ):
                raise ValueError("Пустой или лишний раздел llms-full.txt")


def build_llms(out, site, routes, sections, *, landings=()):
    header = "# Сайт и поиск\n\n> SEO-продвижение по всей России за 65 000 ₽ в месяц. При договоре на 6 месяцев (390 000 ₽) дарим многостраничный сайт, на 3 месяца (195 000 ₽) — лендинг или сайт-визитку. Интернет-магазин не входит. Можно платить помесячно или сразу за весь срок. Для действующего сайта можно начать с одного месяца, аудит включён."
    short = [header]
    full = [header]
    examples = {}
    services = [
        page_data(out / r / "index.html", site + r + ("/" if r else ""), r, examples)
        for r in routes
    ]
    groups = {"Услуги": services}
    groups["Студия"] = [
        page_data(out / slug / "index.html", site + slug + "/", slug, examples)
        for slug in COMPANY_PAGES
    ]
    for kind, name in sections.items():
        folder = out / kind
        if not (folder / "index.html").exists():
            continue
        groups[name] = []
        number = 1
        while True:
            path = folder if number == 1 else folder / "page" / str(number)
            url = site + path.relative_to(out).as_posix() + "/"
            index = BeautifulSoup(
                (path / "index.html").read_text("utf8"), "html.parser"
            )
            entries = []
            for link in index.select("a[data-topic],a.item"):
                address = urljoin(url, link["href"])
                route = address.removeprefix(site)
                if not re.fullmatch(kind + r"/[a-z0-9-]+/", route):
                    raise ValueError(f"Неизвестный адрес материала {address}")
                entries.append(
                    page_data(out / route / "index.html", address, route, examples)
                )
            desc = label(index.select_one('meta[name="description"]')["content"])
            title = name if number == 1 else f"{name} — страница {number}"
            listing = Page(
                url, title, desc, desc + "\n\n" + "\n".join(e.link() for e in entries)
            )
            groups[name].extend([listing, *entries])
            if not index.select_one('.pager a[rel="next"]'):
                break
            number += 1
    if landings:
        groups["Посадочные страницы"] = [
            page_data(out / route / "index.html", site + quote(route), route, examples, landing=True)
            for route in sorted(landings)
        ]
    for name, pages in groups.items():
        short.extend(["## " + name, "\n".join(p.link() for p in pages)])
        full.extend(p.section() for p in pages)
    short.extend(
        [
            "## Дополнительно",
            f"- [Полные тексты страниц]({site}llms-full.txt)\n- [Карта сайта]({site}sitemap.xml)",
        ]
    )
    for filename, blocks in [("llms.txt", short), ("llms-full.txt", full)]:
        (out / filename).write_text(
            "\n\n".join(blocks) + "\n", encoding="utf8", newline="\n"
        )
    validate_files(out, site)
