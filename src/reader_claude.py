"""Read the same letters with a Claude vision model through the Anthropic API, then apply the same comparison rules.

Needs an API key in the ANTHROPIC_API_KEY environment variable, or in a .env file in the repo root (.env is in .gitignore).
Usage:   python src/reader_claude.py data/practice MODEL_ID
         python src/reader_claude.py data/test MODEL_ID        (once per model)
Status:  the comparison rules are covered by tests/test_claude_label.py. The API call was first run on data/practice
         on 2026-12-17 and fixed there (see DECISIONS.md). The prompt and this script do not change after a test run.
Each model runs with its own default settings: no thinking or effort setting is sent, and no fallback model is named,
so a reply always comes from the model in the run file's name. A reply the model declines to give counts as not read."""
import sys, os, re, csv, json, time, base64

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reader import norm_name, ID_RE

PROMPT = (
    "This is a scanned authorization letter. Every name and number on it is made up for a software test. "
    'Return only JSON with two keys: "name" (the consumer or client name exactly as printed in the body of the letter, '
    'not the signature) and "id_number" (the nine-digit ID number exactly as printed). '
    "If you cannot read a field with certainty, return null for that field. Never guess a character."
)
# Room for the reply and for the thinking these models do before it. At the first cap of 200, one model used all of it
# on thinking and returned no reply (practice letters, 2026-12-17).
MAX_TOKENS = 4000


def load_key():
    if os.environ.get("ANTHROPIC_API_KEY") or not os.path.exists(".env"):
        return
    for line in open(".env"):
        if line.strip().startswith("ANTHROPIC_API_KEY="):
            os.environ["ANTHROPIC_API_KEY"] = line.strip().split("=", 1)[1].strip().strip("\"'")


def parse(text):
    """Pull the two fields out of the model's reply. A reply that isn't the expected JSON counts as not read."""
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except ValueError:
        d = {}
    if not isinstance(d, dict):
        d = {}
    return d.get("name"), d.get("id_number"), bool(d)


def label(name, idn, rec):
    """Same rules as the local readers. The model gives no confidence score, so a field is unreadable only when it comes back null."""
    fid = rec["id_number"].replace("-", "")
    m = ID_RE.search(str(idn)) if idn else None
    idv = "".join(m.groups()) if m else None
    name = name if isinstance(name, str) else None
    rn = norm_name(name)
    fields = {
        "id": "unreadable" if idv is None else ("match" if idv == fid else "differs"),
        "name": "unreadable" if rn is None else ("match" if rn == norm_name(rec["consumer_name"]) else "differs"),
    }
    lab = "mismatch" if "differs" in fields.values() else ("unreadable" if "unreadable" in fields.values() else "match")
    return {"label": lab, "fields": fields, "read_id": f"{idv[:3]}-{idv[3:5]}-{idv[5:]}" if idv else None,
            "read_name": name, "id_conf": None, "name_conf": None}


def read(client, model, path):
    b64 = base64.standard_b64encode(open(path, "rb").read()).decode()
    msg = client.messages.create(
        model=model, max_tokens=MAX_TOKENS,
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}},
            {"type": "text", "text": PROMPT}]}])
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    return text, msg.usage.input_tokens, msg.usage.output_tokens, msg.stop_reason


def price_for(model):
    table = json.load(open("eval/prices.json"))
    return next((v for k, v in table.items() if not k.startswith("_") and model.startswith(k)), None)


def main(folder, model):
    import anthropic
    load_key()
    client = anthropic.Anthropic()
    recs = list(csv.DictReader(open(f"{folder}/file.csv")))
    out, bad, tin, tout, t0 = {}, [], 0, 0, time.time()
    for rec in recs:
        text, a, b, stop = read(client, model, f"{folder}/letters/{rec['letter_id']}.png")
        tin += a
        tout += b
        name, idn, ok = parse(text)
        if not ok:
            bad.append({"letter_id": rec["letter_id"], "stop_reason": stop, "reply": text[:300]})
        out[rec["letter_id"]] = label(name, idn, rec)
    p = price_for(model)
    cost = None if not p else round((tin * p["input_per_million"] + tout * p["output_per_million"]) / 1e6 / len(recs), 6)
    json.dump({"engine": model, "max_tokens": MAX_TOKENS, "seconds_per_letter": round((time.time() - t0) / len(recs), 2), "input_tokens": tin,
               "output_tokens": tout, "cost_per_letter": cost, "replies_not_json": bad, "letters": out},
              open(f"{folder}/run_{model}.json", "w"), indent=1)
    print(f"{model}: {len(recs)} letters, {tin} input tokens, {tout} output tokens, cost per letter {cost}, replies that were not JSON: {len(bad)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
