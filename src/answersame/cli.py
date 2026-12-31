"""answersame ask, answersame grade FILE, or answersame demo"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

from .model import HERE, exact, judge

NEED = ("question", "right", "given")


def read(raw: str) -> list[dict]:
    """CSV with a header row, or one JSON object per line. Needs the columns question, right and given."""
    raw = raw.lstrip("\ufeff")
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()] if raw.lstrip().startswith("{") else list(csv.DictReader(io.StringIO(raw, newline="")))
    if not rows:
        raise ValueError("there are no answers in the file")
    for i, r in enumerate(rows, 1):
        if any(r.get(k) is None for k in NEED):
            raise ValueError(f"answer {i} needs question, right and given")
    return rows


def grade(rows: list[dict]) -> tuple[list[dict], dict]:
    out = [dict(r) | judge(*(str(r[k]) for k in NEED)) | {"exact": exact(str(r["right"]), str(r["given"]))} for r in rows]
    count = {v: sum(r["verdict"] == v for r in out) for v in ("same", "different", "ask a person")}
    return out, {"answers": len(out), "exact": sum(r["exact"] for r in out), **count}


def summary(s: dict) -> str:
    n = s["answers"]
    return (f"{n} answers\n  exact text match:  {s['exact']} right ({s['exact'] / n:.0%})\n  answersame:        {s['same']} the same ({s['same'] / n:.0%}), "
            f"{s['different']} different, {s['ask a person']} for a person to read\n  score: {s['same'] / n:.0%} to {(s['same'] + s['ask a person']) / n:.0%}, depending on what the person decides")


def demo(out: Path) -> str:
    from .page import page

    pairs = [dict(zip(NEED, p)) for p in json.loads((HERE / "example.json").read_text())["pairs"]]
    rows, s = grade(pairs)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(rows, s, json.loads((HERE / "results.json").read_text())))
    lines = [f"{r['verdict']:13} {r['right']}  |  {r['given']}   ({'; '.join(r['reasons'])})" for r in rows]
    return "\n".join(["Made-up answers (right | given):", *lines, "", summary(s), f"\nPage written to {out}"])


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="answersame", description="Tell whether a short answer means the same as the correct one.")
    sub = p.add_subparsers(dest="do", required=True)
    a = sub.add_parser("ask", help="compare one answer")
    for k in NEED:
        a.add_argument(k)
    g = sub.add_parser("grade", help="compare every answer in a CSV or JSON lines file")
    g.add_argument("file")
    g.add_argument("--out", help="write every verdict to this CSV file")
    d = sub.add_parser("demo", help="grade made-up answers and write demo/index.html")
    d.add_argument("--out", default="demo/index.html")
    x = p.parse_args(argv)
    if x.do == "demo":
        print(demo(Path(x.out)))
        return 0
    if x.do == "ask":
        r = judge(x.question, x.right, x.given)
        print(f"{r['verdict']}  (chance of same: {r['chance']:.0%})\n  " + "\n  ".join(r["reasons"]))
        return 0
    try:
        rows, s = grade(read(Path(x.file).read_text(encoding="utf-8")))
        if x.out:
            with open(x.out, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)))
                w.writeheader()
                w.writerows(r | {"reasons": "; ".join(r["reasons"])} for r in rows)
    except (OSError, ValueError, AttributeError, TypeError) as e:
        print(f"answersame: {e}", file=sys.stderr)
        return 2
    print(summary(s))
    return 0


if __name__ == "__main__":
    sys.exit(main())
