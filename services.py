"""Страницы студии. Общий каркас, примеры и формы берём из исходных макетов."""

import json
from html import escape

from bs4 import BeautifulSoup
from bs4.formatter import HTMLFormatter


class TemplateFormatter(HTMLFormatter):
    def attributes(self, tag):
        return tag.attrs.items()


NEW = "sozdanie-sayta-s-seo"
SEO = "seo-prodvizhenie"
TEMPLATES = {
    "": "",
    NEW: "tri-mesyatsa",
    SEO: "pilot",
    "pilot": "pilot",
    "tri-mesyatsa": "tri-mesyatsa",
}
NAMES = {NEW: "Создание сайта с SEO", SEO: "Продвижение действующего сайта"}
MONTH = "65 000 ₽ в месяц"
TOTAL = "390 000 ₽"
PAGES = {
    "": {
        "title": "Создание и продвижение сайтов для бизнеса по России",
        "description": "Студия «Сайт и поиск» создаёт новые сайты с SEO и продвигает действующие в Яндексе, Google и ответах ИИ.",
        "intro": "Создаём новые сайты с SEO и продвигаем действующие в Яндексе, Google и ответах ИИ.",
        "eyebrow": "Работаем во всей России",
        "heading": ("Сайт, который", "легко найти"),
        "action": ("Нужен новый сайт", "Сайт уже есть"),
        "offer": "Обсудить проект",
        "selected": "Подберём формат работы",
        "request": (
            "С чего начнём?",
            "Оставьте контакт. Обсудим, что вы продаёте, где работаете и как сейчас получаете заказы. Если сайт уже есть, начнём с него.",
        ),
        "included": (
            "Как мы работаем",
            "Сначала разбираемся, что ищут ваши покупатели. Если нужная страница уже есть, проверяем, что мешает ей приводить обращения.",
        ),
        "steps": [
            (
                "Выбираем направление",
                "Вы называете приоритетный товар или услугу и регионы продаж. Мы изучаем запросы и смотрим, с кем вас сравнивает покупатель.",
            ),
            (
                "Показываем, что стоит изменить",
                "Для нового сайта составим карту страниц и покажем макет. Для действующего найдём, где прерывается путь к заказу, и составим список правок.",
            ),
            (
                "Согласуем объём и цену",
                "До договора записываем, какие страницы и функции войдут в работу, кто готовит материалы, когда проверяем результат и за что вы платите.",
            ),
            (
                "Проверяем путь заявки",
                "Проверим на телефоне и компьютере, можно ли найти цену, выбрать вариант и связаться с вами. Сверим отправки с тем, что действительно получил менеджер.",
            ),
        ],
        "questions": [
            (
                "Нужен ли новый сайт, если старый не приносит заявок?",
                "Сначала стоит проверить, видит ли поиск важные страницы и доходят ли сообщения до менеджера. Если проблема в форме или одной странице, начнём с неё.",
            ),
            (
                "Вы работаете с компаниями из других регионов?",
                "Да, работаем удалённо по всей России. Для продвижения выбираем регионы, где вы действительно принимаете заказы или доставляете товар.",
            ),
            (
                "Что вы делаете для поиска с ИИ?",
                "Помогаем ясно описать услуги, стоимость и ограничения. Проверяем доступность страниц для роботов, связываем ответы с первоисточниками и отслеживаем упоминания. Гарантировать ссылку в конкретном ответе нельзя.",
            ),
            (
                "Как понять, что продвижение окупается?",
                "Сопоставим расходы с подтверждёнными обращениями и продажами, если вы ведёте их учёт. Клики и заполнения формы покажем отдельно. Для оценки прибыли понадобятся данные о марже.",
            ),
        ],
        "reading": ["poisk", "otvety-ii"],
    },
    NEW: {
        "title": "Создание сайта с SEO под ключ для бизнеса",
        "intro": "Создадим сайт под запросы покупателей и полгода будем продвигать его в Яндексе и Google.",
        "eyebrow": "Разработка и 6 месяцев SEO",
        "heading": ("Создание сайта", "с продвижением"),
        "price": (MONTH, TOTAL + " за полгода. Разработка включена."),
        "action": ("Обсудить разработку", "Что входит в цену"),
        "offer": NAMES[NEW],
        "selected": NAMES[NEW],
        "request": (
            "Каким будет ваш сайт?",
            "Оставьте контакт. Уточним, какие товары или услуги вы хотите продвигать, сколько у вас направлений и когда нужен запуск.",
        ),
        "included": (
            "Что вы получите",
            "От первого списка запросов до работающего сайта вы общаетесь с одной командой. На каждом этапе понятно, что нужно проверить и согласовать.",
        ),
        "steps": [
            (
                "Карту страниц по спросу",
                "Сгруппируем запросы покупателей по задачам. На примере кухни на заказ покажем, когда достаточно фильтра по материалу, а когда для угловых кухонь полезна отдельная страница с размерами и ценами.",
            ),
            (
                "Макеты и тексты для согласования",
                "Вы предоставляете цены, фотографии и условия работы. Мы собираем прототип, пишем тексты и показываем, как покупатель выберет товар и оставит заявку с телефона.",
            ),
            (
                "Сайт, готовый к приёмке",
                "Сверстаем страницы, настроим аналитику, проверим ссылки и доступ для поиска. Вместе пройдём путь от открытия страницы до получения тестового обращения. Зафиксируем, какие доступы передаём вам.",
            ),
            (
                "Шесть месяцев SEO",
                "Проверим, какие страницы появились в поиске, по каким запросам их видят и открывают. Будем дорабатывать содержание и устранять технические ошибки. Отдельно сверим обращения с вашими данными.",
            ),
        ],
        "questions": [
            (
                "Когда начнутся шесть месяцев SEO?",
                "До подписания договора отдельно зафиксируем дату запуска и событие, с которого отсчитываем срок продвижения. Срок разработки зависит от числа страниц, материалов и интеграций.",
            ),
            (
                "Что оплачивается отдельно?",
                "В полугодовой формат входит разработка в согласованном объёме. До начала работ уточним, нужны ли платные сервисы, лицензии и нестандартные интеграции, и кто за них платит.",
            ),
            (
                "Когда лучше начать с одного направления?",
                "Если вы проверяете спрос на один продукт, можно запустить компактный сайт. Для такого проекта разработку и три месяца SEO рассчитаем отдельно.",
            ),
            (
                "Что будет, если остановиться раньше?",
                "До подписания договора согласуем порядок расчёта за выполненную работу и передачи материалов при досрочном завершении. Не закладывайте в бюджет только один платёж за разработку.",
            ),
            (
                "Когда ждать первые заявки?",
                "Срок зависит от спроса и конкуренции. После запуска проверим доступность страниц, затем показы и переходы. Первые обращения сверим с теми, которые реально получил отдел продаж.",
            ),
        ],
        "reading": ["smeta", "poisk"],
    },
    SEO: {
        "title": "SEO-продвижение действующего сайта в Яндексе и Google",
        "intro": "Выясним, почему из поиска мало заявок. Исправим страницы и проверим, доходят ли обращения до менеджера.",
        "eyebrow": "SEO в Яндексе и Google по всей России",
        "heading": ("Продвижение", "вашего сайта"),
        "price": (
            "Первый месяц по смете",
            "Продолжение по вашему решению.",
        ),
        "action": ("Обсудить мой сайт", "Как работаем"),
        "offer": NAMES[SEO],
        "selected": NAMES[SEO],
        "request": (
            "Разберём ваш сайт?",
            "Оставьте контакт. Уточним адрес сайта, какие страницы важны для продаж и в какой момент стало меньше обращений.",
        ),
        "included": (
            "Где теряются клиенты?",
            "Причину ищем по данным. Сначала определяем, на каком этапе возникает проблема, затем договариваемся, как проверим исправление.",
        ),
        "steps": [
            (
                "Страниц нет в поиске",
                "Сверим нужные адреса с отчётами Яндекс Вебмастера и Google Search Console. Проверим запреты для роботов, дубли и внутренние ссылки. После исправлений повторно проверим статус страниц.",
            ),
            (
                "Есть показы, но мало переходов",
                "Посмотрим, по каким запросам появляется сайт и какая страница попадает в выдачу. Проверим, совпадают ли заголовок и предложение с задачей покупателя.",
            ),
            (
                "Люди заходят, но не обращаются",
                "Пройдём путь покупателя на смартфоне. Например, проверим, можно ли узнать размеры кресла, цену и срок доставки до того, как магазин попросит номер телефона.",
            ),
            (
                "Форма срабатывает, а обращений нет",
                "Сверим событие в аналитике с приёмом формы и доставкой менеджеру. Разделим повторные отправки, тесты и обращения клиентов. Продажи проверим по вашим данным.",
            ),
        ],
        "questions": [
            (
                "Какие доступы понадобятся?",
                "Для диагностики обычно достаточно чтения отчётов Метрики и поисковых кабинетов. Права на изменение сайта согласуем отдельно. Пароли в форму заявки отправлять не нужно.",
            ),
            (
                "Кто исправит ошибки на сайте?",
                "Согласованные правки внедрим сами. Если изменения доступны только вашему разработчику, до старта определим его задачи и критерии приёмки. Крупные переделки оценим отдельно.",
            ),
            (
                "У нас есть аудит. Можно начать с него?",
                "Да. Сверим рекомендации с текущим состоянием сайта и разберём, какие из них влияют на видимость и обращения. Повторно выполнять уже закрытые пункты не нужно.",
            ),
            (
                "Чем продолжение отличается от первого месяца?",
                "В первый месяц берём ограниченный список исправлений и проверяем их. Для дальнейшего продвижения выбираем группы запросов, дорабатываем страницы и отслеживаем результат. Объём и бюджет согласуем отдельно.",
            ),
            (
                "Можно ли гарантировать рост продаж?",
                "Нет. Мы можем показать, что исправили, как изменились показы, переходы и подтверждённые обращения. На продажи также влияют цена, наличие товара и работа менеджера.",
            ),
        ],
        "reading": ["net-zayavok", "otchet-seo"],
    },
}


def fragment(markup):
    return BeautifulSoup(markup, "html.parser")


def graphic(slug):
    if slug == NEW:
        inside = """<div class="window"><div class="chrome"><i></i><i></i><i></i></div>
        <div class="sample"><img src="/assets/kitchen.webp" alt="" width="960" height="640" fetchpriority="high">
        <b>Кухни<br>по размеру</b><span>Заказать замер</span></div></div>
        <svg class="cursor" viewBox="0 0 64 74"><path d="M5 5L57 38L34 42L24 65Z" stroke="white" fill="#171716" stroke-linejoin="round" stroke-width="4"/></svg>
        <div class="measure"><span>2 400 мм</span></div>"""
    else:
        inside = """<div class="sheet"><div class="chrome"><i></i><i></i><i></i></div>
        <div class="result"><img src="/assets/product.webp" alt="" width="960" height="640" fetchpriority="high">
        <div><small>Коллекция</small><b>Кресла из дерева</b><span>Ткань на выбор</span></div></div>
        <div class="trend"><span>Переходы из поиска</span>
        <svg viewBox="0 0 320 88" preserveAspectRatio="none"><path pathLength="1" d="M0 78L28 63L47 67L90 39L116 55L146 44L162 48L192 27L219 36L253 14L278 27L310 7"/><circle cx="310" cy="7" r="6"/></svg></div></div>
        <div class="lens"><i></i></div>"""
    return f'<div class="object" aria-hidden="true">{inside}</div>'


def accordion(rows, steps):
    parts = []
    for i, (heading, copy) in enumerate(rows, 1):
        count = f'<span class="index">{i:02}</span>' if steps else ""
        opened = " open" if steps and i == 1 else ""
        parts.append(
            f'<details{opened}><summary>{count}<span>{escape(heading)}</span><span class="toggle" aria-hidden="true"></span></summary><p>{escape(copy)}</p></details>'
        )
    return "".join(parts)


def compose(doc, slug, page, out):
    title = page["title"] + " | Сайт и поиск"
    desc = page.get("description", page["intro"])
    if slug == NEW:
        desc = "Создание сайта под ключ и 6 месяцев SEO за 390 000 ₽. От структуры и макетов до проверки заявок. По 65 000 ₽ в месяц, разработка включена."
    doc.title.string = title
    doc.select_one("meta[name=description]")["content"] = desc
    doc.select_one('meta[property="og:title"]')["content"] = title
    doc.select_one('meta[property="og:description"]')["content"] = desc
    doc.body["data-service"] = slug or "studio"
    doc.select_one(".eyebrow").string = page["eyebrow"]
    heading, accent = page["heading"]
    doc.h1.clear()
    doc.h1.append(
        fragment(f'<span>{heading}</span> <em>{accent}<span class="stop">.</span></em>')
    )
    doc.select_one(".intro").string = page["intro"]
    actions = doc.select(".actions a")
    for el, title in zip(actions, page["action"]):
        el.string = title
    if slug:
        actions[0]["href"] = "#request"
        actions[1]["href"] = "#included"
        doc.select_one(".price strong").string, doc.select_one(".price span").string = (
            page["price"]
        )
        for el in doc.select("link[as=image]"):
            el.decompose()
        photo = "kitchen" if slug == NEW else "product"
        doc.select_one('meta[property="og:image"]')["content"] = f"/assets/{photo}.webp"
        portrait = doc.select_one(".portrait")
        portrait.clear()
        portrait.append(fragment(graphic(slug)))
        doc.select_one(".eyebrow").wrap(
            doc.new_tag("div", attrs={"class": "service-context"})
        )
        doc.select_one(".service-context").insert(
            0, fragment('<a href="/">Главная</a>')
        )
    else:
        doc.select_one(".price").decompose()
        actions[0]["href"] = f"/{NEW}/"
        actions[1]["href"] = f"/{SEO}/"
        actions[1]["class"] = "button outline"
    doc.form["data-offer"] = page["offer"]
    doc.select_one(".selected").find(string=True, recursive=False).replace_with(
        page["selected"]
    )
    (
        doc.select_one("#request-title").string,
        doc.select_one("#request .section-copy p").string,
    ) = page["request"]
    (
        doc.select_one("#included h2").string,
        doc.select_one("#included .section-copy p").string,
    ) = page["included"]
    for selector, data in [("#included .rows", "steps"), ("#faq .rows", "questions")]:
        group = doc.select_one(selector)
        group.clear()
        group.append(fragment(accordion(page[data], data == "steps")))
    doc.select_one(".example-head").insert_before(
        fragment('<p class="eyebrow illustrative">Условные примеры для бизнеса</p>')
    )
    if slug:
        if slug == NEW:
            title = "Как принять новый сайт"
            note = "До запуска проверьте вместе с нами один реальный сценарий покупки. Например, заказ кухни по размерам."
            checks = [
                "С телефона легко найти материал, размеры и условия замера.",
                "Цена или способ расчёта понятны до отправки номера.",
                "Менеджер получил тестовый запрос и видит, какой товар выбрал покупатель.",
                "Согласованы доступы, список доработок и дата начала SEO.",
            ]
        else:
            title = "Что подготовить к разбору"
            note = "Начните с одного товара или услуги. Если форма показывает «Спасибо», а менеджер ничего не получил, отметьте время сбоя."
            checks = [
                "Адрес страницы и регион продаж.",
                "Период, за который стало меньше обращений.",
                "Обезличенные данные об отправках и полученных заявках за один период.",
                "Последние изменения сайта и предыдущий аудит, если он есть.",
            ]
        labels = "".join(
            f'<label><input type="checkbox"><span>{escape(item)}</span></label>'
            for item in checks
        )
        doc.select_one("#faq").insert_before(
            fragment(
                f'<section class="wrap chapter two accept" aria-labelledby="accept-title"><div class="section-copy"><h2 id="accept-title">{title}</h2><p>{note}</p></div><div class="verify">{labels}</div></section>'
            )
        )
    terms(doc, slug)
    reading = []
    for name in page["reading"]:
        path = out / "blog" / name / "index.html"
        if path.exists():
            text = fragment(path.read_text("utf8")).h1.get_text(" ", strip=True)
            reading.append(f'<a href="/blog/{name}/">{escape(text)}</a>')
    if reading:
        doc.select_one("#request").insert_before(
            fragment(
                '<aside class="wrap further"><h2>По теме</h2><div>'
                + "".join(reading)
                + "</div></aside>"
            )
        )


def terms(doc, slug):
    new = (
        NEW,
        "Новый сайт и 6 месяцев SEO",
        f"Разработка включена. {MONTH}, за полгода {TOTAL}.",
    )
    compact = (
        "tri-mesyatsa",
        "Сайт для одного направления",
        "Разработку и три месяца продвижения считаем отдельно по смете.",
    )
    old = (
        SEO,
        "Продвижение вашего сайта",
        "Диагностика, исправления и дальнейшее SEO. Стоимость зависит от объёма задач.",
    )
    pilot = (
        "pilot",
        "Первый месяц работы",
        "Согласованный список правок с проверкой результата. Продление по желанию.",
    )
    if slug == NEW:
        fee = ("Сайт и 6 месяцев SEO", MONTH, "Обсудить разработку")
        copy = (
            f"{TOTAL} за полгода",
            "Отдельного счёта за разработку нет. До договора определим состав страниц, сроки запуска, дату начала продвижения и условия расчёта при досрочном завершении.",
        )
        rows = [compact, old]
    elif slug == SEO:
        fee = ("SEO для действующего сайта", "По оценке сайта", "Узнать стоимость")
        copy = (
            "Что влияет на смету",
            "Оценим объём правок для приоритетных страниц, возможности вашей системы управления сайтом и задачи разработчика. Согласуем стоимость первого месяца. Продолжение обсудим после проверки результатов.",
        )
        rows = [pilot, new]
    else:
        plans = [
            (
                "Новый сайт",
                f"/{NEW}/#included",
                "Сайт и 6 месяцев SEO",
                MONTH,
                f"{TOTAL} за полгода",
                "Для бизнеса с несколькими направлениями. Включены разработка, запуск и продвижение. Отдельно за сайт платить не нужно.",
                "Что входит в цену",
            ),
            (
                "Сайт уже есть",
                f"/{SEO}/#terms",
                "Продвижение сайта",
                "После оценки",
                "Начнём с одного месяца",
                "Проверим страницы, согласуем стоимость правок и внедрим их. После проверки решите, стоит ли продолжать работу.",
                "Как оценим работу",
            ),
            (
                "Одно направление",
                "/tri-mesyatsa/#terms",
                "Компактный сайт",
                "По смете",
                "Для одного товара или услуги",
                "Подойдёт для проверки спроса. Разработку и три месяца продвижения посчитаем отдельными строками.",
                "Посмотреть условия",
            ),
        ]
        block = doc.select_one("#terms")
        block.clear()
        buttons = []
        panels = []
        for i, (label, href, name, price, heading, detail, cta) in enumerate(plans):
            buttons.append(
                f'<button type="button" aria-controls="plan-{i}" aria-pressed="{str(i == 0).lower()}">{label}</button>'
            )
            panels.append(
                f'<div class="plan" id="plan-{i}"><div class="fee"><span>{name}</span><strong>{price}</strong><a class="button accent" href="{href}">{cta}</a></div><div class="quote-copy"><h3>{heading}</h3><p>{detail}</p></div></div>'
            )
        block.append(
            fragment(
                '<h2 id="terms-title">Сколько стоит работа</h2><div class="price-options" role="group" aria-label="Сравнить условия" hidden>'
                + "".join(buttons)
                + '</div><div class="quote" aria-live="polite">'
                + "".join(panels)
                + "</div>"
            )
        )
        return
    doc.select_one("#terms h2").string = "Сколько стоит работа"
    for selector, value in zip(
        (".fee span", ".fee strong", ".fee a", ".quote-copy h3", ".quote-copy p"),
        (*fee, *copy),
    ):
        doc.select_one(selector).string = value
    doc.select_one("#formats-title").string = "Другие варианты"
    icons = [str(x) for x in doc.select(".formats svg")]
    listing = doc.select_one(".other-list")
    listing.clear()
    for i, (path, name, details) in enumerate(rows):
        listing.append(
            fragment(
                f'<a class="other" href="/{path}/#terms"><span>{icons[i]}<strong>{name}</strong></span><span>{details}</span><span class="text-link">Условия</span></a>'
            )
        )


def render_service(markup, slug, out, site):
    doc = fragment(markup)
    doc.select_one('meta[property="og:url"]')["content"] = site + (
        slug + "/" if slug else ""
    )
    if slug in PAGES:
        compose(doc, slug, PAGES[slug], out)
    else:
        for el in doc.select(".other"):
            if el["href"] == "../index.html#terms":
                el["href"] = f"/{NEW}/#terms"
    if slug and slug not in NAMES:
        doc.select_one(".eyebrow").wrap(
            doc.new_tag("div", attrs={"class": "service-context"})
        )
        parent = NEW if slug == "tri-mesyatsa" else SEO
        doc.select_one(".service-context").insert(
            0,
            fragment(
                f'<a href="/{parent}/">{"Создание сайта" if parent == NEW else "Продвижение"}</a>'
            ),
        )
    image = doc.select_one('meta[property="og:image"]')
    if image["content"].startswith("/"):
        image["content"] = site + image["content"][1:]
    nav = doc.select_one("#menu")
    nav["aria-label"] = "Основное меню"
    links = nav.select("a")
    for el, route, title in zip(links, [NEW, SEO], ["Создание сайта", "Продвижение"]):
        el["href"] = "/" + route + "/"
        el.string = title
        if slug == route:
            el["aria-current"] = "page"
    ribbon = [
        (NEW, "Создание сайта с SEO", "Несколько направлений"),
        ("tri-mesyatsa", "Компактный сайт", "Одно направление"),
        (SEO, "Продвижение сайта", "Сайт уже есть"),
    ]
    for el, (path, title, comment) in zip(doc.select(".formats a"), ribbon):
        el.attrs.pop("aria-current", None)
        el["href"] = "/" + path + "/"
        el.strong.string = title
        el.small.string = comment
        if slug == path:
            el["aria-current"] = "page"
    doc.head.append(fragment('<link rel="stylesheet" href="/assets/services.css?v=2">'))
    for el in doc.select('script[src*="director.js"]'):
        el["src"] = "/assets/director.js?v=studio3"
    fmt = TemplateFormatter(
        entity_substitution=HTMLFormatter.REGISTRY["minimal"].entity_substitution,
        void_element_close_prefix="",
        empty_attributes_are_booleans=True,
    )
    return (
        doc.decode(formatter=fmt)
        .replace("viewbox=", "viewBox=")
        .replace("preserveaspectratio=", "preserveAspectRatio=")
    )


def structured_data(markup, route, site):
    doc = fragment(markup)
    company = {
        "@type": "Organization",
        "@id": site + "#studio",
        "name": "Сайт и поиск",
        "url": site,
        "areaServed": {"@type": "Country", "name": "Россия"},
    }
    things = []
    if not route:
        company["description"] = PAGES[""]["description"]
        company["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": "Услуги студии",
            "itemListElement": [
                {
                    "@type": "Offer",
                    "itemOffered": {
                        "@type": "Service",
                        "name": name,
                        "@id": site + slug + "/#service",
                        "url": site + slug + "/",
                    },
                }
                for slug, name in NAMES.items()
            ],
        }
    things.append(company)
    things.append(
        {
            "@type": "WebSite",
            "@id": site + "#website",
            "url": site,
            "name": "Сайт и поиск",
            "publisher": {"@id": site + "#studio"},
        }
    )
    if route in ("pilot/", "tri-mesyatsa/", "blog/"):
        chain = [("Главная", site)]
        if route != "blog/":
            parent = NEW if route == "tri-mesyatsa/" else SEO
            chain.append((NAMES[parent], site + parent + "/"))
        chain.append((doc.title.get_text().split(" | ")[0], site + route))
        things.append(
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i, "name": title, "item": address}
                    for i, (title, address) in enumerate(chain, 1)
                ],
            }
        )
    slug = route.strip("/")
    if slug in NAMES:
        service = {
            "@type": "Service",
            "@id": site + route + "#service",
            "name": NAMES[slug],
            "url": site + route,
            "description": PAGES[slug]["intro"],
            "provider": {"@id": site + "#studio"},
            "areaServed": {"@type": "Country", "name": "Россия"},
        }
        if slug == NEW:
            service["offers"] = {
                "@type": "Offer",
                "name": "Сайт и 6 месяцев SEO",
                "price": str(int(TOTAL.split("₽")[0].replace(" ", "").strip())),
                "priceCurrency": "RUB",
                "url": site + route + "#terms",
            }
        things.extend(
            [
                service,
                {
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
                            "name": NAMES[slug],
                            "item": site + route,
                        },
                    ],
                },
            ]
        )
    if doc.select("#faq details"):
        things.append(
            {
                "@type": "FAQPage",
                "@id": site + route + "#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": d.summary.get_text(" ", strip=True),
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": d.p.get_text(" ", strip=True),
                        },
                    }
                    for d in doc.select("#faq details")
                ],
            }
        )
    return json.dumps(
        {"@context": "https://schema.org", "@graph": things}, ensure_ascii=False
    ).replace("<", "\\u003c")
