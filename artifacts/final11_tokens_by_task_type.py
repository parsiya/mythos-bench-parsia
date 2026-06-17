"""Generate token stats by task type (whole_file vs function)."""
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
        "latency": 0.0,
    })

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            model, effort = split_model(row["model"])
            task_type = row.get("task_type", "unknown")
            key = (model, effort, task_type)
            current = stats[key]
            current["count"] += 1
            current["input_tokens"] += row.get("input_tokens", 0)
            current["output_tokens"] += row.get("output_tokens", 0)
            current["latency"] += row.get("latency_s", 0)

    # Organize by model/effort first
    model_efforts = sorted({(model, effort) for model, effort, _ in stats}, 
                          key=lambda item: (item[0], EFFORT_ORDER[item[1]]))

    lines = [
        "| Model | Effort | Task Type | Avg Input | Avg Output | Avg Latency (s) |",
        "| :---- | :----: | :-------: | :-------: | :--------: | :-------------: |",
    ]

    for model_idx, (model, effort) in enumerate(model_efforts):
        # Get both task types for this model/effort pair
        whole_file = stats[(model, effort, "whole_file")]
        function = stats[(model, effort, "function")]
        
        # Add rows for both task types
        for task_idx, (task_type, stat) in enumerate([("whole_file", whole_file), ("function", function)]):
            if stat["count"] > 0:
                input_avg = stat["input_tokens"] / stat["count"]
                output_avg = stat["output_tokens"] / stat["count"]
                latency_avg = stat["latency"] / stat["count"]
                
                if task_idx == 0:
                    # First task type shows model/effort
                    lines.append(
                        f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {task_type} | {input_avg:.0f} | {output_avg:.0f} | {latency_avg:.2f} |"
                    )
                else:
                    # Second task type is blank for model/effort columns
                    lines.append(
                        f"| | | {task_type} | {input_avg:.0f} | {output_avg:.0f} | {latency_avg:.2f} |"
                    )
        
        if model_idx != len(model_efforts) - 1 and model_efforts[model_idx + 1][0] != model:
            lines.append("| <br/> |  |  |  |  |  |")

    return "\n".join(lines)


def main() -> None:
    print(markdown_table())


if __name__ == "__main__":
    main()
