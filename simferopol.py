"""Контент и оформление симферопольской страницы на шаблоне SEO."""

from bs4 import BeautifulSoup

from offers import MONTH, NEW, PAYMENT, QUARTER, RATE, SHORT, TOTAL, rubles

FIRST_MONTH = f"{rubles(RATE)} за первый месяц"
QUERY = "кухни на заказ Симферополь"
OUTCOME = "Запрос на замер"

PAGE = {
    "title": f"Продвижение сайтов в Симферополе за {RATE:,} ₽ в месяц".replace(
        ",", " "
    ),
    "description": "SEO для бизнеса в Симферополе. Аудит и правки действующего сайта за 65 000 ₽ в месяц. Лендинг или многостраничный сайт по договору на SEO. Работаем дистанционно.",
    "eyebrow": "SEO в Яндексе и Google",
    "heading": ("Продвижение сайтов", "в&nbsp;Симферополе"),
    "intro": "Студия «Сайт и поиск» продвигает действующие сайты компаний в Симферополе. Проведём SEO-аудит, исправим согласованные ошибки и доработаем страницы под запросы покупателей.",
    "price": (FIRST_MONTH, "Без обязательного продления. Работаем дистанционно."),
    "action": ("Обсудить мой сайт", "Если сайта ещё нет"),
    "selected": "Продвижение действующего сайта",
    "request": (
        "Разберём ваш сайт?",
        "Оставьте контакт. Попросим ссылку и уточним, по каким товарам или услугам вам нужны заявки в Симферополе.",
    ),
    "included": (
        "Что входит в первый месяц SEO",
        "Получите аудит с приоритетами, список внедрённых правок и отчёт по показам, переходам и подтверждённым обращениям.",
    ),
    "steps": [
        (
            "Снимем исходные показатели",
            "Посмотрим, какие страницы появляются в поиске по запросам с Симферополем и без названия города. Зафиксируем показы, переходы и обращения по этим страницам.",
        ),
        (
            "Проведём аудит и выберем правки",
            "Проверим, какие страницы доступны поиску, где есть дубли, ошибки в заголовках и ссылках. Согласуем исправления, которые можно внедрить и проверить в течение месяца.",
        ),
        (
            "Доработаем страницы и проверим форму",
            "Уточним на сайте, что вы продаёте, где принимаете заказы и каковы условия. Проверим с телефона, удаётся ли отправить заявку и получает ли её менеджер.",
        ),
        (
            "Сверим результат и обсудим следующий месяц",
            "Покажем, что изменилось в показах, переходах и подтверждённых обращениях. Если данных пока мало, отметим это в отчёте. Продление вы решаете после первого месяца.",
        ),
    ],
    "questions": [
        (
            "Нужно ли отдельно оплачивать аудит?",
            f"Аудит и согласованные исправления входят в {FIRST_MONTH}. После отчёта вы решаете, продолжать ли работу.",
        ),
        (
            "Как работаем с компаниями из Симферополя?",
            "Обсуждаем задачи и согласуем правки дистанционно. Для диагностики обычно достаточно доступа на чтение к Метрике и поисковым кабинетам. Если исправления вносит ваш разработчик, подготовим задачи и критерии проверки.",
        ),
        (
            "Когда ждать первые заявки?",
            "В конце первого месяца покажем, какие правки внесли и что видно в статистике. Срок появления заявок зависит от индексации страниц, спроса и конкуренции.",
        ),
        (
            "Что можно обещать по позициям и ответам ИИ?",
            "Заранее согласуем состав работ и способ проверки. Позиции, число заявок и упоминания в конкретном ответе ИИ заранее не обещаем.",
        ),
    ],
    "reading": ["sayt-na-neskolko-gorodov", "otchet-seo"],
}

STORY = """
<h3>От поиска кухни до записи на замер</h3>
<p>Допустим, мастерская делает кухни на заказ в Симферополе и выезжает на замеры за город. Покупателю важно заранее понять, приедет ли замерщик по его адресу и сколько будет стоить выезд.</p>
<h4>Что ищут покупатели</h4>
<p>Сравним выдачу Яндекса и Google для Симферополя по фразам «кухни на заказ» и «кухни на заказ Симферополь». В Вордстате отдельно проверим спрос на «замер кухни с выездом».</p>
<div class="wordstat">
  <h4>Спрос по данным Яндекс Вордстата</h4>
  <dl>
    <div><dt>«кухни на заказ»</dt><dd><strong>336</strong> запросов</dd></div>
    <div><dt>«кухни на заказ Симферополь»</dt><dd><strong>177</strong> запросов</dd></div>
  </dl>
</div>
<h4>Куда и на каких условиях выезжают</h4>
<p>Уточним, обслуживает ли мастерская весь Симферополь, в какие районы и населённые пункты за городом выезжает, когда возможен замер и как рассчитывается выезд. Подтверждённые условия добавим рядом с кнопкой записи. В форме попросим указать населённый пункт и предложим приложить план кухни.</p>
<p>Местные производители уже раскрывают условия замера для города и выездов по Крыму. <a href="https://homich-mebel.ru/calc-kuhni">Пример на сайте ателье «Хомич»</a>.</p>
<h4>Какие заявки получил менеджер</h4>
<p>Сопоставим отправки формы с журналом менеджера по номеру заявки. За один период посчитаем полученные обращения из поиска и назначенные замеры отдельно для Симферополя и выездов за город. Дубли и спам исключим из подсчёта.</p>
"""


def plans():
    cards = []
    for slug, term, total, period, copy in (
        (
            SHORT,
            "3 месяца",
            QUARTER,
            "за три месяца",
            "Для одного товара или услуги. В подарок лендинг или сайт-визитка. Подготовим дизайн и тексты, настроим форму и аналитику, будем продвигать выбранное направление.",
        ),
        (
            NEW,
            "полгода",
            TOTAL,
            "за полгода",
            "Для нескольких направлений. В подарок многостраничный сайт с индивидуальным дизайном, текстами и формами. Подготовим отдельные страницы услуг и будем продвигать их в течение полугода.",
        ),
    ):
        cards.append(f"""
<article class="bill">
  <h3>SEO на {term}</h3>
  <div class="rate"><strong>{MONTH}</strong></div>
  <div class="sum"><b>{total}</b><span>{period}</span></div>
  <p>{copy}</p>
  <div class="bill-links">
    <a class="button accent" href="/{slug}/#request">Обсудить SEO на {term}</a>
    <a class="text-link" href="/{slug}/">Условия на {term}</a>
  </div>
</article>
""")
    return f"""
<div id="plans" class="region-plans" aria-labelledby="plans-title">
  <div class="section-copy"><h2 id="plans-title">Если сайта ещё нет</h2>
    <p>Один товар или услугу можно начать продвигать на лендинге. Для нескольких направлений нужен сайт с отдельными страницами услуг.</p>
  </div>
  <div class="ledger">{"".join(cards)}</div>
  <p class="plan-note">{PAYMENT} Разработка сайта в согласованном объёме входит в договор на SEO. Число страниц, функции и сроки запуска согласуем заранее. Интернет-магазин в эти варианты не входит.</p>
  <a class="text-link" href="/ceny/">Сравнить условия всех услуг</a>
</div>
"""


def localize(doc):
    doc.form["data-city"] = "Симферополь"
    def add(target, markup):
        doc.select_one(target).append(BeautifulSoup(markup, "html.parser"))

    doc.body["data-region"] = "simferopol"
    doc.select_one(".journey")["tabindex"] = "-1"
    doc.select(".hero .actions a")[1]["href"] = "#plans"
    add(
        ".hero .actions",
        '<a class="text-link story-fallback" href="#examples">Смотреть пример</a>',
    )
    hero_query = doc.select_one(".visual .search-sample")
    hero_query["aria-label"] = f"Показать пример по запросу «{QUERY}»"
    hero_query.span.string = QUERY
    doc.select_one(".flight span").find(string=True, recursive=False).replace_with(
        QUERY
    )
    doc.select_one(".demo-logo").find(string=True, recursive=False).replace_with(
        "Мастерская кухонь"
    )
    for el, title in zip(
        doc.select(".demo-title > *, .demo-nav span, .demo-action"),
        (
            "Кухни",
            "на заказ",
            "Материалы",
            "Замер",
            "Выезд",
            "Записаться на замер",
        ),
        strict=True,
    ):
        el.string = title
    doc.select_one(".demo-photo img")["src"] = "/assets/kitchen.webp"
    doc.select_one(".lead-slip strong").string = "Условная заявка"
    doc.select_one(".lead-slip span").string = OUTCOME
    doc.select_one(
        ".receipt-copy p"
    ).string = (
        "Сверим, какие заявки получил менеджер и по каким адресам назначили замер."
    )

    doc.select_one('#included > .section-copy > a.text-link[href="#terms"]').decompose()
    doc.select_one("#example-title").string = "Кухни на заказ в Симферополе"
    doc.select_one("#examples .illustrative").string = "Условный пример"
    doc.select_one(".choices").decompose()
    for el in doc.select("article.example:not(#example-kitchen)"):
        el.decompose()
    kitchen = doc.select_one("#example-kitchen")
    del kitchen["hidden"]
    kitchen.select_one(".query span").string = QUERY
    kitchen.select_one(".outcome").find(string=True, recursive=False).replace_with(
        OUTCOME
    )
    kitchen.select_one(".story").clear()
    add("#example-kitchen .story", STORY)

    doc.select_one("#terms .fee strong").string = FIRST_MONTH
    doc.select_one("#terms .quote-copy h3").string = "Без обязательного продления"
    add(
        "#terms .quote-copy",
        '<a class="text-link region-card-link" href="/pilot/">Условия первого месяца SEO</a>',
    )
    doc.select_one("#formats-title").decompose()
    doc.select_one("#terms .other-list").decompose()
    add("#terms", plans())
    add("head", '<link rel="stylesheet" href="/assets/simferopol.css?v=2">')
