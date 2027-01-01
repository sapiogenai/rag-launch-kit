#!/usr/bin/env python3
"""Score a RAG run against a test set. Standard library only.

Usage: python score.py TEST_SET.csv RUN.jsonl [--k 5]

Exit codes: 0 = no access leaks, 1 = at least one leak, 2 = bad input.
"""
import argparse
import csv
import json
import sys


def split_ids(value):
    return [part.strip() for part in (value or "").split(";") if part.strip()]


def load_test_set(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = {"id", "question", "expected_ids", "forbidden_ids"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing columns: {', '.join(sorted(missing))}")
        tests = {}
        for row in reader:
            if row["id"] in tests:
                raise ValueError(f"{path}: duplicate id {row['id']!r}")
            tests[row["id"]] = {
                "question": row["question"],
                "expected": split_ids(row["expected_ids"]),
                "forbidden": split_ids(row["forbidden_ids"]),
            }
    if not tests:
        raise ValueError(f"{path}: no questions found")
    return tests


def load_run(path):
    run = {}
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
                key = str(record["id"])
            except (json.JSONDecodeError, KeyError, TypeError) as error:
                raise ValueError(f"{path}, line {number}: {error!r}") from error
            if key in run:
                raise ValueError(f"{path}, line {number}: duplicate id {key!r}")
            run[key] = record
    return run


def score(tests, run, k):
    missing = [key for key in tests if key not in run]
    if missing:
        raise ValueError(f"no run record for: {', '.join(missing)}")

    hits, ranks, citations, right_refusals, wrong_refusals = [], [], [], [], []
    leaks, problems = [], []

    for key, test in tests.items():
        record = run[key]
        retrieved = record.get("retrieved") or []
        cited = record.get("cited") or []
        refused = bool(record.get("refused"))

        # A leak counts at any rank, not only in the top k.
        leaked = sorted(set(test["forbidden"]) & (set(retrieved) | set(cited)))
        if leaked:
            leaks.append(key)
            problems.append((key, f"access leak: {', '.join(leaked)}"))

        if test["expected"]:
            position = next(
                (i for i, pid in enumerate(retrieved[:k], 1) if pid in test["expected"]), None
            )
            hits.append(position is not None)
            ranks.append(1 / position if position else 0.0)
            wrong_refusals.append(refused)
            if position is None:
                problems.append((key, "expected passage not retrieved"))
            if refused:
                problems.append((key, "refused an answerable question"))
            else:
                match = bool(set(cited) & set(test["expected"]))
                citations.append(match)
                if not match:
                    problems.append((key, "answer doesn't cite an expected passage"))
        else:
            right_refusals.append(refused)
            if not refused:
                problems.append((key, "answered a question the content doesn't cover"))

    return {
        "hits": hits,
        "ranks": ranks,
        "citations": citations,
        "right_refusals": right_refusals,
        "wrong_refusals": wrong_refusals,
        "leaks": leaks,
        "problems": problems,
    }


def share(values):
    if not values:
        return "n/a"
    return f"{sum(values) / len(values):.0%} ({sum(values)}/{len(values)})"


def report(tests, result, k):
    ranks = result["ranks"]
    mrr = f"{sum(ranks) / len(ranks):.2f}" if ranks else "n/a"
    rows = [
        ("Questions", str(len(tests))),
        (f"Hit rate at {k}", share(result["hits"])),
        ("Mean reciprocal rank", mrr),
        ("Citation match", share(result["citations"])),
        ("Correct refusals", share(result["right_refusals"])),
        ("Wrong refusals", share(result["wrong_refusals"])),
        ("Access leaks", str(len(result["leaks"]))),
    ]
    for label, value in rows:
        print(f"{label:<22}{value}")
    if result["problems"]:
        print("\nTo fix:")
        for key, text in result["problems"]:
            print(f"  {key}: {text}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Score a RAG run against a test set.")
    parser.add_argument("test_set")
    parser.add_argument("run")
    parser.add_argument("--k", type=int, default=5, help="how many results count (default 5)")
    args = parser.parse_args(argv)
    if args.k < 1:
        parser.error("--k must be at least 1")
    try:
        tests = load_test_set(args.test_set)
        result = score(tests, load_run(args.run), args.k)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    report(tests, result, args.k)
    return 1 if result["leaks"] else 0


if __name__ == "__main__":
    sys.exit(main())
