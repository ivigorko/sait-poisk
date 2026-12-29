"""Страницы студии. Общий каркас, примеры и формы берём из исходных макетов."""

import json
from html import escape

from bs4 import BeautifulSoup
from bs4.formatter import HTMLFormatter

from offers import (
    LABELS,
    LEAD_TYPES,
    MONTH,
    NAMES,
    NEW,
    PAYMENT,
    PILOT,
    QUARTER,
    RATE,
    SEO,
    SHORT,
    SIMFEROPOL,
    SUMMARY,
    TOTAL,
    offer,
    rubles,
)
from simferopol import PAGE as SIMFEROPOL_PAGE
from simferopol import localize


class TemplateFormatter(HTMLFormatter):
    def attributes(self, tag):
        return tag.attrs.items()


TEMPLATES = {
    "": "",
    NEW: "tri-mesyatsa",
    SEO: "pilot",
    "pilot": "pilot",
    "tri-mesyatsa": "tri-mesyatsa",
    SIMFEROPOL: "pilot",
}
PAY_FAQ = (
    "Можно платить помесячно?",
    f"Да. {PAYMENT} Сайт вы получаете в подарок при заключении договора на выбранный срок. Отдельной платы за разработку в согласованном объёме нет.",
)
STOP_FAQ = (
    "Что будет при досрочном расторжении?",
    "До подписания договора обсудим, как рассчитывается стоимость выполненной работы и как передаются материалы, если вы решите завершить проект раньше.",
)
AI_FAQ = (
    "Что вы делаете для поиска с ИИ?",
    "На страницах прямо отвечаем на вопросы о цене, составе услуги и ограничениях. Проверяем, доступен ли текст поисковым роботам и верно ли ИИ описывает ваше предложение. Гарантировать упоминание в конкретном ответе нельзя.",
)
RESULT_FAQ = (
    "Когда появятся первые заявки?",
    "Срок зависит от спроса и конкуренции. После запуска проверяем, какие страницы появились в поиске и по каким запросам их открывают. Обращения сверяем с тем, что получил менеджер. Заранее обещать число заявок нельзя.",
)

PAGES = {
    SIMFEROPOL: SIMFEROPOL_PAGE,
    "": {
        "title": "SEO-продвижение за 65 000 ₽ в месяц и сайт в подарок",
        "description": "Продвигаем бизнес в Яндексе и Google по всей России. При договоре на 6 месяцев дарим многостраничный сайт, на 3 месяца — лендинг или визитку. Действующие сайты продвигаем от одного месяца.",
        "intro": "Закажите SEO в Яндексе и Google на 6 месяцев и получите многостраничный сайт в подарок. Дизайн разработаем под ваш бизнес.",
        "eyebrow": "Работаем во всей России",
        "heading": ("Сайт, который", "легко найти"),
        "action": ("Что входит в SEO", "Сайт уже есть"),
        "selected": "Подберём срок продвижения",
        "request": (
            "Что будем продвигать?",
            "Оставьте контакт. Обсудим, какие заказы вам нужны и в каких регионах вы работаете. Если у вас уже есть сайт, начнём с аудита.",
        ),
        "included": (
            "Как продвигаем бизнес в поиске",
            "Изучаем запросы покупателей и отвечаем на них прямо на странице. Для магазина укажем цену и сроки доставки, для клиники — стоимость приёма и расписание врачей.",
        ),
        "steps": [
            (
                "Находим запросы будущих клиентов",
                "Уточняем, какие товары или услуги вы хотите продавать и в каких регионах. Смотрим, что люди вводят в Яндексе и Google, когда готовы заказать.",
            ),
            (
                "Выбираем страницы для продвижения",
                "Для нескольких услуг спроектируем многостраничный сайт. Для одного предложения подойдёт лендинг. Если сайт уже есть, изучим его страницы и сохраним то, что приносит обращения.",
            ),
            (
                "Оптимизируем сайт",
                "Проверяем индексацию и скорость загрузки. Уточняем заголовки, добавляем ответы о цене и условиях заказа, связываем страницы между собой.",
            ),
            (
                "Сверяем обращения с продажами",
                "По данным аналитики смотрим, откуда пришли посетители и что они сделали на сайте. Вместе с вами проверяем, какие обращения получил менеджер и какие закончились продажей.",
            ),
        ],
        "questions": [
            (
                "За что я плачу, если сайт в подарок?",
                f"Вы оплачиваете SEO по {MONTH}. При договоре на полгода дарим многостраничный сайт с индивидуальным дизайном, на три месяца — лендинг или сайт-визитку. Интернет-магазин в подарок не входит.",
            ),
            PAY_FAQ,
            (
                "Можно продвигать мой нынешний сайт?",
                f"Да. Начать можно с одного месяца за {rubles(RATE)}. Проведём аудит, согласуем приоритетные правки и внедрим их. Дальше вы решаете, продолжать ли работу.",
            ),
            AI_FAQ,
            RESULT_FAQ,
        ],
        "reading": ["smeta", "otvety-ii"],
    },
    NEW: {
        "title": NAMES[NEW],
        "description": "Полгода SEO за 390 000 ₽ с оплатой сразу или по 65 000 ₽ в месяц. Создадим многостраничный сайт с индивидуальным дизайном в подарок. Интернет-магазины исключены.",
        "intro": "Для каждой услуги подготовим отдельную страницу. Разработаем дизайн сайта и будем продвигать его в Яндексе и Google.",
        "eyebrow": "Многостраничный сайт для бизнеса",
        "heading": ("6 месяцев SEO", "и сайт в подарок"),
        "price": (MONTH, f"{TOTAL} за полгода. Интернет-магазин не входит."),
        "action": ("Обсудить SEO", "Что входит в цену"),
        "selected": "SEO на полгода и многостраничный сайт в подарок",
        "request": (
            "Какие услуги продвигаем?",
            "Оставьте контакт. Уточним, что вы продаёте и в каких регионах работаете. Предложим, какие страницы запустить первыми.",
        ),
        "included": (
            "Что вы получите",
            "Вы платите за полгода SEO. За дизайн и разработку многостраничного сайта доплачивать не нужно. В отчёте покажем, с каких страниц пришли заявки.",
        ),
        "steps": [
            (
                "План SEO для каждой услуги",
                "Соберём запросы покупателей и сгруппируем их по задачам. Например, для кухни на заказ и замены фасадов нужны разные страницы, цены и примеры работ.",
            ),
            (
                "Многостраничный сайт с индивидуальным дизайном",
                "Спроектируем главную и страницы услуг, подготовим тексты и макеты для телефона и компьютера. Согласуем их с вами, соберём сайт и проверим формы. Корзина и оформление интернет-заказов в этот формат не входят.",
            ),
            (
                "Оптимизация страниц в течение полугода",
                "Проверим, как роботы обходят сайт. Будем устранять технические ошибки, уточнять содержание страниц по реальным запросам и добавлять внутренние ссылки. Для поиска с ИИ подготовим понятные ответы о ваших услугах.",
            ),
            (
                "Отчёт по страницам и обращениям",
                "Покажем, по каким запросам вас видят, откуда приходят посетители и какие страницы приводят обращения. По результатам выберем следующие задачи.",
            ),
        ],
        "questions": [
            PAY_FAQ,
            (
                "Что входит в подарок?",
                "Разработка многостраничного сайта для бизнеса, включая дизайн, тексты и формы заявок. Число страниц и функции запишем в договоре. Интернет-магазин не входит. Платные сервисы, лицензии и нестандартные интеграции обсудим заранее.",
            ),
            (
                "Когда начинаются шесть месяцев SEO?",
                "До подписания договора зафиксируем дату запуска сайта и дату начала продвижения. Срок создания сайта зависит от числа страниц, материалов и интеграций.",
            ),
            (
                "Если у меня одна услуга?",
                f"Можно выбрать три месяца SEO за {QUARTER}. Для одного направления сделаем в подарок лендинг или сайт-визитку. Число страниц согласуем индивидуально.",
            ),
            STOP_FAQ,
            RESULT_FAQ,
        ],
        "reading": ["smeta", "poisk"],
    },
    SHORT: {
        "title": "SEO на 3 месяца и сайт в подарок для одного направления",
        "description": "Три месяца SEO за 195 000 ₽. Лендинг или сайт-визитка в подарок. Продвигаем одно направление в Яндексе и Google. Можно платить по 65 000 ₽ в месяц.",
        "intro": "Будем продвигать один товар или услугу в Яндексе и Google. Подготовим лендинг или сайт-визитку. Число страниц согласуем с вами.",
        "eyebrow": "Лендинг или сайт-визитка",
        "heading": ("3 месяца SEO", "и сайт в подарок"),
        "price": (MONTH, f"{QUARTER} за три месяца. Можно платить помесячно."),
        "action": ("Обсудить SEO", "Что входит в цену"),
        "selected": "SEO на 3 месяца и лендинг или визитка в подарок",
        "request": (
            "Что хотите продвигать?",
            "Оставьте контакт. Уточним, кому нужен ваш товар или услуга и что покупатель должен узнать перед заказом. Подберём формат сайта.",
        ),
        "included": (
            "Что вы получите",
            "Если мастерская хочет получать заказы на реставрацию кресел, на сайте покажем примеры работ, объясним, от чего зависит цена, и предложим отправить фото для оценки.",
        ),
        "steps": [
            (
                "Запросы по одному направлению",
                "Проверим, как покупатели называют услугу, что уточняют перед заказом и в каких городах вы можете их обслужить.",
            ),
            (
                "Лендинг или сайт-визитку в подарок",
                "Продумаем дизайн и структуру, напишем тексты, покажем примеры работ и условия заказа. Настроим форму и проверим её на телефоне. Количество страниц согласуем индивидуально.",
            ),
            (
                "Три месяца SEO",
                "Настроим заголовки и описания, подключим аналитику, проверим индексацию. По запросам, которые приводят посетителей, будем дополнять страницы и уточнять предложение.",
            ),
            (
                "Выводы о спросе",
                "Покажем, какие запросы дали показы и переходы и сколько обращений дошло до вас. Обсудим, стоит ли расширять сайт и какие страницы добавить первыми.",
            ),
        ],
        "questions": [
            PAY_FAQ,
            (
                "Сколько будет страниц?",
                "Зависит от предложения. Для записи на замер может хватить одного лендинга. Если важно отдельно показать примеры работ и условия, предложим сайт-визитку. Состав согласуем до договора.",
            ),
            (
                "Чем отличается договор на полгода?",
                f"За {TOTAL} вы получаете шесть месяцев продвижения и многостраничный сайт с индивидуальным дизайном в подарок. Этот вариант подходит для нескольких направлений.",
            ),
            (
                "Можно получить интернет-магазин?",
                "Нет. В подарок за три месяца SEO мы создаём лендинг или сайт-визитку для одного направления. В них можно оставить заявку.",
            ),
            STOP_FAQ,
            RESULT_FAQ,
        ],
        "reading": ["smeta", "net-zayavok"],
    },
    SEO: {
        "title": "SEO-продвижение действующего сайта за 65 000 ₽ в месяц",
        "description": "Проведём аудит сайта, исправим технические ошибки, оптимизируем страницы и проверим заявки. Продвижение в Яндексе и Google за 65 000 ₽ в месяц без обязательного продления.",
        "intro": "Проведём SEO-аудит, исправим ошибки и доработаем страницы под запросы покупателей. Проверим, с каких страниц приходят заявки.",
        "eyebrow": "SEO в Яндексе и Google",
        "heading": ("Продвижение", "вашего сайта"),
        "price": (MONTH, "Можно начать с одного месяца. Аудит входит в цену."),
        "action": ("Обсудить мой сайт", "Что входит в SEO"),
        "selected": "Продвижение действующего сайта",
        "request": (
            "Разберём ваш сайт?",
            "Оставьте контакт. Попросим ссылку на сайт и уточним, по каким товарам или услугам вам нужны заявки.",
        ),
        "included": (
            "Что входит в SEO",
            "Сравним показы в поиске, переходы и заявки. Так мы увидим, какие страницы трудно найти, а с каких покупатели уходят, не сделав заказ.",
        ),
        "steps": [
            (
                "Аудит и технические исправления",
                "Проверим доступность страниц для поиска, дубли, скорость загрузки и внутренние ссылки. Выберем ошибки, которые мешают продвижению, и внедрим согласованные исправления.",
            ),
            (
                "Запросы и страницы",
                "Сверим спрос с тем, что уже есть на сайте. Распределим запросы по страницам, уточним заголовки и тексты. Найдём темы, для которых нужны новые страницы.",
            ),
            (
                "Проверка формы и доставки заявок",
                "Пройдём путь от поискового запроса до обращения с телефона и компьютера. Проверим, понятны ли цены и условия и доходят ли сообщения до менеджера.",
            ),
            (
                "Отчёт и план дальнейшего продвижения",
                "Покажем изменения по страницам, переходам и подтверждённым заявкам. Согласуем, какие направления развивать в следующем месяце, если вы решите продолжить.",
            ),
        ],
        "questions": [
            (
                "Нужно ли отдельно оплачивать аудит?",
                f"Нет. Аудит и согласованные исправления входят в {rubles(RATE)} за первый месяц. Вы можете начать с одного месяца без обязательного продления.",
            ),
            (
                "Какие доступы понадобятся?",
                "Для диагностики обычно достаточно чтения отчётов Метрики и поисковых кабинетов. Права на изменение сайта согласуем отдельно. Пароли в форму заявки не присылайте.",
            ),
            (
                "Кто исправит ошибки на сайте?",
                "Согласованные правки внедрим сами. Если изменения доступны только вашему разработчику, до старта определим его задачи и критерии приёмки. Крупные переделки обсудим отдельно.",
            ),
            (
                "У нас есть аудит. Можно начать с него?",
                "Да. Сверим рекомендации с текущим состоянием сайта и разберём, какие из них влияют на видимость и обращения.",
            ),
            AI_FAQ,
            RESULT_FAQ,
        ],
        "reading": ["net-zayavok", "otchet-seo"],
    },
    PILOT: {
        "title": "Первый месяц SEO для действующего сайта за 65 000 ₽",
        "description": "Как проходит первый месяц SEO за 65 000 ₽. Аудит, исправление приоритетных ошибок, проверка заявок и отчёт о работе без обязательного продления.",
        "intro": "Проведём аудит и исправим ошибки, которые согласуем с вами. В конце месяца покажем, что изменилось. Вы решите, продолжать ли работу.",
        "eyebrow": "Для действующего сайта",
        "heading": ("Первый месяц", "продвижения"),
        "price": (MONTH, "Аудит и внедрение правок. Без автопродления."),
        "action": ("Обсудить старт", "План работ"),
        "selected": "Первый месяц продвижения действующего сайта",
        "request": (
            "Что происходит с сайтом?",
            "Оставьте контакт. Обсудим, какие страницы должны приносить заявки и что сейчас вас не устраивает.",
        ),
        "included": (
            "Как пройдёт месяц",
            "Это первый этап продвижения действующего сайта. Вместе выберем задачи, которые можно выполнить и проверить в течение месяца.",
        ),
        "steps": [
            (
                "Зафиксируем исходные показатели",
                "Сверим данные Метрики и поисковых кабинетов. Выберем страницы, по которым будем сравнивать показы, переходы и обращения.",
            ),
            (
                "Проведём SEO-аудит",
                "Проверим индексацию, технические ошибки и содержание страниц. Согласуем список задач на месяц и определим, кто внедрит изменения.",
            ),
            (
                "Внесём исправления",
                "Например, устраним дубли, уточним заголовки или исправим форму. Перед каждым изменением определим, как проверить результат.",
            ),
            (
                "Покажем результат",
                "Подготовим список изменений и сравним показатели с началом месяца. Отметим, где данных пока недостаточно. Договоримся о следующих шагах, если вы захотите продолжить.",
            ),
        ],
        "questions": [
            (
                "Нужно ли продлевать договор?",
                "Нет. Первый месяц стоит 65 000 ₽. После отчёта вы сами решаете, продолжать ли продвижение.",
            ),
            (
                "Можно ли успеть всё за месяц?",
                "Объём зависит от состояния сайта. Сначала берём задачи, которые можно выполнить и проверить за месяц. Для остальных составим план.",
            ),
            RESULT_FAQ,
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
        photo, caption, heading, detail = (
            ("kitchen", "Мастерская", "Кухни на заказ", "Замер по адресу")
            if slug == SIMFEROPOL
            else ("product", "Коллекция", "Кресла из дерева", "Ткань на выбор")
        )
        inside = f"""<div class="sheet"><div class="chrome"><i></i><i></i><i></i></div>
        <div class="result"><img src="/assets/{photo}.webp" alt="" width="960" height="640" fetchpriority="high">
        <div><small>{caption}</small><b>{heading}</b><span>{detail}</span></div></div>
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
    doc.title.string = title
    doc.select_one("meta[name=description]")["content"] = desc
    doc.select_one('meta[property="og:title"]')["content"] = title
    doc.select_one('meta[property="og:description"]')["content"] = desc
    family = SEO if slug == SIMFEROPOL else slug
    doc.body["data-service"] = family or "studio"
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
        price = doc.select_one(".hero-copy .price")
        price.strong.string, price.span.string = page["price"]
        actions[0]["href"] = "#request"
        actions[1]["href"] = "#included"
        if slug in (NEW, SEO, SIMFEROPOL):
            for el in doc.select("link[as=image]"):
                el.decompose()
            photo = "product" if slug == SEO else "kitchen"
            doc.select_one('meta[property="og:image"]')["content"] = (
                f"/assets/{photo}.webp"
            )
            portrait = doc.select_one(".portrait")
            portrait.clear()
            portrait.append(fragment(graphic(slug)))
    else:
        doc.select_one(".hero-copy .price").decompose()
        actions[0]["href"] = f"/{NEW}/#included"
        actions[1]["href"] = f"/{SEO}/"
        actions[1]["class"] = "button outline"
    doc.form["data-offer"] = LEAD_TYPES[family]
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
    terms(doc, family)
    reading = []
    for name in page["reading"]:
        path = out / "blog" / name / "index.html"
        if path.exists():
            text = (
                fragment(path.read_text("utf8"))
                .h1.get_text(" ", strip=True)
                .removesuffix(".")
                .rstrip()
            )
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
    if slug:
        name = "Первый месяц SEO" if slug == PILOT else LABELS[slug]
        fee = (
            name if slug != SEO else "SEO действующего сайта",
            MONTH,
            PAGES[slug]["action"][0],
        )
        title, detail = SUMMARY[slug]
        if slug in (NEW, SHORT):
            detail += " " + PAYMENT
        copy = title, detail
        others = {
            NEW: (SHORT, SEO),
            SHORT: (NEW, SEO),
            SEO: (PILOT, NEW),
            PILOT: (SEO, NEW),
        }
        rows = [
            (
                other,
                LABELS.get(other, "Первый месяц SEO"),
                " · ".join((MONTH, SUMMARY[other][0])) + ". " + SUMMARY[other][1],
            )
            for other in others[slug]
        ]
    else:
        tabs = {NEW: "Полгода", SHORT: "3 месяца", SEO: "Сайт уже есть"}
        plans = [
            (
                tabs[key],
                f"/{key}/#included",
                LABELS[key] if key != SEO else "SEO действующего сайта",
                MONTH,
                *SUMMARY[key],
                "Что входит в цену",
            )
            for key in NAMES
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
                '<h2 id="terms-title">Стоимость продвижения</h2><div class="price-options" role="group" aria-label="Сравнить условия" hidden>'
                + "".join(buttons)
                + '</div><div class="quote" aria-live="polite">'
                + "".join(panels)
                + "</div>"
            )
        )
        return
    doc.select_one("#terms h2").string = "Стоимость продвижения"
    for selector, value in zip(
        (".fee span", ".fee strong", ".fee a", ".quote-copy h3", ".quote-copy p"),
        (*fee, *copy),
    ):
        doc.select_one(selector).string = value
    doc.select_one("#formats-title").string = "Другие варианты"
    icons = dict(zip(LABELS, map(str, doc.select(".formats svg")), strict=True))
    icons[PILOT] = icons[SEO]
    doc.select_one(".selected svg").replace_with(fragment(icons[slug]))
    listing = doc.select_one(".other-list")
    listing.clear()
    for path, name, details in rows:
        listing.append(
            fragment(
                f'<a class="other" href="/{path}/#terms"><span>{icons[path]}<strong>{name}</strong></span><span>{details}</span><span class="text-link">Условия</span></a>'
            )
        )


def crumbs(label, parent=None):
    middle = f'<a href="/{parent[0]}/">{escape(parent[1])}</a>' if parent else ""
    return (
        '<nav class="pathline" aria-label="Путь к странице">'
        f'<a href="/">Главная</a>{middle}<span aria-current="page">{escape(label)}</span></nav>'
    )


def render_service(markup, slug, out, site):
    doc = fragment(markup)
    doc.select_one('meta[property="og:url"]')["content"] = site + (
        slug + "/" if slug else ""
    )
    compose(doc, slug, PAGES[slug], out)
    # При прокрутке анимация отключает интерактивность всего первого экрана.
    doc.main.insert_before(doc.header.extract())
    if slug:
        trail = {
            NEW: (LABELS[NEW], None),
            SEO: ("Продвижение сайта", None),
            SHORT: (LABELS[SHORT], None),
            "pilot": ("Первый месяц", (SEO, "Продвижение")),
            SIMFEROPOL: ("Симферополь", (SEO, "Продвижение сайта")),
        }
        doc.select_one(".hero").insert_before(fragment(crumbs(*trail[slug])))
    image = doc.select_one('meta[property="og:image"]')
    if image["content"].startswith("/"):
        image["content"] = site + image["content"][1:]
    nav = doc.select_one("#menu")
    nav["aria-label"] = "Основное меню"
    ribbon = [
        (NEW, LABELS[NEW], "Многостраничный сайт в подарок"),
        (SHORT, LABELS[SHORT], "Лендинг или визитка в подарок"),
        (SEO, "Сайт уже есть", "Аудит и продвижение"),
    ]
    for el, (path, title, comment) in zip(doc.select(".formats a"), ribbon):
        el.attrs.pop("aria-current", None)
        el["href"] = "/" + path + "/"
        el.strong.string = title
        el.small.string = comment
        if slug == path:
            el["aria-current"] = "page"
        elif slug == SIMFEROPOL and path == SEO:
            el["aria-current"] = "location"
    doc.head.append(
        fragment('<link rel="stylesheet" href="/assets/services.css?v=seo5">')
    )
    for el in doc.select('script[src*="director.js"]'):
        el["src"] = "/assets/director.js?v=studio8"
    if slug == SIMFEROPOL:
        localize(doc)
    elif slug == SEO:
        doc.select_one("#examples .wrap").append(
            fragment(f'<p class="service-region"><a class="text-link" href="/{SIMFEROPOL}/">Продвижение в Симферополе на примере мастерской кухонь</a></p>')
        )
    return serialize_template(doc)


def serialize_template(doc):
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
    if route in ("", "ceny/"):
        company["description"] = PAGES[""]["description"]
        company["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": "Услуги студии",
            "itemListElement": [
                {
                    **offer(slug, site),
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
    if route in ("pilot/", "blog/", SIMFEROPOL + "/") or route.startswith("blog/page/"):
        chain = [("Главная", site)]
        if route.startswith("blog/page/"):
            chain.append(("Блог", site + "blog/"))
        elif route != "blog/":
            parent = "Продвижение сайта" if route == SIMFEROPOL + "/" else NAMES[SEO]
            chain.append((parent, site + SEO + "/"))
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
        service["offers"] = offer(slug, site)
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
    if slug == SIMFEROPOL:
        things.append(
            {
                "@type": "Service",
                "@id": site + route + "#service",
                "name": "Продвижение сайтов в Симферополе",
                "url": site + route,
                "description": SIMFEROPOL_PAGE["intro"],
                "provider": {"@id": site + "#studio"},
                "areaServed": {"@type": "City", "name": "Симферополь"},
                "offers": {**offer(SEO, site), "url": site + route + "#terms"},
            }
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
