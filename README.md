# answersame

Tests of AI systems often mark a right answer wrong because it is written another way, such as "fifty-seven" for "57 ships". answersame compares a short answer with the correct one and says same, different or ask a person, with the reason.

![An exam sheet with made-up answers marked same, different or ask a person](demo/screenshot.png)

## Quick start

```sh
uv sync
uv run answersame demo                                   # made-up answers, writes demo/index.html
uv run answersame ask "How many ships were lost?" "57 ships" "fifty-seven"
uv run answersame grade examples/answers.csv --out marked.csv
```

A file to grade needs the columns `question`, `right` and `given`, as CSV or JSON lines.

```
10 answers
  exact text match:  0 right (0%)
  answersame:        4 the same (40%), 3 different, 3 for a person to read
  score: 40% to 70%, depending on what the person decides
```

## How it works

1. Both answers are tidied: "fifty-seven" becomes 57, "$1.5 million" becomes 1500000 dollar, word endings go.
2. It lists what is missing and what was added, and sets aside words the question already had.
3. 150 small decision trees turn 46 such facts into a chance that the two mean the same. They were fitted on 11,817 pairs judged by people.
4. A high chance gives "same", a low one "different", and the rest goes to a person. A clash in a number, a "not" or an opposite word can never give "same". Initials go to a person.

No language model runs. It is plain Python with no packages, and the trees take 31 KB.

## Results

Google Research's Answer Equivalence set has people's verdicts on whether two short answers mean the same. The test part has 5,817 pairs on 2,342 questions, none of them used for fitting.

| | Agrees with people |
|---|---|
| Exact text match | 61.4% |
| Counting shared words, cut-off set on the fitting data | 81.2% |
| **answersame, forced to choose every time** | **89.9%** (likely range 88.9 to 90.8) |
| **answersame, firm verdicts only** | **94.5%**, with 10.4% of pairs passed to a person |

- When it says "same", people agree 95.7% of the time. When it says "different", 93.8%. I aimed for 95% on both.
- **Against Google's own model (BEM):** the [paper](https://arxiv.org/abs/2202.07654) reports 89.7% for a model with 110 million settings, counted over single ratings. Counted that way, answersame gets 89.6%, exact match 54.7% and shared words 83.0%. The paper gives the same 54.7% for exact match, so the counts line up. I did not run BEM myself.
- **The test part had been scored before.** While choosing this dataset I tried a simpler set of facts on it once, and got 89.0%. The final version was designed on the other parts and scored once.

## Limits

- The answers in the data are short phrases copied from Wikipedia passages by three question answering models. Freely worded answers from a chat model differ more, so expect lower agreement. I have not measured how much.
- It does not know meanings. "One month" for "30 days" and "navy" for "dark blue" come out as different.
- The data's judges were strict: they often called an answer different for leaving out a detail. Your own rule may be looser.
- Pairs where the judges split evenly are left out of the test.
- English only, one correct answer at a time.

## Data

Answer Equivalence, Google Research, Apache 2.0. Its text is not in this repo; `scripts/fetch.py` downloads it. See [DATA_LICENSES.md](DATA_LICENSES.md). To repeat the measurements: `uv run python scripts/fetch.py`, `scripts/fit.py`, `scripts/final.py`.

MIT licence for the code.
