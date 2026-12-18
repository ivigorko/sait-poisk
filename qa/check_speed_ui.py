"""Проверки после оптимизации. Запросы к Метрике и почтовому обработчику не выходят в сеть."""

import base64
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ORIGIN = "https://saitipoisk.ru"


def check_price_header(browser, serve):
    """Проверяем пиксели после анимации. Геометрия элементов при сбое не меняется."""
    page = browser.new_page(viewport={"width": 1689, "height": 967})
    page.clock.set_fixed_time(datetime(2026, 12, 19, tzinfo=timezone.utc))
    page.route("**/*", serve)
    scripts = {}

    def delay(route):
        scripts[urlsplit(route.request.url).path] = route

    page.route("**/assets/company.js*", delay)
    page.route("**/winter/holiday.js*", delay)
    page.goto(ORIGIN + "/ceny/", wait_until="commit")
    page.locator(".ledger").wait_for()
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(650)
    serve(scripts["/assets/company.js"])
    page.locator(".pick").wait_for()
    # Декор может загрузиться позже первого кадра с ценами.
    page.wait_for_timeout(800)
    winter = scripts.get("/winter/holiday.js")
    if winter:
        serve(winter)
    page.wait_for_load_state("load")
    if winter:
        page.locator("header .ny-lights").wait_for(state="attached")
    page.wait_for_timeout(3000)
    png = base64.b64encode(page.screenshot()).decode("ascii")
    dark = page.evaluate(
        """async png => {
            const image = new Image();
            image.src = 'data:image/png;base64,' + png;
            await image.decode();
            const y = Math.ceil(document.querySelector('header').getBoundingClientRect().bottom);
            const canvas = document.createElement('canvas');
            canvas.width = image.width;
            canvas.height = 14;
            const ctx = canvas.getContext('2d');
            ctx.drawImage(image, 0, -y - 1);
            const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
            let count = 0;
            for (let i = 0; i < pixels.length; i += 4) {
                if (Math.max(pixels[i], pixels[i+1], pixels[i+2]) < 60) count++;
            }
            return count;
        }""",
        png,
    )
    assert dark < 50, f"Стоимость. Под шапкой осталось {dark} тёмных пикселей"
    page.close()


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
            payload = req.post_data_json
            assert payload["consent"] is True
            assert payload["consentVersion"] == page.locator(
                "#lead-consent"
            ).get_attribute("value")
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
        check_price_header(browser, serve)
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
        page.goto(ORIGIN + "/")
        page.locator('#privacy-choice [data-choice="no"]').click()
        page.reload()
        assert not calls and not page.evaluate("window.ym")
        page.locator("footer [data-privacy-settings]").click()
        page.locator('#privacy-choice [data-choice="yes"]').click()
        page.wait_for_function("window.ym && window.ym.a.length")
        page.wait_for_load_state("networkidle")
        assert calls == ["id=115167060"]
        calls.clear()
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
        page.locator('#lead-consent[aria-invalid="true"]').wait_for()
        assert answers == [503, 200]
        page.locator("#lead-consent").check()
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
        assert not page.locator("#lead-consent").is_checked()
        page.evaluate("document.cookie = '_ym_uid=demo; path=/'")
        page.locator("footer [data-privacy-settings]").click()
        with page.expect_navigation():
            page.locator('#privacy-choice [data-choice="no"]').click()
        assert not page.evaluate("window.ym")
        assert "_ym_uid=" not in page.evaluate("document.cookie")
        assert calls == ["id=115167060"] * 5
        page.goto(ORIGIN + "/cookies.html")
        assert "отказались" in page.locator("[data-analytics-status]").inner_text()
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
        assert calls == ["id=115167060"] * 5
        assert not errors, errors
        print(
            "Проверены анимации, загрузка картинок и четыре цели без сетевых отправок"
        )
        browser.close()


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
