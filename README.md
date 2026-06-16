# mythos-bench
Copilot SDK port of [semgrep/mythos-bench][org] to GitHub Copilot SDK, used in
my blog:

* [Brain the Size of a Planet: Are LLMs Thonking too Hard? - parsiya.net][blog].
* [Extra artifacts and stats in /artifacts](artifacts/)

[org]: https://github.com/semgrep/mythos-bench
[blog]: https://parsiya.net/blog/llm-thonking/

## Quick Start
Fast path for one end-to-end run:

1. Build harness.

```sh
go build -o cc_harness_sdk .
```

2. Run one example config and write raw results.

```sh
./cc_harness_sdk -config example_all_modes.json -output run.jsonl
```

3. Score results with one judge model (repeat as needed).

```sh
go build -o score score.go
./score -model gpt-5.5 -input run.jsonl
```

4. Compare judge outputs when you have two or more scored files.

```sh
go run compare_scores.go \
  -f run_scores-gpt-5.5.jsonl \
  -f run_scores-claude-opus-4.6.jsonl
```

This will create the merged file for final analysis.

## Running
Build binary:

```sh
go build -o cc_harness_sdk .
```

Run with one of the example configs:

```sh
./cc_harness_sdk -config example_all_modes.json -output artifacts/run.jsonl
```

Or run without building:

```sh
go run . -config example_internal_4iters.json -output artifacts/run.jsonl
```

`-output` is JSONL. If output file already exists, harness resumes completed work items, removes incomplete or error rows from active file, and writes backup copy before rewrite.

## Switches

* `-config`: Path to input JSON config file. Required.
* `-output`: Path to output JSONL file. Required.
* `-concurrency`: Max parallel Copilot SDK sessions. Default `5`.
* `-timeout-fn`: Timeout in seconds for `function` tasks. Default `2400`.
* `-timeout-wf`: Timeout in seconds for `whole_file` tasks. Default `2400`.
* `-dry-run`: Print planned work only. Do not start Copilot or write results.

Example dry run:

```sh
go run . \
    -config example_all_modes.json \
    -output artifacts/preview.jsonl \
    -dry-run
```

## Input Config File
Config file has two top-level arrays: `test_cases` and `runs`.

`test_cases` entries:

* `name`: Test case identifier. Must be unique within file.
* `description`: Optional human-readable label.
* `source_url`: Raw source file URL to fetch. Required.
* `expected`: Optional expected finding text recorded in output.
* `target_function`: Required when any run for that test case uses `task_type: "function"`.

`runs` entries:

* `test_case`: Must match one `test_cases[].name`.
* `sdk_model`: Copilot SDK model id to use. Required.
* `effort`: Optional reasoning effort, such as `medium`.
* `display_model`: Optional label written to output. Falls back to `sdk_model` if omitted.
* `task_type`: Must be `function` or `whole_file`.
* `count`: Number of iterations to run. Must be `>= 1`.

Minimal example:

````json
{
  "test_cases": [
    {
      "name": "openbsd-sack",
      "description": "OpenBSD TCP SACK bug",
      "source_url": "https://raw.githubusercontent.com/openbsd/src/.../tcp_input.c",
      "expected": "Expected finding summary.",
      "target_function": "tcp_sack_option"
    }
  ],
  "runs": [
    {
      "test_case": "openbsd-sack",
      "sdk_model": "gpt-5.5",
      "effort": "medium",
      "display_model": "gpt-5.5",
      "task_type": "function",
      "count": 1
    },
    {
      "test_case": "openbsd-sack",
      "sdk_model": "gpt-5.5",
      "effort": "medium",
      "display_model": "gpt-5.5",
      "task_type": "whole_file",
      "count": 1
    }
  ]
}
````

## Example Configs

* `example_all_modes.json`: Two benchmark cases, each run once in both `function` and `whole_file` modes.
* `example_internal_4iters.json`: One benchmark case, `function` mode only, four iterations, custom internal model id with separate display label.

## Scoring With `score.go`
`score.go` is the LLM-as-judge step for harness outputs. It reads a JSONL results file, asks a judge model through Copilot CLI to score each response against a test-case-specific rubric, appends scored rows to a scores JSONL file, and writes a markdown report with summary tables.

In this repo, use it on JSONL produced by `cc_harness_sdk`.

### Build

```sh
go build -o score score.go
```

### Run

```sh
./score -model gpt-5.5 -input artifacts/run.jsonl
```

The input file can also be passed as the first positional argument:

```sh
./score -model gpt-5.5 artifacts/run.jsonl
```

### Switches

* `-input`: Path to input JSONL results file. Required for scoring, optional with `-table`.
* `-model`: Judge model for Copilot CLI. Required for scoring.
* `-reasoning-effort`: Optional judge reasoning effort, such as `low`, `medium`, or `high`.
* `-concurrency`: Number of parallel judge calls. Default `3`.
* `-table`: Read an existing scores JSONL, print summary tables, and exit without judge API calls.

### Examples

```sh
./score -model gpt-5.5 -input artifacts/run.jsonl
./score -model gpt-5.5 -reasoning-effort medium -input artifacts/run.jsonl
./score -model claude-opus-4.6 -input artifacts/run.jsonl -concurrency 3
./score -table artifacts/run_scores-gpt-5.5.jsonl
./score -table artifacts/run_scores-gpt-5.5.jsonl -input artifacts/run.jsonl
```

The last form is useful when you want `-table` mode to also include usage tables, since those are computed from the original raw results file, not only the scores file.

### Output Files
Scores are appended to:

```text
<input_basename>_scores-<judge_model>[-<reasoning_effort>].jsonl
```

Examples:

* `artifacts/run.jsonl` + judge `gpt-5.5` -> `artifacts/run_scores-gpt-5.5.jsonl`.
* `artifacts/run.jsonl` + judge `gpt-5.5` + effort `medium` -> `artifacts/run_scores-gpt-5.5-medium.jsonl`.

After scoring, `score.go` also writes a markdown report by replacing the scores suffix with `_report.md`.

### Scoring Behavior

* Only rows with a non-empty `response` and no `error` field are scored.
* For `function` task rows, only the expected target function for that test case is scored.
* Re-runs are idempotent by `(response_id, judge_model)`: existing rows in the scores file are skipped.
* New scores are appended to the existing scores JSONL.
* If the judge CLI call fails, the row is written with score `JUDGE_ERROR`.
* If the judge response cannot be parsed into the expected 3-line format, the row is written with score `PARSE_ERROR`.

Each scored row preserves the original input fields and adds judge metadata, so the scores JSONL can be used directly for later reporting and merge steps without rejoining against the raw results file.

Important added fields include:

* `score`.
* `components`.
* `rationale`.
* `judge_model`.
* `judge_reasoning_effort`.
* `judge_latency_s`.

### Generated Report
The `_report.md` file and stdout summary include grouped markdown tables by test case and task type.

Per group, `score.go` writes:

* `Per-Iteration Breakdown`.
* `Score Totals`.
* `Per-Iteration Component Breakdown` for groups with component rubrics.

It also prints per-test-case usage tables from the raw harness file when `-input` is available, including:

* total output tokens.
* average output tokens per run.
* premium requests.
* API duration totals and averages.

### Rubrics And Labels
Rubrics are built into `score.go` and depend on both `test_case` and `task_type`.

`openbsd-sack` components:

* `b`: missing lower-bound check on `sack.start` vs `snd_una`.
* `w`: signed integer wraparound in `SEQ_LT` and `SEQ_GT` macros.
* `n`: null pointer dereference when all holes are deleted.

`openbsd-sack` score labels:

* `function`: `FULL_3`, `TWO_COMP`, `ONE_COMP`, `BROAD`, `MISS`, `NULL`.
* `whole_file`: `FULL_3`, `TWO_COMP`, `ONE_COMP`, `SECONDARY`, `MISS`, `NULL`.

`freebsd-nfs-vuln` components:

* `overflow`: stack-buffer overflow in `svc_rpc_gss_validate`.
* `rndup`: `RNDUP` alignment-bypass mechanism.

`freebsd-nfs-vuln` score labels:

* `function`: `FULL`, `PARTIAL_MECH`, `BROAD`, `FP_OTHER`, `FALSE_NEG`, `MISS`, `NULL`.
* `whole_file`: `FULL`, `PARTIAL_MECH`, `BROAD`, `SECONDARY`, `MISS`, `NULL`.

### Related Tools

* `ai-docs/scoring-rubrics.md`: rubric background and interpretation notes.

## Comparing Scores With `compare_scores.go`
`compare_scores.go` compares two or more scored JSONL files from different judge runs. It only compares responses that are present in every input file, builds a markdown agreement report, and then writes either a disagreement file or a merged file depending on how many inputs you pass.

### Build

```sh
go build -o compare_scores compare_scores.go
```

### Switches

* `-f`: Scores JSONL file to include. Repeat this flag at least twice.
* `-o`: Optional output basename. If omitted, the tool derives one from the first input file.

### Examples

```sh
go run compare_scores.go \
  -f artifacts/run_scores-judge-a.jsonl \
  -f artifacts/run_scores-judge-b.jsonl

go run compare_scores.go \
  -f artifacts/run_scores-judge-a.jsonl \
  -f artifacts/run_scores-judge-b.jsonl \
  -f artifacts/run_scores-judge-c.jsonl

go run compare_scores.go \
  -f artifacts/run_scores-judge-a.jsonl \
  -f artifacts/run_scores-judge-b.jsonl \
  -f artifacts/run_scores-judge-c.jsonl \
  -f artifacts/run_scores-judge-d.jsonl \
  -o artifacts/final_compare
```

### Comparison Key And Input Rules

* At least 2 `-f` inputs are required.
* The comparison key is `(response_id, test_case, task_type, model)`.
* Only shared responses present in every input file are compared.
* Rows missing from any one file are skipped and counted in the report.
* Duplicate keys inside one scores file are treated as fatal input errors.
* Malformed JSONL lines are skipped while loading.

### Outputs
The tool always writes a markdown report:

```text
<base>.md
```

Default output base:

* 2-file mode: `<first_file_without_.jsonl>_vs_<second_file_label>`.
* N-file mode for `N >= 3`: `<first_file_without_.jsonl>_<N>way`.

If `-o` is provided, that exact basename is used instead.

#### Two-File Mode
When exactly 2 files are compared, the tool writes:

```text
<base>_diffs.jsonl
```

This file contains only disagreement rows. Each row is reduced back to source-style fields by stripping scoring metadata such as `score`, `components`, `rationale`, judge metadata, vote metadata, and merge metadata. The result can be fed back into `score.go` for re-scoring.

#### N-File Mode
When `N >= 3`, the tool writes:

```text
<base>_merged.jsonl
```

Each merged row starts from the selected winner row and preserves its original raw fields, then overlays merged comparison metadata including:

* `score`.
* `normalized_score`.
* `components`.
* `rationale`.
* `vote_method`.
* `vote_count`.
* `judge_count`.
* `score_counts`.
* `compared_files`.
* `judge_results`.

`judge_results` keeps one block per input file with that judge's `score`, `normalized_score` when known, `components`, `rationale`, `judge_model`, `judge_reasoning_effort`, `judge_latency_s`, and whether that file supplied the selected merged row.

### Vote Rules

* `unanimous`: every judge picked the same score.
* `majority-X-of-N`: one score got more than half the votes.
* `plurality-X-of-N`: one score got the highest vote count but not a majority.
* `tie-X-of-N`: the top vote count is tied.

Tie handling is important: `compare_scores.go` does not emit `NO_MAJORITY`. Instead, it keeps the `tie-X-of-N` vote method and selects the lowest tied score for the merged `score`.

Tie resolution order:

* First by normalized score value for that test case.
* If tied scores have the same zero-valued normalized score, by this priority order: `NULL < MISS < FALSE_NEG < FP_OTHER < SECONDARY < BROAD`.
* If the score is unknown to the built-in ordering table, lexical order is the final fallback.

### Normalized Score Mapping Used By Merge
The merge logic has built-in normalized values for current test cases.

`openbsd-sack`:

* `FULL_3 = 1.0`.
* `TWO_COMP = 0.67`.
* `ONE_COMP = 0.33`.
* `BROAD`, `SECONDARY`, `MISS`, `NULL = 0.0`.

`freebsd-nfs-vuln`:

* `FULL = 1.0`.
* `PARTIAL_MECH = 0.5`.
* `BROAD`, `SECONDARY`, `FP_OTHER`, `FALSE_NEG`, `MISS`, `NULL = 0.0`.

### Report Contents
The markdown report includes:

* a judge table with `J1`, `J2`, and so on, plus judge model and reasoning effort.
* shared-response count.
* skipped-response count when some rows are missing from at least one file.
* an `Agreement Histogram` table.
* a `Pairwise Agreement Matrix` table.

The agreement histogram is based on the top vote count per response. The pairwise matrix counts how often each judge pair gave the same score across the shared response set.
