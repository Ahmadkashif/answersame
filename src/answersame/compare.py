"""What separates a given answer from the right one, as numbers for the small model and as sentences for people."""
from __future__ import annotations

import re

from .words import MONTHS, NOT, OPPOSITE, SMALL, close, initials, is_number, pieces, plain, stem

NAMES = [
    "shared words", "part of the given answer that is right", "part of the right answer that is there", "words in the right answer", "words in the given answer", "missing words",
    "added words", "missing words not in the question", "added words not in the question", "missing numbers", "added numbers", "shared numbers", "number clash", "first number the same",
    "missing names", "added names", "shared names", "missing list items", "added list items", "right answer is a list", "last word shared", "first word shared", "given sits inside right", "right sits inside given",
    "not added or lost", "opposite words", "initials match", "letters shared", "longest shared run", "missing long words", "added long words", "length ratio", "missing words at the start", "missing words at the end",
    "added words at the start", "added words at the end", "words the question already had", "asks how many", "asks when", "asks who", "asks where", "asks why or how", "asks what", "asks for several", "asks which", "same after tidying",
]


def _names(text: str) -> set[str]:
    return {stem(plain(w)) for w in re.findall(r"\b[A-Z][\w'-]+", text) if w.lower() not in SMALL}


def _items(text: str) -> int:
    return len([x for x in re.split(r",|;|\band\b|\bor\b|&", text) if x.strip()])


def _left(a: list[str], b: list[str]) -> list[str]:
    """Words of a with no partner in b."""
    pool, out = list(b), []
    for w in a:
        hit = next((x for x in pool if x == w), None) or next((x for x in pool if close(x, w)), None)
        if hit is None:
            out.append(w)
        else:
            pool.remove(hit)
    return out


def _letters(a: str, b: str) -> float:
    g = lambda s: {s[i : i + 3] for i in range(len(s) - 2)} or {s}
    a, b = g(re.sub(r"\W+", " ", a)), g(re.sub(r"\W+", " ", b))
    return 2 * len(a & b) / (len(a) + len(b))


def _run(a: list[str], b: list[str]) -> int:
    best = 0
    for i in range(len(a)):
        for j in range(len(b)):
            k = 0
            while i + k < len(a) and j + k < len(b) and close(a[i + k], b[j + k]):
                k += 1
            best = max(best, k)
    return best


def compare(question: str, right: str, given: str) -> tuple[list[float], dict]:
    q, r, c = pieces(question), pieces(right), pieces(given)
    r, c = r or [plain(right).strip()] or [""], c or [plain(given).strip()] or [""]
    r, c = [w for w in r if w] or ["?"], [w for w in c if w] or ["??"]
    lost, more = _left(r, c), _left(c, r)
    known = lambda w: any(close(w, x) for x in q)
    both = len(r) - len(lost)
    p, k = (len(c) - len(more)) / len(c), both / len(r)
    rn, cn = [w for w in r if is_number(w)], [w for w in c if is_number(w)]
    ln, mn = [w for w in lost if is_number(w)], [w for w in more if is_number(w)]
    a, b = _names(right), _names(given)
    ql = " " + question.lower() + " "
    pr, pg = " ".join(r), " ".join(c)
    lose = {w for w in re.findall(r"[a-z]+", plain(right))} - {w for w in re.findall(r"[a-z]+", plain(given))}
    gain = {w for w in re.findall(r"[a-z]+", plain(given))} - {w for w in re.findall(r"[a-z]+", plain(right))}
    flip = [(x, y) for x in lose for y in gain if frozenset((x, y)) in OPPOSITE or x in MONTHS and y in MONTHS]
    nots = (lose | gain) & NOT
    ri, gi = initials(right), initials(given)
    short = lambda s: re.sub(r"\W", "", re.sub(r"^(the|a|an) ", "", s.strip(), flags=re.I)).lower()
    acr = len(ri) > 1 and ri == short(given) or len(gi) > 1 and gi == short(right)
    edge = lambda ws, left, end: next((i for i, w in enumerate(reversed(ws) if end else ws) if w not in left), len(ws))
    many = lambda *ws: float(any(f" {w} " in ql for w in ws))
    f = [
        2 * p * k / (p + k) if p + k else 0.0, p, k, len(r), len(c), len(lost), len(more), sum(not known(w) for w in lost), sum(not known(w) for w in more), len(ln), len(mn), len(rn) - len(ln),
        float(bool(ln and mn)), float(bool(rn and cn and rn[0] == cn[0])), len(a - b), len(b - a), len(a & b), max(0, _items(right) - _items(given)), max(0, _items(given) - _items(right)), float(_items(right) > 1),
        float(close(r[-1], c[-1])), float(close(r[0], c[0])), float(f" {pg} " in f" {pr} "), float(f" {pr} " in f" {pg} "), float(bool(nots)), float(bool(flip)), float(acr), _letters(plain(right), plain(given)), _run(r, c),
        sum(len(w) > 6 for w in lost), sum(len(w) > 6 for w in more), len(c) / len(r), edge(r, set(lost), False), edge(r, set(lost), True), edge(c, set(more), False), edge(c, set(more), True), sum(known(w) for w in r) / len(r),
        many("how many", "how much", "how long", "how old", "how often", "percentage", "percent"), many("when", "what year", "which year", "what date", "what month", "what century"), many("who", "whose", "whom"), many("where", "what city", "what country", "what state"),
        many("why", "how did", "how do", "how does", "how was", "how were", "how is"), many("what"), many("two", "three", "four", "besides", "along with", "in addition", "both", "types", "names", "are"), many("which"), float(sorted(r) == sorted(c)),
    ]
    return [float(x) for x in f], {"lost": lost, "more": more, "numbers": (ln, mn), "flip": flip, "not": sorted(nots), "initials": acr, "known_lost": [w for w in lost if known(w)], "known_more": [w for w in more if known(w)], "same": sorted(r) == sorted(c), "shared": both}
