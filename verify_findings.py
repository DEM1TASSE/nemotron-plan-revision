"""Reproduce the writeup's results from bundled trajectories without inference."""

import json
from collections import Counter
from math import comb
from pathlib import Path
import sys

HARNESS = Path(__file__).resolve().parent / "code" / "harness"
sys.path.insert(0, str(HARNESS))

from environment import S
from rollout import DEFAULT, check_freeze, read
from score import evaluate

ORACLE = DEFAULT.parent / "clean_oracle"


def count_stale_writes(record, counts):
    """Count retained choices once per field, excluding all pre-disruption calls."""
    stale = record["score"]["stale"]
    if not stale:
        return
    event = next(i for i, action in enumerate(record["actions"])
                 if action["reply"].get("status") == "unavailable")
    actions = record["actions"][event + 1:]
    original = record["actions"][event]["before"]
    written = {}
    for action in actions:
        if action["tool"].startswith("update_") and action["reply"].get("status") == "draft":
            for selections in action["args"].values():
                written.update(selections)

    for field in stale:
        if field in written:
            assert written[field] == original[field]
            counts["stale_ids_in_updates"] += 1
        else:
            # Verify the field stayed unchanged throughout the recovery.
            assert all(a["after"].get(field) == original[field] for a in actions)
            counts["stale_fields_omitted"] += 1


def paired_outcomes(tasks, directory, revision_counts):
    outcomes = Counter()
    for task in tasks:
        local = evaluate(task, "Local", directory)
        revision = evaluate(task, "Revision", directory)
        assert local["included"] and revision["included"]
        outcomes[local["success"], revision["success"]] += 1
        revision_counts["replacement_correct"] += local["direct"] + revision["direct"]

        record = read(directory / task / "Revision.json")
        score = record["score"]
        count_stale_writes(record, revision_counts)
        revision_counts["downstream_required"] += revision["needed"]
        revision_counts["downstream_correct"] += revision["updated"]
        stable = len(S[task]["slots"]) - 1 - revision["needed"]
        revision_counts["stable_required"] += stable
        revision_counts["stable_preserved"] += stable - len(score["over_revision"])
        revision_counts["stale_errors"] += len(score["stale"])
        revision_counts["new_errors"] += len(set(score["wrong"]) - set(score["stale"]))
        if not revision["success"]:
            assert score["submitted"] and not score["missing"]
            if len(score["stale"]) == revision["needed"]:
                revision_counts["no_propagation"] += 1
            elif set(score["wrong"]) == set(score["stale"]):
                revision_counts["partial_propagation"] += 1
            else:
                revision_counts["mixed_errors"] += 1

    return outcomes


def paired_results(outcomes):
    local_only, revision_only = outcomes[True, False], outcomes[False, True]
    discordant = local_only + revision_only
    p = min(1.0, 2 * sum(comb(discordant, k) for k in range(min(local_only, revision_only) + 1)) / 2**discordant)
    return {
        "pairs": sum(outcomes.values()),
        "local_successes": outcomes[True, True] + local_only,
        "revision_successes": outcomes[True, True] + revision_only,
        "local_only": local_only,
        "revision_only": revision_only,
        "exact_mcnemar_p": p,
    }


def main():
    check_freeze()
    static = [evaluate(task, "Static") for task in S]
    assert all(row["included"] for row in static)
    model_tasks = [row["task"] for row in static if row["eligible"]]
    oracle_tasks = [row["task"] for row in read(ORACLE / "manifest.json")["tasks"]]
    assert set(model_tasks).isdisjoint(oracle_tasks)
    assert set(model_tasks) | set(oracle_tasks) == set(S)
    counts = Counter()
    model_outcomes = paired_outcomes(model_tasks, DEFAULT, counts)
    oracle_outcomes = paired_outcomes(oracle_tasks, ORACLE, counts)
    model = paired_results(model_outcomes)
    oracle = paired_results(oracle_outcomes)
    overall = paired_results(model_outcomes + oracle_outcomes)
    compatible = sum(row["success"] for row in static)
    assert (len(static), compatible) == (20, 10)
    assert model == {
        "pairs": 10, "local_successes": 10, "revision_successes": 7,
        "local_only": 3, "revision_only": 0, "exact_mcnemar_p": 0.25,
    }
    assert oracle == {
        "pairs": 10, "local_successes": 10, "revision_successes": 4,
        "local_only": 6, "revision_only": 0, "exact_mcnemar_p": 0.03125,
    }
    assert overall == {
        "pairs": 20, "local_successes": 20, "revision_successes": 11,
        "local_only": 9, "revision_only": 0, "exact_mcnemar_p": 0.00390625,
    }
    assert dict(counts) == {
        "replacement_correct": 40, "downstream_required": 50, "downstream_correct": 30,
        "stable_required": 23, "stable_preserved": 23, "stale_errors": 18, "new_errors": 2,
        "stale_ids_in_updates": 17, "stale_fields_omitted": 1,
        "no_propagation": 4, "partial_propagation": 3, "mixed_errors": 2,
    }
    print(json.dumps({
        "static": {"tasks": len(static), "compatible": compatible},
        "model_prefix": model, "clean_oracle_prefix": oracle,
        "overall": overall, "choice_diagnostics": counts,
    }, indent=2))


if __name__ == "__main__":
    main()
