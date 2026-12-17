"""Build the single static page from the recorded runs. The page makes no network requests."""
import json, csv, base64, io, glob, os, sys, re
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score
D = "data/test"; PRIMARY = "rapidocr"
key = json.load(open(f"{D}/key.json"))["letters"]; recs = {r["letter_id"]: r for r in csv.DictReader(open(f"{D}/file.csv"))}
NAMES = {"rapidocr": "RapidOCR (free, runs locally)", "tesseract": "Tesseract, default settings (free, runs locally)"}
SHORT = {"rapidocr": "RapidOCR, free (main reader)", "tesseract": "Tesseract, free"}
found = [os.path.basename(p)[4:-5] for p in glob.glob(f"{D}/run_*.json")]; runs = {e: json.load(open(f"{D}/run_{e}.json")) for e in found}
PRICES = json.load(open("eval/prices.json"))
def per_thousand(e):
    """API cost of reading 1,000 letters, from the tokens the run recorded and the prices in eval/prices.json. The local readers make no API call."""
    r = runs[e]
    if e in NAMES: return 0.0
    pr = PRICES[e]; return (r["input_tokens"] * pr["input_per_million"] + r["output_tokens"] * pr["output_per_million"]) / 1e6 / len(r["letters"]) * 1000
engines = sorted(found, key=lambda e: (e != PRIMARY, e not in NAMES, per_thousand(e), e))  # the main reader, the other free reader, then the Claude models from cheapest up
scores = {e: score(D, e) for e in engines}
P = runs[PRIMARY]["letters"]; sp = scores[PRIMARY]
WHAT = {"wrong_digit": "Planted: one digit of the ID number is wrong", "wrong_digit_poor_scan": "Planted: one digit is wrong, on a poor scan",
        "swapped": "Planted: two digits are swapped", "last_name": "Planted: a different last name", "other_consumer": "Planted: another consumer's letter",
        "poor_scan": "Clean, but a poor scan", "caps": "Clean: name in capitals", "middle_initial": "Clean: a middle initial added",
        "last_first": "Clean: last name written first", "id_spacing": "Clean: ID number written with spaces", None: "Clean"}
def first(pred, n=1): return [k for k in sorted(key) if pred(k)][:n]
sel = []
for t in ("wrong_digit", "wrong_digit_poor_scan", "swapped", "last_name", "other_consumer"): sel += first(lambda k: key[k]["type"] == t)
sel += [k for k in sorted(key) if key[k]["kind"] == "planted" and P[k]["label"] == "match" and k not in sel]
sel += first(lambda k: key[k]["kind"] != "planted" and P[k]["label"] == "mismatch")
sel += first(lambda k: key[k]["kind"] == "poor_scan", 2) + first(lambda k: key[k]["type"] == "last_first") + first(lambda k: key[k]["type"] == "middle_initial")
sel += first(lambda k: key[k]["kind"] == "clean" and P[k]["label"] == "match", 3)
sel = sorted(dict.fromkeys(sel), key=lambda k: ({"mismatch": 0, "unreadable": 1, "match": 2}[P[k]["label"]], k))
def img_uri(k):
    im = Image.open(f"{D}/letters/{k}.png").convert("RGB"); im = im.resize((780, int(780 * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=68); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
letters = [{"id": k, "img": img_uri(k), "file_name": recs[k]["consumer_name"], "file_id": recs[k]["id_number"], "read_name": P[k]["read_name"], "read_id": P[k]["read_id"],
            "fields": P[k]["fields"], "label": P[k]["label"], "truth": {"planted": key[k]["kind"] == "planted", "what": WHAT[key[k]["type"]]}} for k in sel]
def bars_met(s): return sum([len(s["planted_match"]) == 0, s["planted_mismatch"] >= 8, len(s["clean_mismatch"]) <= 4, len(s["clean_unreadable"]) <= 8])
def pretty(e):
    m = re.match(r"claude-([a-z]+)-(\d+)-(\d+)", e)
    return NAMES.get(e) or (f"Claude {m.group(1).title()} {m.group(2)}.{m.group(3)} (API)" if m else e)
def short(e): return SHORT.get(e) or pretty(e).replace(" (API)", "")
def cost(e): c = runs[e].get("cost_per_letter"); return "$0" if c is None and e in NAMES else ("not recorded" if c is None else f"${c:.4f}")
def money(e): return "$0" if e in NAMES else f"${per_thousand(e):.2f}"
def row(e):
    s = scores[e]; bad = " class='n badc'" if s["planted_match"] else " class='n'"
    return (f"<tr><td>{pretty(e)}</td><td class='n'>{s['planted_mismatch']}</td><td class='n'>{s['planted_unreadable']}</td><td{bad}>{len(s['planted_match'])}</td>"
            f"<td class='n'>{len(s['clean_mismatch'])}</td><td class='n'>{len(s['clean_unreadable'])}</td><td class='n'>{s['clean_match']}</td><td class='n'>{s['seconds_per_letter']}</td><td class='n'>{cost(e)}</td><td class='n nw'>{bars_met(s)} of 4</td></tr>")

# The page's sentences are written for this record: 50 letters, six readers, four of them Claude models. If a run file changes any of it, stop here and fix the words.
NP = sum(v["kind"] == "planted" for v in key.values()); NC = len(key) - NP; api = [e for e in engines if e not in NAMES]
assert (NP, NC, len(engines), len(api)) == (10, 40, 6, 4), "the page says 10 planted and 40 clean letters, six readers and four Claude models"
assert all(not scores[e]["planted_match"] for e in engines), "the page says no reader passed a planted problem"
assert all(not scores[e]["clean_mismatch"] for e in engines), "the page says no reader wrongly flagged a clean letter"
assert len({(scores[e]["planted_mismatch"], scores[e]["clean_match"]) for e in api}) == 1 and scores[api[0]]["planted_mismatch"] == NP and scores[api[0]]["clean_match"] == NC, "the page says the four Claude models made the same calls"

# The cost and accuracy table: one row for each reader, and every row adds up to the 50 letters.
COLS = [f"Problems flagged, of {NP}", f"Problems passed, of {NP}", f"Clean letters matched, of {NC}", f"Couldn't read, of {NP + NC}", "Cost per 1,000 letters", "Bars met, of 4"]  # a letter the reader couldn't read goes to a person
def crow(e):
    s = scores[e]; unread = s["planted_unreadable"] + len(s["clean_unreadable"])
    vals = [s["planted_mismatch"], len(s["planted_match"]), s["clean_match"], unread, money(e), bars_met(s)]
    assert s["planted_mismatch"] + len(s["planted_match"]) + s["clean_match"] + unread == NP + NC, e
    return f"<tr><td>{short(e)}</td>" + "".join(f'<td class="n" data-l="{l}">{v}</td>' for l, v in zip(COLS, vals)) + "</tr>"
compare_html = "<thead><tr><th>Reader</th>" + "".join(f'<th class="n">{l}</th>' for l in COLS) + "</tr></thead><tbody>" + "".join(crow(e) for e in engines) + "</tbody>"

cheap, dear = min(api, key=per_thousand), max(api, key=per_thousand)  # the recommendation on the page names both prices
facts = [(f"0 of {NP}", "problem letters passed, by any reader"),
         (f"{sp['planted_mismatch']} of {NP}", "flagged by the free main reader. The bar was 8."),
         (f"{NP} of {NP}", "flagged by each of four Claude models"),
         (money(cheap), "per 1,000 letters, cheapest Claude model")]
facts_html = "".join(f"<div><b>{b}</b><span>{t}</span></div>" for b, t in facts)

# The bars, in the words of eval/prereg.yaml, for the main reader only. One sentence of it shows by the table, and the card is in the fold below it.
bars = [("Safety", "It passes 0 of the 10 planted problems as a match", len(sp["planted_match"]) == 0, f"{len(sp['planted_match'])} passed as a match"),
        ("Catch", "It labels at least 8 of the 10 planted problems a mismatch", sp["planted_mismatch"] >= 8, f"{sp['planted_mismatch']} labeled a mismatch, {sp['planted_unreadable']} sent to a person as unreadable"),
        ("False alarms", "It wrongly flags no more than 4 of the 40 clean letters", len(sp["clean_mismatch"]) <= 4, f"{len(sp['clean_mismatch'])} wrongly flagged"),
        ("Workload", "It sends no more than 8 of the 40 clean letters to a person as unreadable", len(sp["clean_unreadable"]) <= 8, f"{len(sp['clean_unreadable'])} sent as unreadable")]
bars_html = "".join(f"<li><span class='chip {'ok' if ok else 'bad'}'>{'Passed' if ok else 'Failed'}</span> <b>{n}.</b> {txt}. <span class='mute'>Result: {res}.</span></li>" for n, txt, ok, res in bars)
barline = (f"The free main reader met {bars_met(sp)} of 4: it flagged {sp['planted_mismatch']} problems, and the bar was 8." if sp["planted_mismatch"] < 8
           else f"The free main reader met {bars_met(sp)} of 4.")
TY = [("wrong_digit", "One digit wrong"), ("wrong_digit_poor_scan", "One digit wrong, poor scan"), ("swapped", "Two digits swapped"), ("last_name", "Different last name"), ("other_consumer", "Another consumer's letter"),
      ("poor_scan", "Clean, poor scan"), ("caps", "Clean, name in capitals"), ("middle_initial", "Clean, middle initial added"), ("last_first", "Clean, last name first"), ("id_spacing", "Clean, ID with spaces"), ("plain", "Clean, no differences")]
types_html = "".join(f"<tr><td>{lab}</td><td class='n'>{sp['by_type'][t]['n']}</td><td class='n'>{sp['by_type'][t]['mismatch']}</td><td class='n'>{sp['by_type'][t]['unreadable']}</td><td class='n'>{sp['by_type'][t]['match']}</td></tr>" for t, lab in TY if t in sp["by_type"])
verdict = (f"The main reader missed its catch bar. It labeled {sp['planted_mismatch']} of the 10 planted problems a mismatch and sent the other {sp['planted_unreadable']} to a person as unreadable. None passed as a match, so a person saw every one of them."
           if sp["planted_mismatch"] < 8 else f"The main reader met its catch bar: {sp['planted_mismatch']} of the 10 planted problems labeled a mismatch, {sp['planted_unreadable']} sent to a person as unreadable, and none passed as a match.")
note = ("All readers use the same comparison rules. A reader never guesses: a field it can't read, or reads differently with low confidence, goes to a person as unreadable. "
        "Tesseract ran with default settings and no tuning, so treat its row as a floor."
        " The Claude models give no confidence score, so for them a field is unreadable only when the model returns nothing for it. Each of them read the 50 letters once, after the two free readers.")

# The three screenshots, made by src/shots.py from the review screen itself. They are embedded, so the page still asks the network for nothing.
ALT = {"mismatch": "The review screen on a made-up letter. The letter shows ID number 000-61-7623 and the file shows 000-61-7323. The reader says mismatch and marks the digit that differs. A flag asks whether it is the same person, with three answers: Same person, Different person, Can't tell. Approve and Reject are locked.",
       "unreadable": "The review screen on a blurred, tilted scan of a made-up letter. The reader says unreadable: the ID number matches the file and the name could not be read. A flag asks the reviewer to read the name on the letter, with three answers: It matches, It doesn't match, Can't read it. Approve and Reject are locked.",
       "match": "The review screen on a made-up letter with the name in capitals, FARAH QUINTERO. The file shows Farah Quintero and the same ID number. The reader says match, both fields show Matches, there is no flag, and Approve and Reject are unlocked."}
def uri(path): return "data:image/webp;base64," + base64.b64encode(open(path, "rb").read()).decode()
def picture(name):
    big, small = f"docs/screens/{name}.webp", f"docs/screens/{name}-phone.webp"
    assert os.path.exists(big) and os.path.exists(small), "run python src/shots.py first: it makes the screenshots this page embeds"
    (bw, bh), (sw, sh) = Image.open(big).size, Image.open(small).size  # captured at twice the size they are shown
    return (f'<picture><source media="(max-width:699.98px)" srcset="{uri(small)}" width="{sw // 2}" height="{sh // 2}">'
            f'<img src="{uri(big)}" width="{bw // 2}" height="{bh // 2}" alt="{ALT[name]}"></picture>')

html = open("src/page_template.html").read().replace("__VERDICT__", verdict).replace("__NOTE__", note)
for name in ALT: html = html.replace(f"__PIC_{name.upper()}__", picture(name))
html = (html.replace("__ROWS__", "".join(row(e) for e in engines)).replace("__BARS__", bars_html).replace("__TYPES__", types_html)
        .replace("__COMPARE__", compare_html).replace("__FACTS__", facts_html).replace("__BARLINE__", barline).replace("__CHEAP__", money(cheap)).replace("__DEAR__", money(dear))
        .replace("__NREVIEW__", str(len(letters))).replace("__DATA__", json.dumps({"letters": letters})))
assert not re.findall(r"__[A-Z_]+__", html.split("<script>")[0]), "a slot in the template was left empty"
os.makedirs("docs", exist_ok=True); open("docs/index.html", "w").write(html)
labels = [l["label"] for l in letters]
print("page", len(html) // 1024, "KB;", len(letters), "review letters;", {x: labels.count(x) for x in ("mismatch", "unreadable", "match")}, "; readers:", [pretty(e) for e in engines])
