"""Проверка закрепления примера и контрастных ссылок на локальной сборке."""

import argparse
import json
from pathlib import Path

from check_menu import CHECK_LAYOUT
from check_simferopol import CITY, intercepted_page, load, scroll_to
from playwright.sync_api import expect, sync_playwright

VIEWPORTS = ((1920, 846), (1280, 900), (390, 844), (320, 640))
MIN_MOTION_HEIGHT = 450
WHITE = "rgb(255, 255, 255)"
PEACH = "rgb(255, 192, 166)"
LAYOUT = """() => {
    const example = document.querySelector('#example-kitchen');
    const scene = example.querySelector('.scene');
    const story = example.querySelector('.story');
    const pixels = (element) => {
        const {top, left, right, bottom, height} = element.getBoundingClientRect();
        return {top, left, right, bottom, height};
    };
    const header = document.querySelector('body > header');
    const styles = getComputedStyle(scene);
    return {
        y: scrollY, viewport: innerHeight, position: styles.position,
        inset: parseFloat(styles.top) || 0,
        headerHeight: header.offsetHeight, headerBottom: header.getBoundingClientRect().bottom,
        example: pixels(example), scene: pixels(scene), story: pixels(story),
        query: pixels(scene.querySelector('.query')), outcome: pixels(scene.querySelector('.outcome')),
        photoY: Number(window.gsap?.getProperty(scene.querySelector('img'), 'yPercent') || 0),
    };
}"""
PHOTO_READY = """() => {
    const photo = document.querySelector('#example-kitchen .scene img');
    if (!photo.complete || !photo.naturalWidth) return false;
    if (!document.documentElement.classList.contains('directing')) return true;
    const timeline = ScrollTrigger.getAll().find(entry =>
        entry.trigger?.id === 'examples' && entry.animation.getChildren()
            .some(animation => animation.targets().includes(photo))
    );
    return timeline && Math.abs(timeline.progress - timeline.animation.progress()) < .015;
}"""


def check_scene(page, width, height, evidence=None):
    baseline = page.evaluate(LAYOUT)
    start = baseline["y"] + baseline["example"]["top"]
    end = baseline["y"] + baseline["example"]["bottom"]
    inset = baseline["inset"]
    sticky = width > 760 and height >= MIN_MOTION_HEIGHT
    assert baseline["position"] == ("sticky" if sticky else "relative"), baseline

    if sticky:
        anchor = start - inset
        release = end - inset - baseline["scene"]["height"]
        assert release - anchor > 120, baseline
        points = {
            "approach": anchor - 55,
            "start": anchor + 32,
            "middle": (anchor + release) / 2,
            "end": release + 55,
        }
    else:
        points = {"start": start - 150, "middle": start + 140, "end": end - 115}

    samples = {}
    for label, y in points.items():
        scroll_to(page, round(y))
        page.wait_for_function(PHOTO_READY)
        samples[label] = page.evaluate(LAYOUT)
        if evidence and (width > 760 or label == "start") and label != "approach":
            page.screenshot(path=evidence / f"kitchen-{width}-{height}-{label}.jpg", quality=85)

    if sticky:
        before = samples["approach"]
        assert abs(before["scene"]["top"] - before["example"]["top"]) < 2, before
        assert before["scene"]["top"] > inset + 45, before
        for label in ("start", "middle"):
            marker = samples[label]
            assert abs(marker["scene"]["top"] - inset) < 2, marker
            assert marker["scene"]["top"] >= marker["headerHeight"] + 14, marker
            assert marker["scene"]["bottom"] <= marker["viewport"] - 14, marker
            assert marker["query"]["bottom"] < marker["outcome"]["top"], marker
        assert samples["start"]["story"]["top"] - samples["middle"]["story"]["top"] > 45
        after = samples["end"]
        assert abs(after["scene"]["bottom"] - after["example"]["bottom"]) < 2, after
        assert after["scene"]["top"] < inset - 45, after
        scroll_to(page, round(points["middle"] - 20))
        page.wait_for_function("() => !document.querySelector('body > header').classList.contains('away')")
        returning = page.evaluate(LAYOUT)
        assert abs(returning["scene"]["top"] - inset) < 2, returning
        assert returning["scene"]["top"] >= returning["headerBottom"] + 14, returning
        samples["return"] = returning
    else:
        document_tops = [sample["y"] + sample["scene"]["top"] for sample in samples.values()]
        assert max(document_tops) - min(document_tops) < 2, samples

    for sample in samples.values():
        if width > 760:
            assert sample["scene"]["right"] < sample["story"]["left"], sample
        else:
            assert sample["story"]["top"] >= sample["scene"]["bottom"], sample
    if height >= MIN_MOTION_HEIGHT:
        assert abs(samples["start"]["photoY"] - samples["middle"]["photoY"]) > 0.2, samples
    return samples


def check_links(page, can_hover):
    quote_start = page.locator(".quote").evaluate(
        "(el) => Math.round(el.getBoundingClientRect().top + scrollY - innerHeight * .3)"
    )
    scroll_to(page, quote_start)
    page.wait_for_function("""() => {
        const quote = document.querySelector('.quote');
        const reveal = ScrollTrigger.getAll().find(entry => entry.trigger === quote);
        return reveal && reveal.animation.progress() > .99;
    }""")
    pairs = (
        (page.locator(".quote-copy .region-card-link"), page.locator(".quote .fee a")),
        (page.locator(".bill-links .text-link").first, page.locator(".bill-links .button").first),
        (page.locator(".bill-links .text-link").last, page.locator(".bill-links .button").last),
    )
    readings = []
    for link, previous in pairs:
        page.mouse.move(3, 3)
        link.scroll_into_view_if_needed()
        assert link.evaluate("""(el) =>
            [...document.styleSheets].flatMap(sheet => [...sheet.cssRules]).some(rule =>
                rule.selectorText?.includes(':any-link') &&
                el.matches(rule.selectorText) && ['#fff', 'white', 'rgb(255, 255, 255)'].includes(rule.style.color)
            )""")
        expect(link).to_have_css("color", WHITE)
        if can_hover:
            link.hover()
            expect(link).to_have_css("color", PEACH)
            page.mouse.move(3, 3)
            expect(link).to_have_css("color", WHITE)
        previous.focus()
        page.keyboard.press("Tab")
        expect(link).to_be_focused()
        assert link.evaluate("(el) => el.matches(':focus-visible')")
        expect(link).to_have_css("outline-width", "2px")
        expect(link).to_have_css("outline-style", "solid")
        expect(link).to_have_css("outline-color", PEACH)
        readings.append({"path": link.get_attribute("href"), "normal": WHITE, "keyboard": PEACH,
                         "hover": PEACH if can_hover else None})
    return readings


def run(browser, root, width, height, evidence=None):
    mobile = width <= 760
    ctx, page, trace = intercepted_page(
        browser, root, width, height, has_touch=mobile, is_mobile=mobile
    )
    try:
        load(page, CITY, directed=height >= MIN_MOTION_HEIGHT)
        motion = check_scene(page, width, height, evidence)
        if evidence:
            links = check_links(page, can_hover=not mobile)
            expect(page.locator("form.brief")).to_have_count(1)
            expect(page.locator("footer")).to_have_count(1)
            if width == 1920:
                page.screenshot(path=evidence / "price-keyboard-focus.jpg", quality=85)
            scroll_to(page, 0)
            assert not page.evaluate(CHECK_LAYOUT)
        else:
            links = []
        assert not trace["errors"] and not trace["blocked"], trace
        assert not trace["forms"] and not trace["counter"], trace
        return {"motion": motion, "links": links}
    finally:
        ctx.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    root = args.preview.resolve()
    results = {}
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(args=["--host-resolver-rules=MAP * ~NOTFOUND"])
        for width, height in (*VIEWPORTS, (1280, 500), (1280, 400)):
            label = f"{width}x{height}"
            results[label] = run(
                browser, root, width, height, evidence if (width, height) in VIEWPORTS else None
            )
            print(f"{label} проверено", flush=True)
        browser.close()
    (evidence / "motion-and-links.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
