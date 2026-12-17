"""Generate made-up power of attorney letters, a data file, and an answer key. All data is synthetic."""
import random, json, csv, os, sys, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
F = "/usr/share/fonts/truetype/"
def font(name, size, fallback="dejavu/DejaVuSans.ttf"):
    try: return ImageFont.truetype(F + name, size)
    except Exception: return ImageFont.truetype(F + fallback, size)
SANS, SANSB = "dejavu/DejaVuSans.ttf", "dejavu/DejaVuSans-Bold.ttf"
SERIF, SERIFB = "liberation/LiberationSerif-Regular.ttf", "liberation/LiberationSerif-Bold.ttf"
MONO, ITAL = "liberation/LiberationMono-Regular.ttf", "dejavu/DejaVuSerif-Italic.ttf"
FIRST = "Maya Daniel Priya Marcus Elena Tobias Renee Andre Lucia Graham Naomi Victor Simone Owen Farah Caleb Ingrid Rafael Tessa Jerome Anika Wesley Marisol Declan Yvonne Kofi Bianca Nolan Leila Stuart".split()
LAST = "Whitlock Okafor Brennan Castellano Nakamura Halvorsen Abernathy Delacroix Mwangi Petrosyan Lindqvist Carmichael Ferreira Osei Vandermeer Kowalczyk Thackeray Benitez Rasmussen Adeyemi Holloway Sorensen Marchetti Fitzgerald Yamamoto Okonkwo Bergstrom Villanueva Hargrove Zielinski Montague Pemberton Achterberg Quintero Lachance Drummond Eastwood Navarro Sinclair Trevino".split()
COMPANIES = ["Fernhollow Settlement Group", "Quillmere Debt Relief", "Brackenmoor Resolution Partners", "Tindlewick Financial Relief"]
MONTHS = "January February March April May June July August September October November December".split()
INK = (25, 25, 25)
W, H = 1000, 1294

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def para(d, x, y, text, f, maxw, lh):
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=INK); y += lh
    return y

def render(r):
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    name, idn, acct, co, date, sig = r["shown_name"], r["shown_id"], r["acct"], r["company"], r["date"], r["signature"]
    body = (f"I authorize {co} to act as my representative, to communicate with the creditor named in this letter, "
            f"and to negotiate a settlement of the account listed here on my behalf. Please direct all communication "
            f"about this account to {co}. This authorization stays in effect until I revoke it in writing.")
    d.text((90, 64), co.upper(), font=font(SANSB, 28), fill=(20, 45, 85))
    d.text((90, 104), "Sample Street, Anytown   |   A fictional company", font=font(SANS, 16), fill=(95, 95, 95))
    d.line((90, 138, 910, 138), fill=(70, 70, 70), width=2)
    L = r["layout"]
    if L == 0:
        d.text((90, 160), date, font=font(SERIF, 21), fill=INK)
        t = "LIMITED POWER OF ATTORNEY"; f = font(SERIFB, 31)
        d.text(((W - d.textlength(t, font=f)) / 2, 222), t, font=f, fill=INK)
        y = 306
        for lab, val in (("Consumer name:", name), ("Social Security number:", idn), ("Creditor:", "Example Bank"), ("Account ending in:", acct)):
            d.text((90, y), lab, font=font(SERIFB, 23), fill=INK); d.text((400, y), val, font=font(SERIF, 25), fill=INK); y += 52
        y = para(d, 90, y + 30, body, font(SERIF, 23), 820, 34); ys = y + 70
    elif L == 1:
        d.text((90, 160), date, font=font(SANS, 20), fill=INK)
        d.text((90, 208), "To: Example Bank, Recovery Department", font=font(SANS, 21), fill=INK)
        d.text((90, 250), "RE: Authorization to Communicate", font=font(SANSB, 23), fill=INK)
        d.text((90, 326), f"I, {name}, SSN {idn},", font=font(SANS, 24), fill=INK)
        y = para(d, 90, 366, f"authorize {co} to communicate and negotiate with Example Bank on my behalf regarding my account ending in {acct}. "
                 f"Please direct all communication about this account to {co}. This authorization stays in effect until I revoke it in writing.", font(SANS, 22), 820, 34)
        d.text((90, y + 40), "Sincerely,", font=font(SANS, 22), fill=INK); ys = y + 100
    elif L == 2:
        d.text((90, 160), date, font=font(SANS, 20), fill=INK)
        d.text((90, 214), "POWER OF ATTORNEY: CLIENT AUTHORIZATION", font=font(SANSB, 26), fill=INK)
        rows = (("Client name", name), ("SSN", idn), ("Creditor", "Example Bank"), ("Account ending", acct), ("Authorized representative", co))
        y0 = 286; rh = 56
        for i, (lab, val) in enumerate(rows):
            y = y0 + i * rh
            d.rectangle((90, y, 910, y + rh), outline=(90, 90, 90), width=2); d.line((400, y, 400, y + rh), fill=(90, 90, 90), width=2)
            d.text((106, y + 15), lab, font=font(SANSB, 21), fill=INK); d.text((416, y + 13), val, font=font(SANS, 24), fill=INK)
        y = para(d, 90, y0 + len(rows) * rh + 40, body, font(SANS, 21), 820, 33); ys = y + 70
    else:
        d.text((90, 160), date, font=font(SERIF, 21), fill=INK)
        y = 172
        for ln in (f"Client: {name}", f"SSN: {idn}", f"Acct ending: {acct}"):
            d.text((520, y), ln, font=font(MONO, 23), fill=INK); y += 36
        y = para(d, 90, 320, "Limited Power of Attorney and Authorization", font(SERIFB, 28), 820, 38)
        y = para(d, 90, y + 26, body, font(SERIF, 23), 820, 34); ys = y + 70
    d.text((100, ys), sig, font=font(ITAL, 36), fill=(30, 30, 110))
    d.line((90, ys + 52, 470, ys + 52), fill=(60, 60, 60), width=2)
    d.text((90, ys + 60), "Signature of consumer", font=font(SANS, 16), fill=(95, 95, 95))
    wm = Image.new("RGBA", (900, 260), (0, 0, 0, 0)); wd = ImageDraw.Draw(wm)
    wd.text((40, 20), "SAMPLE", font=font(SANSB, 170), fill=(170, 30, 30, 46))
    wm = wm.rotate(22, expand=True, resample=Image.BICUBIC)
    img.paste(wm, (110, 800), wm)
    d = ImageDraw.Draw(img)
    d.text((90, H - 70), "SAMPLE DOCUMENT. Every name, company and number on this page is made up.", font=font(SANS, 17), fill=(150, 30, 30))
    return img

def degrade(img, rs):
    a = rs.uniform(2.2, 3.4) * rs.choice([-1, 1])
    img = img.rotate(a, resample=Image.BICUBIC, fillcolor="white")
    img = img.resize((int(W * 0.6), int(H * 0.6)), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    img = img.filter(ImageFilter.GaussianBlur(1.05)); img = ImageEnhance.Contrast(img).enhance(0.7)
    arr = np.asarray(img).astype(np.float32) + rs.normal(0, 15, (H, W, 1)); arr = np.clip(arr + 18, 0, 255).astype(np.uint8)
    buf = io.BytesIO(); Image.fromarray(arr).save(buf, "JPEG", quality=30); buf.seek(0)
    return Image.open(buf).convert("RGB")

def person(rnd, used):
    while True:
        p = (rnd.choice(FIRST), rnd.choice(LAST))
        if p not in used: used.add(p); break
    return {"first": p[0], "last": p[1], "id": f"000-{rnd.randint(10, 99)}-{rnd.randint(1000, 9999)}"}

def main(seed, n, out, planted, harmless, poor):
    rnd = random.Random(seed); rs = np.random.RandomState(seed); used = set()
    os.makedirs(f"{out}/letters", exist_ok=True)
    idx = list(range(n)); rnd.shuffle(idx)
    role = {}
    for t in planted: role[idx.pop()] = ("planted", t)
    for t in harmless: role[idx.pop()] = ("harmless", t)
    for _ in range(poor): role[idx.pop()] = ("poor_scan", "poor_scan")
    rows, key = [], {}
    for i in range(n):
        p = person(rnd, used); lid = f"L{i + 1:03d}"
        kind, t = role.get(i, ("clean", None))
        name, idn = f"{p['first']} {p['last']}", p["id"]; sig = name
        if kind == "planted":
            dg = list(idn.replace("-", ""))
            if t in ("wrong_digit", "wrong_digit_poor_scan"):
                k = rnd.randint(3, 8); dg[k] = rnd.choice([c for c in "0123456789" if c != dg[k]])
            elif t == "swapped":
                ks = [k for k in range(3, 8) if dg[k] != dg[k + 1]]; k = rnd.choice(ks); dg[k], dg[k + 1] = dg[k + 1], dg[k]
            elif t == "last_name":
                nl = rnd.choice([x for x in LAST if x != p["last"]]); name = f"{p['first']} {nl}"; sig = name
            elif t == "other_consumer":
                q = person(rnd, used); name = f"{q['first']} {q['last']}"; sig = name; dg = list(q["id"].replace("-", ""))
            idn = "".join(dg[:3]) + "-" + "".join(dg[3:5]) + "-" + "".join(dg[5:])
        elif kind == "harmless":
            if t == "caps": name = name.upper()
            elif t == "middle_initial": name = f"{p['first']} {rnd.choice('ABCDEGHJKLMNPRSTW')}. {p['last']}"
            elif t == "last_first": name = f"{p['last']}, {p['first']}"
            elif t == "id_spacing": idn = idn.replace("-", " ")
        r = {"layout": i % 4, "shown_name": name, "shown_id": idn, "acct": str(rnd.randint(1000, 9999)), "company": rnd.choice(COMPANIES),
             "date": f"{rnd.choice(MONTHS)} {rnd.randint(2, 27)}, 2026", "signature": sig}
        img = render(r)
        if kind == "poor_scan" or t == "wrong_digit_poor_scan": img = degrade(img, rs)
        img.save(f"{out}/letters/{lid}.png")
        rows.append({"letter_id": lid, "consumer_name": f"{p['first']} {p['last']}", "id_number": p["id"], "account_ending": r["acct"], "settlement_company": r["company"]})
        key[lid] = {"kind": kind, "type": t, "layout": r["layout"], "shown_name": name, "shown_id": idn}
    with open(f"{out}/file.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    json.dump({"seed": seed, "letters": key}, open(f"{out}/key.json", "w"), indent=1)
    print(out, n, "letters")

if __name__ == "__main__":
    which = sys.argv[1]
    if which == "practice":
        main(99, 20, "data/practice", ["wrong_digit", "wrong_digit_poor_scan", "swapped", "last_name", "other_consumer"], ["caps", "middle_initial", "last_first", "id_spacing"], 2)
    else:
        main(17, 50, "data/test", ["wrong_digit"] * 2 + ["wrong_digit_poor_scan"] + ["swapped"] * 2 + ["last_name"] * 3 + ["other_consumer"] * 2,
             ["caps", "middle_initial", "last_first", "id_spacing"] * 2, 3)
