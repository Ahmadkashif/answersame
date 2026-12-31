"""Fit the small trees on the train and dev parts, and set the two cut-offs so each firm verdict is right about 95% of the time on dev questions held out of the fit."""
import json
import sys

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupKFold

sys.path[:0] = ["scripts"]
from answersame.compare import NAMES, compare
from answersame.model import HERE, chance, tidy
from load import load

tr, dv = load("train"), load("dev")
f = lambda R: (np.array([compare(r["question"], r["right"], r["given"])[0] for r in R]), np.array([r["same"] for r in R]))
(xt, yt), (xd, yd) = f(tr), f(dv)
new = lambda: HistGradientBoostingClassifier(max_iter=150, max_leaf_nodes=8, learning_rate=0.08, min_samples_leaf=30, l2_regularization=2, early_stopping=False)
p = np.zeros(len(yd))
for a, b in GroupKFold(6).split(xd, yd, [r["id"] for r in dv]):
    p[b] = new().fit(np.vstack([xt, xd[a]]), np.r_[yt, yd[a]]).predict_proba(xd[b])[:, 1]
grid = np.linspace(0.02, 0.98, 97)
hi = next(float(t) for t in grid if t >= 0.5 and yd[p >= t].mean() >= 0.95)
lo = next(float(t) for t in grid[::-1] if t <= 0.5 and (~yd[p <= t]).mean() >= 0.95)


def words_f1(r):
    from collections import Counter
    a, b = tidy(r["right"]).split(), tidy(r["given"]).split()
    c = sum((Counter(a) & Counter(b)).values())
    return 2 * c / (len(a) + len(b)) if c else 0.0


s, y = np.array([words_f1(r) for r in tr + dv]), np.r_[yt, yd]
cut = max(np.linspace(0, 1, 101), key=lambda t: ((s > t) == y).mean())
m = new().fit(np.vstack([xt, xd]), y)
trees = [[[round(float(m._baseline_prediction.ravel()[0]), 5)][0]]]
for (t,) in m._predictors:
    trees.append([round(float(n["value"]), 5) if n["is_leaf"] else [int(n["feature_idx"]), float(n["num_threshold"]), int(n["left"]), int(n["right"])] for n in t.nodes])
HERE.mkdir(exist_ok=True)
(HERE / "model.json").write_text(json.dumps({"names": NAMES, "same_from": round(hi, 2), "different_to": round(lo, 2), "shared_words_cut": round(float(cut), 2), "pairs": len(y), "trees": trees}, separators=(",", ":")) + "\n")
gap = max(abs(chance(list(map(float, r)), trees) - q) for r, q in zip(xd[:800], m.predict_proba(xd[:800])[:, 1]))
print("pairs", len(y), "dev right", round(((p > 0.5) == yd).mean(), 4), "cuts", hi, lo, "asked", round(((p < hi) & (p > lo)).mean(), 3), "shared words cut", cut, "gap", round(gap, 6))
