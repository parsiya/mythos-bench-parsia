"""Generate time-to-first-token stats by model and reasoning effort."""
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
        "ttft_sum": 0.0,
        "ttft_min": float("inf"),
        "ttft_max": 0.0,
    })

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            model, effort = split_model(row["model"])
            current = stats[(model, effort)]
            ttft = row.get("time_to_first_token_ms", 0)
            if ttft > 0:
                current["count"] += 1
                current["ttft_sum"] += ttft
                current["ttft_min"] = min(current["ttft_min"], ttft)
                current["ttft_max"] = max(current["ttft_max"], ttft)

    rows = sorted({(model, effort) for model, effort in stats}, key=lambda item: (item[0], EFFORT_ORDER[item[1]]))

    lines = [
        "| Model | Effort | Avg TTFT (s) | Min (s) | Max (s) |",
        "| :---- | :----: | :----------: | :-----: | :-----: |",
    ]

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        if stat["count"] > 0:
            ttft_avg = (stat["ttft_sum"] / stat["count"]) / 1000.0
            ttft_min = stat["ttft_min"] / 1000.0
            ttft_max = stat["ttft_max"] / 1000.0
        else:
            ttft_avg = ttft_min = ttft_max = 0.0
        
        lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {ttft_avg:.2f} | {ttft_min:.2f} | {ttft_max:.2f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            lines.append("| <br/> |  |  |  |  |")

    return "\n".join(lines)


def main() -> None:
    print(markdown_table())


if __name__ == "__main__":
    main()
