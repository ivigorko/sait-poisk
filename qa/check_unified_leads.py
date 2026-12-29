"""Проверка форм сайта, Sites, Gmail и целей без доступа к сети."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlencode, urlsplit
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
from playwright.sync_api import expect, sync_playwright

from build_pages import LEAD_API, SITE, build_pages
from lead_pages import register_lead_page

ORIGIN = SITE.rstrip("/")
CONTACT = "local-qa@example.org"
OLD_TAB_CONTACT = "old-tab@example.org"


@dataclass(frozen=True)
class Form:
    path: str
    offer: str
    city: str | None = None

    @property
    def subject(self):
        title = f"{self.offer} · {self.city}" if self.city else self.offer
        return "Новая заявка · " + title


EXISTING = (
    Form("/", "Обсудить проект"),
    Form("/kontakty/", "Обсудить проект"),
    Form("/sozdanie-sayta-s-seo/", "Полгода SEO"),
    Form("/seo-prodvizhenie/", "Продвижение действующего сайта"),
    Form("/pilot/", "Месяц для действующего сайта"),
    Form("/tri-mesyatsa/", "Сайт и три месяца SEO"),
    Form("/simferopol/", "Продвижение действующего сайта", "Симферополь"),
)
EXAMPLES = (
    Form("/uslugi/audit-sayta/", "Аудит посадочной страницы"),
    Form("/akcii/zima/start/", "Зимний аудит сайта"),
    Form("/regiony/yaroslavl/", "Аудит и развитие сайта", "Ярославль"),
)


def snapshot(root):
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob("*")
        if path.is_file()
    }


def build_examples(source, workspace):
    root = workspace / "input"
    for folder in ("base", "content", "media"):
        shutil.copytree(source / folder, root / folder)
    before = snapshot(root)
    template = (root / "base/pilot/index.html").read_text("utf-8").replace('"../', '"/')
    fixtures = set()
    for example in EXAMPLES:
        data = f'data-offer="{escape(example.offer)}"'
        if example.city:
            data += f' data-city="{escape(example.city)}"'
        markup, count = re.subn(
            r'data-offer="[^"]*"', lambda _, data=data: data, template
        )
        assert count == 1
        title = escape(example.offer)
        markup = re.sub(
            r"<title>.*?</title>",
            lambda _, title=title: f"<title>{title} | Сайт и поиск</title>",
            markup,
        )
        file = root / "base/landings" / example.path.strip("/") / "index.html"
        file.parent.mkdir(parents=True)
        file.write_text(markup, encoding="utf-8")
        fixtures.add(file.relative_to(root).as_posix())
    after = snapshot(root)
    assert set(after) - set(before) == fixtures
    assert {name: after[name] for name in before} == before
    out = workspace / "output"
    build_pages(out, root)
    assert after == snapshot(root)
    print("Добавлены только три шаблона. Общие файлы на месте.", flush=True)
    return out


def sitemap(root):
    return [child.text for child in ET.parse(root / "sitemap.xml").findall(".//{*}loc")]


def check_indexes(baseline, output):
    before = sitemap(baseline)
    after = sitemap(output)
    assert len(set(after)) == len(after)
    assert set(after) - set(before) == {ORIGIN + item.path for item in EXAMPLES}
    assert set(before) <= set(after)
    assert ORIGIN + "/blog/pisma-s-sayta/" in after
    short = (output / "llms.txt").read_text("utf-8")
    full = (output / "llms-full.txt").read_text("utf-8")
    form_configs = list((output / "assets/lead-pages").rglob("index.json"))
    assert len(form_configs) == len(EXISTING) + len(EXAMPLES)
    for item in EXISTING + EXAMPLES:
        file = output / item.path.strip("/") / "index.html"
        doc = BeautifulSoup(file.read_text("utf-8"), "html.parser")
        assert doc.select_one('link[rel="canonical"]')["href"] == ORIGIN + item.path
        brief = doc.select_one("form.brief")
        data = json.loads(
            (
                output / "assets/lead-pages" / item.path.strip("/") / "index.json"
            ).read_text("utf-8")
        )
        assert (brief["action"], brief["data-lead-key"]) == (LEAD_API, data["key"])
        assert data["offer"] == brief["data-offer"] == item.offer
        assert data.get("city") == brief.get("data-city") == item.city
        assert data["page"] == item.path
        if item in EXAMPLES or item == EXISTING[-1]:
            url = ORIGIN + item.path
            assert short.count("](" + url + ")") == 1, url
            assert (
                sum(
                    line.startswith("## [") and line.endswith("](" + url + ")")
                    for line in full.splitlines()
                )
                == 1
            ), url
        assert len(doc.select('script[src="/assets/studio.js?v=leads2"]')) == 1
    print(
        f"Карта сайта: {len(before)} прежних адресов и {len(after) - len(before)} новых. "
        "Canonical, настройки форм и оба файла llms сверены.",
        flush=True,
    )


def goals(page):
    return page.evaluate("(window.ym?.a || []).map(row => Array.from(row))")


def goal_events(page):
    return [row[2:] for row in goals(page) if row[1] == "reachGoal"]


def count_success(page):
    return sum(event[0] == "lead_success" for event in goal_events(page))


def check_paths(page, target):
    allowed = {"terms_view", "lead_click", "lead_start", "lead_success"}
    events = goal_events(page)
    assert all(
        len(event) == 2 and event[0] in allowed and event[1] == {"page": target}
        for event in events
    ), events
    assert CONTACT not in str(goals(page)) and OLD_TAB_CONTACT not in str(goals(page))


def analytics_choice(page, value):
    page.locator("footer [data-privacy-settings]").click()
    page.locator(f'#privacy-choice [data-choice="{value}"]').click()


class OfflineBrowser:
    def __init__(self, browser, chain, out):
        self.browser = browser
        self.chain = chain
        self.out = out
        self.attempts = []
        self.mail = []
        self.metrika = []
        self.blocked = []
        self.errors = []
        self.config_failure = None
        self.fake_response = None
        self.quota = 20

    def serve(self, route, static, legacy):
        request = route.request
        if request.url == LEAD_API and request.method in {"POST", "OPTIONS"}:
            body = None
            if request.method == "POST":
                body = request.post_data_json
                expected = "offer" if legacy else "landingKey"
                assert set(body) == {
                    expected,
                    "page",
                    "contact",
                    "consent",
                    "consentVersion",
                }
                assert body["consent"] is True
                self.attempts.append(body)
                if self.fake_response:
                    status, payload = self.fake_response
                    route.fulfill(
                        status=status,
                        headers={"Access-Control-Allow-Origin": ORIGIN},
                        json=payload,
                    )
                    return
            self.chain.stdin.write(
                json.dumps(
                    {
                        "method": request.method,
                        "body": body,
                        "quota": self.quota,
                        "configFailure": self.config_failure,
                    }
                )
                + "\n"
            )
            self.chain.stdin.flush()
            line = self.chain.stdout.readline()
            assert line, "Процесс Sites и Gmail завершился до ответа"
            reply = json.loads(line)
            assert reply["outside"] == 0
            if request.method == "POST":
                self.mail.append(reply)
            args = {"json": reply["body"]} if reply["body"] is not None else {}
            route.fulfill(status=reply["status"], headers=reply["headers"], **args)
            return
        url = urlsplit(request.url)
        if (
            url.hostname == "mc.yandex.ru"
            and url.path == "/metrika/tag.js"
            and request.method == "GET"
        ):
            self.metrika.append(url.path)
            route.fulfill(
                content_type="text/javascript", body="/* Счётчик заменён заглушкой */"
            )
            return
        if url.hostname == "saitipoisk.ru" and request.method == "GET":
            file = (static / unquote(url.path).lstrip("/")).resolve()
            if file.is_dir():
                file /= "index.html"
            if file.is_relative_to(static) and file.is_file():
                route.fulfill(path=file)
                return
        self.blocked.append((request.method, url.hostname, url.path))
        route.abort()

    def open(self, path, *, desktop=False, baseline=None):
        width, height = (1280, 900) if desktop else (390, 844)
        page = self.browser.new_page(
            viewport={"width": width, "height": height},
            is_mobile=not desktop,
            has_touch=not desktop,
            service_workers="block",
            reduced_motion="reduce",
        )
        page.set_default_timeout(12000)
        page.on("pageerror", lambda error: self.errors.append(str(error)))
        static = baseline or self.out
        page.route(
            "**/*", lambda route: self.serve(route, static, baseline is not None)
        )
        page.goto(ORIGIN + path, wait_until="load")
        return page


def form_elements(page, value=CONTACT):
    field = page.locator('form.brief [name="contact"]')
    field.fill(value)
    return field, page.locator('form.brief [type="submit"]')


def assert_failed(page, field):
    expect(page.locator("form.brief output")).to_have_attribute("data-state", "error")
    expect(page.locator(".lead-confirmation")).to_be_hidden()
    expect(field).to_have_value(CONTACT)
    assert count_success(page) == 0


def check_config_failures(browser, page, field, submit, mail_count):
    for mode, status in (("missing", 409), ("invalid-json", 503), ("offline", 503)):
        browser.config_failure = mode
        submit.click()
        assert_failed(page, field)
        actual = browser.mail[-1]
        assert actual["status"] == status and actual["mailCount"] == mail_count, actual
        assert actual["body"] == {"ok": False, "code": "page-configuration"}
    browser.config_failure = None
    for fake in ((200, {"ok": False}), (201, {"ok": True})):
        browser.fake_response = fake
        submit.click()
        assert_failed(page, field)
    browser.fake_response = None
    browser.quota = 0
    try:
        submit.click()
        assert_failed(page, field)
        actual = browser.mail[-1]
        assert actual["status"] == 502 and actual["mailCount"] == mail_count, actual
    finally:
        browser.quota = 20
    print(
        "Три сбоя чтения, два неверных подтверждения и отказ почты: "
        "контакт сохранён, целей успеха нет.",
        flush=True,
    )


def check_completed(browser, page, target, total, *, duplicate=False, legacy=False):
    expect(page.locator(".lead-confirmation")).to_be_visible()
    actual = browser.mail[-1]
    assert actual["status"] == 200 and actual["mailCount"] == total, actual
    expected = {"ok": True, **({"duplicate": True} if duplicate else {})}
    assert actual["body"] == expected, actual
    assert actual["subject"] == target.subject and actual["page"] == target.path, actual
    if not legacy and not duplicate:
        assert actual["city"] == target.city, actual
    assert browser.attempts[-1]["page"] == target.path


def check_campaigns(browser):
    city_campaign = "sip_simferopol_20261229"
    form_campaign = "sip_form_20261228"
    leap_campaign = "sip_form_20240229"
    cases = (
        ("/simferopol/", [("utm_campaign", city_campaign)], city_campaign),
        ("/", [("utm_campaign", form_campaign)], form_campaign),
        ("/", [("utm_campaign", leap_campaign)], leap_campaign),
        (
            "/",
            [("utm_campaign", "sip_form_20260229"), ("utm_content", city_campaign)],
            None,
        ),
        ("/", [("utm_campaign", "sip_simferopol_20261301")], None),
        ("/", [("utm_campaign", "sip_form_20261200")], None),
        ("/", [("utm_campaign", "sip_other_20261229")], None),
        ("/", [("utm_campaign", "20261229")], None),
        ("/", [("utm_campaign", city_campaign), ("utm_campaign", form_campaign)], None),
        (
            "/",
            [
                ("utm_campaign", "sip_form_12025550101"),
                ("utm_source", "+1 (202) 555-0101"),
                ("utm_medium", "1-202-555-0101"),
                ("utm_content", "1__202--555_0101"),
                ("utm_term", CONTACT),
            ],
            None,
        ),
    )
    for path, query, expected in cases:
        counters = len(browser.metrika)
        page = browser.open(path + "?" + urlencode(query))
        assert not goals(page) and len(browser.metrika) == counters
        with page.expect_response(
            re.compile(r"^https://mc\.yandex\.ru/metrika/tag\.js\?")
        ):
            analytics_choice(page, "yes")
        visits = [row[2]["url"] for row in goals(page) if row[1] == "init"]
        visit = ORIGIN + path
        if expected is not None:
            visit += "?" + urlencode({"utm_campaign": expected})
        assert visits == [visit], (query, visits, visit)
        page.context.close()

    counters = len(browser.metrika)
    page = browser.open("/simferopol/?" + urlencode({"utm_campaign": city_campaign}))
    analytics_choice(page, "no")
    page.reload(wait_until="load")
    assert not goals(page) and len(browser.metrika) == counters
    page.context.close()
    print(
        "UTM: две метки проекта и високосная дата приняты с согласия. "
        "Без согласия счётчик не загружается. "
        "Неверные даты, длинные номера, контакты и дубли отфильтрованы.",
        flush=True,
    )


def check_forms(browser):
    for index, target in enumerate(EXISTING + EXAMPLES):
        no_analytics = target == EXAMPLES[0]
        desktop = target in (EXISTING[0], EXISTING[3], EXAMPLES[1])
        query = urlencode(
            [
                ("utm_source", "yandex"),
                ("utm_medium", "cpc"),
                ("utm_campaign", "zimniy-audit"),
                ("utm_term", CONTACT),
                ("utm_content", "79123456789"),
                ("contact", CONTACT),
            ]
        )
        anchor = "#request" if target == EXISTING[3] else ""
        fragment = anchor or ("#" + CONTACT if target == EXAMPLES[1] else "")
        page = browser.open(target.path + "?" + query + fragment, desktop=desktop)
        assert not goals(page)
        counters = len(browser.metrika)
        analytics_choice(page, "no" if no_analytics else "yes")
        if not no_analytics:
            visit = (
                ORIGIN
                + target.path
                + "?utm_source=yandex&utm_medium=cpc&utm_campaign=zimniy-audit"
                + anchor
            )
            assert goals(page)[0][2]["url"] == visit
            assert "79123456789" not in str(goals(page))
        field, submit = form_elements(page)
        if no_analytics:
            posted = len(browser.attempts)
            field.fill("Некорректный контакт")
            submit.click()
            expect(page.locator("form.brief output")).to_have_attribute(
                "data-state", "invalid"
            )
            field.fill(CONTACT)
            submit.click()
            expect(page.locator("#lead-consent")).to_have_attribute(
                "aria-invalid", "true"
            )
            assert len(browser.attempts) == posted
            assert len(browser.metrika) == counters
        page.locator("#lead-consent").check()
        if target == EXAMPLES[1]:
            check_config_failures(browser, page, field, submit, index)
        submit.click()
        check_completed(browser, page, target, index + 1)
        if no_analytics:
            assert not goals(page)
        else:
            assert ["lead_start", {"page": target.path}] in goal_events(page)
        assert count_success(page) == int(not no_analytics)
        check_paths(page, target.path)
        page.reload(wait_until="load")
        expect(page.locator(".lead-confirmation")).to_be_visible()
        assert count_success(page) == 0
        page.close()
        print(
            f"{target.path} Письмо и цели на заглушках проверены. {target.subject}",
            flush=True,
        )


def check_old_tab(browser, baseline):
    target = EXISTING[-1]
    total = len(EXISTING) + len(EXAMPLES)
    old = browser.open(target.path, baseline=baseline)
    assert old.locator("form.brief[data-lead-key]").count() == 0
    analytics_choice(old, "yes")
    _, submit = form_elements(old, OLD_TAB_CONTACT)
    old.locator("#lead-consent").check()
    before = browser.mail[-1]["configReads"]
    submit.click()
    check_completed(browser, old, target, total + 1, legacy=True)
    assert browser.mail[-1]["configReads"] == before
    assert browser.attempts[-1]["offer"] == "SEO-продвижение действующего сайта"
    assert count_success(old) == 1
    check_paths(old, target.path)

    current = browser.open(target.path)
    analytics_choice(current, "yes")
    _, submit = form_elements(current, OLD_TAB_CONTACT)
    current.locator("#lead-consent").check()
    submit.click()
    check_completed(browser, current, target, total + 1, duplicate=True)
    assert count_success(current) == 0
    check_paths(current, target.path)
    current.close()

    old.locator(".lead-confirmation button").click()
    _, submit = form_elements(old, OLD_TAB_CONTACT)
    old.locator("#lead-consent").check()
    before = len(browser.attempts)
    submit.click()
    expect(old.locator(".lead-confirmation")).to_be_visible()
    assert len(browser.attempts) == before and count_success(old) == 1
    first_success = count_success(old)
    old.evaluate(
        """key => { localStorage.removeItem(key); sessionStorage.removeItem(key); }""",
        "sait-poisk:lead:" + target.path,
    )
    old.reload(wait_until="load")
    assert count_success(old) == 0
    send_contact(old, OLD_TAB_CONTACT)
    check_completed(browser, old, target, total + 1, duplicate=True, legacy=True)
    assert len(browser.attempts) == before + 1
    assert first_success + count_success(old) == 2
    old.close()
    print(
        "Вкладка R2 и новая вкладка: прежняя тема, один контакт, одно письмо и одна цель. "
        "При потере браузерной записи R2 повторно считает цель, даже когда почта узнала повтор.",
        flush=True,
    )


def send_contact(page, contact):
    _, submit = form_elements(page, contact)
    page.locator("#lead-consent").check()
    submit.click()


def check_changed_offer(browser):
    previous = EXAMPLES[0]
    updated = Form(previous.path, "Технический аудит магазина")
    contact = "same-tab.qa@example.org"
    storage = "sait-poisk:lead:v2:" + previous.path
    page = browser.open(previous.path)
    analytics_choice(page, "yes")
    form = page.locator("form.brief")
    receipt = page.locator(".lead-confirmation")
    old_key = form.get_attribute("data-lead-key")
    total = browser.mail[-1]["mailCount"] + 1
    send_contact(page, contact)
    check_completed(browser, page, previous, total)
    assert count_success(page) == 1
    original_records = page.evaluate("key => localStorage.getItem(key)", storage)
    assert contact not in original_records
    assert json.loads(original_records)[0]["formKey"] == old_key

    page.reload(wait_until="load")
    expect(receipt).to_be_visible()
    assert count_success(page) == 0
    before = len(browser.attempts)
    route = previous.path.lstrip("/")
    file = browser.out / route / "index.html"
    markup = file.read_text(encoding="utf-8")
    attribute = f'data-offer="{previous.offer}"'
    assert markup.count(attribute) == 1
    markup = markup.replace(attribute, f'data-offer="{updated.offer}"')
    file.write_text(
        register_lead_page(markup, route, browser.out, LEAD_API), encoding="utf-8"
    )

    page.reload(wait_until="load")
    expect(form).to_have_attribute("data-offer", updated.offer)
    new_key = form.get_attribute("data-lead-key")
    assert old_key and new_key and old_key != new_key
    expect(receipt).to_be_hidden()
    assert (
        page.evaluate("key => localStorage.getItem(key)", storage) == original_records
    )
    assert len(browser.attempts) == before and count_success(page) == 0

    send_contact(page, contact)
    check_completed(browser, page, updated, total + 1)
    assert len(browser.attempts) == before + 1 and count_success(page) == 1
    assert browser.attempts[-1]["landingKey"] == new_key
    check_paths(page, updated.path)
    assert contact not in str(goals(page))

    receipt.locator("button").click()
    send_contact(page, contact)
    expect(receipt).to_be_visible()
    assert len(browser.attempts) == before + 1 and count_success(page) == 1
    assert browser.mail[-1]["mailCount"] == total + 1
    page.context.close()

    fresh = browser.open(updated.path)
    analytics_choice(fresh, "yes")
    send_contact(fresh, contact)
    check_completed(browser, fresh, updated, total + 1, duplicate=True)
    assert len(browser.attempts) == before + 2 and count_success(fresh) == 0
    fresh.context.close()
    print(
        "Смена предложения в той же вкладке без очистки: старая квитанция скрыта, "
        "прежний контакт дал один POST, одно письмо с новой темой и одну цель. "
        "Повтор при сохранённой записи не отправлен. Без записи сервер подтвердил повтор "
        "без нового письма и цели.",
        flush=True,
    )


def check_unscoped_records(browser):
    target = EXAMPLES[2]
    contact = "unscoped-record.qa@example.org"
    page = browser.open(target.path)
    key = page.locator("form.brief").get_attribute("data-lead-key")
    legacy = "sait-poisk:lead:" + target.path
    current = "sait-poisk:lead:v2:" + target.path
    old_digest = hashlib.sha256(f"{legacy}:{contact}".encode()).hexdigest()
    new_digest = hashlib.sha256(f"{current}:{key}:{contact}".encode()).hexdigest()
    page.evaluate(
        """([legacy, current, oldDigest, newDigest]) => {
          const until = Date.now() + 60000;
          localStorage.setItem(legacy, JSON.stringify([{key: oldDigest, until}]));
          localStorage.setItem(current, JSON.stringify([{key: newDigest, until}]));
          sessionStorage.setItem(legacy, String(until));
          sessionStorage.setItem(current, JSON.stringify({until}));
        }""",
        [legacy, current, old_digest, new_digest],
    )
    page.reload(wait_until="load")
    expect(page.locator(".lead-confirmation")).to_be_hidden()
    assert not goals(page)
    before = len(browser.attempts)
    total = browser.mail[-1]["mailCount"]
    send_contact(page, contact)
    check_completed(browser, page, target, total + 1)
    assert len(browser.attempts) == before + 1 and not goals(page)
    page.context.close()
    print(
        "Записи без ключа формы не показывают квитанцию и не подавляют новую отправку. "
        "Без согласия на аналитику целей нет.",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bridge", type=Path)
    parser.add_argument(
        "baseline", type=Path, help="Сборка опубликованной базы 86fd687"
    )
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    bridge = args.bridge.resolve()
    baseline = args.baseline.resolve()
    tracked = [
        source / name
        for name in (
            "build_pages.py",
            "lead_pages.py",
            "llms.py",
            "base/assets/studio.js",
            "base/assets/metrika.js",
            "base/assets/director.js",
        )
    ]
    tracked += [bridge.parent.parent / name for name in ("lead.mjs", "gmail-bridge.gs")]
    before = {path: path.read_bytes() for path in tracked}
    with TemporaryDirectory(prefix="saitipoisk-qa-") as temp:
        output = build_examples(source, Path(temp).resolve())
        check_indexes(baseline, output)
        with (
            subprocess.Popen(
                ["node", str(bridge), str(output)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
                encoding="utf-8",
            ) as chain,
            sync_playwright() as runtime,
        ):
            browser = runtime.chromium.launch(
                args=["--host-resolver-rules=MAP * ~NOTFOUND"]
            )
            try:
                local = OfflineBrowser(browser, chain, output)
                check_campaigns(local)
                check_forms(local)
                check_old_tab(local, baseline)
                check_changed_offer(local)
                check_unscoped_records(local)
                assert not local.errors and not local.blocked, (
                    local.errors,
                    local.blocked,
                )
            finally:
                browser.close()
                chain.stdin.close()
                assert chain.wait(timeout=10) == 0
    assert before == {path: path.read_bytes() for path in tracked}
    print(
        "Семь прежних и три новых формы прошли полностью на заглушках. Внешних вызовов нет."
    )


if __name__ == "__main__":
    main()
