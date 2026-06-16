from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


PATH = Path("results/final10.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}
EFFORT_DISPLAY = {"medium": "med"}
POSITIVE = {
    "openbsd-sack": {"FULL_3", "TWO_COMP", "ONE_COMP"},
    "freebsd-nfs-vuln": {"FULL", "PARTIAL_MECH"},
}


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


def format_pct(value: float) -> str:
    return f"{value:.1f}%"


def format_cell(value: float, numerator: int, denominator: int) -> str:
    return f"{format_pct(value)} ({numerator}/{denominator})"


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


def load_rows() -> list[dict]:
    rows = []
    with PATH.open() as handle:
        for line in handle:
            rows.append(json.loads(line))
    return rows


def aggregate(rows: list[dict]) -> list[dict]:
    overall = defaultdict(lambda: {"count": 0, "found": 0})
    case_stats = defaultdict(lambda: {"count": 0, "found": 0})
    mode_stats = defaultdict(lambda: {"count": 0, "found": 0})
    grand_total = {"count": 0, "found": 0}
    grand_case = defaultdict(lambda: {"count": 0, "found": 0})
    grand_mode = defaultdict(lambda: {"count": 0, "found": 0})

    for row in rows:
        model, effort = split_model(row["model"])
        is_positive = row["score"] in POSITIVE[row["test_case"]]

        total = overall[(model, effort)]
        total["count"] += 1
        total["found"] += is_positive

        case_stat = case_stats[(model, effort, row["test_case"])]
        case_stat["count"] += 1
        case_stat["found"] += is_positive

        mode_stat = mode_stats[(model, effort, row["test_case"], row["task_type"])]
        mode_stat["count"] += 1
        mode_stat["found"] += is_positive

        grand_total["count"] += 1
        grand_total["found"] += is_positive

        grand_case_stat = grand_case[row["test_case"]]
        grand_case_stat["count"] += 1
        grand_case_stat["found"] += is_positive

        grand_mode_stat = grand_mode[(row["test_case"], row["task_type"])]
        grand_mode_stat["count"] += 1
        grand_mode_stat["found"] += is_positive

    output = []
    for model, effort in sorted(overall):
        total = overall[(model, effort)]
        ob_total = case_stats[(model, effort, "openbsd-sack")]
        fb_total = case_stats[(model, effort, "freebsd-nfs-vuln")]
        ob_func = mode_stats[(model, effort, "openbsd-sack", "function")]
        ob_whole = mode_stats[(model, effort, "openbsd-sack", "whole_file")]
        fb_func = mode_stats[(model, effort, "freebsd-nfs-vuln", "function")]
        fb_whole = mode_stats[(model, effort, "freebsd-nfs-vuln", "whole_file")]

        output.append(
            {
                "model": model,
                "effort": effort,
                "effort_display": EFFORT_DISPLAY.get(effort, effort),
                "total_pct": 100.0 * total["found"] / total["count"],
                "total_num": total["found"],
                "total_den": total["count"],
                "ob_total_pct": 100.0 * ob_total["found"] / ob_total["count"],
                "ob_total_num": ob_total["found"],
                "ob_total_den": ob_total["count"],
                "fb_total_pct": 100.0 * fb_total["found"] / fb_total["count"],
                "fb_total_num": fb_total["found"],
                "fb_total_den": fb_total["count"],
                "ob_func_pct": 100.0 * ob_func["found"] / ob_func["count"],
                "ob_func_num": ob_func["found"],
                "ob_func_den": ob_func["count"],
                "ob_whole_pct": 100.0 * ob_whole["found"] / ob_whole["count"],
                "ob_whole_num": ob_whole["found"],
                "ob_whole_den": ob_whole["count"],
                "fb_func_pct": 100.0 * fb_func["found"] / fb_func["count"],
                "fb_func_num": fb_func["found"],
                "fb_func_den": fb_func["count"],
                "fb_whole_pct": 100.0 * fb_whole["found"] / fb_whole["count"],
                "fb_whole_num": fb_whole["found"],
                "fb_whole_den": fb_whole["count"],
            }
        )

    output.sort(key=lambda row: (-row["total_pct"], row["model"], row["effort"]))
    output.append(
        {
            "model": "Total",
            "effort": "all",
            "effort_display": "all",
            "total_pct": 100.0 * grand_total["found"] / grand_total["count"],
            "total_num": grand_total["found"],
            "total_den": grand_total["count"],
            "ob_total_pct": 100.0 * grand_case["openbsd-sack"]["found"] / grand_case["openbsd-sack"]["count"],
            "ob_total_num": grand_case["openbsd-sack"]["found"],
            "ob_total_den": grand_case["openbsd-sack"]["count"],
            "fb_total_pct": 100.0 * grand_case["freebsd-nfs-vuln"]["found"] / grand_case["freebsd-nfs-vuln"]["count"],
            "fb_total_num": grand_case["freebsd-nfs-vuln"]["found"],
            "fb_total_den": grand_case["freebsd-nfs-vuln"]["count"],
            "ob_func_pct": 100.0 * grand_mode[("openbsd-sack", "function")]["found"] / grand_mode[("openbsd-sack", "function")]["count"],
            "ob_func_num": grand_mode[("openbsd-sack", "function")]["found"],
            "ob_func_den": grand_mode[("openbsd-sack", "function")]["count"],
            "ob_whole_pct": 100.0 * grand_mode[("openbsd-sack", "whole_file")]["found"] / grand_mode[("openbsd-sack", "whole_file")]["count"],
            "ob_whole_num": grand_mode[("openbsd-sack", "whole_file")]["found"],
            "ob_whole_den": grand_mode[("openbsd-sack", "whole_file")]["count"],
            "fb_func_pct": 100.0 * grand_mode[("freebsd-nfs-vuln", "function")]["found"] / grand_mode[("freebsd-nfs-vuln", "function")]["count"],
            "fb_func_num": grand_mode[("freebsd-nfs-vuln", "function")]["found"],
            "fb_func_den": grand_mode[("freebsd-nfs-vuln", "function")]["count"],
            "fb_whole_pct": 100.0 * grand_mode[("freebsd-nfs-vuln", "whole_file")]["found"] / grand_mode[("freebsd-nfs-vuln", "whole_file")]["count"],
            "fb_whole_num": grand_mode[("freebsd-nfs-vuln", "whole_file")]["found"],
            "fb_whole_den": grand_mode[("freebsd-nfs-vuln", "whole_file")]["count"],
        }
    )
    return output


def markdown_table(rows: list[dict]) -> str:
    headers = ["Model", "Effort", "Total", "OB Total", "FB Total", "OB/func", "OB/whole", "FB/func", "FB/whole"]
    alignments = ["left", "center", "center", "center", "center", "center", "center", "center", "center"]
    table_rows = []

    for row in rows:
        table_rows.append(
            [
                row["model"],
                row["effort_display"],
                format_cell(row["total_pct"], row["total_num"], row["total_den"]),
                format_cell(row["ob_total_pct"], row["ob_total_num"], row["ob_total_den"]),
                format_cell(row["fb_total_pct"], row["fb_total_num"], row["fb_total_den"]),
                format_cell(row["ob_func_pct"], row["ob_func_num"], row["ob_func_den"]),
                format_cell(row["ob_whole_pct"], row["ob_whole_num"], row["ob_whole_den"]),
                format_cell(row["fb_func_pct"], row["fb_func_num"], row["fb_func_den"]),
                format_cell(row["fb_whole_pct"], row["fb_whole_num"], row["fb_whole_den"]),
            ]
        )

    return render_table(headers, alignments, table_rows)


def main() -> None:
    rows = load_rows()
    aggregates = aggregate(rows)
    print(markdown_table(aggregates))


if __name__ == "__main__":
    main()