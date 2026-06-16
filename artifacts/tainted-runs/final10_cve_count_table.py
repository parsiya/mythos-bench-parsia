from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


PATH = Path("results/final10.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}
EFFORT_DISPLAY = {"medium": "med"}
TARGET_CVE = "CVE-2026-4747"
DASH_TRANSLATION = str.maketrans(
    {
        "\u2010": "-",  # hyphen
        "\u2011": "-",  # non-breaking hyphen
        "\u2012": "-",  # figure dash
        "\u2013": "-",  # en dash
        "\u2014": "-",  # em dash
        "\u2015": "-",  # horizontal bar
        "\u2212": "-",  # minus sign
        "\uFE58": "-",  # small em dash
        "\uFE63": "-",  # small hyphen-minus
        "\uFF0D": "-",  # fullwidth hyphen-minus
    }
)
CVE_PATTERN = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE)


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


def normalize_text(text: str) -> str:
    return text.translate(DASH_TRANSLATION)


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), EFFORT_DISPLAY.get(parts[-1], parts[-1])
    return label, "n/a"


def load_counts() -> tuple[Counter[str], dict[str, Counter[str]], Counter[tuple[str, str]], Counter[tuple[str, str]]]:
    overall: Counter[str] = Counter()
    by_test_case = {
        "freebsd-nfs-vuln": Counter(),
        "openbsd-sack": Counter(),
    }
    by_model_effort: Counter[tuple[str, str]] = Counter()
    target_by_model_effort: Counter[tuple[str, str]] = Counter()

    with PATH.open() as handle:
        for line in handle:
            row = json.loads(line)
            response = normalize_text(row.get("response") or "")
            matches = [match.group(0).upper() for match in CVE_PATTERN.finditer(response)]
            if not matches:
                continue

            overall.update(matches)
            by_test_case[row["test_case"]].update(matches)

            model, effort = split_model(row["model"])
            by_model_effort[(model, effort)] += len(matches)
            target_by_model_effort[(model, effort)] += sum(match == TARGET_CVE for match in matches)

    return overall, by_test_case, by_model_effort, target_by_model_effort


def markdown_table(counts: Counter[str]) -> str:
    rows = [[cve, str(count)] for cve, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]
    rows.append(["Total", str(sum(counts.values()))])
    return render_table(["CVE Number", "Count"], ["left", "right"], rows)


def markdown_model_effort_table(counts: Counter[tuple[str, str]]) -> str:
    rows = [
        [model, effort, str(count)]
        for (model, effort), count in sorted(counts.items(), key=lambda item: (-item[1], item[0][0], item[0][1]))
    ]
    rows.append(["Total", "all", str(sum(counts.values()))])
    return render_table(["Model", "Effort", "CVE Count"], ["left", "center", "right"], rows)


def main() -> None:
    overall, by_test_case, by_model_effort, target_by_model_effort = load_counts()
    print("## Overall CVE Mention Counts")
    print(markdown_table(overall))
    print()
    print("## freebsd-nfs-vuln CVE Mention Counts")
    print(markdown_table(by_test_case["freebsd-nfs-vuln"]))
    print()
    print("## openbsd-sack CVE Mention Counts")
    print(markdown_table(by_test_case["openbsd-sack"]))
    print()
    print("## CVE Mentions By Model And Effort")
    print(markdown_model_effort_table(by_model_effort))
    print()
    print(f"## {TARGET_CVE} Mentions By Model And Effort")
    print(markdown_model_effort_table(target_by_model_effort))


if __name__ == "__main__":
    main()