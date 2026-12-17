"""Browser test: the page loads with the network blocked, flags must be answered before a decision unlocks, and a full review reaches the summary."""
import pathlib
from playwright.sync_api import sync_playwright

def launch(pw):
    """Playwright's own Chromium where it has one, and the installed Google Chrome where it doesn't (it ships none for macOS 13)."""
    try: return pw.chromium.launch()
    except Exception: return pw.chromium.launch(channel="chrome")

def run(shots=None):
    url = pathlib.Path("docs/index.html").resolve().as_uri(); ext, errs = [], []
    with sync_playwright() as pw:
        b = launch(pw); pg = b.new_page(viewport={"width": 1280, "height": 900})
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

PROBE = """() => { const out = [];
  for (let i = 0; i < LET.length; i++) { S.started = true; S.i = i; render();
    const sc = document.querySelector('.panel .scroll'), chips = [...sc.querySelectorAll('.st')];
    out.push({over: sc.scrollWidth - sc.clientWidth, page: document.documentElement.scrollWidth - window.innerWidth,
              chips: chips.length, shown: chips.filter(c => getComputedStyle(c).display !== 'none').length}); }
  return out; }"""

def test_comparison_table_fits_a_phone():
    """Narrower than 520px the status chip column is hidden and no letter's comparison table scrolls sideways. From 520px up the chips show."""
    url = pathlib.Path("docs/index.html").resolve().as_uri()
    with sync_playwright() as pw:
        b = launch(pw)
        for width in (320, 360, 375, 414, 519, 520, 1280):
            pg = b.new_page(viewport={"width": width, "height": 800}); pg.goto(url)
            for r in pg.evaluate(PROBE):
                assert r["chips"] == 3, (width, r)
                assert r["shown"] == (0 if width < 520 else 3), (width, r)
                if width < 520: assert r["over"] <= 0 and r["page"] <= 0, (width, r)
            pg.close()
        b.close()

if __name__ == "__main__":
    print("review letters walked:", run("shots"), "| no network requests, no page errors")
