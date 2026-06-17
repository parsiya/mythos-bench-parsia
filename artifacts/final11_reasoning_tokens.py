"""Generate reasoning tokens stats by model and reasoning effort."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


PATH = Path("last-run/final11_compare_merged.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}
EFFORT_ORDER = {"low": 0, "medium": 1, "high": 2, "xhigh": 3, "n/a": 4}
EFFORT_DISPLAY = {"medium": "med"}


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


def markdown_table() -> str:
    stats = defaultdict(lambda: {
        "count": 0,
        "reasoning_tokens": 0,
    })

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            model, effort = split_model(row["model"])
            current = stats[(model, effort)]
            current["count"] += 1
            current["reasoning_tokens"] += row.get("reasoning_tokens", 0)

    rows = sorted({(model, effort) for model, effort in stats}, key=lambda item: (item[0], EFFORT_ORDER[item[1]]))

    avg_lines = [
        "| Model | Effort | Avg Reasoning Tokens |",
        "| :---- | :----: | :------------------: |",
    ]

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        count = stat["count"]
        reasoning_avg = stat["reasoning_tokens"] / count
        
        avg_lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {reasoning_avg:.0f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            avg_lines.append("| <br/> |  |  |")

    total_lines = [
        "",
        "### Reasoning Tokens by Model and Effort - Totals",
        "",
        "This table keeps the same row layout as above, but reports total reasoning tokens.",
        "",
        "| Model | Effort | Total Reasoning Tokens |",
        "| :---- | :----: | :--------------------: |",
    ]

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        total_lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {stat['reasoning_tokens']:.0f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            total_lines.append("| <br/> |  |  |")

    return "\n".join(avg_lines + total_lines)


def main() -> None:
    print(markdown_table())


if __name__ == "__main__":
    main()
