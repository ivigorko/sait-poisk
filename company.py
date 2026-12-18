"""Страницы студии и сквозные ссылки. Контакты посетителей остаются в форме."""

import re
from html import escape

from build import publish
from services import MONTH, NEW, SEO, TOTAL, crumbs, fragment

PAGES = {
    "o-studii": (
        "О студии",
        "Как мы создаём сайты и продвигаем их в поиске, что берём на себя и как вы можете проверить нашу работу. Работаем по всей России.",
        "AboutPage",
        "portrait",
    ),
    "kontakty": (
        "Контакты студии",
        "Оставьте телефон, почту или имя в Telegram, чтобы обсудить новый сайт или продвижение действующего. Работаем удалённо по всей России.",
        "ContactPage",
        "portrait",
    ),
    "ceny": (
        "Стоимость создания и продвижения сайта",
        "Сайт и полгода SEO за 390 000 ₽. Сравните условия разработки для нескольких направлений, запуска одного продукта и продвижения действующего сайта.",
        "WebPage",
        "kitchen",
    ),
}


def navigation(html, route, sections):
    current = route.strip("/").split("/")[0]
    items = [
        (NEW, "Создание сайта"),
        (SEO, "Продвижение"),
        ("ceny", "Стоимость"),
        ("o-studii", "О студии"),
    ]
    if "blog" in sections:
        items.append(("blog", "Блог"))
    items.append(("kontakty", "Контакты"))
    links = []
    for path, title in items:
        active = ' aria-current="page"' if path == current else ""
        prefix = "/" if route else "./"
        links.append(f'<a href="{prefix}{path}/"{active}>{title}</a>')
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
    local = current in (NEW, SEO, "pilot", "tri-mesyatsa", "")
    target = "#faq" if local else "/#faq"
    if local or current in PAGES:
        links = f'<nav class="studio-end" aria-label="Студия"><a href="/o-studii/">О студии</a><a href="/ceny/">Стоимость</a><a href="{target}">Вопросы</a><a href="/kontakty/">Контакты</a></nav>'
        html = html.replace("</footer>", links + "</footer>")
    return html.replace(
        "</head>", '<link rel="stylesheet" href="/assets/company.css?v=2"></head>'
    ).replace("studio.js?v=0639736fc7", "studio.js?v=company1")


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
        <p class="standfirst">Создаём сайты и продвигаем их в поиске. Сами проектируем страницы, пишем тексты и запускаем сайт. После запуска проверяем, по каким запросам приходят клиенты и где теряются заявки.</p>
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
        <div><h3>Мы предлагаем решение и показываем его до запуска</h3><p>Для нового сайта готовим карту страниц и макет. Для действующего находим слабые места и показываем, что можно исправить без полной переделки.</p></div>
        <div><h3>Вместе сверяем результат</h3><p>Мы проверяем, как покупатель находит страницу и отправляет заявку. Вы подтверждаете, что она дошла до менеджера. Так можно отличить нажатие кнопки от реального обращения.</p></div>
      </div>
    </section>
    <section class="evidence" id="example">
      <h2>Как это работает <em>на нашем сайте</em></h2>
      <div class="evidence-grid">
        <div class="proof"><h3>Два пути с главной</h3><p>У владельца бизнеса без сайта и у того, кто уже вложился в разработку, разные вопросы. Поэтому на главной есть отдельный вход для каждой задачи.</p><a class="text-link" href="/">Посмотреть главную</a></div>
        <div class="proof"><h3>Что можно проверить до договора</h3><p>На странице разработки перечислены этапы приёмки. На странице стоимости видно, что входит в полугодовой бюджет и когда нужна отдельная смета.</p><a class="text-link" href="/{NEW}/#accept-title">Посмотреть чек-лист приёмки</a></div>
        {reading}
      </div>
    </section>
    {bottom("С чего начать?", "Сравните варианты для нового и действующего сайта.", "Сравнить стоимость", "/ceny/")}"""


def contact(form):
    return f"""{crumbs("Контакты")}
    <section class="contact-grid company-hero" id="request" aria-labelledby="request-title">
      <div class="contact-copy">
        <p class="eyebrow">Работаем во всей России</p>
        <h1>Обсудим <br><em>ваш сайт<span class="stop">?</span></em></h1>
        <p class="standfirst">Оставьте удобный контакт. Свяжемся с вами, уточним задачу и предложим, с чего начать.</p>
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
        <div><h3>Если нужен новый сайт</h3><p>Уточним, что вы продаёте, где принимаете заказы и какие направления хотите запустить первыми. Так определим объём разработки.</p><a class="text-link" href="/{NEW}/#included">Что входит в разработку</a></div>
        <div><h3>Если сайт уже есть</h3><p>Попросим ссылку и уточним, что изменилось. Например, посетителей стало меньше или трафик остался прежним, а заявки пропали.</p><a class="text-link" href="/{SEO}/#included">Как проверяем сайт</a></div>
      </div>
    </section>"""


PLANS = [
    (
        "Новый сайт",
        "Сайт и 6 месяцев SEO",
        MONTH,
        "6 платежей",
        TOTAL,
        "за полгода",
        "Для нескольких товаров или услуг. Разработка уже входит в сумму.",
        "Что входит в цену",
        f"/{NEW}/#included",
        "Обсудить разработку",
        f"/{NEW}/#request",
    ),
    (
        "Одно направление",
        "Сайт и 3 месяца SEO",
        "По смете",
        "Одно направление",
        "Сайт и SEO",
        "отдельно",
        "Для запуска одного продукта. Сначала определим число страниц и нужные функции.",
        "Что сделаем за три месяца",
        "/tri-mesyatsa/#included",
        "Запросить расчёт",
        "/tri-mesyatsa/#request",
    ),
    (
        "Сайт уже есть",
        "Продвижение сайта",
        "После оценки",
        "Первый этап",
        "1 месяц",
        "без автопродления",
        "Проверим, как клиент находит услугу и отправляет заявку. Согласуем список исправлений и цену до начала работы.",
        "Как пройдёт месяц",
        "/pilot/#included",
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
            "Несколько направлений бизнеса",
            "Один продукт или услуга",
            "Уже есть сайт и нужны правки",
        ),
        (
            "Что получите",
            "Карта страниц, тексты, дизайн, запуск и SEO",
            "Компактный сайт и проверка спроса",
            "Исправления по списку и результаты проверки",
        ),
        (
            "Бюджет",
            f"{TOTAL} за полгода. {MONTH}",
            "Отдельная смета на разработку и на три месяца SEO",
            "Цена за первый месяц после оценки сайта",
        ),
        (
            "Сроки",
            "До договора определим дату запуска и начало шести месяцев SEO",
            "Срок разработки согласуем отдельно от трёх месяцев SEO",
            "Один месяц. Продолжение согласуем отдельно",
        ),
        (
            "Кто внедряет",
            "Студия. Вы согласуете содержание и макеты",
            "Студия. Вы уточняете характеристики продукта",
            "Студия или ваш разработчик по согласованному списку",
        ),
        (
            "Что уточнить отдельно",
            "Платные сервисы, лицензии и нестандартные интеграции",
            "Дополнительные направления после запуска",
            "Крупные доработки вне списка на первый месяц",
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
      <div><p class="eyebrow">Разработка и SEO</p><h1>Сколько стоит <br><em>ваш сайт<span class="stop">?</span></em></h1>
      <p class="standfirst">Выберите, что вам нужно. Покажем, что входит в цену.</p>
      <div class="pick" role="group" aria-label="Ваша задача" hidden>{"".join(buttons)}</div>
      <a class="text-link" href="#compare">Сравнить все варианты</a></div>
      <div class="ledger" aria-live="polite">{"".join(panels)}</div>
    </section>
    <section id="compare"><h2>Что входит <em>в стоимость</em></h2>
    <p>Условия проверены <time datetime="2026-12-18">18 декабря 2026 года</time>.</p>{table}{extra}</section>
    {bottom("Нужна точная смета?", "Расскажите о задаче. Определим, что нужно для запуска и что можно отложить.", "Обсудить проект", "/kontakty/#request")}"""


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
        <link rel="stylesheet" href="/assets/studio.css?v=blog1">
        <link rel="stylesheet" href="/assets/services.css?v=3">
        <script defer src="/assets/studio.js?v=company1"></script><script defer src="/assets/company.js?v=1"></script>
        </head><body class="company {slug}"><a class="skip" href="#main">К содержанию</a>{header}
        <main class="wrap" id="main">{body}</main>
        <footer><div class="wrap bottom">{header.select_one(".brand")}<a class="text-link" href="#top">В начало страницы</a></div></footer>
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
