"""Build the single static page from the recorded runs. The page makes no network requests."""
import json, csv, base64, io, glob, os, sys, re
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score
D = "data/test"; PRIMARY = "rapidocr"
key = json.load(open(f"{D}/key.json"))["letters"]; recs = {r["letter_id"]: r for r in csv.DictReader(open(f"{D}/file.csv"))}
engines = sorted((os.path.basename(p)[4:-5] for p in glob.glob(f"{D}/run_*.json")), key=lambda e: (e != PRIMARY, e != "tesseract", e))
NAMES = {"rapidocr": "RapidOCR (free, runs locally)", "tesseract": "Tesseract, default settings (free, runs locally)"}
runs = {e: json.load(open(f"{D}/run_{e}.json")) for e in engines}; scores = {e: score(D, e) for e in engines}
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
def cost(e): c = runs[e].get("cost_per_letter"); return "$0" if c is None and e in NAMES else ("not recorded" if c is None else f"${c:.4f}")
def row(e):
    s = scores[e]; bad = " class='n badc'" if s["planted_match"] else " class='n'"
    return (f"<tr><td>{pretty(e)}</td><td class='n'>{s['planted_mismatch']}</td><td class='n'>{s['planted_unreadable']}</td><td{bad}>{len(s['planted_match'])}</td>"
            f"<td class='n'>{len(s['clean_mismatch'])}</td><td class='n'>{len(s['clean_unreadable'])}</td><td class='n'>{s['clean_match']}</td><td class='n'>{s['seconds_per_letter']}</td><td class='n'>{cost(e)}</td><td class='n nw'>{bars_met(s)} of 4</td></tr>")
bars = [("Safety", "It passes 0 of the 10 planted problems as a match", len(sp["planted_match"]) == 0, f"{len(sp['planted_match'])} passed as a match"),
        ("Catch", "It labels at least 8 of the 10 planted problems a mismatch", sp["planted_mismatch"] >= 8, f"{sp['planted_mismatch']} labeled a mismatch, {sp['planted_unreadable']} sent to a person as unreadable"),
        ("False alarms", "It wrongly flags no more than 4 of the 40 clean letters", len(sp["clean_mismatch"]) <= 4, f"{len(sp['clean_mismatch'])} wrongly flagged"),
        ("Workload", "It sends no more than 8 of the 40 clean letters to a person as unreadable", len(sp["clean_unreadable"]) <= 8, f"{len(sp['clean_unreadable'])} sent as unreadable")]
bars_html = "".join(f"<li><span class='chip {'ok' if ok else 'bad'}'>{'Passed' if ok else 'Failed'}</span> <b>{n}.</b> {txt}. <span class='mute'>Result: {res}.</span></li>" for n, txt, ok, res in bars)
TY = [("wrong_digit", "One digit wrong"), ("wrong_digit_poor_scan", "One digit wrong, poor scan"), ("swapped", "Two digits swapped"), ("last_name", "Different last name"), ("other_consumer", "Another consumer's letter"),
      ("poor_scan", "Clean, poor scan"), ("caps", "Clean, name in capitals"), ("middle_initial", "Clean, middle initial added"), ("last_first", "Clean, last name first"), ("id_spacing", "Clean, ID with spaces"), ("plain", "Clean, no differences")]
types_html = "".join(f"<tr><td>{lab}</td><td class='n'>{sp['by_type'][t]['n']}</td><td class='n'>{sp['by_type'][t]['mismatch']}</td><td class='n'>{sp['by_type'][t]['unreadable']}</td><td class='n'>{sp['by_type'][t]['match']}</td></tr>" for t, lab in TY if t in sp["by_type"])
verdict = (f"The main reader missed its catch bar. It labeled {sp['planted_mismatch']} of the 10 planted problems a mismatch and sent the other {sp['planted_unreadable']} to a person as unreadable. None passed as a match, so a person saw every one of them."
           if sp["planted_mismatch"] < 8 else f"The main reader met its catch bar: {sp['planted_mismatch']} of the 10 planted problems labeled a mismatch, {sp['planted_unreadable']} sent to a person as unreadable, and none passed as a match.")
api = [e for e in engines if e not in NAMES]
note = (("All readers" if api else "Both readers") + " use the same comparison rules. A reader never guesses: a field it can't read, or reads differently with low confidence, goes to a person as unreadable. "
        "Tesseract ran with default settings and no tuning, so treat its row as a floor."
        + (" The Claude models give no confidence score, so for them a field is unreadable only when the model returns nothing for it. Each of them read the 50 letters once, after the two free readers." if api else ""))
html = open("src/page_template.html").read().replace("__VERDICT__", verdict).replace("__NOTE__", note)
html = (html.replace("__ROWS__", "".join(row(e) for e in engines)).replace("__BARS__", bars_html).replace("__TYPES__", types_html)
        .replace("__NREVIEW__", str(len(letters))).replace("__DATA__", json.dumps({"letters": letters})))
os.makedirs("docs", exist_ok=True); open("docs/index.html", "w").write(html)
labels = [l["label"] for l in letters]
print("page", len(html) // 1024, "KB;", len(letters), "review letters;", {x: labels.count(x) for x in ("mismatch", "unreadable", "match")}, "; readers:", [pretty(e) for e in engines])
