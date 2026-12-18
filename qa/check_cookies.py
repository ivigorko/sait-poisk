"""Проверка баннера в готовой сборке без обращений к внешним сервисам."""

import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ORIGIN = "https://saitipoisk.ru"
SIZES = [(1366, 768), (1689, 967), (820, 1180), (390, 844), (320, 640)]
CHECK = """(panel, initial) => {
    const rect = panel.getBoundingClientRect();
    const problems = [];
    const position = getComputedStyle(panel).position;
    if (position !== (initial ? 'fixed' : 'static')) problems.push('Положение плашки');
    if (rect.left < -1 || rect.right > innerWidth + 1 ||
        rect.top < -1 || rect.bottom > innerHeight + 1 ||
        document.documentElement.scrollWidth > innerWidth) problems.push('Выход за границы');
    if (initial) {
        const mobile = innerWidth <= 760;
        if (rect.width > (mobile ? 370 : 280) || rect.height > (mobile ? 70 : 132))
            problems.push('Плашка слишком велика');
        if (innerHeight - rect.bottom > 85) problems.push('Плашка далеко от нижнего края');
    }
    const controls = panel.querySelectorAll('a, button');
    if (controls.length !== 3) problems.push('Нет ссылки или кнопок');
    for (const control of controls) {
        const r = control.getBoundingClientRect();
        if (control.matches('button') && r.height < 44) problems.push('Мелкая кнопка');
        for (const x of [.15,.5,.85]) {
            const hit = document.elementFromPoint(r.left + x*r.width, r.top + r.height/2);
            if (!control.contains(hit)) problems.push('Недоступно: ' + control.innerText);
        }
    }
    for (const el of document.querySelectorAll(
        'header, main a, main button, main input, main form, .search-sample, h1, h2, main p, ' +
        'main li, main strong, main h3, main h4, main td, main th, main dt, main dd, ' +
        'main label, main summary, main time, main figcaption, main blockquote, main pre, ' +
        'main [role=button], main textarea, main select, .byline, .cue > span, .rate, .sum, footer a, footer button'
    )) {
        if (panel.contains(el) || getComputedStyle(el).visibility === 'hidden') continue;
        const r = el.getBoundingClientRect();
        if (Math.min(r.bottom,rect.bottom) > Math.max(r.top,rect.top) + 1 &&
            Math.min(r.right,rect.right) > Math.max(r.left,rect.left) + 1)
            problems.push('Перекрытие: ' + el.tagName + ' ' + el.className);
    }
    return problems;
}"""


def check(root):
    pages = sorted(root.rglob("*.html"))
    assert (root / "index.html") in pages
    errors = []

    def serve(route):
        url = urlsplit(route.request.url)
        path = (root / url.path.lstrip("/")).resolve()
        if path.is_dir():
            path /= "index.html"
        if (
            url.hostname == "saitipoisk.ru"
            and path.is_relative_to(root)
            and path.is_file()
            and route.request.method == "GET"
        ):
            route.fulfill(path=path)
        else:
            errors.append(route.request.url)
            route.abort()

    with sync_playwright() as runtime:
        browser = runtime.chromium.launch()
        for width, height in SIZES:
            page = browser.new_page(
                viewport={"width": width, "height": height},
                is_mobile=width <= 1024,
                has_touch=width <= 1024,
                service_workers="block",
            )
            page.route("**/*", serve)
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.set_default_timeout(8000)
            panel = page.locator("#privacy-choice")
            for file in pages:
                path = "/" + file.relative_to(root).as_posix().removesuffix(
                    "index.html"
                )
                case = (path, width)
                page.goto(ORIGIN + path)
                page.evaluate("document.fonts.ready")
                assert panel.count() == 1, case
                assert panel.locator("a").get_attribute("href") == "/cookies.html", case
                if page.locator('meta[name=robots][content*="noindex"]').count():
                    assert panel.is_hidden(), case
                else:
                    if path == "/" or (path == "/ceny/" and width == 1366):
                        page.wait_for_timeout(1750)
                        assert panel.is_visible(), case
                    elif page.locator(".journey").count():
                        page.wait_for_timeout(1950)
                    if panel.is_visible():
                        issues = panel.evaluate(CHECK, True)
                        assert not issues, (case, issues)
                    else:
                        assert panel.get_attribute("data-side") == "busy", case
                    if path == "/" and width == 820:
                        assert page.locator(".play-story").evaluate(
                            "el => el.getBoundingClientRect().bottom <= innerHeight + 1"
                        ), case
                    toggle = page.locator(".menu-button")
                    if toggle.is_visible():
                        toggle.click()
                        page.locator(".menu.open").wait_for()
                        assert panel.is_hidden(), case
                        toggle.click()
                    for target in (
                        "innerHeight/2",
                        "(document.documentElement.scrollHeight-innerHeight)/2",
                    ):
                        page.evaluate(
                            "scrollTo({top:" + target + ",behavior:'instant'})"
                        )
                        page.wait_for_timeout(400)
                        if panel.is_visible():
                            issues = panel.evaluate(CHECK, True)
                            assert not issues, (case, issues, target)
                settings = page.locator("footer [data-privacy-settings]")
                settings.click()
                panel.wait_for()
                page.wait_for_timeout(320)
                issues = panel.evaluate(CHECK, False)
                assert not issues, (case, issues)
                page.keyboard.press("Escape")
                assert settings.evaluate("el => el === document.activeElement"), case
                assert not errors, (case, errors)
            page.close()
            print(f"{width}×{height} — проверено страниц: {len(pages)}", flush=True)
        browser.close()


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
