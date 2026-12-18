"""Проверка меню в локальной сборке. Запуск после установки Playwright и Chromium.

python qa/check_menu.py _site
"""

import argparse
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ORIGIN = "https://saitipoisk.ru"
CHECK_LAYOUT = """() => {
    const issues = [];
    if (document.documentElement.scrollWidth > innerWidth)
        issues.push("Горизонтальная прокрутка");
    const controls = document.querySelectorAll(
        'h1, .menu-button, .price-options button, .pick button, .brief input:not([type=hidden]), .brief button, .hero-copy .button'
    );
    for (const el of controls) {
        const r = el.getBoundingClientRect();
        if (!r.width || !r.height) continue;
        if (r.left < -1 || r.right > innerWidth + 1 || el.scrollWidth > el.clientWidth + 2)
            issues.push('За границей экрана или обрезано: ' + (el.innerText || el.id || el.className));
    }
    const tabs = [...document.querySelectorAll('.price-options button')];
    if (tabs.length && (tabs.length !== 3 || new Set(tabs.map(t => t.offsetTop)).size > 1))
        issues.push('Тарифы не помещаются в один ряд');
    return issues;
}"""
# .is_visible() недостаточно. Проверяем, какой элемент получит касание.
CHECK_MENU = """menu => {
    const links = Array.from(menu.querySelectorAll(':scope > a, .service-toggle, details[open] a'));
    const issues = [];
    for (let n=menu; n; n=n.parentElement) {
        if (+getComputedStyle(n).opacity < .99) issues.push('Прозрачный слой ' + n.tagName);
    }
    const bg = getComputedStyle(menu).backgroundColor;
    if (bg.startsWith('rgba(')) issues.push('Прозрачный фон ' + bg);
    for (const link of links) {
        const r = link.getBoundingClientRect();
        if (r.height < 44 || parseFloat(getComputedStyle(link).fontSize)<15)
            issues.push('Мелкая ссылка ' + link.innerText);
        for (const dx of [.1,.5,.9]) {
            const target = document.elementFromPoint(r.left + dx*r.width, r.top + .5*r.height);
            if (target?.closest('a, .service-toggle') !== link) issues.push('Перекрыта ссылка ' + link.innerText);
        }
    }
    return {issues, count:links.length};
}"""


def check(folder):
    pages = sorted(folder.rglob("index.html"))
    assert pages and (folder / "index.html").is_file(), "Нужна готовая сборка"

    def local(route):
        url = urlsplit(route.request.url)
        path = (folder / url.path.lstrip("/")).resolve()
        if path.is_dir():
            path = path / "index.html"
        if (
            url.hostname == "saitipoisk.ru"
            and path.is_relative_to(folder)
            and path.is_file()
            and route.request.method == "GET"
            and path.name != "metrika.js"
        ):
            route.fulfill(path=path)
        else:
            route.abort()

    with sync_playwright() as runtime:
        browser = runtime.chromium.launch()
        page = browser.new_page(is_mobile=True, has_touch=True, service_workers="block")
        page.route("**/*", local)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.set_default_timeout(5000)
        button = page.locator(".menu-button")
        menu = page.locator(".menu.open")
        toggle = page.locator(".service-toggle")
        options = page.locator(".service-options")
        desktop = browser.new_page(
            viewport={"width": 1280, "height": 850}, service_workers="block"
        )
        desktop.route("**/*", local)
        desktop.on("pageerror", lambda exc: errors.append(str(exc)))
        desktop.set_default_timeout(5000)
        page.emulate_media(reduced_motion="reduce")
        page.goto(ORIGIN + "/404.html")
        page.evaluate("document.fonts.ready")
        for width in (320, 390, 768, 820, 1280):
            page.set_viewport_size({"width": width, "height": 840})
            assert not page.evaluate(CHECK_LAYOUT), ("404", width)
            assert page.locator(".replay").is_hidden()
            assert page.locator(".absent").is_visible()
            assert page.locator(".glass .gap b").inner_text() == "404"
            for link in page.locator(".mast a, .actions a").all():
                box = link.bounding_box()
                assert (
                    box and box["x"] >= -1 and box["x"] + box["width"] <= width + 1
                ), ("404", width)
        page.emulate_media(reduced_motion="no-preference")
        assert not errors, errors
        signature_checked = False
        for file in pages:
            page.goto(
                ORIGIN
                + "/"
                + file.relative_to(folder).as_posix().removesuffix("index.html")
            )
            page.evaluate("document.fonts.ready")
            if not button.count():
                assert "raboty" in file.parts, file
                continue
            author = page.locator(".byline a[rel=author]")
            if not signature_checked and author.count():
                page.set_viewport_size({"width": 390, "height": 240})
                page.reload()
                page.evaluate("document.fonts.ready")
                assert author.get_attribute("data-fold") == "waiting", file
                author.scroll_into_view_if_needed()
                page.locator(".byline [data-fold=running] .panels").wait_for(
                    state="attached"
                )
                page.locator(".byline [data-fold]").wait_for(state="detached")
                assert author.inner_text() == "Сайт и поиск", file
                assert author.get_attribute("href") == "/o-studii/", file
                page.evaluate("window.scrollTo(0,0)")
                signature_checked = True
            desktop.goto(page.url)
            desktop.evaluate("document.fonts.ready")
            assert not desktop.locator(".back-top, .skip-film").count(), file
            desktop.evaluate(
                "window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})"
            )
            desktop.wait_for_function(
                "document.querySelector('body > header').getBoundingClientRect().bottom <= 0"
            )
            desktop.mouse.wheel(0, -85)
            desktop.wait_for_function(
                "document.querySelector('body > header').getBoundingClientRect().top === 0"
            )
            trigger = desktop.locator(".service-toggle")
            trigger.hover()
            trigger.click()
            desktop.locator(".service-options a").first.click(trial=True)
            desktop.keyboard.press("Escape")
            page.set_viewport_size({"width": 1280, "height": 850})
            assert page.locator(".mast .menu > *").count() == 5, file
            assert not options.is_visible(), file
            toggle.press("Enter")
            options.wait_for()
            page.keyboard.press("Tab")
            assert page.locator(".service-options a:focus").count(), file
            page.keyboard.press("Escape")
            assert not options.is_visible() and toggle.evaluate(
                "el => el.matches(':focus')"
            ), file
            toggle.click()
            for item in options.locator("a").all():
                item.click(trial=True)
            page.mouse.click(2, 2)
            assert not options.is_visible(), file
            for width, height in [
                (320, 700),
                (390, 844),
                (820, 1180),
                (760, 900),
                (1024, 768),
                (844, 390),
            ]:
                page.set_viewport_size({"width": width, "height": height})
                issues = page.evaluate(CHECK_LAYOUT)
                assert not issues, (file, width, issues)
                button.tap()
                menu.wait_for()
                assert not options.is_visible(), file
                if height > 450:
                    result = menu.evaluate(CHECK_MENU)
                    assert result["count"] == 5 and not result["issues"], (
                        file,
                        width,
                        result,
                    )
                toggle.tap()
                options.wait_for()
                if width > height and height < 450:
                    # На низком экране до нижней ссылки нужно прокрутить панель.
                    last = menu.locator("a").last
                    last.scroll_into_view_if_needed()
                    last.click(trial=True)
                else:
                    result = menu.evaluate(CHECK_MENU)
                    assert result["count"] == 8 and not result["issues"], (
                        file,
                        width,
                        result,
                    )
                if width == 390:
                    page.keyboard.press("Escape")
                    assert menu.is_visible() and not options.is_visible(), file
                    page.keyboard.press("Escape")
                else:
                    button.tap()
                menu.wait_for(state="hidden")
            assert not errors, (file, errors)
            print(file.relative_to(folder), flush=True)
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    check(parser.parse_args().folder.resolve())
