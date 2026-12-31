# Data used

| What | Where | Licence, as quoted | In this repo |
|---|---|---|---|
| Answer Equivalence, train, dev and test | https://github.com/google-research-datasets/answer-equivalence-dataset | LICENSE file: "Apache License Version 2.0, January 2004" | No. Only the fitted trees and scores |
| The passages and questions inside it come from SQuAD | https://rajpurkar.github.io/SQuAD-explorer/ | "distributed under the CC BY-SA 4.0 license" | No text from it |

Fetched on 2026-12-31 as plain file downloads (`scripts/fetch.py`).

Google's published scores are quoted from table 4 of https://arxiv.org/abs/2202.07654, read on 2026-12-31. `src/answersame/data/example.json` and `examples/answers.csv` are made up.
