"""Проверка городской страницы с полностью перехваченными сетевыми запросами."""

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from check_menu import CHECK_LAYOUT, CHECK_MENU, ORIGIN
from playwright.sync_api import expect, sync_playwright

CITY = "/simferopol/"
SEO = "/seo-prodvizhenie/"
LEAD_HOST = "sait-i-poisk-seo.ivigorko.chatgpt.site"
CONSENT = "2026-12-18.1"
FAKE_CONTACT = "simferopol-qa@example.org"
WINTER = datetime(2026, 12, 28, 12, tzinfo=timezone.utc)


def intercepted_page(browser, root, width=1280, height=900, gmail=None, **options):
    context = browser.new_context(
        viewport={"width": width, "height": height}, service_workers="block", **options
    )
    trace = {
        "requests": [], "blocked": [], "forms": [], "counter": [], "errors": [], "bridge": []
    }

    def handle(route):
        request = route.request
        url = urlsplit(request.url)
        path = (root / url.path.lstrip("/")).resolve()
        if path.is_dir():
            path /= "index.html"
        trace["requests"].append((request.method, url.hostname, url.path))
        if (
            request.method == "GET"
            and url.hostname == "saitipoisk.ru"
            and path.is_relative_to(root)
            and path.is_file()
        ):
            route.fulfill(path=path)
        elif gmail and url.hostname == "mc.yandex.ru" and url.path == "/metrika/tag.js":
            trace["counter"].append(url.path)
            route.fulfill(body="", content_type="application/javascript")
        elif (
            gmail
            and url.hostname == LEAD_HOST
            and url.path == "/api/leads"
            and request.method in ("OPTIONS", "POST")
        ):
            body = request.post_data_json if request.method == "POST" else None
            result = gmail_reply(gmail, request.method, body, int(bool(trace["forms"])))
            assert result["outside"] == 0
            if request.method == "POST":
                trace["forms"].append(body)
                trace["bridge"].append(result)
            args = {"json": result["body"]} if result["body"] is not None else {}
            route.fulfill(status=result["status"], headers=result["headers"], **args)
        else:
            trace["blocked"].append((request.method, url.hostname, url.path))
            route.abort()

    context.route("**/*", handle)
    page = context.new_page()
    page.set_default_timeout(7000)
    page.on("pageerror", lambda error: trace["errors"].append(str(error)))
    page.clock.install(time=WINTER)
    return context, page, trace


def gmail_reply(process, method, body, quota):
    payload = {"method": method, "body": body, "quota": quota}
    process.stdin.write(json.dumps(payload) + "\n")
    process.stdin.flush()
    line = process.stdout.readline()
    assert line, "Локальная связка Sites и Gmail завершилась без ответа"
    return json.loads(line)


def load(page, path, directed=True):
    page.goto(ORIGIN + path, wait_until="load")
    page.evaluate("document.fonts.ready.then(() => true)")
    if directed:
        page.wait_for_function(
            """() => document.documentElement.classList.contains('directing') &&
            Math.abs(+getComputedStyle(document.querySelector('.hero-copy')).opacity - 1) < .01"""
        )
    expect(page.locator("h1")).to_be_visible()


def scroll_to(page, y):
    page.mouse.move(8, 160)
    page.mouse.wheel(0, y - page.evaluate("Math.round(scrollY)"))
    page.wait_for_function("(y) => Math.abs(scrollY - y) < 3", arg=y)


def check_menu(page, width):
    details = page.locator("header .service-menu")
    summary = page.locator("header .service-toggle")
    mobile = page.locator(".menu-button")
    if width <= 1024:
        mobile.tap()
        expect(mobile).to_have_attribute("aria-expanded", "true")
        summary.tap()
        expect(details).to_have_attribute("open", "")
        result = page.locator("#menu").evaluate(CHECK_MENU)
        assert not result["issues"], result
    else:
        summary.hover()
        summary.focus()
        page.keyboard.press("Enter")
        expect(details).to_have_attribute("open", "")
    expect(details.get_by_role("link", name="Сайт уже есть")).to_be_visible()
    page.keyboard.press("Escape")
    expect(summary).to_be_focused()
    assert details.get_attribute("open") is None
    if width <= 1024:
        page.keyboard.press("Escape")
        expect(mobile).to_have_attribute("aria-expanded", "false")
        expect(mobile).to_be_focused()


def compare(browser, root, path, label, width, height, evidence):
    ctx, page, trace = intercepted_page(
        browser, root, width, height, has_touch=width <= 1024, is_mobile=width <= 1024
    )
    load(page, path)
    page.wait_for_function(
        """() => document.querySelectorAll('script[src*="holiday.js"]').length === 1 &&
            document.querySelector('header .ny-lights') &&
            [...document.querySelectorAll('.opening h1 > span, .opening h1 > em, .opening .portrait')]
                .every(element => !element.style.clipPath) &&
            document.querySelector('.opening .search-sample span').getAnimations()
                .every(animation => animation.playState === 'finished')"""
    )
    assert page.evaluate(
        'document.fonts.load(\'500 24px "Inter Tight"\', "Симферополь").then(f => f.length > 0)'
    )
    assert ("GET", "saitipoisk.ru", "/assets/inter-tight-cyrillic.woff2") in trace[
        "requests"
    ]
    issues = page.evaluate(CHECK_LAYOUT)
    assert not issues, issues
    reject_cookie = page.locator('#privacy-choice [data-choice="no"]')
    if label == "live" and reject_cookie.is_visible():
        reject_cookie.click()
    page.screenshot(path=evidence / f"{label}-{width}-first.png")
    check_menu(page, width)
    scroll_to(page, 85)
    page.wait_for_function(
        "() => document.querySelector('body > header').classList.contains('away')"
    )
    scroll_to(page, 0)
    page.wait_for_function(
        "() => !document.querySelector('body > header').classList.contains('away')"
    )

    film = page.evaluate("""() => {
        const scene = ScrollTrigger.getAll().find(entry => entry.trigger?.matches('.journey'));
        return {start: scene.start, end: scene.end};
    }""")
    for stage, fraction, selector in (
        ("query", 0.24, ".ask-title em"),
        ("site", 0.55, ".demo-action"),
        ("lead", 0.88, ".lead-slip"),
    ):
        scroll_to(page, round(film["start"] + (film["end"] - film["start"]) * fraction))
        page.wait_for_function(
            "(selector) => Number(getComputedStyle(document.querySelector(selector)).opacity) > .84",
            arg=selector,
        )
        page.screenshot(path=evidence / f"{label}-{width}-{stage}.png")
    scroll_to(page, 0)
    play = page.get_by_role("button", name="Смотреть пример")
    play.click()
    pause = page.get_by_role("button", name="Пауза")
    expect(pause).to_be_focused()
    page.keyboard.press("Space")
    expect(page.get_by_role("button", name="Продолжить")).to_be_visible()
    held = page.evaluate("scrollY")
    page.wait_for_timeout(260)
    assert abs(page.evaluate("scrollY") - held) <= 1
    page.keyboard.press("Space")
    expect(page.get_by_role("button", name="Пауза")).to_be_visible()
    page.wait_for_function("(held) => scrollY > held + 15", arg=held)
    page.keyboard.press("Escape")
    expect(pause).to_be_hidden()
    if path == CITY:
        assert page.evaluate("document.activeElement.matches('.play-story,.journey')")
    page.locator("#examples h2").scroll_into_view_if_needed()
    page.screenshot(path=evidence / f"{label}-{width}-example.png")
    if path == CITY:
        plans = page.locator("#plans")
        expect(plans.locator(".bill")).to_have_count(2)
        assert plans.evaluate(
            """(plans) => [...plans.querySelectorAll('.bill, .sum b, a')].every(el => {
                const box = el.getBoundingClientRect();
                return box.width > 0 && box.left >= 0 && box.right <= innerWidth;
            })"""
        )
        for suffix, target in (
            ("plans", plans),
            ("plan-6", plans.locator(".bill").last),
        ):
            y = target.evaluate(
                "(el) => Math.round(el.getBoundingClientRect().top + scrollY - 100)"
            )
            scroll_to(page, y)
            page.screenshot(path=evidence / f"{label}-{width}-{suffix}.png")
    assert not trace["errors"] and not trace["blocked"], trace
    assert not trace["forms"] and not trace["counter"]
    print(
        f"{label} {width}x{height}: шрифт, шапка, меню, сезон, прокрутка, три сцены, пауза",
        flush=True,
    )
    ctx.close()


def fallbacks(browser, root):
    for width, js in ((390, True), (390, False), (320, True)):
        ctx, page, trace = intercepted_page(
            browser,
            root,
            width,
            844,
            is_mobile=True,
            has_touch=True,
            java_script_enabled=js,
            reduced_motion="reduce",
        )
        load(page, CITY, directed=False)
        expect(
            page.get_by_role("link", name="Смотреть пример", exact=True)
        ).to_be_visible()
        assert not page.evaluate(
            "document.documentElement.classList.contains('directing')"
        )
        assert not page.evaluate(CHECK_LAYOUT)
        expect(page.locator("#example-kitchen")).to_be_visible()
        if not js:
            expect(page.locator("form.brief button")).to_be_disabled()
        assert not trace["errors"]
        ctx.close()

    ctx, page, trace = intercepted_page(browser, root, 390, 844)
    page.clock.set_system_time(datetime(2027, 1, 11, 12, tzinfo=timezone.utc))
    load(page, CITY)
    page.emulate_media(reduced_motion="reduce")
    expect(page.locator(".story-fallback")).to_be_visible()
    assert not page.locator('script[src*="holiday.js"]').count()
    assert not trace["errors"]
    ctx.close()
    print(
        "Сокращённое движение, смена настройки, 320 пикселей, страница без JS и без сезонного оформления",
        flush=True,
    )


def check_preview(browser, root, width, height):
    ctx, page, trace = intercepted_page(
        browser,
        root,
        width,
        height,
        reduced_motion="reduce",
        is_mobile=width == 390,
        has_touch=width == 390,
    )
    load(page, CITY + "#request", directed=False)
    form = page.locator("form.brief")
    expect(form).to_have_attribute("action", "about:blank")
    expect(page.locator("meta[name=robots]")).to_have_attribute(
        "content", "noindex,nofollow,noarchive"
    )
    assert page.evaluate("document.documentElement.hasAttribute('data-preview')")
    submit = form.get_by_role("button", name="Проверить форму")
    submit.click()
    expect(form.locator("output")).to_have_attribute("data-state", "invalid")
    form.locator("#contact").fill(FAKE_CONTACT)
    submit.click()
    expect(form.locator("output")).to_have_attribute("data-state", "consent")
    form.locator("#lead-consent").check()
    submit.click()
    expect(form.locator("output")).to_contain_text("заявка не отправляется")
    expect(page.locator(".lead-confirmation")).to_be_hidden()
    page.get_by_role("button", name="Настройки cookie").click()
    page.locator("#privacy-choice [data-choice=yes]").click()
    assert page.evaluate("typeof window.ym === 'undefined'")
    assert {method for method, *_ in trace["requests"]} == {"GET"}
    assert not trace["errors"] and not trace["blocked"], trace
    ctx.close()
    print(
        f"Копия {width} пикселей: проверка контакта и согласия, 0 POST и 0 запросов Метрики",
        flush=True,
    )


def check_release(browser, root, evidence, gmail):
    ctx, page, trace = intercepted_page(
        browser, root, gmail=gmail, reduced_motion="reduce"
    )
    load(page, CITY, directed=False)
    page.get_by_role("button", name="Настройки cookie").click()
    page.locator("#privacy-choice [data-choice=yes]").click()
    assert page.evaluate("typeof window.ym === 'function'")
    page.locator("#terms .quote").scroll_into_view_if_needed()
    page.wait_for_function("() => ym.a.some(event => event[2] === 'terms_view')")
    page.locator("#terms .fee a").click()
    form = page.locator("form.brief")
    form.locator("#contact").fill(FAKE_CONTACT)
    submit = form.get_by_role("button", name="Оставить заявку")
    submit.click()
    expect(form.locator("output")).to_have_attribute("data-state", "consent")
    assert not trace["forms"]
    form.locator("#lead-consent").check()
    submit.click()
    expect(form.locator("output")).to_have_attribute("data-state", "error")
    expect(form.locator("#contact")).to_have_value(FAKE_CONTACT)
    expect(page.locator(".lead-confirmation")).to_be_hidden()
    refused = trace["bridge"][0]
    assert refused["status"] == 502 and refused["mailCount"] == 0, refused
    assert refused["body"] == {"ok": False, "code": "unconfirmed"}, refused
    assert page.evaluate("!ym.a.some(event => event[2] === 'lead_success')")
    submit.click()
    expect(page.locator("#receipt-title")).to_be_focused()
    expect(page.locator(".lead-confirmation")).to_be_visible()
    goals = page.evaluate(
        "ym.a.filter(event => event[1] === 'reachGoal').map(event => Array.from(event).slice(2))"
    )
    assert sorted(goals, key=lambda goal: goal[0]) == sorted(
        [
            [name, {"page": CITY}]
            for name in ("terms_view", "lead_click", "lead_start", "lead_success")
        ],
        key=lambda goal: goal[0],
    )
    page.reload(wait_until="load")
    expect(page.locator(".lead-confirmation")).to_be_visible()
    page.locator(".lead-confirmation button").click()
    form.locator("#contact").fill(FAKE_CONTACT)
    form.locator("#lead-consent").check()
    submit.click()
    expect(page.locator(".lead-confirmation")).to_be_visible()
    assert page.evaluate("!ym.a.some(event => event[2] === 'lead_success')")
    sent = {
        "landingKey": form.get_attribute("data-lead-key"),
        "page": CITY,
        "contact": FAKE_CONTACT,
        "consent": True,
        "consentVersion": CONSENT,
    }
    assert sent["landingKey"] and trace["forms"] == [sent, sent]
    assert not trace["errors"] and not trace["blocked"], trace
    success = trace["bridge"][1]
    assert success["status"] == 200 and success["mailCount"] == 1, success
    assert success["page"] == CITY and success["body"] == {"ok": True}, success
    assert success["subject"] == "Новая заявка · Продвижение действующего сайта · Симферополь"
    sent.pop("contact")
    (evidence / "goals.json").write_text(
        json.dumps(
            {
                "sites_statuses": [refused["status"], success["status"]],
                "mail_stub_counts": [refused["mailCount"], success["mailCount"]],
                "mail_subject": success["subject"],
                "lead": sent,
                "goals": goals,
                "requests_on_duplicate": 0,
                "external_requests": 0,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    ctx.close()
    print(
        "Sites и doPost на заглушках: отказ 502, успех 200 с одним письмом, повтор без POST, четыре цели",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("release", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--gmail-chain", required=True, type=Path)
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(args=["--host-resolver-rules=MAP * ~NOTFOUND"])
        for width, height in ((1280, 900), (390, 844)):
            compare(
                browser, args.preview.resolve(), CITY, "copy", width, height, evidence
            )
            compare(
                browser,
                args.baseline.resolve(),
                SEO,
                "baseline",
                width,
                height,
                evidence,
            )
            check_preview(browser, args.preview.resolve(), width, height)
        fallbacks(browser, args.preview.resolve())
        with subprocess.Popen(
            ["node", str(args.gmail_chain.resolve()), str(args.release.resolve())],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            encoding="utf-8",
        ) as gmail:
            check_release(browser, args.release.resolve(), evidence, gmail)
            gmail.stdin.close()
            assert gmail.wait(timeout=10) == 0


if __name__ == "__main__":
    main()
