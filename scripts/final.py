"""Score the test part and write data/results.json. While choosing the dataset, a quick trial with other clues was scored on this part once (89.0% right)."""
import json
import random
import sys
from collections import Counter, defaultdict

sys.path[:0] = ["scripts"]
from answersame.compare import compare
from answersame.model import HERE, chance, exact, judge, model, tidy
from load import load


def words_f1(r):
    a, b = tidy(r["right"]).split(), tidy(r["given"]).split()
    c = sum((Counter(a) & Counter(b)).values())
    return 2 * c / (len(a) + len(b)) if c else 0.0


R = load("test")
cut = model()["shared_words_cut"]
rows = []
for r in R:
    v = judge(r["question"], r["right"], r["given"])["verdict"]
    rows.append({"id": r["id"], "same": r["same"], "exact": exact(r["right"], r["given"]), "words": words_f1(r) > cut, "small": chance(compare(r["question"], r["right"], r["given"])[0]) > 0.5, "v": v, "votes": r["votes"]})
# the paper scores every single rating, not the majority of each pair, so ours is also given that way
each = lambda f: sum((r[f] == v) for r in rows for v in r["votes"]) / sum(len(r["votes"]) for r in rows)
part = lambda xs, f: sum(map(f, xs)) / len(xs) if xs else None


def score(rs):
    firm = [r for r in rs if r["v"] != "ask a person"]
    return {"exact": part(rs, lambda r: r["exact"] == r["same"]), "words": part(rs, lambda r: r["words"] == r["same"]), "small": part(rs, lambda r: r["small"] == r["same"]),
            "asked": 1 - len(firm) / len(rs), "firm": part(firm, lambda r: (r["v"] == "same") == r["same"]),
            "same_right": part([r for r in rs if r["v"] == "same"], lambda r: r["same"]), "different_right": part([r for r in rs if r["v"] == "different"], lambda r: not r["same"])}


by = defaultdict(list)
for r in rows:
    by[r["id"]].append(r)
rnd, draws = random.Random(1), []
for _ in range(1000):
    draws.append(score([r for q in rnd.choices(list(by), k=len(by)) for r in by[q]]))
span = lambda f: [sorted(map(f, draws))[i] for i in (25, 974)]
pairs = [(v, [w for j, w in enumerate(r["votes"]) if j != i]) for r in rows if len(r["votes"]) > 2 for i, v in enumerate(r["votes"])]
pairs = [(v, sum(o) * 2 > len(o)) for v, o in pairs if sum(o) * 2 != len(o)]
one = [r for r in rows if len(r["votes"]) == 1]
out = {"pairs": len(rows), "questions": len(by), "same_share": part(rows, lambda r: r["same"]), "score": score(rows), "ranges": {k: span(lambda d: d[k]) for k in draws[0]}, "lead": span(lambda d: d["small"] - d["words"]),
       "counts": {v: [sum(r["v"] == v and r["same"] for r in rows), sum(r["v"] == v and not r["same"] for r in rows)] for v in ("same", "different", "ask a person")},
       "person": {"agree": part(pairs, lambda t: t[0] == t[1]), "ratings": len(pairs)}, "one_rating": len(one), "per_rating": {"ratings": sum(len(r["votes"]) for r in rows), "exact": each("exact"), "words": each("words"), "small": each("small"), "bem_published": 0.8966, "bem_published_tuned": 0.8984, "exact_published": 0.5469}}
(HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
