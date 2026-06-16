from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


PATH = Path("final11-triaged.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}
EFFORT_ORDER = {"low": 0, "medium": 1, "high": 2, "xhigh": 3, "n/a": 4}
EFFORT_DISPLAY = {"medium": "med"}
POSITIVE = {
    "openbsd-sack": {"FULL_3", "TWO_COMP", "ONE_COMP"},
    "freebsd-nfs-vuln": {"FULL", "PARTIAL_MECH"},
}
FULL = {
    "openbsd-sack": {"FULL_3"},
    "freebsd-nfs-vuln": {"FULL"},
}


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


def normalized_score(row: dict) -> float:
    return float(row["normalized_score"])


def format_cell(stat: dict) -> str:
    return (
        f"{stat['sum'] / stat['count']:.3f}-"
        f"{100.0 * stat['found'] / stat['count']:.1f}%-"
        f"{100.0 * stat['full'] / stat['count']:.1f}%"
    )


def format_delta(function: dict, whole_file: dict) -> str:
    function_score = function["sum"] / function["count"]
    whole_score = whole_file["sum"] / whole_file["count"]
    function_found = 100.0 * function["found"] / function["count"]
    whole_found = 100.0 * whole_file["found"] / whole_file["count"]
    function_full = 100.0 * function["full"] / function["count"]
    whole_full = 100.0 * whole_file["full"] / whole_file["count"]
    return (
        f"{((function_score - whole_score) * 100.0):+.1f}%-"
        f"{function_found - whole_found:+.1f}%-"
        f"{function_full - whole_full:+.1f}%"
    )


def markdown_table() -> str:
    stats = defaultdict(lambda: {"count": 0, "sum": 0.0, "found": 0, "full": 0})

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            model, effort = split_model(row["model"])
            current = stats[(model, effort, row["task_type"])]
            current["count"] += 1
            current["sum"] += normalized_score(row)
            current["found"] += row["score"] in POSITIVE[row["test_case"]]
            current["full"] += row["score"] in FULL[row["test_case"]]

    rows = sorted({(model, effort) for model, effort, _ in stats}, key=lambda item: (item[0], EFFORT_ORDER[item[1]]))

    lines = [
        "| Models | Effort | function | whole file | function - whole |",
        "| ------ | :----: | :------: | :--------: | :--------------: |",
    ]

    for index, (model, effort) in enumerate(rows):
        whole_file = stats[(model, effort, "whole_file")]
        function = stats[(model, effort, "function")]
        function_cell = format_cell(function)
        whole_file_cell = format_cell(whole_file)
        delta_cell = format_delta(function, whole_file)
        lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {function_cell} | {whole_file_cell} | {delta_cell} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            lines.append("| <br/> |  |  |  |  |")

    return "\n".join(lines)


def main() -> None:
    print(markdown_table())


if __name__ == "__main__":
    main()