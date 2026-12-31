# Status: done

- **Tests:** `41 passed in 0.36s` (`uv run pytest`). One of them needs the downloaded data and is skipped without it.
- **Demo:** `uv run answersame demo` (offline, under a second, writes `demo/index.html`)

| Criterion | Evidence |
|---|---|
| 1. Same thing, other writing | `test_pieces_match`, `test_same` |
| 2. A clash is never "same" | `test_clash_is_never_same`, `test_initials_go_to_a_person` |
| 3. Verdict with a reason | `test_reasons`, `test_odd_text_does_not_break` |
| 4. Files | `test_grade_csv_and_json`, `test_bad_files` |
| 5. Demo | `test_demo_page_is_self_contained` |
| 6. Measured | `scripts/final.py`, `src/answersame/data/results.json`, table in the README |

## Known gaps

- Not measured on freely worded chat answers.
- It does not know meanings, so a synonym with no shared word comes out as different.
- A simpler trial was scored on the test part once while the dataset was being chosen.
