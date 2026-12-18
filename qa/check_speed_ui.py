"""Проверки после оптимизации. Запросы к Метрике и почтовому обработчику не выходят в сеть."""

import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ORIGIN = "https://saitipoisk.ru"


def check(root):
    errors = []
    calls = []
    answers = [503, 200]

    def serve(route):
        req = route.request
        url = urlsplit(req.url)
        if url.hostname == "mc.yandex.ru" and url.path == "/metrika/tag.js":
            calls.append(url.query)
            route.fulfill(
                content_type="text/javascript", body="/* Проверяется очередь ym */"
            )
            return
        if req.method == "POST" and url.path == "/api/leads":
            status = answers.pop(0)
            route.fulfill(
                status=status,
                headers={"Access-Control-Allow-Origin": ORIGIN},
                json={"ok": status == 200},
            )
            return
        path = (root / url.path.lstrip("/")).resolve()
        if path.is_dir():
            path /= "index.html"
        if (
            req.method == "GET"
            and url.hostname == "saitipoisk.ru"
            and path.is_relative_to(root)
            and path.is_file()
        ):
            route.fulfill(path=path)
        else:
            errors.append(req.url)
            route.abort()

    with sync_playwright() as runtime:
        browser = runtime.chromium.launch()
        page = browser.new_page(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            device_scale_factor=2,
            service_workers="block",
        )
        page.route("**/*", serve)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.set_default_timeout(12000)
        for path in [
            "/",
            "/tri-mesyatsa/",
            "/sozdanie-sayta-s-seo/",
            "/seo-prodvizhenie/",
        ]:
            page.goto(ORIGIN + path)
            page.wait_for_function(
                'document.documentElement.classList.contains("directing")'
            )
            # Кнопка должна срабатывать и до окончания вступления.
            page.locator(".play-story").evaluate("el => el.click()")
            page.wait_for_function('document.querySelector(".journey.rolling")')
            page.locator(".pause-story").click()
            assert page.locator("html.paused").count()
            page.keyboard.press("Escape")
            assert not page.locator("html.playing").count()
            page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
            page.wait_for_function('!document.querySelector(".journey.rolling")')
            assert page.evaluate(
                'document.querySelector(".portrait img").naturalWidth>0'
            )
            assert not errors, (path, errors)
        assert calls == ["id=115167060"] * 4, calls
        page.goto(ORIGIN + "/#terms")
        page.wait_for_function('window.ym.a.some(a => a[2]==="terms_view")')
        page.locator(".header-cta").evaluate("el => el.click()")
        page.wait_for_url(ORIGIN + "/#request")
        field = page.locator("form.brief input[name=contact]")
        field.fill("test@example.invalid")
        button = page.locator("form.brief [type=submit]")
        button.click()
        page.wait_for_function(
            'document.querySelector("form.brief output").textContent.includes("недоступна")'
        )
        assert page.evaluate('window.ym.a.every(a => a[2]!=="lead_success")')
        button.click()
        page.wait_for_function('window.ym.a.some(a => a[2]==="lead_success")')
        queue = page.evaluate("window.ym.a.map(a => Array.from(a))")
        assert queue[0][1] == "init" and queue[0][2]["url"] == ORIGIN + "/#terms"
        assert all(row[0] == 115167060 for row in queue)
        assert sorted(row[2] for row in queue[1:]) == [
            "lead_click",
            "lead_start",
            "lead_success",
            "terms_view",
        ], queue
        assert not answers and "test@example.invalid" not in str(queue)
        if (root / "blog/index.html").exists():
            page.goto(ORIGIN + "/blog/")
            first = page.locator(".spot img")
            first.evaluate("el => el.decode()")
            assert first.evaluate("el => el.naturalWidth>0")
            assert page.locator('link[href*="/assets/theme-"]').count() == 1
            if page.locator(".teaser").count():
                image = page.locator(".teaser img").first
                image.scroll_into_view_if_needed()
                image.evaluate("el => el.decode()")
                assert image.evaluate("el => el.naturalWidth>0")
        assert not errors, errors
        print(
            "Проверены анимации, загрузка картинок и четыре цели без сетевых отправок"
        )
        browser.close()


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
