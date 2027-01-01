# Automation and errors

## Run the check on every change

The script ends with an exit code that a build server can read:

| Code | Meaning |
| --- | --- |
| 0 | The files were read and there are no access leaks |
| 1 | At least one access leak |
| 2 | A file is missing or has a mistake in it |

Only leaks fail a build. A lower hit rate doesn't, because the right target depends on your content. Save the report with each build and compare it with the last one.

In GitHub Actions, add two steps to a job that already checks out your code and sets up Python:

```yaml
- name: Run the test questions
  run: python log_run.py

- name: Score the run
  run: python score.py my_test_set.csv my_run.jsonl --k 5
```

Here `log_run.py` is your own script from step 4 of [Getting started](getting-started.md).

## When to run it again

- The documents change, or you index them again
- You change how documents are split
- You change the search settings, the reranker or the number of passages
- You change the model or the prompt
- You add a user role or edit access rights

## Error messages

| Message | What to do |
| --- | --- |
| `no run record for: q6` | The log has no line for that question. Your system may have stopped halfway, so run it again |
| `duplicate id 'q1'` | The same question ID appears twice. This often means that new lines were added to an old log. Start with an empty file |
| `missing columns: expected_ids, forbidden_ids` | The header row is different from the template. Copy the first line of `templates/test_set.csv` |
| `no questions found` | The test set has a header row and nothing under it |
| `JSONDecodeError` with a line number | That line isn't complete JSON. Write each record with `json.dumps`, one to a line |

## Mistakes that give no error

- **Different ID styles.** `Returns#1` and `returns#1` are two different IDs to the script. If the hit rate is 0%, compare the IDs in both files first.
- **Old expected IDs.** If you split the documents in a new way, the passage IDs can change. Update `expected_ids` before you compare scores.
- **Extra lines in the log.** A record whose ID isn't in the test set is ignored.
- **An empty `cited` list.** If your system doesn't record citations, every answer counts as a citation miss. Ignore that line of the report until it does.
