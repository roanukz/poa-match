"""Capture the pictures the page and the README show: three screenshots of the review screen, and the share card.

The screenshots are the real screen, not a drawing of it. This script loads src/page_template.html, the same styles and script
the public page runs, gives it three letters from data/practice as the main reader read them, and photographs the result at a
desktop width and at a phone width. Practice letters are used so that no letter in the page's own review is shown ahead of
time. Nothing here reads an answer key.

Usage: python src/shots.py, then python src/build_page.py, which embeds the screenshots in the page.
"""
import base64, csv, io, json, os, pathlib, re, tempfile
from PIL import Image
from playwright.sync_api import sync_playwright

D = "data/practice"; READER = "rapidocr"; OUT = "docs/screens"
# One letter for each thing the reader can say, in the order the review shows them.
EXAMPLES = [("mismatch", "L013"), ("unreadable", "L005"), ("match", "L004")]
# Viewport width and height, then the margin of page background kept around the screen. The letter box is 84% of the window's height, so a short
# window shows the top of the letter, where the name and ID number are. At the desktop width the window is then sized so the letter box is as tall as the panel beside it.
SIZES = {"": (1160, 480, 16), "-phone": (390, 330, 8)}
COLUMN = (330, 870)  # the share card keeps everything inside this center column, because some sites crop the card to a square
CARD = "docs/og-image"

def img_uri(k):
    """The same image the public page shows for a letter: 780px wide, JPEG."""
    im = Image.open(f"{D}/letters/{k}.png").convert("RGB"); im = im.resize((780, int(780 * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=68); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

def records():
    recs = {r["letter_id"]: r for r in csv.DictReader(open(f"{D}/file.csv"))}; run = json.load(open(f"{D}/run_{READER}.json"))["letters"]
    out = []
    for label, k in EXAMPLES:
        assert run[k]["label"] == label, f"{k} is {run[k]['label']} in the practice run, not {label}"
        out.append({"id": k, "img": img_uri(k), "file_name": recs[k]["consumer_name"], "file_id": recs[k]["id_number"], "read_name": run[k]["read_name"],
                    "read_id": run[k]["read_id"], "fields": run[k]["fields"], "label": label})
    return out

def launch(pw):
    """Playwright's own Chromium where it has one, and the installed Google Chrome where it doesn't (it ships none for macOS 13)."""
    try: return pw.chromium.launch()
    except Exception: return pw.chromium.launch(channel="chrome")

def webp(png, path):
    Image.open(io.BytesIO(png)).convert("RGB").save(path, "WEBP", quality=80, method=6)

def main():
    html = open("src/page_template.html").read().replace("__DATA__", "\x00")
    html = re.sub(r"__[A-Z_]+__", "", html).replace("\x00", json.dumps({"letters": records()}))  # every other slot stays empty: only the review screen is photographed
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        page_file = pathlib.Path(tmp) / "screen.html"; page_file.write_text(html); b = launch(pw)
        for suffix, (w, h, m) in SIZES.items():
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2, color_scheme="light"); pg.goto(page_file.as_uri())
            for i, (label, k) in enumerate(EXAMPLES):
                pg.set_viewport_size({"width": w, "height": h})
                pg.evaluate("i => { S.started = true; S.i = i; render(); document.querySelector('#review').style.marginBottom = '48px' }", i)  # the gap keeps the heading above out of the picture
                if not suffix: pg.set_viewport_size({"width": w, "height": max(380, round(pg.evaluate("document.querySelector('.panel').getBoundingClientRect().height") / 0.84))})
                r = pg.evaluate("() => { const b = document.querySelector('.rvgrid').getBoundingClientRect(); return {x: b.x + scrollX, y: b.y + scrollY, width: b.width, height: b.height} }")
                clip = {"x": r["x"] - m, "y": r["y"] - m, "width": r["width"] + 2 * m, "height": r["height"] + 2 * m}
                path = f"{OUT}/{label}{suffix}.webp"; webp(pg.screenshot(clip=clip, full_page=True), path)
                im = Image.open(path); print(path, im.size, os.path.getsize(path) // 1024, "KB")
            pg.close()
        if os.path.exists(CARD + ".svg"):
            pg = b.new_page(viewport={"width": 1200, "height": 627}, device_scale_factor=2); pg.goto(pathlib.Path(CARD + ".svg").resolve().as_uri())
            out = pg.evaluate("""([lo, hi]) => [...document.querySelectorAll('svg > *')].slice(1).map(e => { const b = e.getBoundingClientRect(); return [e.tagName, Math.round(b.left), Math.round(b.right), (e.textContent || '').trim().slice(0, 30)] }).filter(x => x[1] < lo || x[2] > hi)""", list(COLUMN))
            assert not out, f"share card elements outside the center column {COLUMN}: {out}"
            pg.screenshot(path=CARD + ".png"); print(CARD + ".png", Image.open(CARD + ".png").size, os.path.getsize(CARD + ".png") // 1024, "KB"); pg.close()
        b.close()

if __name__ == "__main__": main()
