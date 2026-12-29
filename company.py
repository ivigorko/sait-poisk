"""Страницы студии и сквозные ссылки. Контакты посетителей остаются в форме."""

import re
from html import escape

from build import publish
from offers import (
    LABELS,
    MONTH,
    NEW,
    QUARTER,
    RATE,
    SEO,
    SHORT,
    SIMFEROPOL,
    SUMMARY,
    TOTAL,
    rubles,
)
from services import crumbs, fragment

PAGES = {
    "o-studii": (
        "О студии",
        "Продвигаем сайты в Яндексе и Google по всей России. Как выбираем запросы для SEO, работаем с действующими сайтами и проверяем обращения.",
        "AboutPage",
        "portrait",
    ),
    "kontakty": (
        "Контакты студии",
        "Оставьте контакт, чтобы обсудить SEO за 65 000 ₽ в месяц. Сайт в подарок при договоре на 3 или 6 месяцев. Работаем по всей России.",
        "ContactPage",
        "portrait",
    ),
    "ceny": (
        "Стоимость SEO-продвижения за месяц, три месяца и полгода",
        "SEO за 65 000 ₽ в месяц. За 6 месяцев — 390 000 ₽, за 3 месяца — 195 000 ₽. Сайт в подарок по договору на 3 или 6 месяцев. Для действующего сайта можно начать с месяца.",
        "WebPage",
        "kitchen",
    ),
}


def navigation(html, route, sections, *, landing=False):
    current = route.strip("/").split("/")[0]
    items = [
        ("ceny", "Стоимость"),
        ("o-studii", "О студии"),
    ]
    if "blog" in sections:
        items.append(("blog", "Блог"))
    items.append(("kontakty", "Контакты"))

    def link(path, title, caption=""):
        if path == current:
            active = ' aria-current="page"'
        elif current == SIMFEROPOL and path == SEO:
            active = ' aria-current="location"'
        else:
            active = ""
        prefix = "/" if route else "./"
        note = f"<small>{caption}</small>" if caption else ""
        return f'<a href="{prefix}{path}/"{active}>{title}{note}</a>'

    captions = {
        NEW: "Многостраничный сайт в подарок",
        SHORT: "Лендинг или визитка в подарок",
        SEO: "Аудит и продвижение от 1 месяца",
    }
    local = landing or current in (*LABELS, "pilot", SIMFEROPOL, "")
    selected = " is-current" if local and current else ""
    services = "".join(
        link(path, title, captions[path]) for path, title in LABELS.items()
    )
    links = [
        (
            f'<details class="service-menu{selected}"><summary class="service-toggle">Услуги</summary>'
            f'<div class="service-options">{services}</div></details>'
        ),
        *(link(path, title) for path, title in items),
    ]
    html = re.sub(
        r'(<nav [^>]*class="menu"[^>]*>).*?</nav>',
        lambda m: (
            m[1].replace("Разделы страницы", "Основное меню")
            + "".join(links)
            + "</nav>"
        ),
        html,
        count=1,
        flags=re.DOTALL,
    )
    if local:
        # Зарезервировать место шапки до первого отображения основного содержимого.
        # При изменении размера окна измерение повторяет navigation.js.
        html = html.replace(
            "</header>",
            """</header><script>
            (function () {
              const root = document.documentElement;
              const header = document.querySelector('body > header');
              if (!header) return;
              root.style.setProperty('--bar-height', header.offsetHeight + 'px');
              root.classList.add('floating-nav');
            }());
            </script>""",
            1,
        )
    target = "#faq" if local and (not landing or 'id="faq"' in html) else "/#faq"
    if local or current in PAGES or current == "blog" or current.endswith(".html"):
        offerings = "".join(link(path, title) for path, title in LABELS.items())
        sections = "".join(link(path, title) for path, title in items[1:])
        footer = f"""<footer><div class="wrap site-end">
          <a class="brand" href="/" aria-label="Сайт и поиск, главная"><span class="mark" aria-hidden="true"></span>Сайт и поиск</a>
          <nav aria-label="Услуги"><strong>Услуги</strong>{offerings}{link("ceny", "Стоимость")}</nav>
          <nav aria-label="Разделы сайта"><strong>Студия</strong>{sections}<a href="{target}">Вопросы</a></nav>
        </div></footer>"""
        html = re.sub(
            r"<footer>.*?</footer>", lambda _: footer, html, count=1, flags=re.DOTALL
        )
        html = html.replace(
            "</head>", '<script defer src="/assets/navigation.js?v=2"></script></head>'
        )
    return html.replace(
        "</head>", '<link rel="stylesheet" href="/assets/company.css?v=seo7"></head>'
    ).replace("studio.js?v=0639736fc7", "studio.js?v=seo2")


def bottom(title, text, label, href):
    return f"""<section class="next-step"><div class="wrap"><div><h2>{title}</h2><p>{text}</p></div>
    <a class="button accent" href="{href}">{label}</a></div></section>"""


def about(out):
    reading = ""
    if (out / "blog" / "index.html").is_file():
        reading = """<div class="proof"><h3>Кто пишет статьи</h3><p>За материалы отвечает студия «Сайт и поиск». В блоге разбираем, как сравнить сметы, проверить работу подрядчика и найти причину потери заявок.</p><a class="text-link" href="/blog/">Открыть блог</a></div>"""
    return f"""{crumbs("О студии")}
    <section class="about-intro company-hero">
      <div>
        <p class="eyebrow">Работаем во всей России</p>
        <h1>Студия <br><em>«Сайт и поиск»</em></h1>
        <p class="standfirst">Продвигаем бизнес в Яндексе и Google. Если у вас есть сайт, начнём с аудита. Если сайта пока нет, создадим его в подарок при договоре на 3 или 6 месяцев SEO.</p>
        <a class="button accent" href="#teamwork">Как устроена работа</a>
      </div>
      <div class="desk" aria-hidden="true">
        <div class="sun"></div>
        <div class="photo-print"><img src="/assets/kitchen.webp" width="960" height="640" alt=""><b>Кухни по размерам</b></div>
        <div class="drawing"><div class="paper-top"><i></i><i></i><i></i></div><div class="mock"><div><small>Коллекция</small><b>Кресла<br><em>из дерева</em></b><span>Выбрать ткань</span></div><img src="/assets/product.webp" alt="" width="960" height="640"></div></div>
        <svg class="pencil" viewBox="0 0 520 470" fill="none"><path pathLength="1" d="M45 380C21 411 148 418 178 384S93 348 49 370C13 389 66 412 116 410" stroke="#ff5225" stroke-width="4" stroke-linecap="round"/></svg>
      </div>
    </section>
    <section class="split-band" id="teamwork">
      <div><p class="eyebrow">От запроса до обращения</p><h2>Кто за что <br><em>отвечает</em></h2></div>
      <div class="sequence">
        <div><h3>Вы определяете, что продавать в первую очередь</h3><p>Нам важно знать, какие заказы для вас выгодны, куда вы доставляете товар и какие ограничения стоит объяснить клиенту заранее.</p></div>
        <div><h3>Мы готовим план работ</h3><p>Изучаем, как клиенты ищут ваши услуги. Для нового сайта готовим карту страниц и макет. На действующем проверяем, что мешает страницам появляться в поиске.</p></div>
        <div><h3>Вместе сверяем результат</h3><p>Мы проверяем, как покупатель находит страницу и отправляет заявку. Вы подтверждаете, что она дошла до менеджера. Так можно отличить нажатие кнопки от реального обращения.</p></div>
      </div>
    </section>
    <section class="evidence" id="example">
      <h2>Как это работает <em>на нашем сайте</em></h2>
      <div class="evidence-grid">
        <div class="proof"><h3>Два пути с главной</h3><p>Если сайта пока нет, на главной можно узнать, как получить его в подарок. Кнопка «Сайт уже есть» ведёт к условиям продвижения действующего сайта.</p><a class="text-link" href="/">Посмотреть главную</a></div>
        <div class="proof"><h3>Что входит в цену</h3><p>Для каждого срока мы указали полную стоимость договора и описали, какой сайт вы получите в подарок. На странице услуги можно посмотреть, как мы будем его продвигать.</p><a class="text-link" href="/{NEW}/#included">Что входит в полгода SEO</a></div>
        {reading}
      </div>
    </section>
    {bottom("С чего начать?", "Сравните сроки продвижения и узнайте, какой сайт получите в подарок.", "Сравнить стоимость", "/ceny/")}"""


def contact(form):
    return f"""{crumbs("Контакты")}
    <section class="contact-grid company-hero" id="request" aria-labelledby="request-title">
      <div class="contact-copy">
        <p class="eyebrow">Работаем во всей России</p>
        <h1>Обсудим <br><em>ваш сайт<span class="stop">?</span></em></h1>
        <p class="standfirst">Оставьте контакт. Обсудим продвижение вашего сайта за {MONTH}. Если сайта нет, расскажем, какой вы получите в подарок при договоре на 3 или 6 месяцев.</p>
        <svg class="plane" viewBox="0 0 510 165" aria-hidden="true" fill="none">
          <path class="flightline" d="M3 107 C99 160 193 149 210 83 S114 25 147 84 C181 144 285 136 370 65" stroke="#ef4920" stroke-width="2.2" stroke-dasharray="6 8" stroke-linecap="round"/>
          <g class="fold"><path d="M357 42 L505 5 L436 130 L410 77Z" fill="#ff5225"/><path d="M410 77L505 5L394 66L396 115Z" fill="#a92607"/><path d="M396 115L426 108L410 77Z" fill="#e33c0c"/><path d="M357 42L505 5L394 66Z" fill="#ff7952"/></g>
        </svg>
      </div>
      <div class="letter"><div class="chapter">
        <div class="two"><div class="section-copy"><h2 id="request-title">Куда вам ответить?</h2></div>{form}</div>
      </div></div>
    </section>
    <section class="split-band contact-help">
      <div><h2>Что обсудим <br><em>при знакомстве</em></h2><p>Для первого разговора достаточно описать задачу своими словами. Пароли и доступ к аналитике не понадобятся.</p></div>
      <div class="sequence">
        <div><h3>Если нужен новый сайт</h3><p>Уточним, что вы продаёте, где принимаете заказы и какие направления хотите запустить первыми. Определим, хватит ли вам лендинга или понадобятся отдельные страницы для разных услуг.</p><a class="text-link" href="/{NEW}/#included">Что входит в SEO на полгода</a></div>
        <div><h3>Если сайт уже есть</h3><p>Попросим ссылку и уточним, что изменилось. Например, посетителей стало меньше или трафик остался прежним, а заявки пропали.</p><a class="text-link" href="/{SEO}/#included">Что входит в продвижение</a></div>
      </div>
    </section>"""


PLANS = [
    (
        LABELS[NEW],
        "Многостраничный сайт в подарок",
        MONTH,
        "6 месяцев",
        TOTAL,
        "за полгода",
        "Для нескольких направлений. Создадим сайт с индивидуальным дизайном и отдельными страницами услуг. Интернет-магазин не входит.",
        "Что входит в цену",
        f"/{NEW}/#included",
        "Обсудить SEO",
        f"/{NEW}/#request",
    ),
    (
        LABELS[SHORT],
        "Лендинг или визитка в подарок",
        MONTH,
        "3 месяца",
        QUARTER,
        "за три месяца",
        "Продвигаем один товар или услугу. Вместе решим, какие страницы нужны и сколько их будет.",
        "Что входит в цену",
        f"/{SHORT}/#included",
        "Обсудить SEO",
        f"/{SHORT}/#request",
    ),
    (
        LABELS[SEO],
        "SEO действующего сайта",
        MONTH,
        "от 1 месяца",
        rubles(RATE),
        "за первый месяц",
        SUMMARY[SEO][1],
        "Что входит в SEO",
        f"/{SEO}/#included",
        "Обсудить сайт",
        f"/{SEO}/#request",
    ),
]


def prices(out):
    buttons = []
    panels = []
    for i, (
        name,
        product,
        fee,
        schedule,
        total,
        term,
        desc,
        more,
        link,
        cta,
        target,
    ) in enumerate(PLANS):
        buttons.append(
            f'<button type="button" aria-controls="bill-{i}" aria-pressed="{str(i == 0).lower()}"><i aria-hidden="true"></i>{name}</button>'
        )
        panels.append(f"""<article id="bill-{i}" class="bill"><h2>{product}</h2>
          <div class="rate"><strong>{fee}</strong><span>{schedule}</span></div>
          <div class="sum"><b>{total}</b><span>{term}</span></div><p>{desc}</p>
          <div class="bill-links"><a class="button accent" href="{target}">{cta}</a> <a class="text-link" href="{link}">{more}</a></div>
        </article>""")
    rows = [
        (
            "Для кого",
            "Бизнес с несколькими направлениями",
            "Один продукт или услуга",
            "Уже есть сайт и нужны клиенты из поиска",
        ),
        (
            "Сайт в подарок",
            "Многостраничный сайт с индивидуальным дизайном. Без интернет-магазина",
            "Лендинг или сайт-визитка. Число страниц согласуем с вами",
            "Работаем с вашим сайтом. Новый сайт в этот вариант не входит",
        ),
        (
            "Состав SEO",
            "Запросы по направлениям, оптимизация страниц услуг и технические правки",
            "Запросы по одному направлению, оптимизация сайта и проверка спроса",
            "Аудит, исправление ошибок, работа с запросами и доработка страниц",
        ),
        ("Стоимость", f"{TOTAL} за полгода", f"{QUARTER} за три месяца", MONTH),
        (
            "Оплата",
            "Помесячно или сразу за полгода",
            "Помесячно или сразу за три месяца",
            "Можно начать с месяца без обязательного продления",
        ),
        (
            "Как проверяем результат",
            "Смотрим переходы и обращения по каждой услуге",
            "Проверяем запросы, переходы и обращения по одному продукту",
            "Сравниваем показатели до и после правок. Сверяем обращения с менеджером",
        ),
    ]
    table = (
        '<table><thead><tr><th scope="col">Условия</th>'
        + "".join(f'<th scope="col">{plan[0]}</th>' for plan in PLANS)
        + "</tr></thead><tbody>"
    )
    for label, *cells in rows:
        table += (
            f'<tr><th scope="row">{label}</th>'
            + "".join(
                f'<td data-label="{plan[0]}">{value}</td>'
                for value, plan in zip(cells, PLANS)
            )
            + "</tr>"
        )
    table += "</tbody></table>"
    extra = (
        '<a class="text-link" href="/blog/smeta/">Как проверить смету на полгода</a>'
        if (out / "blog/smeta/index.html").is_file()
        else ""
    )
    return f"""{crumbs("Стоимость")}
    <section class="pricing company-hero">
      <div><p class="eyebrow">Стоимость SEO</p><h1>Сколько стоит <br><em>продвижение<span class="stop">?</span></em></h1>
      <p class="standfirst">Все варианты стоят {MONTH}. По договору на 3 или 6 месяцев можно платить помесячно или сразу за весь срок.</p>
      <div class="pick" role="group" aria-label="Ваша задача" hidden>{"".join(buttons)}</div>
      <a class="text-link" href="#compare">Сравнить все варианты</a></div>
      <div class="ledger" aria-live="polite">{"".join(panels)}</div>
    </section>
    <section id="compare"><h2>Что входит <em>в стоимость</em></h2>
    <p>До подписания договора согласуем состав работ и дату начала продвижения.</p>{table}{extra}</section>
    {bottom("Какой срок выбрать?", "Расскажите, что продаёте и есть ли у вас сайт. Предложим, с чего начать продвижение.", "Обсудить проект", "/kontakty/#request")}"""


def render_company(out, root, site, endpoint):
    source = fragment((root / "base/index.html").read_text("utf8"))
    header = source.header
    header.select_one(".brand")["href"] = "/"
    form = source.select_one("form.brief")
    form["action"] = endpoint
    form["data-offer"] = "Обсудить проект"
    form.select_one(".selected").decompose()
    receipt = source.select_one(".lead-confirmation")
    content = {
        "o-studii": about(out),
        "kontakty": contact(str(form)),
        "ceny": prices(out),
    }
    schemas = {}
    for slug, (title, desc, kind, image) in PAGES.items():
        route = slug + "/"
        header.select_one(".header-cta")["href"] = (
            "#contact" if slug == "kontakty" else "/kontakty/#request"
        )
        body = fragment(content[slug])
        if slug == "kontakty":
            body.select_one(".letter .chapter").append(receipt)
        markup = f"""<!doctype html><html lang="ru" id="top"><head><meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow">
        <title>{escape(title)} | Сайт и поиск</title><meta name="description" content="{escape(desc)}">
        {source.select_one("link[rel=icon]")}
        <link rel="preload" href="/assets/inter-tight-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
        <link rel="preload" href="/assets/lora-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
        <link rel="stylesheet" href="/assets/studio.css?v=seo7">
        <link rel="stylesheet" href="/assets/services.css?v=seo5">
        <script defer src="/assets/studio.js?v=seo2"></script><script defer src="/assets/company.js?v=2"></script>
        </head><body class="company {slug}"><a class="skip" href="#main">К содержанию</a>{header}
        <main class="wrap" id="main">{body}</main>
        <footer></footer>
        </body></html>"""
        publish(out, slug, markup.replace("viewbox=", "viewBox="))
        schemas[route] = {
            "@type": kind,
            "image": site + "assets/" + image + ".webp",
            "about": {"@id": site + "#studio"},
            "breadcrumb": {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": "Главная",
                        "item": site,
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": title,
                        "item": site + route,
                    },
                ],
            },
        }
    return schemas
