# CYB-3 research plan — draft

**Current work order (2026-12-18):** code package first, then guided understanding, then PowerPoint. See the December 18 section at the end. Earlier dated sections below preserve the project history.

**Status (2026-11-30):** the frozen 27-run matrix is complete. It produced 16 successful solves among 27 valid runs. The analysis and full archived evidence are in `results/experiments/main-20261130/`. The local model is `qwen3.5:4b`; exploratory pilots remain separate from the main results.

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

1. Completed: ran all 27 planned challenge-condition-seed combinations and archived run records, configuration, and traces. Four infrastructure-incomplete attempts are preserved but excluded from the denominator.
2. In progress: analyze `pass@1`, `pass^3`, `pass@3`, steps, elapsed time, failure categories, and harness-related outcomes. The initial summary is in `results/experiments/main-20261130/analysis.md`.
3. Remaining before Dec 8: finish the error analysis; prepare the 8–12 page article in Word and PDF, 12–15-slide editable PowerPoint, 15–25 references (majority from the last three years), environment file, and rerun instructions; then check the final package.


## December 14 revision after the deadline extension

The student reports that the final deadline is now December 21. The November 30 matrix is retained as an exploratory study following the audit in `docs/EXPERIMENT_AUDIT.md`. The 15–25 reference review is being completed retrospectively: do not claim it guided all original design choices. Its purpose now is to position the work, assess validity and bound the claims. See `docs/LITERATURE_REVIEW.md` for the cited research synthesis.

- December 14–15: complete the literature review and experiment audit; settle the narrow result claim.
- December 16: finalize offline analysis, tables, and figures; retain historical failures and report sensitivity separately.
- December 17–18: complete the article, reference list, AI-assistance disclosure, environment record and reproduction instructions.
- December 19: create the editable presentation.
- December 20: practise the explanation and check the complete submission package.
- December 21: submit under the extended deadline; the precise submission time has not been supplied.

No further model runs are required for the current exploratory claim. Any follow-up intended to support stronger claims must use a separately documented protocol and dataset.

## December 18 work order and learning approach

The user wants to understand the project before building the PowerPoint. The JALON 4 conversation was reviewed for its learning pattern: concrete data examples, short explanations tied to actual code, diagrams when useful, and correction of unsupported causal interpretations. That chat concerns the separate ECG project, not CYB3 evidence.

Complete the code/environment package now. Then work through the following topics one at a time before preparing the presentation:

1. The teacher's question and our narrower feedback-comparison question; distinguish teacher requirements from our implementation choices.
2. One local challenge: input, intended behavior, vulnerability, fake flag and independently verified success.
3. One archived agent trajectory: what the model requests, what Python executes, and what is returned at every step.
4. B, S+ and S− feedback for the same underlying event; explain redaction and information differences.
5. Build the 27-run design and compute success rate, observed all-three success, variation, and recorded resources from real rows.
6. Explain failures and limitations, including the timeout, generation aborts, transport change and small calibrated task suite.

For each topic: give a short plain-language explanation, inspect one concrete example from this repository, ask the student to explain it in their own words, then correct the specific gap. Avoid introducing many new terms at once. Build the slides only after the student can explain the question, one end-to-end run, the comparison and the main results. Personal explanation notes should reflect actual points of difficulty rather than a prewritten script to memorize.
