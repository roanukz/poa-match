import csv, json, os
def test_ids_cannot_be_real():
    for folder in ("data/test", "data/practice"):
        for r in csv.DictReader(open(f"{folder}/file.csv")): assert r["id_number"].startswith("000-")
        for v in json.load(open(f"{folder}/key.json"))["letters"].values(): assert v["shown_id"].replace(" ", "-").startswith("000")
def test_fifty_letters_ten_planted():
    k = json.load(open("data/test/key.json"))["letters"]
    assert len(k) == 50 and sum(v["kind"] == "planted" for v in k.values()) == 10
    assert all(os.path.exists(f"data/test/letters/{i}.png") for i in k)
def test_no_reader_passed_a_planted_problem():
    k = json.load(open("data/test/key.json"))["letters"]
    for e in ("rapidocr", "tesseract"):
        run = json.load(open(f"data/test/run_{e}.json"))["letters"]
        assert not [i for i in k if k[i]["kind"] == "planted" and run[i]["label"] == "match"]
def test_the_key_file_is_never_committed():
    assert ".env" in open(".gitignore").read().split()
