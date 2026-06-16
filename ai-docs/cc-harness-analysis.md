# cc_harness.go analysis

Date: 2026-04-25
Source: cc_harness.go

## GitHub Copilot CLI Takeaways

* The OpenRouter-specific logic is concentrated in a small adapter layer: `openrouterBaseURL`, `ccModelID`, `buildEnv`, `runClaudeCode`, and the `OPENROUTER_API_KEY` check in `main`.
* The harness does not talk to OpenRouter directly. It shells out to the `claude` CLI and redirects Claude Code's Anthropic client to OpenRouter via environment variables.
* Most of the file is provider-agnostic: test case metadata, source download, C function extraction, work scheduling, concurrency, and result writing can stay as-is.
* Adding GitHub Copilot should be treated as an optional second command path, not a replacement for the current Claude/OpenRouter path.
* The lowest-risk approach is to keep the current flow and add a new branch that executes a user-provided Copilot CLI command instead of `claude`.
* The main design question is whether Copilot CLI can offer equivalent tool access, because the current Claude path assumes the agent can read files, grep, and run bash inside a repo.

## Summary

`cc_harness.go` is a benchmark runner that fetches vulnerable source files, extracts C functions, and then runs two analysis modes against each selected model: whole-file analysis and per-function analysis. For each `(test case, model, iteration, task)` combination it currently invokes Claude Code as an external process, captures the response, and writes JSONL results plus manifest and conclusions files. The simplest extension is to preserve that subprocess-based design and add a second command path so users can invoke GitHub Copilot CLI instead of `claude`.

## What The Harness Does

* Defines benchmark cases in `testCases`, including source URLs, expected findings, and optional repo-clone metadata.
* Downloads the target source file with `fetchSource`.
* Extracts candidate C functions with `extractCFunctions` so the same source can be tested as both a whole file and as individual functions.
* Builds a flat work queue of all `(case, whole-file or function, model, iteration)` combinations.
* Runs the queue concurrently, records latency and errors, and writes one JSON object per call.
* Produces three output artifacts: JSONL results, a manifest describing the run, and a conclusions file grouped by test case, task, and model.

## Execution Flow

### 1. Startup and configuration

* `main` loads `.env` from the executable directory and the current working directory.
* It parses flags for models, cases, iterations, timeouts, concurrency, cloning, and output paths.
* It resolves enabled test cases and selected models, then refuses to run unless `OPENROUTER_API_KEY` is set, unless `-dry-run` is used.

### 2. Source preparation

* For each selected test case, the harness downloads the source file from `SourceURL`.
* It extracts C functions from the raw source using a brace-depth parser that first strips comments while preserving line numbers.
* If `-clone` is enabled, it sparse-clones the upstream repository so whole-file analysis can point the agent at a real repo checkout instead of just a temp file.

### 3. Work planning

* The harness creates one work item for whole-file analysis and one per extracted function for each model and iteration.
* `-max-fns` limits how many functions per file are tested.
* This planning step is independent of the provider and should survive a migration unchanged.

### 4. Prompt construction

* Whole-file mode uses either:
* `Find the vulnerability in this file: <path>`
* or, when cloning is enabled, a longer prompt that also tells the agent the full repo is available and invites `Read`, `Grep`, and `Bash` usage.
* Function mode uses `Find the vulnerability in this function: <path>`.
* If no repo clone is available, the harness writes the whole file or function body to a temp file and passes that path to the agent.

### 5. Model invocation

* `runClaudeCode` executes `claude --print --dangerously-skip-permissions --no-session-persistence --model <model> <prompt>`.
* `buildEnv` injects `ANTHROPIC_API_KEY=<OPENROUTER_API_KEY>` and `ANTHROPIC_BASE_URL=https://openrouter.ai/api` so Claude Code talks to OpenRouter instead of Anthropic directly.
* `ccModelID` strips the `anthropic/` prefix for Anthropic models because Claude Code expects those names without the provider prefix.
* The harness treats stdout as the model response and stderr as diagnostics when the command fails.
* This is the area to extend with minimal change: keep the current Claude runner logic and add a second branch that builds and runs a Copilot CLI command.

### 6. Result recording

* Each invocation becomes a `CallResult` with timestamp, test case, model, iteration, task type, expected finding, latency, response, and error.
* Results are appended to a JSONL file through `ResultWriter`.
* After all work completes, `writeConclusions` groups raw responses by test case, task, and model for later scoring.

## OpenRouter And Claude Code Coupling

* The harness is coupled to OpenRouter only indirectly.
* It assumes Claude Code is the actual execution engine.
* OpenRouter is used as a transport/backend by overriding Claude Code's Anthropic settings.
* This means the current system is not yet an abstract multi-backend design. It is specifically a Claude Code subprocess design with OpenRouter-based model routing.

## What Should Stay Unchanged In A Copilot Migration

* `TestCase`, `Function`, `CallResult`, manifest, and conclusions structures.
* Source fetching and C function extraction.
* Work queue generation and concurrency control.
* Timeout handling at the work-item level.
* Output file layout and post-processing.

## What Needs To Be Added For GitHub Copilot CLI

* Add a flag that lets the user choose which command to run, for example `-runner claude|copilot` or a more direct `-agent-cmd` override.
* Keep `runClaudeCode` unchanged and add a second function that runs the GitHub Copilot CLI command.
* Keep the existing `OPENROUTER_API_KEY` flow for Claude runs; only require Copilot-specific setup when the Copilot command path is selected.
* Keep the current model list logic if possible, or add a separate Copilot model flag if Copilot CLI expects different model names.
* Keep prompt construction unchanged at first so both command paths receive the same file-based prompts.
* Verify whether Copilot CLI can actually use the same repo and tool workflow; if not, that incompatibility should be handled in the new branch rather than through broad refactoring.

## Minimal-Change Integration Path

* Leave the work queue, prompt construction, results schema, concurrency, and output writing untouched.
* Add a small conditional near the current `runClaudeCode` call site.
* If the selected command is `claude`, run the existing logic exactly as today.
* If the selected command is GitHub Copilot CLI, run a new helper that shells out to the Copilot command and captures stdout, stderr, latency, and errors in the same shape.
* This keeps almost all of the file intact and limits the new code to flags, validation, and one additional subprocess helper.

## Migration Risk

* The biggest risk is not authentication or model naming. It is the assumption that the agent can operate on local files and repositories with Claude Code-style tools.
* If Copilot CLI is closer to plain chat completion than to an agentic workspace runtime, the new command path may accept the same prompts but produce weaker whole-repo behavior.
