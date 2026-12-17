"""Score a reader run against the answer key."""
import json, sys
def score(folder, engine):
    key = json.load(open(f"{folder}/key.json"))["letters"]; run = json.load(open(f"{folder}/run_{engine}.json"))
    L = run["letters"]; planted = [k for k in key if key[k]["kind"] == "planted"]; clean = [k for k in key if key[k]["kind"] != "planted"]
    s = {"engine": engine, "seconds_per_letter": run["seconds_per_letter"], "planted": len(planted), "clean": len(clean),
         "planted_mismatch": sum(L[k]["label"] == "mismatch" for k in planted), "planted_unreadable": sum(L[k]["label"] == "unreadable" for k in planted),
         "planted_match": [k for k in planted if L[k]["label"] == "match"],
         "clean_mismatch": [k for k in clean if L[k]["label"] == "mismatch"], "clean_unreadable": [k for k in clean if L[k]["label"] == "unreadable"],
         "clean_match": sum(L[k]["label"] == "match" for k in clean), "by_type": {}}
    for k in key:
        t = key[k]["type"] or "plain"; s["by_type"].setdefault(t, {"n": 0, "match": 0, "mismatch": 0, "unreadable": 0}); s["by_type"][t]["n"] += 1; s["by_type"][t][L[k]["label"]] += 1
    return s
if __name__ == "__main__":
    s = score(sys.argv[1], sys.argv[2])
    if "--ids" not in sys.argv:  # counts only by default, so the reviewer's own check stays blind
        s = {k: (len(v) if isinstance(v, list) else v) for k, v in s.items() if k != "by_type"}
    print(json.dumps(s, indent=1))
