import csv
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import pytest

from answersame.cli import main
from answersame.compare import NAMES, compare
from answersame.model import HERE, exact, judge, model
from answersame.words import close, pieces

ROOT = Path(__file__).parent.parent


# 1. the same thing written another way
@pytest.mark.parametrize("a,b", [("57", "fifty-seven"), ("$1.5 million", "1,500,000 dollars"), ("two hundred and ten", "210"), ("3rd", "third"), ("twice", "2"), ("25 percent", "25%"), ("twenty five", "25"), ("U.S.", "USA"), ("Zürich", "Zurich"), ("12,000", "12000")])
def test_pieces_match(a, b):
    assert sorted(pieces(a)) == sorted(pieces(b))


def test_numbers_stay_apart():
    assert pieces("1998 2001") == ["1998", "2001"]
    assert pieces("one two") != pieces("three")
    assert not close("1998", "1999") and close("organisation", "organization") and not close("cat", "car")


@pytest.mark.parametrize("q,r,g", [("How many ships were lost?", "57 ships", "fifty-seven"), ("When did it open?", "May 3, 1998", "3 May 1998"), ("What is the bridge made of?", "steel", "The bridge is made of steel."), ("Who won?", "The Greens", "greens")])
def test_same(q, r, g):
    assert judge(q, r, g)["verdict"] == "same"


@pytest.mark.parametrize("q,r,g", [("How many people work there?", "340", "430"), ("Who wrote it?", "Jane Austen", "Emily Bronte"), ("Which two cities?", "Rome and Milan", "Rome"), ("Who won?", "The Greens", "  ")])
def test_different(q, r, g):
    assert judge(q, r, g)["verdict"] == "different"


# 2. a clash is never waved through, however alike the rest is
@pytest.mark.parametrize("r,g,word", [("it is allowed in the main hall on weekdays", "it is not allowed in the main hall on weekdays", "not"), ("the northern gate of the old city wall", "the southern gate of the old city wall", "southern"),
                                      ("opened in 1998 by the city council of Leeds", "opened in 1989 by the city council of Leeds", "1989"), ("on 3 May 1998", "on 3 June 1998", "june")])
def test_clash_is_never_same(r, g, word):
    j = judge("What does the notice say?", r, g)
    assert j["verdict"] != "same" and word in " ".join(j["reasons"])


def test_initials_go_to_a_person():
    j = judge("Who runs it?", "World Health Organization", "the WHO")
    assert j["verdict"] == "ask a person" and "initials" in j["reasons"][0]


# 3. reasons are always there and use the words as written
def test_reasons():
    assert judge("Which two cities?", "Rome and Milan", "Rome")["reasons"] == ["missing: Milan"]
    for q, r, g in json.loads((HERE / "example.json").read_text())["pairs"]:
        assert judge(q, r, g)["reasons"]


@pytest.mark.parametrize("r,g", [("the", "a"), ("?", "!"), ("東京", "東京"), ("東京", "大阪"), ("x" * 3000, "y"), ("", "something")])
def test_odd_text_does_not_break(r, g):
    assert judge("", r, g)["verdict"] in ("same", "different", "ask a person")


def test_symbols_that_differ_are_not_the_same_text():
    assert judge("Which sign is it?", "+", "-")["chance"] < 1


# 4. files
def test_grade_csv_and_json(tmp_path, capsys):
    out = tmp_path / "o.csv"
    assert main(["grade", str(ROOT / "examples/answers.csv"), "--out", str(out)]) == 0
    text = capsys.readouterr().out
    assert "10 answers" in text and "0 right" in text
    rows = list(csv.DictReader(open(out)))
    assert len(rows) == 10 and rows[0]["verdict"] == "ask a person"
    f = tmp_path / "a.jsonl"
    f.write_text('{"question": "How many?", "right": 7, "given": "seven"}\n')
    assert main(["grade", str(f)]) == 0 and "1 the same" in capsys.readouterr().out


@pytest.mark.parametrize("text", ["", "question,right\na,b\n", "{broken"])
def test_bad_files(tmp_path, text):
    f = tmp_path / "a.csv"
    f.write_text(text)
    assert main(["grade", str(f)]) == 2


# 5. demo
def test_demo_page_is_self_contained(tmp_path, monkeypatch):
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: pytest.fail("network used"))
    out = tmp_path / "x/index.html"
    assert main(["demo", "--out", str(out)]) == 0
    page = out.read_text()
    assert "http" not in page and "<script" not in page and "ask a person" in page


# 6. published numbers
def test_numbers_in_the_readme():
    r, readme = json.loads((HERE / "results.json").read_text()), (ROOT / "README.md").read_text()
    for x in [r["score"][k] for k in ("exact", "words", "small", "firm", "asked", "same_right", "different_right")] + [r["per_rating"][k] for k in ("exact", "words", "small")]:
        assert f"{100 * x:.1f}%" in readme, x
    assert model()["names"] == NAMES and len(compare("a", "b", "c")[0]) == len(NAMES)


def test_exact_is_the_usual_comparison():
    assert exact("The Greens!", "greens") and not exact("57", "fifty-seven")


@pytest.mark.skipif(not (ROOT / "data/test.jsonl").exists(), reason="data not downloaded")
def test_no_question_on_both_sides():
    ids = {p: {json.loads(x)["question"] for x in open(ROOT / f"data/{p}.jsonl")} for p in ("train", "dev", "test")}
    assert not ids["test"] & (ids["train"] | ids["dev"])


def test_no_outside_packages():
    code = "import sys, answersame.cli; print([m for m in ('numpy','sklearn') if m in sys.modules])"
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip() == "[]"
