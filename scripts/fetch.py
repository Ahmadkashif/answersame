"""Download the rated answer pairs into data/ (25 MB)."""
import urllib.request
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
DATA.mkdir(exist_ok=True)
for ours, theirs in (("train", "train"), ("dev", "ae_dev"), ("test", "ae_test")):
    urllib.request.urlretrieve(f"https://raw.githubusercontent.com/google-research-datasets/answer-equivalence-dataset/main/v1/{theirs}.jsonl", DATA / f"{ours}.jsonl")
    print(ours, (DATA / f"{ours}.jsonl").stat().st_size)
