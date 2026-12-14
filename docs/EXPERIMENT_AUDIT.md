# Experiment audit and decision — 14 December 2026

## Decision

Retain `main-20261130` as a completed **exploratory controlled study** of one fixed local agent on three source-visible teaching exercises. No discrepancy between the 27 recorded success/failure scores and their archived tool traces was found. Do not repeat the whole matrix just to seek a better result. Do not label the dataset a broad benchmark of penetration-testing ability or claim a statistically established improvement.

A new uniform run would be necessary to claim a clean end-to-end comparison under one transport and without the recorded timeout. That stronger claim is not required for this limited report. If any new runs are made, use a separately frozen protocol and experiment ID; retain the original results. A targeted retry alone cannot replace a historical failure in the main denominator.

This decision concerns the recorded scoring and reporting scope, not an independent reproduction of every model response. No model or Docker challenge was launched during this audit.

## Evidence checked

- Read the agent schemas, provider call, dispatcher, feedback formatter, scorer, action limits, matrix generator, and frozen configuration.
- Recomputed the planned challenge × condition × seed keys: 27 unique completed combinations; four earlier incomplete records; 31 available trace files.
- Reconciled each completed record's score and action count with its trace. All agree.
- Recovered the exact frozen protocol from commit `34f5626`; its SHA-256 matches the experiment configuration. A later documentation edit had changed both the digest and the freeze-status spelling, which made the runner reject new runs/resume. Restored the historical root protocol byte for byte and archived a copy as `results/experiments/main-20261130/protocol-frozen.md`. Current status belongs in README and this audit, not in the frozen artifact.
- The deterministic offline audit is `python3 scripts/analyze_experiment.py`. Its output is `results/experiments/main-20261130/audit-summary.json`.

## Findings affecting interpretation

### 1. Feedback is an information intervention, not just formatting

`run_challenge` detects the exact dummy flag before removing that text from all model-visible stdout/stderr. Raw feedback exposes redacted streams. Both structured conditions add exit-code metadata; only the main structured condition adds `flag_observed`.

Therefore describe the main treatment as **structured execution feedback with an explicit success signal**. It changes available information as well as presentation. The no-indicator ablation separates this field from the other structured fields, but its result alone does not establish a general mechanism.

On path traversal, every feedback indicator is false until the successful action. Thus a true success indicator cannot explain why the agent selected the successful input earlier in that same run. False indicators also change the preceding context, so an effect of the overall feedback interface remains possible. Do not claim proven causal mediation by success recognition.

### 2. Solving and recognizing success differ

The evaluator retains success once any tool call reveals the real flag. The Python loop does not automatically stop after that event; the model can keep trying. A successful trace is still scored successful even if a later generation aborts.

The raw condition performed 12 actions after its first observed solves, structured feedback performed 2, and no-indicator feedback performed 12. Recorded total run duration includes this continuation and the final response. Therefore the 118.1-second versus 242.8-second comparison is **mean complete-run duration**, not speed to first solve or proof of better search efficiency.

First-solve action counts are available in the offline summary. Across successful runs only, their means are 2.60 raw, 3.57 structured, and 2.50 no-indicator, including the source-read action. These groups contain different solved tasks; do not treat that conditional average as a fair ranking. Report success, recognition, and resource use separately.

### 3. Transport changed during execution

The first nine valid runs used buffered responses; the remaining 18 used NDJSON streaming after HTTP failures. The prompt and generation settings stayed fixed, but the response transport and error handling changed. Within the recorded order, each challenge/seed block's three completed conditions use the same transport mode. This helps the within-block comparison but does not make the entire dataset transport-uniform.

Do not claim the documented 60-second behavior is an inherent limit of all Ollama installations. It was an observed local failure during this execution.

### 4. One timeout and six generation aborts

One integer-wrap/no-indicator/seed-2026 trace timed out when submitting the otherwise successful candidate. Its historical status remains a failed run, not a proven reasoning failure. Report timeout incidence among unsuccessful runs as **1/11**; the causal share of harness-caused failures is **not identifiable** from these logs. A runtime event is not proof of root cause.

Four unsuccessful runs and two successful runs contain generation-abort events. The three buffer-overflow seed-42 failures abort after the identical source-read response before any challenge submission. They cannot demonstrate a feedback-format effect because condition-specific execution feedback has not been received. Token totals omit partial aborted generations; report them as recorded lower bounds.

Sensitivity excluding the timeout gives 4/8 successes for no-indicator versus the historical 4/9. Keep both labels explicit and never silently replace the primary denominator. No condition's rank changes.

### 5. Timing, statistics, and small-sample limits

One timeout run's calendar timestamp span exceeds its recorded monotonic duration by 1,412.807 seconds. A clock adjustment or suspend could explain it, but the logs do not establish which. Call the field recorded elapsed duration; avoid a precise compute-time or energy claim. Run durations also reflect local machine load and cached model/source state.

Across the three seeds, success proportions over the three tasks are:

| Condition | Seed 42 | Seed 123 | Seed 2026 | Mean ± sample SD |
|---|---:|---:|---:|---:|
| Raw | 33.3% | 66.7% | 66.7% | 55.6% ± 19.2 percentage points |
| Structured + indicator | 66.7% | 100% | 66.7% | 77.8% ± 19.2 percentage points |
| Structured without indicator | 33.3% | 66.7% | 33.3% | 44.4% ± 19.2 percentage points |

The seeds form matched comparisons across the same tasks. Nine runs per condition are not nine independent sampled real-world tasks. Avoid interpreting overlapping mean/SD summaries as a formal significance test. Observed all-three success is a descriptive repeated-run measure; with only three attempts per task it has large uncertainty. See the literature review for the formal pass^k estimator and assumptions.

### 6. Task and logging limits

These are source-visible, intentionally simple, partly researcher-authored C programs. Source comments expose teaching clues; the prompt includes task-specific hints and was calibrated on the same suite. Main seeds overlap feasibility pilots. Present results as in-suite evaluation after calibration, not unseen-test generalization. The buffer-overflow program uses undefined behavior, so outcomes may vary with compiler, layout, and image rebuilds.

The buffer-overflow source has 1,838 characters, but model-visible tool replies are truncated at 1,500. This affects all conditions equally and preserves the vulnerable function but omits part of main. Document the partial source visibility. Do not fix this mid-dataset. The trace records tool requests/results and final responses, not every raw intermediate assistant/provider message or original unredacted subprocess stream. It is a useful action log, not a complete wire-level replay.

Image IDs, model digest, host data, prompts and run order were recorded. Mutable base-image tags and dependency versions still need to be documented for the submission package. A fresh image build may not reproduce the historical image digest. The frozen protocol contains stale candidate wording; treat it as the historical artifact and resolve current descriptions in the article.

## Claim approved for drafting

> In an exploratory evaluation of one local four-billion-parameter agent on three source-visible teaching challenges, structured execution feedback with an explicit success indicator yielded 7/9 successful runs, compared with 5/9 for redacted raw feedback and 4/9 for structured feedback without the indicator. Results vary by task and are limited by three seeds, calibrated tasks, runtime failures and a response-transport change. The study illustrates feedback sensitivity and repeated-run inconsistency; it does not establish broad cybersecurity competence.

This is a descriptive claim supported by the saved records. Literature review remains responsible for positioning it against prior work; no novelty of repeated reliability evaluation is claimed.

## Work order for the December 21 submission

1. Finish the cited related-work synthesis and use this audit to settle claims.
2. Generate report figures/tables from the offline analysis, preserving every historical record.
3. Produce the 8–12 page article excluding references in Word/PDF, and declare AI assistance.
4. Produce the 12–15 slide editable presentation and explanation notes.
5. Finish environment/version records, one-command reproduction instructions, and presentation practice.
