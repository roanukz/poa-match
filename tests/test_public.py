"""What the public page promises a reader: it reads in two minutes, its screenshots are the real files, every reader has its cost and accuracy, and a share card names the author."""
import base64, glob, json, pathlib, re, struct, subprocess
from playwright.sync_api import sync_playwright
from test_page import launch

PAGE = pathlib.Path("docs/index.html")
# Two minutes at 238 words a minute, the average for adults reading English nonfiction silently
# (Brysbaert, 2019, "How many words do we read per minute?", Journal of Memory and Language 109).
TWO_MINUTES = 2 * 238

def looks(width, js):
    with sync_playwright() as pw:
        b = launch(pw); pg = b.new_page(viewport={"width": width, "height": 900}); pg.goto(PAGE.resolve().as_uri()); out = pg.evaluate(js); b.close()
    return out

def test_reads_in_two_minutes():
    """Everything on screen before the optional review starts, table cells and captions included, with the folded sections left folded."""
    for width in (1280, 375):
        words = [w for w in looks(width, "document.querySelector('main').innerText").split() if re.search(r"[A-Za-z0-9]", w)]
        assert len(words) <= TWO_MINUTES, (width, len(words))

def test_screenshots_are_the_files_and_fit_the_screen():
    html = PAGE.read_text(); files = sorted(glob.glob("docs/screens/*.webp"))
    assert len(files) == 6
    for f in files: assert base64.b64encode(open(f, "rb").read()).decode() in html, f"{f} is not the picture the page embeds: run src/shots.py, then src/build_page.py"
    for width, natural in ((1280, 2224), (375, 732)):  # a phone gets the picture taken at a phone's width
        got = looks(width, "[...document.querySelectorAll('figure.shot img')].map(i => [i.naturalWidth, i.alt.length, i.getBoundingClientRect().width, document.documentElement.scrollWidth - innerWidth])")
        assert len(got) == 3, got
        for nat, alt, shown, over in got: assert nat == natural and alt > 80 and shown <= width and over <= 0, (width, got)

def test_every_reader_has_its_cost_and_accuracy():
    runs = glob.glob("data/test/run_*.json")
    for width in (1280, 375):
        rows = looks(width, "[...document.querySelectorAll('table.rd tbody tr')].map(r => [...r.cells].map(c => c.textContent.trim())).concat([[document.documentElement.scrollWidth - innerWidth]])")
        assert rows.pop() == [0] or rows == [], (width, "the page scrolls sideways")
        assert len(rows) == len(runs) == 6
        for name, flagged, passed, clean, unread, cost, bars in rows:
            assert int(flagged) + int(passed) + int(clean) + int(unread) == 50, name  # every letter is in exactly one column
            assert passed == "0" and re.fullmatch(r"\$\d+(\.\d\d)?", cost) and bars in "01234", name
    costs = {r[0]: float(r[5][1:]) for r in rows}
    for path in runs:  # the cost shown is the price of the tokens the run recorded
        e = pathlib.Path(path).stem[4:]; r = json.load(open(path))
        if "input_tokens" not in r: continue
        p = json.load(open("eval/prices.json"))[e]; per_thousand = (r["input_tokens"] * p["input_per_million"] + r["output_tokens"] * p["output_per_million"]) / 1e6 / len(r["letters"]) * 1000
        name = "Claude " + e.split("-")[1].title() + " " + ".".join(e.split("-")[2:])
        assert abs(costs[name] - per_thousand) < 0.005, (name, costs[name], per_thousand)

def test_share_card_and_author():
    svg = open("docs/og-image.svg").read(); png = open("docs/og-image.png", "rb").read()
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", png[16:24]) == (2400, 1254)
    assert not re.search(r"href|url\(|@import|<image|<script", svg) and svg.count("http") == 1, "the card must not reference anything outside itself"  # the one http is the SVG namespace
    for x, w in re.findall(r'<rect x="([\d.]+)"[^>]*? width="([\d.]+)"', svg): assert 330 <= float(x) and float(x) + float(w) <= 870, (x, w)
    for x1, x2 in re.findall(r'<line x1="([\d.]+)"[^>]*? x2="([\d.]+)"', svg): assert 330 <= float(x1) and float(x2) <= 870, (x1, x2)
    head = PAGE.read_text().split("</head>")[0]
    for tag in ('name="author" content="Roanuk Zaman"', 'property="article:author" content="Roanuk Zaman"', 'property="og:title"', 'property="og:description"', 'name="description"',
                'property="og:image" content="https://roanukz.github.io/poa-match/og-image.png"', 'property="og:image:width" content="2400"', 'property="og:image:height" content="1254"',
                'property="og:image:alt"', 'property="og:url" content="https://roanukz.github.io/poa-match/"', 'name="twitter:card" content="summary_large_image"'):
        assert tag in head, tag

def test_license_names_the_author():
    text = open("LICENSE").read(); assert text.startswith("MIT License") and "Copyright (c) 2026 Roanuk Zaman" in text

DASHES = "[" + chr(0x2013) + chr(0x2014) + "]"  # built from their numbers so this file holds neither

def test_no_long_dashes_in_any_tracked_text_file():
    names = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.split("\n")
    for n in names:
        if n.endswith((".md", ".py", ".html", ".yaml", ".json", ".svg", ".csv", ".txt")) or n in ("LICENSE", ".gitignore"):
            assert not re.search(DASHES, open(n, encoding="utf-8").read()), n

def test_recommendation_is_where_a_scan_finds_it():
    """Three recommendations, each led by a bolded line, under the results and above the first screenshot. The prices in it are the table's."""
    got = looks(1280, "({leads: [...document.querySelectorAll('#recommend li > b:first-child')].map(b => b.textContent), text: document.querySelector('#recommend').innerText, "
                      "facts: document.querySelector('.facts').getBoundingClientRect().top, rec: document.querySelector('#recommend').getBoundingClientRect().top, shot: document.querySelector('figure.shot').getBoundingClientRect().top, "
                      "costs: [...document.querySelectorAll('table.rd tbody tr')].map(r => r.cells[5].textContent).filter(c => c !== '$0')})")
    assert len(got["leads"]) == 3 and got["facts"] < got["rec"] < got["shot"], got
    assert got["costs"][0] in got["text"] and got["costs"][-1] in got["text"], got  # cheapest and most expensive, as the table orders them
