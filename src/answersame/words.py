"""Turn an answer into comparable pieces: numbers in one form, small words out, endings off."""
from __future__ import annotations

import re
import unicodedata

UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
SCALE = {"hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9, "trillion": 10**12}
ORDINAL = {w: i for i, w in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split(), 1)}
MORE = {"once": 1, "twice": 2, "dozen": 12, "half": 0.5}
SMALL = frozenset("a an the of in on at to by for from with and or as is are was were be been being it its their his her they he she that this these those which who what when where how did does do has have had there also into than then about around approximately some such".split())
NOT = frozenset("no not never none neither nor without cannot nobody nothing isnt wasnt dont didnt doesnt non except excluding".split())
OPPOSITE = {frozenset(p.split("/")) for p in "north/south east/west northern/southern eastern/western increase/decrease increased/decreased more/less higher/lower high/low before/after first/last early/late male/female men/women summer/winter yes/no true/false positive/negative above/below left/right upper/lower maximum/minimum largest/smallest oldest/youngest win/lose won/lost internal/external public/private spring/autumn morning/evening day/night".replace("/", "/").split()}
MONTHS = "january february march april may june july august september october november december".split()
SYNONYM = {"us": "america", "usa": "america", "uk": "britain", "percent": "%", "$": "dollar", "\u00a3": "pound", "\u20ac": "euro", "usd": "dollar", "kilometre": "km", "kilometer": "km", "kilogram": "kg", "metre": "meter", "centimetre": "cm", "centimeter": "cm", "mile": "mi", "television": "tv", "wwii": "ww2"}


def plain(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.replace("\u2013", "-").replace("\u2014", " - ").replace("\u2019", "'").replace("\u2212", "-"))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    text = re.sub(r"\b((?:[a-z]\.){2,})", lambda m: m.group().replace(".", ""), text)  # u.s. to us
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text).replace("%", " % ").replace("'s ", " ").replace("n't", "nt")
    return re.sub(r"'s$", "", text)


def stem(w: str) -> str:
    if len(w) > 4:
        for end, put in (("ies", "y"), ("ing", ""), ("ed", ""), ("ly", ""), ("es", "e"), ("s", "")):
            if w.endswith(end) and len(w) - len(end) >= 3 and not w.endswith("ss"):
                w = w[: -len(end)] + put
                break
    elif len(w) == 4 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    return w[:-1] if len(w) > 4 and w.endswith("e") else w


def pieces(text: str) -> list[str]:
    """Words and numbers in order. Numbers come out as digits, whatever way they were written."""
    raw = re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+|[%$\u00a3\u20ac]", plain(text))
    out, i = [], 0
    while i < len(raw):
        w = raw[i]
        if w in UNITS or w in TENS or re.fullmatch(r"\d+(\.\d+)?", w):
            total, run, j = 0.0, 0.0, i
            worded = not w[0].isdigit()
            while j < len(raw):
                x = raw[j]
                if x in SCALE:
                    if x == "hundred":
                        run = (run or 1) * 100
                    else:
                        total, run = total + (run or 1) * SCALE[x], 0.0
                elif worded and x in TENS or worded and x in UNITS and (j == i or raw[j - 1] in TENS or raw[j - 1] in SCALE or raw[j - 1] == "and"):
                    run += TENS.get(x, UNITS.get(x, 0))
                elif j == i:
                    run = float(x)
                elif not (worded and x == "and" and raw[j - 1] in SCALE and j + 1 < len(raw) and (raw[j + 1] in UNITS or raw[j + 1] in TENS)):
                    break
                j += 1
            out.append(f"{total + run:.10g}")
            i = j
            if i < len(raw) and raw[i] in ("st", "nd", "rd", "th"):
                i += 1
            continue
        if w in ORDINAL or w in MORE:
            out.append(f"{ORDINAL.get(w, MORE.get(w)):g}")
        elif w not in SMALL:
            w = SYNONYM.get(w, w)
            w = stem(w)
            out.append(SYNONYM.get(w, w))
        i += 1
    return out


def raw_words(text: str) -> dict[str, str]:
    """From each comparable piece back to the word as written, for messages."""
    out = {}
    for w in text.split():
        for x in pieces(w):
            out.setdefault(x, re.sub(r"^\W+|\W+$", "", w) or w)
    return out


def is_number(w: str) -> bool:
    return w[0].isdigit()


def close(a: str, b: str) -> bool:
    """Same word with a small spelling difference, or one begins with the other. Never for numbers."""
    if a == b:
        return True
    if is_number(a) or is_number(b) or min(len(a), len(b)) < 4:
        return False
    if a.startswith(b) or b.startswith(a):
        return True
    if min(len(a), len(b)) < 6 or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        d = [i for i in range(len(a)) if a[i] != b[i]]
        return len(d) == 1 or len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]]
    a, b = sorted((a, b), key=len)
    return any(b[:i] + b[i + 1 :] == a for i in range(len(b)))


def initials(text: str) -> str:
    return "".join(w[0] for w in re.findall(r"[A-Za-z]+", text) if w.lower() not in SMALL).lower()
