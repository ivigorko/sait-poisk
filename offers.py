"""Единые условия SEO для страниц, сравнений и структурированных данных."""

NEW = "sozdanie-sayta-s-seo"
SHORT = "tri-mesyatsa"
SEO = "seo-prodvizhenie"
SIMFEROPOL = "simferopol"
PILOT = "pilot"
RATE = 65_000
MONTHS = {NEW: 6, SHORT: 3, SEO: 1, PILOT: 1}


def amount(slug):
    return RATE * MONTHS[slug]


def rubles(value):
    return f"{value:,} ₽".replace(",", " ").replace(" ", " ")


MONTH = rubles(RATE) + " в месяц"
TOTAL = rubles(amount(NEW))
QUARTER = rubles(amount(SHORT))
NAMES = {
    NEW: "SEO на 6 месяцев и многостраничный сайт в подарок",
    SHORT: "SEO на 3 месяца и лендинг или сайт-визитка в подарок",
    SEO: "SEO-продвижение действующего сайта",
}
LABELS = {NEW: "SEO на полгода", SHORT: "SEO на 3 месяца", SEO: "Сайт уже есть"}
PAYMENT = "По договору можно платить ежемесячно или сразу за весь срок."
# Темы форм из шаблона услуги.
LEAD_TYPES = {
    "": "Обсудить проект",
    NEW: "Полгода SEO",
    SHORT: "Сайт и три месяца SEO",
    SEO: "Продвижение действующего сайта",
    PILOT: "Месяц для действующего сайта",
}
SUMMARY = {
    NEW: (
        f"{TOTAL} за полгода",
        "Многостраничный сайт в подарок. Для каждого направления подготовим свою страницу. Интернет-магазин в предложение не входит.",
    ),
    SHORT: (
        f"{QUARTER} за 3 месяца",
        "Лендинг или сайт-визитка в подарок. Подходит для одного направления. Число страниц согласуем до договора.",
    ),
    SEO: (
        "Можно начать с месяца",
        "Проведём аудит, исправим ошибки и доработаем страницы, которые могут приводить клиентов из поиска. Вы сами решаете, продолжать ли работу.",
    ),
    PILOT: (
        "Аудит и первые правки",
        "Разберём причины потери трафика и заявок, внедрим согласованные правки и покажем, как проверить результат.",
    ),
}


def offer(slug, site):
    return {
        "@type": "Offer",
        "name": NAMES[slug],
        "price": str(amount(slug)),
        "priceCurrency": "RUB",
        "description": f"{MONTH}. " + " ".join(SUMMARY[slug]),
        "url": site + slug + "/#terms",
    }
