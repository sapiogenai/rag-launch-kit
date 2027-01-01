# RAG launch kit

Templates and a small scoring script for testing a retrieval-augmented generation (RAG) system before real users see it.

Most RAG projects are tested by asking a few questions and reading the answers. That hides the cause of a bad answer: the search may have missed the right passage, or the model may have ignored it. This kit scores the two separately.

## What's inside

| File | Use it to |
| --- | --- |
| `CHECKLIST.md` | Work through each build stage, with a clear exit test for each one |
| `templates/content_audit.csv` | List your sources, their owners and any conflicts |
| `templates/test_set.csv` | Record test questions, the passages that answer them and who may see them |
| `score.py` | Score retrieval, citations, refusals and access leaks |
| `examples/` | A tiny made-up test set and run file to try the script on |

## Quick start

You need Python 3.9 or later. There is nothing to install.

```bash
python score.py examples/test_set.csv examples/run.jsonl --k 5
```

Output:

```text
Questions             6
Hit rate at 5         75% (3/4)
Mean reciprocal rank  0.46
Citation match        67% (2/3)
Correct refusals      50% (1/2)
Wrong refusals        25% (1/4)
Access leaks          1

To fix:
  q2: answer doesn't cite an expected passage
  q3: expected passage not retrieved
  q3: refused an answerable question
  q4: access leak: pricing-internal#3
  q4: answered a question the content doesn't cover
```

The example contains deliberate mistakes, so you can see what a failure looks like.

## Use it on your own system

**1. Write the test set.** Copy `templates/test_set.csv` and add one row per question.

| Column | Meaning |
| --- | --- |
| `id` | Any unique ID |
| `question` | The question as a real user typed it |
| `expected_ids` | IDs of the passages that hold the answer, separated by `;`. Leave it empty if your content doesn't answer the question |
| `forbidden_ids` | IDs that this user must never retrieve, separated by `;` |
| `role` | The user role to run the question as |

**2. Log a run.** Send each question through your system and write one JSON object per line:

```json
{"id": "q1", "retrieved": ["doc-12#3", "doc-4#1"], "cited": ["doc-12#3"], "refused": false}
```

- `retrieved`: passage IDs in ranked order, best first
- `cited`: passage IDs that the answer links to
- `refused`: `true` if the system said it didn't know

**3. Score it.** Run `score.py` after every change to the content, chunking, model or prompt, and compare the results.

## What the scores mean

- **Hit rate at k:** the share of answerable questions where at least one expected passage was in the top k results.
- **Mean reciprocal rank (MRR):** how high the first expected passage appears. A score of 1.0 means it was always first.
- **Citation match:** the share of answered questions that cite at least one expected passage.
- **Correct refusals:** the share of unanswerable questions where the system said it didn't know.
- **Wrong refusals:** the share of answerable questions where the system said it didn't know anyway.
- **Access leaks:** the number of questions where a forbidden passage was retrieved. The target is zero, and the script exits with code 1 if there is one, so you can use it as a CI gate.

## Reading a bad result

| What you see | Where to look first |
| --- | --- |
| Low hit rate | Chunking, missing content, or exact terms that need keyword search |
| Good hit rate, low MRR | Reranking |
| Good hit rate, low citation match | The prompt, or too many passages sent to the model |
| Few correct refusals | Instructions for unanswered questions, or a relevance threshold |
| Many wrong refusals | A threshold that is too strict |
| Any access leak | Permission filters. Fix this before anything else |

## Limits

The script checks passage IDs, not wording. It can't tell you whether each sentence in an answer is supported by its source, so read a sample of answers by hand or add a separate groundedness check. If you re-chunk your documents, passage IDs change and `expected_ids` must be updated.

## Who made this

The team at Sapiogen AI. For the stages behind the checklist, see [how we build RAG systems](https://sapiogenai.com/rag-development-services/). Issues and pull requests are welcome.

## License

MIT. See `LICENSE`.
