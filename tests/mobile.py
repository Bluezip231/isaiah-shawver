"""Smoke-test the static portfolio in isolated mobile layouts."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(browser, base, width):
    page = browser.new_page(
        viewport={"width": width, "height": 800}, is_mobile=True,
        has_touch=True, reduced_motion="reduce", service_workers="block"
    )
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
    loc = page.locator

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), page.url

    for path in sorted(ROOT.glob("*.html")):
        name = path.name
        page.goto(base + name)
        page.evaluate("document.fonts.ready.then(() => true)")
        expect(loc("h1").first).to_be_visible()
        fits()
        if name == "hint-harbor.html":
            loc("#topic").fill("Sharing a pizza")
            loc('#builder [type="submit"]').tap()
            expect(loc("#prompt")).to_be_visible()
            assert "Sharing a pizza" in loc("#prompt").input_value()
            fits()
            continue
        if name == "404.html":
            expect(loc("a")).to_be_visible()
            continue
        if width <= 580:
            menu = loc(".mobile-toggle")
            expect(loc("#links")).to_be_hidden()
            menu.tap()
            expect(menu).to_have_attribute("aria-expanded", "true")
            expect(loc("#links a").first).to_be_visible()
            fits()
            page.keyboard.press("Escape")
            expect(loc("#links")).to_be_hidden()
            expect(menu).to_be_focused()
        else:
            expect(loc("#links")).to_be_visible()

        if name == "index.html":
            expect(loc(".project").first).to_be_visible()
            for mode in ("list", "grid"):
                control = loc(f'[data-mode="{mode}"]')
                control.tap()
                expect(control).to_have_attribute("aria-pressed", "true")
                assert loc(".projects").evaluate("(e) => e.classList.contains('list')") == (mode == "list")
                fits()
            loc(".expand").tap()
            expect(loc("#illustration")).to_be_visible()
            loc(".exit").tap()
            expect(loc("#illustration")).to_be_hidden()
            city = loc('.launch[href="virtual-huntington.html"]')
            expect(city).to_be_visible()
            city.tap()
            expect(page).to_have_url(base + "virtual-huntington.html")
            continue
        if name != "web-design.html":
            choices = loc(".sample button")
            assert choices.count() >= 2, name
            for i in range(choices.count()):
                choice = choices.nth(i)
                choice.tap()
                expect(choice).to_have_attribute("aria-pressed", "true")
                title = loc(f"#choice{i}").evaluate("t => t.content.querySelector('h3').textContent")
                expect(loc(".response h3")).to_have_text(title)
                fits()
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    handler = partial(Quiet, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            for engine in ("chromium", "webkit"):
                channel = os.getenv("CHROME_CHANNEL") if engine == "chromium" else None
                browser = getattr(pw, engine).launch(channel=channel)
                for width in (320, 390, 768):
                    check(browser, f"http://127.0.0.1:{server.server_port}/", width)
                    print(engine, width, "passed", flush=True)
                browser.close()
        finally:
            server.shutdown()
