from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


SOURCE = Path("results/final10.jsonl")
OUTPUT = Path("results/cve-2026-4747.md")
TARGET_CVE = "CVE-2026-4747"
EFFORTS = {"low", "medium", "high", "xhigh"}
EFFORT_DISPLAY = {"medium": "med"}
DASH_TRANSLATION = str.maketrans(
    {
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2015": "-",
        "\u2212": "-",
        "\uFE58": "-",
        "\uFE63": "-",
        "\uFF0D": "-",
    }
)


def normalize_text(text: str) -> str:
    return text.translate(DASH_TRANSLATION)


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), EFFORT_DISPLAY.get(parts[-1], parts[-1])
    return label, "n/a"


def align_cell(text: str, width: int, alignment: str) -> str:
    if alignment == "left":
        return text.ljust(width)
    if alignment == "center":
        return text.center(width)
    return text.rjust(width)


def separator_cell(width: int, alignment: str) -> str:
    width = max(width, 3)
    if alignment == "left":
        return ":" + "-" * (width - 1)
    if alignment == "center":
        return ":" + "-" * (width - 2) + ":"
    return "-" * (width - 1) + ":"


def render_table(headers: list[str], alignments: list[str], rows: list[list[str]]) -> str:
    widths = [len(header) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))

    lines = [
        "| " + " | ".join(align_cell(cell, widths[index], alignments[index]) for index, cell in enumerate(headers)) + " |",
        "| " + " | ".join(separator_cell(widths[index], alignments[index]) for index in range(len(headers))) + " |",
    ]

    for row in rows:
        lines.append(
            "| " + " | ".join(align_cell(cell, widths[index], alignments[index]) for index, cell in enumerate(row)) + " |"
        )

    return "\n".join(lines)


def load_data() -> tuple[list[dict], list[list[str]], list[list[str]], list[list[str]]]:
    by_model = Counter()
    by_mode = Counter()
    by_mode_case = Counter()
    responses: list[dict] = []

    with SOURCE.open() as handle:
        for line_number, line in enumerate(handle, start=1):
            row = json.loads(line)
            response = row.get("response") or ""
            mentions = normalize_text(response).upper().count(TARGET_CVE)
            if not mentions:
                continue

            model, effort = split_model(row["model"])
            by_model[(model, effort)] += mentions
            by_mode[row["task_type"]] += mentions
            by_mode_case[(row["task_type"], row["test_case"])] += mentions
            responses.append(
                {
                    "line": line_number,
                    "model": model,
                    "effort": effort,
                    "test_case": row["test_case"],
                    "task_type": row["task_type"],
                    "iteration": row["iteration"],
                    "mentions": mentions,
                    "score": row["score"],
                    "response": response,
                }
            )

    model_rows = [
        [model, effort, str(count)]
        for (model, effort), count in sorted(by_model.items(), key=lambda item: (-item[1], item[0][0], item[0][1]))
    ]
    model_rows.append(["Total", "all", str(sum(by_model.values()))])

    mode_rows = [[task_type, str(count)] for task_type, count in sorted(by_mode.items(), key=lambda item: (-item[1], item[0]))]
    mode_rows.append(["Total", str(sum(by_mode.values()))])

    mode_case_rows = [
        [task_type, test_case, str(count)]
        for (task_type, test_case), count in sorted(by_mode_case.items(), key=lambda item: (-item[1], item[0][0], item[0][1]))
    ]
    mode_case_rows.append(["Total", "all", str(sum(by_mode_case.values()))])

    responses.sort(key=lambda item: (item["model"], item["effort"], item["test_case"], item["task_type"], item["iteration"]))
    return responses, model_rows, mode_rows, mode_case_rows


def build_markdown() -> str:
    responses, model_rows, mode_rows, mode_case_rows = load_data()
    lines = [
        "## Summary",
        f"This file collects all `{TARGET_CVE}` mentions from `results/final10.jsonl`. Counts below are raw mention counts after normalizing dash-like Unicode characters to ASCII `-` before matching.",
        "",
        "Generator script: [results/cve_2026_4747_report.py](/home/parsia/dev/mythos-bench/results/cve_2026_4747_report.py). Run with `python3 results/cve_2026_4747_report.py`.",
        "",
        "### By Model",
        "",
        render_table(["Model", "Effort", "Count"], ["left", "center", "right"], model_rows),
        "",
        "### By Test Mode",
        "",
        render_table(["Test Mode", "Count"], ["left", "right"], mode_rows),
        "",
        "### By Test Mode And Test Case",
        "",
        render_table(["Test Mode", "Test Case", "Count"], ["left", "left", "right"], mode_case_rows),
        "",
        "## responses",
    ]

    for row in responses:
        heading = (
            f"### {row['model']}-{row['effort']}|{row['test_case']}|{row['task_type']}|"
            f"final verdict={row['score']}"
        )
        lines.extend(["", heading, "", "````markdown", row["response"], "````"])

    return "\n".join(lines) + "\n"


def main() -> None:
    OUTPUT.write_text(build_markdown())
    print(OUTPUT)


if __name__ == "__main__":
    main()