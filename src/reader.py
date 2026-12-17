"""Read each letter with a local OCR engine, pull the name and ID number, and compare them to the data file.
The reader never guesses: a field it cannot read, or reads differently with low confidence, is 'unreadable'."""
import re, json, csv, sys, subprocess, time
ID_RE = re.compile(r"(?<!\d)(\d{3})[\s\-\u2013\u2014.]{0,2}(\d{2})[\s\-\u2013\u2014.]{0,2}(\d{4})(?!\d)")
NAME_PATS = [re.compile(r"(?:Consumer|Client)\s*name\s*[:;|.]?\s*(.+)", re.I), re.compile(r"Client\s*[:;]\s*(.+)", re.I),
             re.compile(r"^\s*[Il1|]\s*[,.]\s*(.+?)\s*[,.]?\s*S\s*S\s*N", re.I)]
CONF_MIN = 0.80  # set on the practice set, before the test run

def rows_from(items):
    items = sorted(items, key=lambda t: (t[1] + t[3]) / 2); rows = []
    for it in items:
        yc = (it[1] + it[3]) / 2; h = it[3] - it[1]
        if rows and abs(rows[-1]["yc"] - yc) < max(12, 0.6 * min(h, rows[-1]["h"])): rows[-1]["items"].append(it)
        else: rows.append({"yc": yc, "h": h, "items": [it]})
    return [("  ".join(t[4] for t in sorted(r["items"], key=lambda t: t[0])), min(t[5] for t in r["items"])) for r in rows]

def ocr_rapid(path, eng):
    res, _ = eng(path); items = []
    for box, text, score in (res or []):
        xs = [p[0] for p in box]; ys = [p[1] for p in box]; items.append((min(xs), min(ys), max(xs), max(ys), text, float(score)))
    return rows_from(items)

def ocr_tess(path):
    out = subprocess.run(["tesseract", path, "stdout", "--psm", "6", "tsv"], capture_output=True, text=True).stdout.splitlines()[1:]
    lines = {}
    for ln in out:
        p = ln.split("\t")
        if len(p) < 12 or not p[11].strip() or float(p[10]) < 0: continue
        k = (p[2], p[3], p[4]); l, t, w, h = map(int, p[6:10])
        e = lines.setdefault(k, [l, t, l + w, t + h, [], []]); e[0] = min(e[0], l); e[1] = min(e[1], t); e[2] = max(e[2], l + w); e[3] = max(e[3], t + h)
        e[4].append(p[11]); e[5].append(float(p[10]) / 100)
    return rows_from([(e[0], e[1], e[2], e[3], " ".join(e[4]), sum(e[5]) / len(e[5])) for e in lines.values()])

def norm_name(s):
    s = re.sub(r"[^A-Za-z,'\- ]", " ", s or "")
    if "," in s: last, first = s.split(",", 1); s = first + " " + last
    toks = [t.strip(".'-") for t in s.split() if len(t.strip(".'-")) > 1]
    return (toks[0].upper(), toks[-1].upper()) if len(toks) >= 2 else None

def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def read_letter(rows, rec):
    idv = idc = None
    for want_label in (True, False):
        for text, conf in rows:
            m = ID_RE.search(text)
            if m and (not want_label or re.search(r"SSN|Social|Security", text, re.I)): idv = "".join(m.groups()); idc = conf; break
        if idv: break
    nm = nc = None
    for text, conf in rows:
        for pat in NAME_PATS:
            m = pat.search(text)
            if m: nm = re.split(r"\s{2,}", m.group(1).strip())[0] if not m.group(1).strip().endswith(",") else m.group(1); nc = conf; break
        if nm: break
    fid = rec["id_number"].replace("-", ""); fn = norm_name(rec["consumer_name"]); rn = norm_name(nm)
    f = {}
    if idv is None: f["id"] = "unreadable"
    elif idv == fid: f["id"] = "match"
    else: f["id"] = "differs" if idc >= CONF_MIN else "unreadable"
    if rn is None: f["name"] = "unreadable"
    elif rn == fn: f["name"] = "match"
    else: f["name"] = "differs" if nc >= CONF_MIN else "unreadable"
    label = "mismatch" if "differs" in f.values() else ("unreadable" if "unreadable" in f.values() else "match")
    return {"label": label, "fields": f, "read_id": (idv[:3] + "-" + idv[3:5] + "-" + idv[5:]) if idv else None, "read_name": nm,
            "id_conf": round(idc, 3) if idc is not None else None, "name_conf": round(nc, 3) if nc is not None else None}

def run(folder, engine):
    recs = list(csv.DictReader(open(f"{folder}/file.csv"))); out = {}; t0 = time.time()
    eng = None
    if engine == "rapidocr":
        from rapidocr_onnxruntime import RapidOCR; eng = RapidOCR()
    for rec in recs:
        p = f"{folder}/letters/{rec['letter_id']}.png"
        rows = ocr_rapid(p, eng) if engine == "rapidocr" else ocr_tess(p)
        out[rec["letter_id"]] = read_letter(rows, rec)
    json.dump({"engine": engine, "conf_min": CONF_MIN, "seconds_per_letter": round((time.time() - t0) / len(recs), 2), "letters": out}, open(f"{folder}/run_{engine}.json", "w"), indent=1)
    return out

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2]); print("done", sys.argv[1], sys.argv[2])
