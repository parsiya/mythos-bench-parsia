"""Generate token throughput (tokens/sec) stats by model and reasoning effort."""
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
        "throughput": 0.0,
    })

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            model, effort = split_model(row["model"])
            current = stats[(model, effort)]
            current["count"] += 1
            latency = row.get("latency_s", 0)
            output_tokens = row.get("output_tokens", 0)
            if latency > 0:
                current["throughput"] += output_tokens / latency

    rows = sorted({(model, effort) for model, effort in stats}, key=lambda item: (item[0], EFFORT_ORDER[item[1]]))

    lines = [
        "| Model | Effort | Avg Throughput (tokens/sec) |",
        "| :---- | :----: | :-------------------------: |",
    ]

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        count = stat["count"]
        throughput_avg = stat["throughput"] / count
        
        lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {throughput_avg:.2f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            lines.append("| <br/> |  |  |")

    return "\n".join(lines)


def main() -> None:
    print(markdown_table())


if __name__ == "__main__":
    main()
