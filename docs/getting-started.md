# Getting started

This guide takes you from the built-in example to a first score for your own system.

## 1. Run the example

Download or clone the [repository](https://github.com/sapiogenai/rag-launch-kit), open a terminal in its folder and run:

```bash
python score.py examples/test_set.csv examples/run.jsonl
```

You should see a report that starts with `Questions 6` and ends with a list called `To fix`. The example has mistakes in it on purpose.

## 2. Collect questions

Copy `templates/test_set.csv` to a new file, such as `my_test_set.csv`. Start with about 30 real questions from tickets, chats or emails, and keep the spelling mistakes. Remove names and other personal details first.

A useful set has four kinds of question:

| Kind | Example | `expected_ids` | `forbidden_ids` |
| --- | --- | --- | --- |
| Everyday question | how long is the warranty on a refurbished unit | The passage with the answer | Empty |
| Exact code or part number | error E-417 after firmware update | The passage with that code | Empty |
| Not covered by your content | do you ship to iceland | Empty | Empty |
| Not for this user | what discount do resellers get | Empty | The internal passage |

People often skip the last two kinds. Without them, the report can't show you made-up answers or access leaks.

## 3. Find the expected passages

For each question, open the source document and find the passage that answers it. Write its ID in `expected_ids`. If either of two passages is enough, list both with a `;` between them. The script counts a hit when it finds at least one.

Do this from the documents and not from your system's own search results. If you copy the IDs from the search, the test will agree with the search even when it's wrong.

## 4. Log a run

The script needs one line of JSON for each question. This example reads your test set, asks your system each question and writes the log:

```python
import csv
import json

from my_rag_system import ask  # replace this with your own function

with open("my_test_set.csv", newline="", encoding="utf-8-sig") as tests, \
        open("my_run.jsonl", "w", encoding="utf-8") as log:
    for row in csv.DictReader(tests):
        answer = ask(row["question"], role=row["role"])
        log.write(json.dumps({
            "id": row["id"],
            "retrieved": answer["retrieved"],  # passage IDs, best first
            "cited": answer["cited"],          # passage IDs the answer links to
            "refused": answer["refused"],      # True if it said it didn't know
        }) + "\n")
```

Two details matter here:

- **Use the role.** Run each question with the access rights of the user in the `role` column. A test that runs as an administrator can't find access leaks.
- **Log what the model received.** If you rerank or filter the results, save the list after that step, in its final order.

## 5. Score it

```bash
python score.py my_test_set.csv my_run.jsonl --k 5
```

Set `--k` to the number of passages that your system sends to the model. Keep the report, because the next one only means something beside it.

Next, see [how to read the scores](reading-the-scores.md).
