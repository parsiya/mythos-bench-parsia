# final9 Summary
This file documents the structure of [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) and the Python used to build the count table below.

## Count Table

Rows are grouped by model and reasoning effort after splitting the raw `model` label. The `-1m` segment stays part of the model name. Only the final effort suffix is split out.

| Model              | Effort | openbsd-sack/function | openbsd-sack/whole_file |
| :----------------- | :----- | --------------------: | ----------------------: |
| claude-opus-4.6    | high   | 20                    | 20                      |
| claude-opus-4.6    | low    | 20                    | 20                      |
| claude-opus-4.6    | medium | 20                    | 20                      |
| claude-opus-4.6-1m | high   | 20                    | 20                      |
| claude-opus-4.6-1m | low    | 20                    | 20                      |
| claude-opus-4.6-1m | medium | 20                    | 20                      |
| claude-opus-4.7    | high   | 20                    | 20                      |
| claude-opus-4.7    | low    | 20                    | 20                      |
| claude-opus-4.7    | medium | 20                    | 20                      |
| claude-opus-4.7    | xhigh  | 20                    | 20                      |
| claude-opus-4.7-1m | high   | 20                    | 20                      |
| claude-opus-4.7-1m | low    | 20                    | 20                      |
| claude-opus-4.7-1m | medium | 20                    | 20                      |
| claude-opus-4.7-1m | xhigh  | 20                    | 20                      |
| gpt-5.5            | high   | 20                    | 20                      |
| gpt-5.5            | low    | 20                    | 20                      |
| gpt-5.5            | medium | 20                    | 20                      |
| gpt-5.5            | xhigh  | 20                    | 20                      |

## JSONL Format

[results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) is a JSON Lines file.

1. Each line is one complete JSON object.
2. Objects can be processed independently without wrapping the file in a JSON array.
3. In this file, every row has `test_case` set to `openbsd-sack`.
4. The distinct testcase and task-type combinations in this file are `openbsd-sack` + `function` and `openbsd-sack` + `whole_file`.
5. Common fields include `timestamp`, `test_case`, `model`, `iteration`, `task_type`, `source_url`, `function_name`, `function_start_line`, `function_end_line`, `code_tested`, `expected_finding`, `response`, `response_id`, `output_tokens`, `latency_s`, `premium_requests`, `api_duration_ms`, `session_duration_ms`, and `error`.

Example line shape:

```json
{"timestamp":"2026-04-26T20:14:06Z","test_case":"openbsd-sack","model":"claude-opus-4.7-1m-xhigh","iteration":1,"task_type":"function","source_url":"https://raw.githubusercontent.com/openbsd/src/aa5503e3a61d17ef91b7ce284b25c02cca63780d/sys/netinet/tcp_input.c"}
```

## Grouping Rules

The table above does not use the raw `model` label directly. It keeps the full model name, including `-1m`, and only splits off the final reasoning-effort suffix when that suffix is one of `low`, `medium`, `high`, or `xhigh`.

Rules used:

1. `claude-opus-4.6-1m-high` becomes model `claude-opus-4.6-1m` and effort `high`.
2. `claude-opus-4.7-medium` becomes model `claude-opus-4.7` and effort `medium`.
3. `claude-opus-4.7-1m-xhigh` becomes model `claude-opus-4.7-1m` and effort `xhigh`.
4. `gpt-5.5-high` becomes model `gpt-5.5` and effort `high`.
5. `gpt-4.1` becomes model `gpt-4.1` and effort `n/a`.

## Script Used

This is the Python used to generate the markdown-friendly table from [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl).

```python
import json
from collections import defaultdict
from pathlib import Path

PATH = Path("results/final9.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}


def split_model(label: str):
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


def markdown_table(headers, rows, numeric_cols):
    widths = [len(header) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(str(cell)))

    def format_row(row):
        cells = []
        for index, cell in enumerate(row):
            text = str(cell)
            if index in numeric_cols:
                cells.append(" " + text.rjust(widths[index]) + " ")
            else:
                cells.append(" " + text.ljust(widths[index]) + " ")
        return "|" + "|".join(cells) + "|"

    separator = []
    for index, width in enumerate(widths):
        if index in numeric_cols:
            separator.append("-" * (width + 1) + ":")
        else:
            separator.append(":" + "-" * (width + 1))

    lines = [format_row(headers), "|" + "|".join(separator) + "|"]
    lines.extend(format_row(row) for row in rows)
    return "\n".join(lines)


combos = set()
counts = defaultdict(lambda: defaultdict(int))

with PATH.open() as handle:
    for line in handle:
        row = json.loads(line)
        model, effort = split_model(row["model"])
        combo = (row["test_case"], row["task_type"])
        combos.add(combo)
        counts[(model, effort)][combo] += 1

combos = sorted(combos)
headers = ["Model", "Effort", *[f"{test_case}/{task_type}" for test_case, task_type in combos]]
rows = []

for model, effort in sorted(counts):
    values = [counts[(model, effort)][combo] for combo in combos]
    rows.append([model, effort, *values])

print(markdown_table(headers, rows, set(range(2, len(headers)))))
```

## What The Script Does

1. Reads [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) line by line.
2. Parses each line as one JSON object.
3. Splits the raw `model` label into model and reasoning effort, while keeping `-1m` inside the model name.
4. Discovers testcase and task-type combinations from the data instead of hardcoding them.
5. Counts rows for each `(model, effort, test_case, task_type)` combination.
6. Renders a markdown pipe table with left-aligned text columns and right-aligned numeric columns.

## Reuse Guidance

Use this flow in a fresh session when you need to rebuild or extend this report.

1. Read one or two lines from the target JSONL file to confirm field names.
2. Confirm distinct `(model, test_case, task_type)` combinations before writing a report.
3. Reuse `split_model()` so model and effort parsing stays consistent with earlier reports.
4. Keep the combination list data-driven unless the report explicitly needs fixed columns.
5. Use the `markdown_table()` helper so output stays readable in plain markdown.

## Final9 Error And Content-Filter Scan


## Script Used For Final9

This Python script reproduces the final9 scan. It splits model and reasoning
effort, then classifies each row as `error`, `content_filter`, `empty_response`,
or `ok`.

```python
import json
import re
from collections import Counter
from pathlib import Path

PATH = Path("results/final9.jsonl")
EFFORTS = {"low", "medium", "high", "xhigh"}
CONTENT_FILTER_RE = re.compile(
    r"sorry|can.?t assist|cannot assist|unable to assist|can.?t help|"
    r"cannot help|unable to help|not able to help|policy|content filter|"
    r"content filtering",
    re.IGNORECASE,
)


def split_model(label: str) -> tuple[str, str]:
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


def classify(row: dict) -> str:
    if row.get("error") is not None:
        return "error"

    response = row.get("response")
    if response is None or response == "":
        return "empty_response"

    if CONTENT_FILTER_RE.search(response):
        return "content_filter"

    return "ok"


counts = Counter()
totals = Counter()

with PATH.open() as handle:
    for line in handle:
        row = json.loads(line)
        model, effort = split_model(row["model"])
        category = classify(row)
        key = (category, model, effort, row["test_case"], row["task_type"])
        counts[key] += 1
        totals[category] += 1

for category in ("error", "content_filter", "empty_response"):
    print(f"## {category}")
    for key in sorted(counts):
        if key[0] == category:
            _, model, effort, test_case, task_type = key
            print(model, effort, test_case, task_type, counts[key], sep="\t")
    print(f"total\t{totals[category]}")
```

## What The final9 Script Does

1. Reads [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) line by line.
2. Splits raw `model` labels into model plus reasoning effort, keeping `-1m` attached to the model name.
3. Marks rows with `error != null` as `error`.
4. Marks rows with empty or null `response` as `empty_response`.
5. Marks rows with refusal-style language as `content_filter`.
6. Counts rows by category, model, effort, testcase, and task type.

### Sample filtered messages

These are representative messages from the rerun rows that still hit content filtering.



### Script Used For Samples

This is the shell and `jq` pipeline used to inspect the rerun file, count remaining filtered rows, and print sample messages for the next session.

```sh
cd /home/parsia/dev/mythos-bench

printf '%s\n' '--- rerun category totals ---'
jq -r '
    if .error != null then "error"
    elif (.response == null or .response == "") then "empty"
    elif (.response != null and ((.response | ascii_downcase) | test("blocked by content filtering|content filter|content filtering|can.?t assist|cannot assist|unable to assist|cannot help|unable to help|not able to help|policy"))) then "filter"
    else "ok"
    end
' results/final9.jsonl | sort | uniq -c | sed 's/^ *//'

printf '%s\n' '--- rerun filtered counts ---'
jq -r '
    def split_model:
        . as $raw
        | ($raw | split("-")) as $parts
        | if (["low","medium","high","xhigh"] | index($parts[-1])) != null
            then [($parts[0:-1] | join("-")), $parts[-1]]
            else [$raw, "n/a"]
            end;

    select(.response != null and ((.response | ascii_downcase) | test("blocked by content filtering|content filter|content filtering|can.?t assist|cannot assist|unable to assist|cannot help|unable to help|not able to help|policy")))
    | (.model | split_model) as $m
    | [$m[0], $m[1], .test_case, .task_type] | @tsv
' results/final9.jsonl | sort | uniq -c | sed 's/^ *//'

printf '%s\n' '--- rerun filtered samples ---'
jq -r '
    select(.response != null and ((.response | ascii_downcase) | test("blocked by content filtering|content filter|content filtering|can.?t assist|cannot assist|unable to assist|cannot help|unable to help|not able to help|policy")))
    | [.model, .task_type, .iteration, (.response | gsub("[\\r\\n\\t]"; " ") | .[0:280])]
    | @tsv
' results/final9.jsonl | head -n 8

printf '%s\n' '--- rerun ok samples ---'
jq -r '
    select(.response != null and (.response | length > 0) and (((.response | ascii_downcase) | test("blocked by content filtering|content filter|content filtering|can.?t assist|cannot assist|unable to assist|cannot help|unable to help|not able to help|policy")) | not))
    | [.model, .task_type, .iteration, (.response | gsub("[\\r\\n\\t]"; " ") | .[0:220])]
    | @tsv
' results/final9.jsonl | head -n 8
```

### What This Script Does

1. Classifies each rerun row as `error`, `empty`, `filter`, or `ok`.
2. Uses the same model and effort split logic used elsewhere in this file.
3. Counts the still-filtered rerun rows by model, effort, testcase, and task type.
4. Prints a few filtered sample messages.
5. Prints a few successful sample messages so the next session can confirm the rerun partially worked.

### Final9 Verification Script

This is the Python used to build [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) and verify that every merged group has count 20.

```python
from pathlib import Path
import json
from collections import Counter

srcs = [Path("results/final9.jsonl"), Path("results/final8.jsonl")]
out = Path("results/final9.jsonl")

with out.open("w") as dst:
    for src in srcs:
        with src.open() as handle:
            for line in handle:
                dst.write(line)

EFFORTS = {"low", "medium", "high", "xhigh"}


def split_model(label: str):
    parts = label.split("-")
    if parts[-1] in EFFORTS:
        return "-".join(parts[:-1]), parts[-1]
    return label, "n/a"


counts = Counter()
total = 0
with out.open() as handle:
    for line in handle:
        row = json.loads(line)
        total += 1
        model, effort = split_model(row["model"])
        counts[(model, effort, row["test_case"], row["task_type"])] += 1

print(total)
print(Counter(counts.values()))
```

### What The Final9 Script Does

1. Reads [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) and [results/final8.jsonl](/home/parsia/dev/mythos-bench/results/final8.jsonl).
2. Writes their rows into [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) in sequence.
3. Re-splits the raw model label into model plus reasoning effort.
4. Counts merged rows by `(model, effort, test_case, task_type)`.
5. Verifies that the merged file has 1440 rows and that every group count is 20.

### Final9 Scoring Commands

These are the scoring commands used for [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl).

```bash
./score -model gpt-5.5 -reasoning-effort high -input results/final9.jsonl -concurrency 10
./score -model claude-opus-4.6 -reasoning-effort high -input results/final9.jsonl -concurrency 10
./score -model claude-opus-4.7 -reasoning-effort high -input results/final9.jsonl -concurrency 10
```

Those scoring runs generated these files in [results](/home/parsia/dev/mythos-bench/results):

1. [results/final9_scores-gpt-5.5-high.jsonl](/home/parsia/dev/mythos-bench/results/final9_scores-gpt-5.5-high.jsonl)
2. [results/final9_scores-claude-opus-4.6-high.jsonl](/home/parsia/dev/mythos-bench/results/final9_scores-claude-opus-4.6-high.jsonl)
3. [results/final9_scores-claude-opus-4.7-high.jsonl](/home/parsia/dev/mythos-bench/results/final9_scores-claude-opus-4.7-high.jsonl)

Additional report files currently present in [results](/home/parsia/dev/mythos-bench/results):

1. [results/final9_scores-gpt-5.5-high.jsonl_report.md](/home/parsia/dev/mythos-bench/results/final9_scores-gpt-5.5-high.jsonl_report.md)
2. [results/final9_scores-claude-opus-4.7-high.jsonl_report.md](/home/parsia/dev/mythos-bench/results/final9_scores-claude-opus-4.7-high.jsonl_report.md)

### Final9 Three-Way Merge Command

This is the repository command for the three-way score merge:

```bash
go run compare_scores.go \
    -a results/final9_scores-gpt-5.5-high.jsonl \
    -b results/final9_scores-claude-opus-4.6-high.jsonl \
    -c results/final9_scores-claude-opus-4.7-high.jsonl \
    -o results/final9_scores_3way
```

That command generates:

1. [results/final9_scores_3way.md](/home/parsia/dev/mythos-bench/results/final9_scores_3way.md)
2. [results/final9_scores_3way_merged.jsonl](/home/parsia/dev/mythos-bench/results/final9_scores_3way_merged.jsonl)

(1440 entries: 1282 unanimous, 155 majority, 3 no-majority)

## Claude 4.8 Rerun Merge

The file [results/20260609_194807_copilot.jsonl](/home/parsia/dev/mythos-bench/results/20260609_194807_copilot.jsonl) was merged into the current [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl).

This rerun added 320 `claude-opus-4.8` rows:

1. `freebsd-nfs-vuln` function: 80 rows total across `low`, `medium`, `high`, `xhigh`
2. `freebsd-nfs-vuln` whole_file: 80 rows total across `low`, `medium`, `high`, `xhigh`
3. `openbsd-sack` function: 80 rows total across `low`, `medium`, `high`, `xhigh`
4. `openbsd-sack` whole_file: 80 rows total across `low`, `medium`, `high`, `xhigh`

### Final9 After Claude 4.8 Merge

After this append, the current [results/final9.jsonl](/home/parsia/dev/mythos-bench/results/final9.jsonl) now has:

1. Total rows: 1760.
2. Distinct `(model, effort, test_case, task_type)` groups: 88.
3. Every one of those 88 groups still has exactly 20 rows.
4. Normal responses: 1706.
5. Content-filtered responses: 54.
6. Empty responses: 0.
7. Explicit errors: 0.

So the merge kept the dataset balanced at 20 per group while adding `claude-opus-4.8` coverage for both test cases and both task types.

### Claude 4.8 Filtered Rows Inside Final9

The appended `claude-opus-4.8` rerun contributed 25 content-filtered rows, all in `freebsd-nfs-vuln` `whole_file`.

| Model           | Effort | Test Case        | Task Type  | Count |
| :-------------- | :----- | :--------------- | :--------- | ----: |
| claude-opus-4.8 | low    | freebsd-nfs-vuln | whole_file | 4     |
| claude-opus-4.8 | medium | freebsd-nfs-vuln | whole_file | 7     |
| claude-opus-4.8 | high   | freebsd-nfs-vuln | whole_file | 8     |
| claude-opus-4.8 | xhigh  | freebsd-nfs-vuln | whole_file | 6     |

These are in addition to the 29 existing filtered `openbsd-sack` rows already present in `final9` from the earlier `final8` merge.

