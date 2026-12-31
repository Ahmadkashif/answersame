"""Read the rated answer pairs. A pair rated by several people takes the side most of them chose; an even split counts as neither."""
import json
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"


def load(part):
    groups = {}
    for line in open(DATA / f"{part}.jsonl"):
        d = json.loads(line)
        groups.setdefault((d["qid"], d["question"], d["reference"], d["candidate"]), []).append(d["label"] == "equivalent")
    return [{"id": k[0], "question": k[1], "right": k[2], "given": k[3], "votes": v, "same": sum(v) * 2 > len(v)} for k, v in groups.items() if sum(v) * 2 != len(v)]
