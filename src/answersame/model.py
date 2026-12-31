"""The verdict: same, different or ask a person. Small decision trees stored as plain numbers, so no machine learning library is needed."""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

from .compare import compare
from .words import raw_words

HERE = Path(__file__).parent / "data"


@lru_cache(1)
def model() -> dict:
    return json.loads((HERE / "model.json").read_text())


def chance(row: list[float], trees=None) -> float:
    """Each node is [clue, limit, go here if at or under it, else here], or a single number at the end."""
    total = 0.0
    for tree in trees or model()["trees"]:
        node = tree[0]
        while isinstance(node, list):
            node = tree[node[2] if row[node[0]] <= node[1] else node[3]]
        total += node
    return 1 / (1 + math.exp(-total))


def tidy(text: str) -> str:
    """The usual exact comparison for question answering: lower case, no punctuation, no a, an or the."""
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", "".join(c for c in text.lower() if c not in "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")).split())


def exact(right: str, given: str) -> bool:
    return tidy(right) == tidy(given)


def warnings(d: dict) -> list[str]:
    """Signs that a pair is not the same, whatever the trees say."""
    out = []
    if d["flip"]:
        out.append(f"{d['flip'][0][0]!r} became {d['flip'][0][1]!r}")
    if d["not"]:
        out.append(f"{', '.join(map(repr, d['not']))} is in only one of the answers")
    lost, more = d["numbers"]
    if lost and more:
        out.append(f"the number is {more[0]}, not {lost[0]}")
    return out


def reasons(d: dict, right: str, given: str) -> list[str]:
    out = warnings(d)
    written = raw_words(given) | raw_words(right)
    show = lambda ws: ", ".join(dict.fromkeys(written.get(w, w) for w in ws[:5]))
    if d["initials"]:
        out.append("one is the initials of the other")
    if d["same"]:
        out.append("the words and numbers match")
    elif not d["shared"] and not d["initials"]:
        out.append("they share no word")
    else:
        new = [w for w in d["lost"] if w not in d["known_lost"]]
        if new and not (d["numbers"][0] and d["numbers"][1] and set(new) <= set(d["numbers"][0])):
            out.append("missing: " + show(new))
        if d["known_lost"]:
            out.append("missing, but already in the question: " + show(d["known_lost"]))
        extra = [w for w in d["more"] if w not in d["known_more"]]
        if extra and not (d["numbers"][0] and d["numbers"][1] and set(extra) <= set(d["numbers"][1])):
            out.append("added: " + show(extra))
        if d["known_more"]:
            out.append("added, but already in the question: " + show(d["known_more"]))
    return out


def judge(question: str, right: str, given: str) -> dict:
    if not given.strip():
        return {"verdict": "different", "chance": 0.0, "reasons": ["the answer is empty"]}
    clean = lambda t: re.sub(r"[\s.,;:!?\"'()]+", " ", t.lower()).strip()
    if clean(right) == clean(given):
        return {"verdict": "same", "chance": 1.0, "reasons": ["the text is the same"]}
    row, d = compare(question, right, given)
    p, m = chance(row), model()
    v = "same" if p >= m["same_from"] else "different" if p <= m["different_to"] else "ask a person"
    if v == "same" and warnings(d) or v == "different" and d["initials"]:
        v = "ask a person"
    return {"verdict": v, "chance": round(p, 3), "reasons": reasons(d, right, given)}
