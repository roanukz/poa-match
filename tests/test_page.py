"""Browser test: the page loads with the network blocked, flags must be answered before a decision unlocks, and a full review reaches the summary."""
import pathlib
from playwright.sync_api import sync_playwright

def run(shots=None):
    url = pathlib.Path("docs/index.html").resolve().as_uri(); ext, errs = [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 900})
        def h(route):
            u = route.request.url
            if u.startswith("file:") or u.startswith("data:"): route.continue_()
            else: ext.append(u); route.abort()
        pg.route("**/*", h); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url)
        if shots: pg.screenshot(path=f"{shots}/top.png")
        pg.click("#start"); n = pg.evaluate("LET.length"); seen = set()
        for i in range(n):
            flags = pg.locator(".flag").count(); label = pg.evaluate("LET[S.i].label")
            if flags:
                assert pg.locator(".go.approve").is_disabled() and pg.locator(".go.reject").is_disabled(), "decision unlocked before flags were answered"
                for k in range(flags): pg.locator(".flag").nth(k).locator(".ans").nth(1).click()
                assert not pg.locator(".go.reject").is_disabled()
                if shots and label not in seen:
                    pg.locator("#review").scroll_into_view_if_needed(); pg.screenshot(path=f"{shots}/review_{label}.png")
                seen.add(label); pg.click(".go.reject")
            else:
                assert not pg.locator(".go.approve").is_disabled(); pg.click(".go.approve")
        assert pg.locator("#yours").count() == 1, "summary not reached"
        if shots: pg.locator("#yours").scroll_into_view_if_needed(); pg.screenshot(path=f"{shots}/summary.png")
        assert pg.locator("button", has_text="Approve all").count() == 0
        b.close()
    assert not ext, f"page made network requests: {ext}"
    assert not errs, f"page errors: {errs}"
    return n

def test_page(): assert run() >= 10

if __name__ == "__main__":
    print("review letters walked:", run("shots"), "| no network requests, no page errors")
