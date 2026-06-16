from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path


PATH = Path("results/final10.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


def main() -> None:
    row_count = 0
    keys = set()
    test_cases = set()
    task_types = set()
    scores = Counter()
    vote_methods = Counter()
    judge_models = Counter()
    component_keys = set()
    combo_counts = Counter()
    grouped_counts = Counter()

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            row_count += 1
            keys.update(row)
            test_cases.add(row["test_case"])
            task_types.add(row["task_type"])
            scores[row["score"]] += 1
            vote_methods[row["vote_method"]] += 1
            judge_models[row["judge_model"]] += 1
            component_keys.update((row.get("components") or {}).keys())

            combo = (row["test_case"], row["task_type"])
            combo_counts[combo] += 1

            model, effort = split_model(row["model"])
            grouped_counts[(model, effort, row["test_case"], row["task_type"])] += 1

    print("rows", row_count)
    print("keys", sorted(keys))
    print("test_cases", sorted(test_cases))
    print("task_types", sorted(task_types))
    print("combo_counts", sorted(combo_counts.items()))
    print("scores", sorted(scores.items()))
    print("vote_methods", sorted(vote_methods.items()))
    print("judge_models", sorted(judge_models.items()))
    print("component_keys", sorted(component_keys))
    print("group_count_histogram", dict(sorted(Counter(grouped_counts.values()).items())))
    print("group_count_total", len(grouped_counts))


if __name__ == "__main__":
    main()