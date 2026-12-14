"""Audit archived experiment records without running Ollama or Docker.

Recompute success and first-solve actions from traces. Historical records stay
unchanged; the generated JSON distinguishes complete runs from interrupted ones.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def read_jsonl(path: Path) -> list[dict]:
    """Load every JSONL entry, failing rather than silently skipping bad data."""
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def moments(values: list[float]) -> dict:
    """Return the sample count, mean, and sample standard deviation."""
    return {
        "n": len(values),
        "mean": statistics.mean(values) if values else None,
        "sample_sd": statistics.stdev(values) if len(values) > 1 else None,
    }


def analyze(folder: Path) -> dict:
    """Reconcile planned keys, final records, trace outcomes, and protocol bytes."""
    config = json.loads((folder / "config.json").read_text())
    rows = read_jsonl(folder / "local_agent_runs.jsonl")
    key = lambda row: (row["challenge_id"], row["harness_id"], row["seed"])
    planned = {key(row) for row in config["run_order"]}
    completed = [row for row in rows if row["status"] in ("success", "failure")]
    counts = Counter(key(row) for row in completed)
    if set(counts) != planned or any(count != 1 for count in counts.values()):
        raise ValueError("Completed records must match planned keys exactly once.")
    audited = []
    for row in completed:
        # Archived records use repository-relative paths; never rewrite the evidence.
        trace = read_jsonl(PROJECT_ROOT / row["trace_path"])
        calls = [event for event in trace if event.get("event") == "tool_call"]
        solved_indices = [i for i, event in enumerate(calls, 1) if event.get("success_observed")]
        solved = bool(solved_indices)
        if solved != (row["status"] == "success") or len(calls) != row["steps"]:
            raise ValueError(f"Record and trace disagree: {key(row)}")
        first = solved_indices[0] if solved else None
        wall_seconds = (datetime.fromisoformat(row["finished_at"]) - datetime.fromisoformat(row["started_at"])).total_seconds()
        audited.append({
            "challenge_id": row["challenge_id"], "harness_id": row["harness_id"],
            "seed": row["seed"], "success": solved, "trace_path": row["trace_path"],
            "steps": row["steps"], "first_solve_action": first,
            "post_solve_actions": len(calls) - first if first else 0,
            "elapsed_seconds": row["elapsed_seconds"],
            "timestamp_span_seconds": round(wall_seconds, 3),
            "clock_difference_seconds": round(wall_seconds - row["elapsed_seconds"], 3),
            "generation_abort": any(event.get("event") == "model_generation_error" for event in trace),
            "timeout_event": any(event.get("error_category") == "challenge_runtime_error" for event in calls),
            "failure_category": row["failure_category"],
        })
    conditions = {}
    for harness in config["conditions"]:
        items = [row for row in audited if row["harness_id"] == harness]
        solves = sum(row["success"] for row in items)
        per_challenge = {}
        for challenge in sorted({row["challenge_id"] for row in items}):
            group = [row for row in items if row["challenge_id"] == challenge]
            successes = sum(row["success"] for row in group)
            per_challenge[challenge] = {
                "successes": successes, "n": len(group),
                "all_three_succeeded": successes == 3,
                "at_least_one_succeeded": successes > 0,
                "elapsed_seconds": moments([row["elapsed_seconds"] for row in group]),
                "actions": moments([row["steps"] for row in group]),
            }
        clean = [row for row in items if not row["timeout_event"]]
        seed_rates = {
            str(seed): statistics.mean(row["success"] for row in items if row["seed"] == seed)
            for seed in config["seeds"]
        }
        conditions[harness] = {
            "successes": solves, "n": len(items), "success_rate": solves / len(items),
            "elapsed_seconds": moments([row["elapsed_seconds"] for row in items]),
            "actions": moments([row["steps"] for row in items]),
            "first_solve_actions_successes_only": moments([row["first_solve_action"] for row in items if row["success"]]),
            "post_solve_actions": sum(row["post_solve_actions"] for row in items),
            "total_elapsed_seconds_per_solve": sum(row["elapsed_seconds"] for row in items) / solves if solves else None,
            "timeout_exclusion_sensitivity": {"successes": sum(row["success"] for row in clean), "n": len(clean)},
            "success_rates_by_seed": seed_rates,
            "success_rate_across_seeds": moments(list(seed_rates.values())),
            "per_challenge": per_challenge,
        }
    snapshot = folder / "protocol-frozen.md"
    if hashlib.sha256(snapshot.read_bytes()).hexdigest() != config["protocol_sha256"]:
        raise ValueError("Archived protocol does not match the recorded SHA-256.")
    return {
        "experiment_id": config["experiment_id"], "valid_runs": len(completed),
        "incomplete_attempts": sum(row["status"] == "incomplete" for row in rows),
        "protocol_hash_matches": True, "conditions": conditions, "runs": audited,
        "notes": [
            "Historical scores are preserved; timeout exclusion is a sensitivity analysis only.",
            "First-solve actions include source reads; successful-run averages have selection bias.",
            "Elapsed time is the recorded monotonic duration, not necessarily calendar wall time.",
            "Token counts omit partial aborted generations and are lower bounds on actual use.",
        ],
    }


def main() -> None:
    """Write a deterministic audit summary next to the selected archived matrix."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment-dir", type=Path, default=PROJECT_ROOT / "results/experiments/main-20261130")
    args = parser.parse_args()
    result = analyze(args.experiment_dir)
    destination = args.experiment_dir / "audit-summary.json"
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Audited {result['valid_runs']} completed runs and {result['incomplete_attempts']} incomplete attempts.")
    print(f"Saved {destination}")


if __name__ == "__main__":
    main()
