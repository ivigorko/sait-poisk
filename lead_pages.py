"""Публикация настроек форм вместе со страницами."""

import hashlib
import json
import re
from unicodedata import category, normalize
from urllib.parse import quote

from bs4 import BeautifulSoup

from build import publish
from services import fragment, serialize_template

FORM_TAG = re.compile(r"<form\b(?:[^<'\">]|\"[^\"]*\"|'[^']*')*>", re.IGNORECASE)


def page_path(route):
    for part in route.rstrip("/").split("/") if route else ():
        if (
            not part
            or not part[0].isalnum()
            or any(not (char.isalnum() or char in "-._~") for char in part)
        ):
            raise ValueError(f"Недопустимый путь формы: {route}")
    page = "/" + quote(route)
    if len(page) > 512:
        raise ValueError(f"Слишком длинный путь формы: {route}")
    return page


def label(value, limit, field, route):
    value = normalize("NFC", value).strip()
    if (
        not any(char.isalnum() for char in value)
        or len(value.encode("utf-16-le")) // 2 > limit
        or any(
            category(char).startswith("C") or char in "\u2028\u2029" for char in value
        )
    ):
        raise ValueError(f"Проверьте {field} у формы на /{route}")
    return value


def publish_landings(out, directory):
    routes = set()
    for template in sorted(directory.rglob("index.html")):
        folder = template.parent.relative_to(directory)
        route = folder.as_posix() + "/"
        if (out / folder / "index.html").exists() or folder.parts[:1] == ("assets",):
            raise ValueError(f"Путь посадочной страницы уже занят: /{route}")
        page_path(route)
        markup = template.read_text(encoding="utf-8")
        doc = fragment(markup)
        header = doc.header
        if header and header.select_one("#menu") and header.find_parent("main"):
            doc.main.insert_before(header.extract())
            markup = serialize_template(doc)
        publish(out, folder, markup)
        routes.add(route)
    return routes


def register_lead_page(html, route, out, endpoint, *, required=False):
    forms = []
    for tag in FORM_TAG.finditer(html):
        form = BeautifulSoup(tag[0], "html.parser").form
        if form and "brief" in form.get("class", ()):
            forms.append((tag, form))
    if not forms and not required:
        return html
    if len(forms) != 1:
        raise ValueError(f"На /{route} нужна одна форма .brief")
    tag, form = forms[0]
    if form.get("method", "").lower() != "post" or form.get("action") not in (
        "/api/leads",
        endpoint,
    ):
        raise ValueError(f"Проверьте подключение формы на /{route}")
    page = page_path(route)
    offer = label(form.get("data-offer", ""), 120, "data-offer", route)
    city = (
        label(form["data-city"], 80, "data-city", route)
        if "data-city" in form.attrs
        else ""
    )
    source = json.dumps([page, offer, city], ensure_ascii=False, separators=(",", ":"))
    key = hashlib.sha256(source.encode("utf-8")).hexdigest()
    data = {"page": page, "offer": offer, "key": key}
    if city:
        data["city"] = city
    config = out / "assets/lead-pages" / route / "index.json"
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")

    form["action"] = endpoint
    form["data-lead-key"] = key
    html = html[: tag.start()] + str(form).removesuffix("</form>") + html[tag.end() :]
    html, count = re.subn(
        r'(?<=\bsrc=")(?:\.{1,2}/)*/?assets/studio\.js(?:\?[^"]*)?(?=")',
        "/assets/studio.js?v=leads2",
        html,
    )
    if count != 1:
        raise ValueError(f"Проверьте подключение studio.js на /{route}")
    return html
