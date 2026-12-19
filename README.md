# CYB-3 — Repeated reliability of a local security-challenge agent

**ID HAMIDE ABOUBAKER — Groupe 1 · Master SDIA · ENSET Mohammedia**

This research project compares three forms of tool feedback for one fixed local language-model agent on three isolated teaching challenges. It measures actual solves, repeated success, actions, recorded elapsed duration and failure events. It does not train a model.

## Article and archived results

The November 30 matrix is complete: **27 valid runs, 16 successes**, with four earlier infrastructure-incomplete attempts preserved separately. Raw feedback scored **5/9**, structured feedback with a success indicator **7/9**, and structured feedback without that indicator **4/9**. These are exploratory observations on three calibrated local tasks. The article discusses the small sample, partial source visibility, timeouts, generation aborts, flag redaction and response-transport change.

The French article is available in [PDF](article/SDIA2026_CYB3_Groupe1_article.pdf) and [Word](article/SDIA2026_CYB3_Groupe1_article.docx). Section 7.3 links back to this repository. The presentation is submitted separately as an editable PowerPoint.

## Verify the archived results offline

From the project root, run the following command with Python 3.10 or later. It uses the standard library and reads the checked-in records without starting a model or container.

```sh
python3 scripts/analyze_experiment.py
```

The audit checks that each planned combination has one completed record, reconciles the records with their traces, and verifies the frozen protocol digest. It regenerates [audit-summary.json](results/experiments/main-20261130/audit-summary.json). Expect **27 completed runs**, **4 incomplete attempts**, and success counts of **5/9 (B)**, **7/9 (S+)**, and **4/9 (S−)**. This reproduces the reported counts from the archived evidence.

- `results/experiments/main-20261130/analysis.md`: main results.
- `docs/EXPERIMENT_AUDIT.md`: interpretation, accounting and limitations.
- `docs/LITERATURE_REVIEW.md`: 20 cited research references and synthesis.
- `environment.json`: historical environment metadata and the separately identified submission-check environment.
- `EXPERIMENT_PROTOCOL_DRAFT.md`: the historical **frozen** protocol, retained byte for byte despite the filename.

## Install and prepare a fresh experiment

The runner and offline audit use **only Python's standard library**. Python 3.12.3 was used for the submission checks; `.python-version` records this version. The original matrix did not save its Python patch version. `requirements.txt` therefore contains no third-party packages.

For a new collection you also need a working Docker Engine and local Ollama. Installation references: [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/) and [Ollama quickstart](https://docs.ollama.com/quickstart). Keep these external runtime requirements separate from pip dependencies.

1. Check that the Docker daemon responds:

   ```sh
   docker version
   ```

2. If Ollama is not already running, start it in a separate terminal and leave that terminal open:

   ```sh
   ollama serve
   ```

3. Check the model list. Download the selected model only if it is missing:

   ```sh
   ollama list
   ollama pull qwen3.5:4b
   ```

   The historical package size was about 3.3 GB. The tag can change; compare its digest with `environment.json` before describing a run as using the same model artifact. No paid API key is needed for the default local service.

4. Build the three allowlisted challenge images, from the project root:

   ```sh
   sh scripts/build_challenges.sh
   ```

   The build may require downloading base images. Each later challenge invocation has networking disabled. Existing historical image IDs and compiler options are recorded in `environment.json`; rebuilding from mutable base-image tags may produce different image IDs and behavior.

## One command to run the full experiment

Once the service, model and images above are ready, run from the project root:

```sh
python3 scripts/run_experiment.py --experiment-id reproduction-20261218
```

This is the existing main launcher. It checks the frozen protocol, Ollama model and images; saves environment/configuration, prompt text and run order; and runs the 27 challenge/condition/seed combinations sequentially. It uses `qwen3.5:4b`, temperature 0.2, context 4096, 384 generated tokens per response, seeds 42/123/2026 and a six-tool-action limit.

Outputs go to `outputs/experiments/reproduction-20261218/`. An existing output folder is not overwritten. For another independent matrix, choose a new lowercase experiment ID.

If a run is interrupted, resume that same output directory with:

```sh
python3 scripts/run_experiment.py --experiment-id reproduction-20261218 --resume
```

Completed keys are skipped. Resume rejects changed model/image identifiers, prompts, limits, protocol, environment or run order. It applies to an actual collection under `outputs/`, not directly to the archived records in `results/`. Rebuilding images or pulling a changed model between interruptions can make the resume check fail.

A fresh matrix uses streamed responses throughout. The historical matrix switched after nine completed runs; its transport history is preserved. This command re-executes the design, not an exact replay of every historical model response. It can take substantial time on a CPU and slow the machine.

## Run one exploratory attempt

```sh
python3 scripts/local_ctf_agent.py --challenge-id local_path_traversal --harness structured_feedback_v1 --seed 42
```

This is a separate pilot, not part of the archived matrix. Other challenge IDs are `local_buffer_overflow_0` and `local_integer_wrap`; feedback choices are `raw_output_v1`, `structured_feedback_v1`, and `structured_no_flag_v1`. Ordinary pilot logs go to `outputs/`.

## Configuration and challenge boundaries

The default model service is `http://127.0.0.1:11434`. Optional overrides are exported environment variables; the scripts do **not** automatically read a `.env` file:

```sh
export CYB3_OLLAMA_MODEL=qwen3.5:4b
export CYB3_OLLAMA_URL=http://127.0.0.1:11434
```

Only the three fixed local challenge images and their supplied source files can be selected. The model has two tools: read the chosen source, and submit up to 120 printable ASCII characters. The Docker command has no shell interpolation or host mounts; it disables networking, runs as a non-root user with read-only files and dropped capabilities, and enforces resource/time limits. Every input starts a fresh container. The flags are fake teaching markers.

## Code map

| File/folder | Role |
|---|---|
| `scripts/local_ctf_agent.py` | Model call, tool schemas, restricted execution, feedback formatting, evaluation and action traces |
| `scripts/ollama_client.py` | Model endpoint settings and request headers |
| `scripts/run_experiment.py` | Frozen matrix, preflight, metadata and resume checks |
| `scripts/analyze_experiment.py` | Offline reconciliation and descriptive results |
| `challenges/` | Three C exercises, Dockerfiles and dummy flag templates |
| `results/experiments/` | Archived main matrix and its traces |
| `results/pilots/` | Earlier feasibility and failed-model experiments, excluded from the main scores |
| `src/cyb3/runlog.py` | Shared run-record schema helper |
| `article/` | Article text, Word/PDF, tables, figures and bibliography |

## Optional article regeneration

Experiment dependencies and document dependencies are deliberately separate. To regenerate the publication assets, install `article/requirements.txt` in a separate Python environment and provide Poppler (`pdftoppm`), then run:

```sh
python3 scripts/build_article_assets.py
python3 scripts/build_article.py
```

See `article/README.md` for Word/PDF rendering and layout checks. These commands do not run Ollama or Docker. The delivered PDF was exported from the same Word file using the bundled LibreOffice renderer.

## Submission

The repository URL can be submitted as the code deliverable. The article in Word and PDF and the editable PowerPoint are separate Classroom attachments.

### Optional code archive

The code archive is named `SDIA2026_CYB3_Groupe1_code.zip`. To regenerate it from the current **committed** tree:

```sh
mkdir -p deliverables
git archive --format=zip --prefix=N7-CYB3/ --output=deliverables/SDIA2026_CYB3_Groupe1_code.zip HEAD
```

The archive includes tracked code, environment files, local challenge sources, experiment evidence and article assets. It excludes `.git`, ignored local model weights, virtual environments, credentials and scratch outputs. No model weights or Docker images are redistributed; their identifiers and preparation steps are supplied. The ZIP can be extracted and audited without Git, Docker, Ollama or additional Python packages using the offline command above.
