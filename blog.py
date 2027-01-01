"""Страницы блога для GitHub Pages и статического хостинга."""

import json
import re
from datetime import date
from hashlib import sha256
from html import escape, unescape
from math import ceil

from blog_order import blog_history, order_posts
from build import media_url, publish, rich
from offers import MONTH, NEW, SEO, TOTAL

STUDIO = "Сайт и поиск"
categories = ["Все статьи", "Разработка", "SEO", "Поиск с ИИ", "Заявки"]
months = [
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
]


def icon(shape):
    return f'<svg class="icon" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{shape}</svg>'


clock = icon('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>')
lens = icon('<circle cx="10.5" cy="10.5" r="7.5"/><path d="M16 16l5 5"/>')
book = icon('<path d="M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14"/>')
close = icon('<path d="M5 5l14 14M19 5L5 19"/>')
printicon = icon('<path d="M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6zM17 11h1"/>')


def frame(root, title, desc, body, kind, site="../../"):
    source = (root / "base/index.html").read_text("utf8")
    cta = re.search(r'<a class="button dark header-cta".*?</a>', source)[0].replace(
        'href="#request"', f'href="{site}#request"'
    )
    brand = re.search(r'<a class="brand".*?</a>', source, re.DOTALL)[0].replace(
        "./index.html", site
    )
    nav = f'''<header><div class="mast wrap">{brand}<nav class="menu" id="nav" aria-label="Основное меню"><a href="{site}{NEW}/">Создание сайта</a><a href="{site}{SEO}/">Продвижение</a><a href="{site}#terms">Стоимость</a><a href="{site}blog/" aria-current="page">Блог</a></nav>{cta}<button type="button" class="menu-button" aria-label="Меню" aria-expanded="false" aria-controls="nav">{icon('<path d="M2 7h20M2 12h20M2 17h20"/>')}{close}</button></div></header>'''
    return f'''<!doctype html>
    <html lang="ru" id="top"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)} | Сайт и поиск</title><meta name="description" content="{escape(desc)}"><meta name="robots" content="noindex,nofollow">
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Cpath fill='%23ff5225' d='M1 36L20 3V36ZM23 36V12L39 36Z'/%3E%3C/svg%3E">
    <link rel="stylesheet" href="{site}assets/editorial.css?v=seo7"><link rel="stylesheet" href="{site}assets/blog.css?v=author1"><script defer src="{site}assets/blog.js?v=cover2"></script></head>
    <body class="{kind}"><a href="#main" class="skip">К содержанию</a>{nav}<main id="main">{body}</main><footer></footer></body></html>'''


PAGE_SIZE = 8


def archive_route(number):
    return "blog/" if number == 1 else f"blog/page/{number}/"


def pager(number, total):
    if total < 2:
        return ""

    def link(n, text, rel=""):
        attr = f' rel="{rel}"' if rel else f' aria-label="Страница {n}"'
        return f'<a href="/{archive_route(n)}"{attr}>{text}</a>'

    parts = [link(number - 1, "Назад", "prev")] if number > 1 else []
    previous = 0
    for n in range(1, total + 1):
        if total > 5 and n not in (1, total) and abs(n - number) > 1:
            continue
        if n > previous + 1:
            parts.append('<span aria-hidden="true">…</span>')
        parts.append(
            f'<span aria-current="page">{n}</span>' if n == number else link(n, n)
        )
        previous = n
    if number < total:
        parts.append(link(number + 1, "Далее", "next"))
    return (
        '<nav class="pager" id="pages" aria-label="Страницы блога">'
        + "".join(parts)
        + "</nav>"
    )


def directory(items, number, total, prefix, catalog):
    buttons = "".join(
        f'<button id="topic-{n}" aria-pressed="{str(not n).lower()}" type="button">{c}</button>'
        for n, c in enumerate(categories)
    )
    spot = card(items[0], prefix, True) if number == 1 else ""
    rest = items[1:] if spot else items
    caption = "Ещё в блоге" if spot else f"Страница {number} из {total}"
    return f'''<div class="wrap" data-catalog="{catalog}" data-size="{PAGE_SIZE}"><div class="directory">
    <h1>Блог<span class="stop">.</span></h1>
    <div class="tools"><div class="filters" role="group" aria-label="Рубрика">{buttons}</div>
    <button class="find" aria-label="Поиск по блогу" aria-expanded="false" aria-controls="search">{lens}{close}</button></div></div>
    <div class="search" id="search" hidden>{lens}<input type="search" id="query" placeholder="Что хотите найти?" aria-label="Поиск по статьям"><span role="status" id="count"></span></div>
    <p class="blog-services">Продвигаем сайты в Яндексе и Google за {MONTH}. <a href="{prefix}ceny/">Сравнить условия SEO</a></p>
    {spot}
    <section class="more" id="more"{" hidden" if not rest else ""}><h2>{caption}</h2><div class="tiles">{"".join(card(item, prefix) for item in rest)}</div></section>
    {pager(number, total)}
    <div id="matches" hidden><p role="status" tabindex="-1"></p><div class="tiles"></div><nav class="pager" aria-label="Страницы результатов"></nav></div>
    <div class="nothing" hidden><h2>По этому запросу статей нет</h2><button class="text-link">Сбросить фильтры</button></div></div>'''


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]*>", " ", html)).split())


def stamp(day):
    d = date.fromisoformat(day)
    return f'<time datetime="{day}">{d.day} {months[d.month - 1]} {d.year}</time>'


def photo(item, prefix, eager=True):
    mode = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<div class="photo"><img class="print" src="{prefix}{item["cover"][1:]}" alt="{escape(item["alt"])}" {mode}></div>'


def headline(item):
    title = item["title"]
    tail = item.get("emphasis")
    if not tail or not title.endswith(tail) or tail == title:
        return escape(title)
    italic = escape(tail)
    if italic.endswith("."):
        italic = italic[:-1] + '<span class="stop">.</span>'
    return escape(title.removesuffix(tail).rstrip()) + "<br><em>" + italic + "</em>"


def duration(item):
    return f'<span class="duration">{clock}{item["minutes"]} мин</span>'


def search_words(item):
    return " ".join(
        [
            item["title"],
            item["topic"],
            item["description"],
            item["answer"],
            *item["headings"],
        ]
    )


def card(item, prefix, lead=False):
    topic = item["topic"]
    desc = escape(item["description"])
    meta = f'<div class="meta"><span class="theme">{topic}</span>{duration(item)}</div>'
    words = escape(search_words(item))
    link = f'<a class="{"spot" if lead else "teaser"}" href="{prefix}blog/{item["slug"]}/" data-topic="{topic}" data-words="{words}">'
    if lead:
        return f'{link}{photo(item, prefix)}<div class="summary">{meta}<h2>{headline(item)}</h2><p>{desc}</p><span class="button accent">{book} Читать статью</span></div></a>'
    return f"{link}{photo(item, prefix, False)}{meta}<h3>{escape(item['title'])}</h3><p>{desc}</p></a>"


def questions(item):
    pairs = item.get("faq") or []
    if not pairs:
        return ""
    rows = []
    for j, pair in enumerate(pairs):
        if not pair["question"].strip() or not pair["answer"].strip():
            raise ValueError(f"Заполните вопрос и ответ в {item['slug']}")
        rows.append(
            f"<details{' open' if j == 0 else ''}><summary>{escape(pair['question'])}</summary><p>{escape(pair['answer'])}</p></details>"
        )
    return '<div class="cases">' + "".join(rows) + "</div>"


def checklist(items):
    if not items:
        return ""
    if not isinstance(items, list) or any(not s.strip() for s in items):
        raise ValueError("Нужен список заполненных пунктов")
    labels = "".join(
        f'<label><input type="checkbox"><span>{escape(s)}</span></label>' for s in items
    )
    return f"""<div class="check"><div class="check-top"><strong>Чек-лист</strong><span role="status" id="meter">0 из {len(items)}</span></div><div class="track"><i></i></div>{labels}<button class="text-link" id="reset">Снять отметки</button></div>"""


def prepare(item, out, root):
    if item.get("topic") not in categories[1:] or not item.get("cover"):
        raise ValueError(f"Нужны обложка и рубрика в {item['slug']}")
    media_url(item["cover"], out, root)
    item["modified"] = date.fromisoformat(
        str(item.get("modified") or item["date"])
    ).isoformat()
    if item["modified"] < item["date"]:
        raise ValueError(f"Проверьте дату обновления в {item['slug']}")
    body = rich(item["body"], out, root).replace(
        "<blockquote>", '<blockquote class="note">'
    )
    parts = re.split(r"<h2>(.*?)</h2>", body, flags=re.DOTALL)
    headings = [plain(h) for h in parts[1::2]]
    if parts[0].strip() or not headings or not all(headings):
        raise ValueError(f"Начните статью {item['slug']} с заголовка второго уровня")
    item["headings"] = headings
    chunks = parts[2::2]
    if item.get("faq"):
        target = item.get("faq_heading") or headings[-1]
        if target not in headings:
            raise ValueError(f"Не найден раздел для вопросов в {item['slug']}")
        chunks[headings.index(target)] += questions(item)
    item["sections"] = "".join(
        f'<section id="part{j}"><h2>{escape(h)}</h2>{chunks[j]}</section>'
        for j, h in enumerate(headings)
    )
    item["check"] = checklist(item.get("checklist"))
    words = plain(item["sections"] + item["check"]).split() + item["answer"].split()
    item["words"] = len(words)
    item["minutes"] = max(1, ceil(len(words) / 180))


def post(item, items):
    topic = item["topic"]
    toc = "".join(
        f'<a href="#part{j}">{escape(h)}</a>' for j, h in enumerate(item["headings"])
    )
    updated = (
        "Обновлено " + stamp(item["modified"])
        if item["date"] != item["modified"]
        else ""
    )
    target, call, contact, detail = {
        "SEO": (
            f"{SEO}/#included",
            "Что входит в SEO",
            "Хотите продвигать свой сайт?",
            f"Аудит и продвижение стоят {MONTH}. Можно начать с одного месяца.",
        ),
        "Первый месяц": (
            "pilot/#included",
            "План первого месяца",
            "Где теряются обращения?",
            f"За {MONTH} проведём аудит, исправим согласованные ошибки и проверим, доходят ли заявки до вас.",
        ),
        "Разработка": (
            f"{NEW}/#included",
            "Что входит в цену",
            "Нужен сайт для нескольких услуг?",
            f"Полгода SEO стоят {TOTAL}. При договоре на этот срок создадим многостраничный сайт в подарок. Можно платить по {MONTH}.",
        ),
    }[item["service"]]
    if item["slug"] == "otvety-ii":
        contact = "Доступен ли ваш сайт для поиска с ИИ?"
        detail = f"Проверим, могут ли роботы открыть страницы и найти ответы о ваших услугах. Продвижение стоит {MONTH}."
    elif item["slug"] == "poisk":
        contact = "Потеряли трафик после переезда?"
        detail = f"Проверим, куда ведут старые ссылки и какие страницы попали в поиск. Согласуем с вами правки и внесём их. SEO стоит {MONTH}."
    elif item["slug"] == "otchet-seo":
        contact = "Как оценить работу по SEO?"
        detail = f"Покажем, какие страницы доработали и как изменились переходы и обращения. Аудит и продвижение стоят {MONTH}."
    more = sorted([p for p in items if p != item], key=lambda p: p["topic"] != topic)[
        :3
    ]
    if item["slug"] == "usluga-dlya-ii":
        more = [entry for entry in more if entry["slug"] != "starye-ceny-v-chatgpt"]
    related = ""
    if more:
        related = f"""<section class="wrap more related"><h2>Читайте также</h2><div class="tiles">{"".join(card(p, "../../") for p in more)}</div></section>"""
    author = escape(item["author"])
    if item["author"] == STUDIO:
        author = f'<a href="/o-studii/" rel="author"><span class="mark" aria-hidden="true"></span><span class="signature">{author}</span></a>'
    return f"""<div class="progress" aria-hidden="true"></div>
    <article class="wrap"><nav class="crumbs" aria-label="Путь к статье"><a href="../">Блог</a><span>/</span><a href="../#topic-{categories.index(topic)}">{topic}</a></nav>
    <div class="opening"><div class="titleblock"><h1>{headline(item)}</h1><p>{escape(item["answer"])}</p>
    <div class="byline"><b>{author}</b>{stamp(item["date"])}{duration(item)}</div></div>{photo(item, "../../")}</div>
    <div class="reading"><aside class="guide"><nav aria-label="Содержание"><strong>В статье</strong>{toc}</nav>
    <button class="print-link text-link">{printicon}Распечатать</button></aside>
    <div class="copy">{item["sections"]}{item["check"]}
    <p class="basis"><strong>Как проверить</strong> <br>{escape(item["basis"])}<br>Факты проверены {stamp(item["checked"])} {updated}</p>
    <div class="closing"><h2>{contact}</h2><p>{detail}</p><a href="../../{target}" class="button accent">{call}</a></div></div></div></article>{related}"""


def render_blog(out, root, items, site):
    for item in items:
        prepare(item, out, root)
    order_posts(items, blog_history(root))
    title = "Блог студии о сайтах, поиске и заявках"
    desc = "Практические материалы для предпринимателей. Как выбрать разработчика, проверить отчёт по SEO и понять, почему сайт не приносит заявок."
    org = {
        "@type": "Organization",
        "name": STUDIO,
        "url": site,
        "@id": site + "#studio",
    }
    blog = {
        "@type": "Blog",
        "@id": site + "blog/#blog",
        "url": site + "blog/",
        "name": title,
    }
    entries = []
    schemas = {}
    for item in items:
        route = "blog/" + item["slug"] + "/"
        url = site + route
        publish(
            out,
            route,
            frame(root, item["title"], item["description"], post(item, items), "post"),
        )
        ref = {
            "@type": "BlogPosting",
            "@id": url + "#article",
            "url": url,
            "headline": item["title"],
            "datePublished": item["date"],
        }
        entries.append(ref)
        crumbs = [(STUDIO, site), ("Блог", blog["url"]), (item["title"], url)]
        schemas[route] = {
            **ref,
            "name": item["title"],
            "articleSection": item["topic"],
            "abstract": item["answer"],
            "dateModified": item["modified"],
            "image": site + item["cover"][1:],
            "author": {**org, "url": site + "o-studii/"}
            if item["author"] == STUDIO
            else {"@type": "Person", "name": item["author"]},
            "wordCount": item["words"],
            "timeRequired": f"PT{item['minutes']}M",
            "publisher": org,
            "isPartOf": blog,
            "mainEntityOfPage": {
                "@type": "WebPage",
                "@id": url,
                "lastReviewed": item["checked"],
                "breadcrumb": {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": n, "name": name, "item": link}
                        for n, (name, link) in enumerate(crumbs, 1)
                    ],
                },
            },
        }
    total = max(1, ceil((len(items) - 1) / PAGE_SIZE))
    catalog = ""
    if total > 1:
        fields = ("title", "slug", "topic", "description", "cover", "alt", "minutes")
        records = [
            {**{k: item[k] for k in fields}, "words": search_words(item)}
            for item in items
        ]
        data = json.dumps(records, ensure_ascii=False, separators=(",", ":")).encode()
        catalog = "/assets/blog-" + sha256(data).hexdigest()[:12] + ".json"
        (out / catalog[1:]).write_bytes(data)
    for number in range(1, total + 1):
        route = archive_route(number)
        first = number == 1
        start = 0 if first else 1 + (number - 1) * PAGE_SIZE
        selection = slice(start, 1 + number * PAGE_SIZE)
        prefix = "../" if first else "../../../"
        heading = title if first else f"{title} — страница {number}"
        summary = (
            desc if first else f"Страница {number} архива. " + items[start]["title"]
        )
        html = directory(items[selection], number, total, prefix, catalog)
        publish(out, route, frame(root, heading, summary, html, "index", prefix))
        schemas[route] = {
            **blog,
            "name": heading,
            "@id": site + route + "#blog",
            "url": site + route,
            "publisher": org,
            "blogPost": entries[selection],
            "image": site + items[start]["cover"][1:],
        }
    return schemas
