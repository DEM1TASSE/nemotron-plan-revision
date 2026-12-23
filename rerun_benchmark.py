"""Generate fresh rollouts and score them in a separate output directory."""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODE = ROOT / "code"
HARNESS = CODE / "harness"
sys.path[:0] = [str(HARNESS), str(HARNESS / "oracle_prefixes")]

from client import call, model
from generate import oracle_prefix
from run_pairs import prepare, export as export_oracle
from sample import CAP, S, BudgetStop, check_freeze, debit, read, run, save, schedule
from score import evaluate, export


def rerun(tasks, output, invoke):
    model_dir = output / "model_prefix"
    oracle_dir = output / "clean_oracle"
    schedule(tasks, invoke, model_dir, mode="core")
    export(model_dir)

    oracle_tasks = [
        task for task in tasks if not evaluate(task, "Static", model_dir)["eligible"]
    ]
    for task in oracle_tasks:
        path = oracle_dir / task / "Prefix.json"
        prefix = oracle_prefix(task)
        if path.exists() and read(path) != prefix:
            raise ValueError(f"{task}: incompatible Oracle checkpoint")
        if not path.exists():
            save(path, prefix)
        prepare(task, oracle_dir)
    try:
        for task in oracle_tasks:
            arms = ("Local", "Revision")
            if list(S).index(task) % 2:
                arms = arms[::-1]
            for arm in arms:
                result = run(task, arm, invoke, oracle_dir)
                print(task, arm, result["stop"], "(clean Oracle)", flush=True)
                if result["stop"] == "api_error":
                    raise SystemExit("API error. Run the same command to resume.")
    finally:
        export_oracle(oracle_tasks, oracle_dir)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="New directory or earlier rerun to resume")
    parser.add_argument("--tasks", choices=list(S), nargs="+", default=list(S))
    parser.add_argument("--limit", type=int, default=CAP, help="Total HTTP attempts including retries")
    args = parser.parse_args()
    if not 1 <= args.limit <= CAP:
        parser.error(f"--limit must be 1–{CAP}")
    if len(set(args.tasks)) != len(args.tasks):
        parser.error("--tasks must be unique")
    output = args.out.resolve()
    if any(output == folder or folder in output.parents for folder in (CODE, ROOT / "results", ROOT / "writeup")):
        parser.error("--out must be outside the bundled code, results and writeup directories")
    if not os.environ.get("OPENROUTER_API_KEY"):
        parser.error("Set OPENROUTER_API_KEY before sampling")
    check_freeze()
    manifest = output / "protocol.json"
    config = {
        "model": model, "tasks": args.tasks, "temperature": 0,
        "prefix_policy": "Fresh eligible Static prefixes first; clean Oracle for the rest",
    }
    if manifest.exists():
        if read(manifest) != config:
            parser.error("Output directory was initialized with a different task list or protocol")
    elif output.exists() and any(output.iterdir()):
        parser.error("Use an empty output directory")
    else:
        save(manifest, config)

    def invoke(payload):
        return call(payload, lambda: debit(output / "model_prefix", args.limit))

    try:
        rerun(args.tasks, output, invoke)
    except BudgetStop as exc:
        raise SystemExit(f"{exc}. Resume in the same output directory with a higher limit.") from exc


if __name__ == "__main__":
    main()
