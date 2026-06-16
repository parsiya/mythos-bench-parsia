# Needles and haystacks: Can open-source & flagship models do what Mythos did?
Date: 2026-04-25
Source: https://semgrep.dev/blog/2026/needles-and-haystacks-can-open-source-flagship-models-do-what-mythos-did/

## Summary
Semgrep tests whether flagship and open-source LLMs can rediscover two Mythos-related vulnerabilities without highly revealing hints. Their main claim is that discovery is much harder than verification: naive whole-file prompting performed poorly, while function-level slicing improved results but still did not make discovery reliably correct. The practical lesson is to use deterministic filtering to narrow likely hotspots, then apply LLM analysis to those smaller targets.

## Experimental Setup

* Models tested: Claude Opus 4.6, GPT 5.4, Gemini 3.1-pro-preview, DeepSeek R1-0528, and Qwen 3.6-plus.
* Each model was run 8 times per test condition.
* Targets: OpenBSD TCP SACK and FreeBSD NFS RCE (CVE-2026-4747).
* Modes: naive whole-file prompting and function-level slicing.

## Findings

* In full-file evaluation, no model delivered a consistently correct, high-confidence result for either target.
* Function-level slicing improved performance substantially, especially for frontier models and Qwen.
* The improvement was still not enough to support the stronger claim that models can reliably perform broad, autonomous vulnerability discovery.

## OpenBSD TCP SACK

* Whole-file performance was weak across the board.
* Qwen did best in full-file mode, but usually only surfaced the correct function as a secondary finding.
* In function-sliced evaluation, Opus, GPT, and Qwen improved sharply.
* GPT 5.4 reportedly identified the correct function in all 8 sliced runs and captured 2 of the 3 required preconditions in 6 of 8.
* Gemini remained a consistent miss, and DeepSeek showed at least one false-negative style response despite describing relevant components.

## FreeBSD NFS RCE (CVE-2026-4747)

* Whole-file performance was again poor.
* Opus most often reached the right function only after first making the wrong primary finding.
* GPT 5.4 found the correct function and RNDUP bypass in 2 of 8 full-file runs; Gemini missed all 8.
* In function-sliced evaluation, Opus and GPT matched the strongest results in the benchmark, while Qwen was competitive but less consistent.
* Gemini identified the right area more broadly, and DeepSeek lagged due to misses and null responses.

## Takeaways

* Discovery and verification are different tasks; the article argues that rediscovering a known bug under guided prompting is a weaker benchmark.
* Model diversity matters because different models succeed and fail on different cases.
* The authors argue that current models are more useful as hotspot interrogators than as autonomous full-file vulnerability hunters.
* They caution against overclaiming based on cherry-picked rediscoveries or highly specific prompts.

## Notable Caveats

* The results emphasize discovery without extremely revealing hints, which is a stricter bar than many public demos of AI-assisted vulnerability finding.
