"""Generate token breakdown stats by model and reasoning effort."""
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
        "input_tokens": 0,
        "output_tokens": 0,
        "reasoning_tokens": 0,
        "cache_read_tokens": 0,
        "cache_write_tokens": 0,
        "current_tokens": 0,
        "conversation_tokens": 0,
        "system_tokens": 0,
        "total_tokens": 0,
    })

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            model, effort = split_model(row["model"])
            current = stats[(model, effort)]
            current["count"] += 1
            current["input_tokens"] += row.get("input_tokens", 0)
            current["output_tokens"] += row.get("output_tokens", 0)
            current["reasoning_tokens"] += row.get("reasoning_tokens", 0)
            current["cache_read_tokens"] += row.get("cache_read_tokens", 0)
            current["cache_write_tokens"] += row.get("cache_write_tokens", 0)
            current["current_tokens"] += row.get("current_tokens", 0)
            current["conversation_tokens"] += row.get("conversation_tokens", 0)
            current["system_tokens"] += row.get("system_tokens", 0)
            current["total_tokens"] += (
                row.get("input_tokens", 0)
                + row.get("output_tokens", 0)
                + row.get("reasoning_tokens", 0)
                + row.get("system_tokens", 0)
            )

    rows = sorted({(model, effort) for model, effort in stats}, key=lambda item: (item[0], EFFORT_ORDER[item[1]]))

    lines = [
        "| Model | Effort | Input | Output | Reasoning | Cache Read | Cache Write | System |",
        "| :---- | :----: | :---: | :----: | :-------: | :--------: | :---------: | :----: |",
    ]

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        count = stat["count"]
        input_avg = stat["input_tokens"] / count
        output_avg = stat["output_tokens"] / count
        reasoning_avg = stat["reasoning_tokens"] / count
        cache_read_avg = stat["cache_read_tokens"] / count
        cache_write_avg = stat["cache_write_tokens"] / count
        system_avg = stat["system_tokens"] / count

        lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {input_avg:.0f} | {output_avg:.0f} | {reasoning_avg:.0f} | {cache_read_avg:.0f} | {cache_write_avg:.0f} | {system_avg:.0f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            lines.append("| <br/> |  |  |  |  |  |  |  |")

    lines.extend([
        "",
        "### Token Breakdown (Core Tokens Only)",
        "",
        "This table shows average tokens for core metrics only: input, output, reasoning, and system (excluding cache columns).",
        "",
        "| Model | Effort | Input | Output | Reasoning | System | Total |",
        "| :---- | :----: | :---: | :----: | :-------: | :----: | :---: |",
    ])

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        count = stat["count"]
        core_total_avg = stat["total_tokens"] / count
        lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {stat['input_tokens'] / count:.0f} | {stat['output_tokens'] / count:.0f} | {stat['reasoning_tokens'] / count:.0f} | {stat['system_tokens'] / count:.0f} | {core_total_avg:.0f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            lines.append("| <br/> |  |  |  |  |  |  |")

    lines.extend([
        "",
        "### Token Breakdown (Core Tokens Only) - Totals",
        "",
        "This table keeps the same row layout as above, but reports total tokens.",
        "",
        "| Model | Effort | Input | Output | Reasoning | System | Total |",
        "| :---- | :----: | :---: | :----: | :-------: | :----: | :---: |",
    ])

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {stat['input_tokens']:.0f} | {stat['output_tokens']:.0f} | {stat['reasoning_tokens']:.0f} | {stat['system_tokens']:.0f} | {stat['total_tokens']:.0f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            lines.append("| <br/> |  |  |  |  |  |  |")

    return "\n".join(lines)


def main() -> None:
    print(markdown_table())


if __name__ == "__main__":
    main()
