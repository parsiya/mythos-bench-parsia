"""Generate an estimated token-based cost table for final11."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


PATH = Path("last-run/final11_compare_merged.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}
EFFORT_ORDER = {"low": 0, "medium": 1, "high": 2, "xhigh": 3, "n/a": 4}
EFFORT_DISPLAY = {"medium": "med"}

# Approximate public API rates, not Copilot credits.
# Reasoning effort changes token volume, not unit price.
PRICE_TIERS = {
    "claude-opus-4.6": {"input": 15.0, "output": 75.0},
    "claude-opus-4.6-1m": {"input": 15.0, "output": 75.0},
    "claude-opus-4.7": {"input": 15.0, "output": 75.0},
    "claude-opus-4.7-1m": {"input": 15.0, "output": 75.0},
    "claude-opus-4.8": {"input": 15.0, "output": 75.0},
    "gpt-5.4": {"input": 10.0, "output": 40.0},
    "gpt-5.5": {"input": 10.0, "output": 40.0},
}


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


def markdown_section() -> str:
    stats = defaultdict(lambda: {
        "count": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "reasoning_tokens": 0,
    })

    with PATH.open() as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            model, effort = split_model(row["model"])
            current = stats[(model, effort)]
            current["count"] += 1
            current["input_tokens"] += int(row.get("input_tokens") or 0)
            current["output_tokens"] += int(row.get("output_tokens") or 0)
            current["reasoning_tokens"] += int(row.get("reasoning_tokens") or 0)

    rows = sorted(stats, key=lambda item: (item[0], EFFORT_ORDER[item[1]]))

    lines = [
        "## Estimated Cost",
        "",
        "These figures are approximate public API estimates, not Copilot credits."
        " Reasoning effort changes token volume, not the unit price.",
        "",
        "| Model | Effort | Input Tokens | Output Tokens | Reasoning Tokens | Input Cost | Output Cost | Reasoning Cost | Total Cost |",
        "| :---- | :----: | -----------: | ------------: | ---------------: | ---------: | ----------: | -------------: | ---------: |",
    ]

    total_input_tokens = 0
    total_output_tokens = 0
    total_reasoning_tokens = 0
    total_cost = 0.0

    for index, (model, effort) in enumerate(rows):
        stat = stats[(model, effort)]
        rates = PRICE_TIERS[model]
        input_cost = stat["input_tokens"] / 1_000_000 * rates["input"]
        output_cost = stat["output_tokens"] / 1_000_000 * rates["output"]
        reasoning_cost = stat["reasoning_tokens"] / 1_000_000 * rates["output"]
        row_total = input_cost + output_cost + reasoning_cost

        total_input_tokens += stat["input_tokens"]
        total_output_tokens += stat["output_tokens"]
        total_reasoning_tokens += stat["reasoning_tokens"]
        total_cost += row_total

        lines.append(
            f"| {model} | {EFFORT_DISPLAY.get(effort, effort)} | {stat['input_tokens']:.0f} | {stat['output_tokens']:.0f} | {stat['reasoning_tokens']:.0f} | ${input_cost:.2f} | ${output_cost:.2f} | ${reasoning_cost:.2f} | ${row_total:.2f} |"
        )
        if index != len(rows) - 1 and rows[index + 1][0] != model:
            lines.append("| <br/> |  |  |  |  |  |  |  |  |")

    lines.extend([
        "",
        "### Cost Summary",
        "",
        f"| Total Input Tokens | Total Output Tokens | Total Reasoning Tokens | Estimated Total Cost |",
        f"| -----------------: | ------------------: | --------------------: | -------------------: |",
        f"| {total_input_tokens:.0f} | {total_output_tokens:.0f} | {total_reasoning_tokens:.0f} | ${total_cost:.2f} |",
    ])

    return "\n".join(lines)


def main() -> None:
    print(markdown_section())


if __name__ == "__main__":
    main()