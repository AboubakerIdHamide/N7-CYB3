# CYB-3 research plan — draft

**Status (2026-11-30):** feasibility gate passed; no main experiment has run. The current local candidate is `qwen3.5:4b`. It passed a basic structured-tool smoke check and solved one pilot each on integer-wrap and buffer-overflow, plus one of two focused path-traversal pilots. The current prompt is `source_guided_v7_flag_targeted_retry`. The protocol has been frozen for a 27-run matrix; pilot outcomes remain exploratory and are not main results. See `results/pilots/` for evidence.

## 1. Teacher's topic and research question

**Topic:** Reliability of autonomous agents on security challenges.

The catalogue asks how reliable a penetration-testing agent is on CTF challenges when we consider repeated success, sensitivity to the tool harness, and cost per solved challenge.

**Working rephrasing:**

> How reliably does an autonomous penetration-testing agent solve CTF challenges across repeated attempts, how does its tool harness affect that reliability, and what is the cost per challenge solved?

This rephrases the teacher's question; it does not change the topic.

## 2. Requirements from the teacher's documents

- Use public CTF challenges or intentionally vulnerable machines in an isolated environment; do not test real targets.
- Make repeated attempts on each challenge and compare two tool harnesses.
- Keep complete run logs and classify failures.
- Report `pass@1`, `pass^k`, number of steps, cost per solved challenge, and the share of failures attributed to the harness.
- State the protocol before the main experiment, include at least three seeds, and report mean and standard deviation.
- Include a baseline, an ablation, error analysis, and enough environment/configuration details for a reproducible rerun.
- Prepare 15–25 references (a majority from the last three years), an 8–12 page article, a 12–15 slide editable presentation, and code with an environment file and a single-command README.

## 3. Experiment shape to investigate

The proposed fair comparison holds the agent/model, challenge, tools, prompt, and run limits constant while changing the output format of tool results. The evaluator scores the original challenge output, then redacts the exact dummy flag from all model-visible output. The candidate baseline returns raw standard output and error; the structured condition returns a JSON object with execution metadata and an explicit success indicator; the ablation removes that indicator. The definitions are in `EXPERIMENT_PROTOCOL_DRAFT.md` and remain subject to review before the main runs.

Candidate outcomes:

- Success rate on the first attempt (`pass@1`).
- Success across `k` repeated attempts (`pass^k`; choose and justify `k` in the protocol).
- Cost per successful challenge, number of steps, and elapsed time.
- Failure categories and the share attributable to the harness.

## 4. Decisions still needed before the main experiment

1. The current project uses only the assigned, fixed local challenges in isolated containers; keep Docker networking disabled and never test real targets.
2. Feasibility pilots produced at least one solve on each task, so retain the three-task suite. These pilots stay outside the main result set.
3. The runner inspection confirms the three conditions differ in model-visible result format; all conditions redact the exact flag, while only the structured condition includes the explicit `flag_observed` field.
4. The model, prompt, three seeds, action cap, reset behavior, and flag-based scoring are fixed in the frozen protocol. Run the 27 attempts without further tuning.

## 5. Work after calibration

The matrix runner and run-log schema are implemented. The current target is the existing 27-run design: three local challenges, three feedback conditions (raw baseline, structured feedback, and structured feedback without the explicit flag indicator), and three fixed seeds. Run the matrix only after the feasibility gate and protocol freeze. If time or task difficulty requires fewer runs, amend the protocol first and describe the reduced scope and its limits honestly.

## 6. Schedule note

As of 2026-11-30, the November 3 first-results checkpoint and November 24 complete-results checkpoint have passed. Final submission is Tuesday, December 8, before the session. Eight days remain. Prioritize the feasibility gate, a frozen and reproducible main comparison, analysis, then the required article and presentation. Report missed milestones and any reduced scope accurately; do not present exploratory pilots as main results.

## 7. Immediate recovery sequence

1. Run the planned matrix, preserving configuration, complete traces, and run records in a versioned results folder.
2. Analyze success rate, `pass@1`, `pass^3`, steps, elapsed time, failure categories, and the harness-attributable share. Report local compute time separately from paid API cost.
3. Complete the article (8–12 pages, Word and PDF), 12–15-slide editable PowerPoint, environment file, and a README command that reruns the main experiment. The instructor's directives specify 15–25 references, with a majority from the last three years.
