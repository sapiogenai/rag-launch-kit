# Worked example: fixing a bad run

This page repairs the example run in the order that we suggest for a real one: access first, then search, then the answer. The system is made up, but you can paste the lines below into files and get the same reports.

## The starting point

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

## Fix 1: the access leak

In q4, a customer asked about reseller discounts and the system found an internal price list. Telling the model to keep it secret isn't a fix, because the passage has already reached the prompt.

Put the permission rule inside the search query, so the passage is never returned for this role. The log line for q4 then looks like this:

```json
{"id": "q4", "retrieved": ["pricing#1"], "cited": [], "refused": true}
```

Copy `examples/run.jsonl` to `my_run.jsonl`, replace the q4 line and score it again. Two problems are gone at once:

```text
Correct refusals      100% (2/2)
Access leaks          0
```

The other scores haven't changed, so the filter didn't hide a passage that the other questions need.

## Fix 2: the passage that wasn't found

In q3, a customer asked "can i return an opened box", and the returns passage never came up. Find out why before you change a setting:

- Is the passage in the index at all? Look it up by its ID.
- Does it make sense when read alone, or did the split cut off its heading?
- Does it use other words than the customer, such as "unsealed item"?

Suppose that the heading was cut off and the passage was indexed again with it. The refusal goes away as well, because the system now has something to answer from:

```json
{"id": "q3", "retrieved": ["returns#1", "shipping#2"], "cited": ["returns#1"], "refused": false}
```

## Fix 3: the right passage in the wrong place

In q2, the passage about error E-417 was in third place, and the answer used the first one. A reranking step, or keyword search for the exact code, can move it up:

```json
{"id": "q2", "retrieved": ["firmware#4", "firmware#1", "firmware#2"], "cited": ["firmware#4"], "refused": false}
```

## The final report

```text
Questions             6
Hit rate at 5         100% (4/4)
Mean reciprocal rank  0.88
Citation match        100% (4/4)
Correct refusals      100% (2/2)
Wrong refusals        0% (0/4)
Access leaks          0
```

The mean reciprocal rank isn't 1.00, because the passage for q6 is still in second place. Its answer cites the right passage, so it can stay as it is.

## What to take from this

- Change one thing at a time and score after each change. Three changes in one run can hide a new fault.
- Run the whole test set each time, and not only the questions that failed.
- A perfect score on six questions is no reason to launch. Add every failed question from your pilot to the test set.
