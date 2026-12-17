"""The Claude reader's comparison rules, tested without calling the API."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from reader_claude import label, parse, price_for

REC = {"consumer_name": "Tessa Okonkwo", "id_number": "000-33-4205"}

def test_harmless_differences_still_match():
    for name, idn in [("Tessa Okonkwo", "000-33-4205"), ("TESSA OKONKWO", "000 33 4205"), ("Okonkwo, Tessa", "000334205"), ("Tessa M. Okonkwo", "000-33-4205")]:
        assert label(name, idn, REC)["label"] == "match", (name, idn)

def test_a_wrong_digit_or_a_wrong_last_name_is_a_mismatch():
    assert label("Tessa Okonkwo", "000-33-4250", REC)["label"] == "mismatch"
    assert label("Tessa Okafor", "000-33-4205", REC)["label"] == "mismatch"

def test_null_is_unreadable_and_never_a_match():
    assert label(None, "000-33-4205", REC)["label"] == "unreadable"
    assert label("Tessa Okonkwo", None, REC)["label"] == "unreadable"
    assert label(None, None, REC)["label"] == "unreadable"

def test_a_wrong_id_outranks_an_unreadable_name():
    assert label(None, "000-33-4250", REC)["label"] == "mismatch"

def test_parse_handles_code_fences_and_refusals():
    assert parse('```json\n{"name": "A B", "id_number": null}\n```') == ("A B", None, True)
    assert parse("I can't help with that.") == (None, None, False)

def test_prices_match_dated_model_ids():
    assert price_for("claude-haiku-5-5-20990101")["input_per_million"] == 0.1
    assert price_for("some-other-model") is None
