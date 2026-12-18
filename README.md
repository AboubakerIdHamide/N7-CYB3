# CYB-3 — Autonomous Agent Reliability on Security Challenges

This is a scientific evaluation project, not a production penetration-testing product. It will study repeated success, tool-harness sensitivity, and cost per solved CTF challenge, following the course brief.

## Current status (2026-12-14)

- The frozen 27-run matrix (`main-20261130`) is complete: 16/27 valid runs solved their local challenge. The tracked run records, configuration, and traces are in `results/experiments/main-20261130/`; the analysis is `results/experiments/main-20261130/analysis.md`.
- Across conditions, structured feedback solved 7/9 runs, raw output solved 5/9, and structured feedback without the explicit flag indicator solved 4/9. Treat this as exploratory evidence from three small local challenges, not a broad claim.
- Four earlier attempts ended as infrastructure-incomplete and were excluded from the 27-run success denominator. The saved archive keeps those attempts and their traces as well.
- Nine runs used Ollama's buffered response transport; after its 60-second HTTP failure, the remaining 18 used NDJSON streaming. The transport history is recorded in the config. Model, prompt, generation settings, tools, and evaluation remained fixed. This technical change is a limitation to discuss in the report.
- The three isolated local challenges, feedback conditions, run order, seeds, and six-action cap are documented in `EXPERIMENT_PROTOCOL_DRAFT.md`. The protocol was frozen before the main matrix.
- Immediate work: finish error analysis and writing, produce the required article and presentation, then verify the package and reproducibility instructions before the extended Dec 21 submission (extension reported by the student).

Earlier exploratory pilots and model selection are documented in `results/pilots/`.

## Safety and scope

When the experiment is eventually run, use only public CTF challenges or intentionally vulnerable machines in an isolated environment, with no real targets. Follow the teacher's written-authorization requirement. Do not use this repository to test systems outside the approved lab.

## Experiment requirements to preserve

- Repeated attempts on each challenge and two tool harnesses.
- Complete run logs and a failure taxonomy.
- `pass@1`, `pass^k`, steps, cost per solved challenge, and the share of failures attributable to the harness.
- At least three seeds, a baseline, an ablation, error analysis, and reproducible configuration.

## Current code components

`src/cyb3/runlog.py` defines a run record and appends records to JSON Lines. It is deliberately independent of the model provider and lab.

`scripts/local_tool_pilot.py` sends a calculator-only tool call to the local Ollama service, runs that allowlisted addition, and returns the result to the model. On 2026-11-15, `qwen3:1.7b` requested `add_numbers(23, 19)`, the script returned `42`, and the model replied with the correct sum. This confirms the local model-tool-model loop works; it is not evidence of CTF-solving ability.

The agent can use local Ollama by default or a remote HTTPS Ollama endpoint permitted by that service's policies by setting `CYB3_OLLAMA_URL`, `CYB3_OLLAMA_MODEL`, and (for remote endpoints) `CYB3_OLLAMA_TOKEN`. Google Colab managed runtimes prohibit offering remote web services/proxies, so they cannot be used as an Ollama endpoint for the PC agent.

`challenges/` contains three deliberately vulnerable, local-only C challenges and fake flag templates. Build their fixed images from the project root with:

```sh
sh scripts/build_challenges.sh
```

The runner keeps networking disabled and applies container resource limits; do not expose an unrestricted shell to the model.

`scripts/local_ctf_agent.py` gives the local Ollama model only two fixed tools: read the selected allowlisted C source and send up to 120 printable ASCII characters to its fixed image. Select a task with `--challenge-id` and one of three feedback conditions with `--harness`: `raw_output_v1`, `structured_feedback_v1`, or `structured_no_flag_v1`. The Docker command is hard-coded, uses no shell or host mounts, never pulls images at run time, disables container networking, and applies non-root, read-only, capability, process, memory, CPU, and timeout limits. Each attempt has at most six tool actions. The script records a JSONL run summary and a full action trace under `outputs/`.

To start one pilot attempt, ensure Ollama is running and the fixed Docker images have been built, then run from the project root:

```sh
python3 scripts/local_ctf_agent.py --challenge-id local_buffer_overflow_0 --harness structured_feedback_v1 --seed 42
```

The main matrix launcher is `python3 scripts/run_experiment.py`; it runs only after the protocol status is changed to frozen. It preflights Ollama and checks that the fixed local images exist, records model and image identifiers plus exact prompt text, randomizes the run order reproducibly, and stops if an infrastructure failure occurs. Attempt numbers are assigned from prior completed runs for the same challenge, harness, model, and seed; infrastructure failures marked `incomplete` do not consume an attempt number. Use `--attempt N` only when intentionally setting one. Start Ollama before running. If run through Codex, Docker access may require approval because the restricted command sandbox blocks Docker's socket; running it in your own terminal uses your host's Docker permissions. Do not use it for other targets or give the model an unrestricted shell.

## Decisions still open

Next: run the frozen 27-run matrix, then analyze and preserve the results. Avoid paid API calls; the current protocol uses a local model.

## Literature review and experiment audit

The December 14 audit is in `docs/EXPERIMENT_AUDIT.md`; primary-source research is in `docs/LITERATURE_REVIEW.md`. Recompute the archived results without loading a model using:

```sh
python3 scripts/analyze_experiment.py
```

This reconciles scores and action counts with traces, verifies the archived protocol digest, and writes `results/experiments/main-20261130/audit-summary.json`. The root protocol is preserved byte for byte from the experiment freeze; read the audit for current status and limitations.


## Article and publication assets (2026-12-17)

A complete French article draft, revised December 18 with continuous section flow and cleaner tables, for ID HAMIDE ABOUBAKER, Groupe 1 is available in `article/`, in Word and PDF, with eight body pages and one reference page. Seven tables and four figures are generated from the reconciled archive. The draft includes related work, methods, per-seed variability, ablation, failure analysis, limitations and AI-assistance disclosure. Read `article/README.md` for generation commands and review status. The editable presentation and full experimental environment package remain to be completed.
