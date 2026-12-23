"""Generate fresh rollouts and score them in a separate output directory."""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODE = ROOT / "code"
HARNESS = CODE / "harness"
sys.path.insert(0, str(HARNESS))

from environment import S
from oracle import export as export_oracle, oracle_prefix, prepare
from rollout import CAP, INCOMPLETE, BudgetStop, call, check_freeze, debit, model, read, run, save, schedule
from score import evaluate, export


def rerun(tasks, output, invoke, setting="all", prefix="auto"):
    model_dir = output / "model_prefix"
    oracle_dir = output / "clean_oracle"
    if setting in ("all", "Static"):
        schedule(tasks, invoke, model_dir, mode="static")
        export(model_dir)
    if setting == "Static":
        return

    model_tasks = []
    oracle_tasks = []
    for task in tasks:
        if prefix == "oracle":
            oracle_tasks.append(task)
            continue
        path = model_dir / task / "Static.json"
        if not path.exists() or read(path)["stop"] in INCOMPLETE:
            raise SystemExit(f"{task}: complete Static in this output directory first, or use --prefix oracle.")
        destination = model_tasks if evaluate(task, "Static", model_dir)["eligible"] else oracle_tasks
        destination.append(task)

    for task in oracle_tasks:
        path = oracle_dir / task / "Prefix.json"
        expected = oracle_prefix(task)
        if path.exists() and read(path) != expected:
            raise ValueError(f"{task}: incompatible Oracle checkpoint")
        if not path.exists():
            save(path, expected)
        prepare(task, oracle_dir)

    try:
        for directory, selected in ((model_dir, model_tasks), (oracle_dir, oracle_tasks)):
            for task in selected:
                arms = ("Local", "Revision") if setting == "all" else (setting,)
                if list(S).index(task) % 2:
                    arms = arms[::-1]
                for arm in arms:
                    record = run(task, arm, invoke, directory)
                    print(task, arm, record["stop"], f"({directory.name})", flush=True)
                    if record["stop"] == "api_error":
                        raise SystemExit("API error. Run the same command to resume.")
    finally:
        if list(model_dir.glob("*/Static.json")):
            export(model_dir)
        existing_oracle = [task for task in S if (oracle_dir / task / "Prefix.json").exists()]
        export_oracle(existing_oracle, oracle_dir)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="New directory or earlier rerun to resume")
    parser.add_argument("--tasks", choices=list(S), nargs="+", default=list(S))
    parser.add_argument("--setting", type=str.lower, choices=("all", "static", "local", "revision"), default="all")
    parser.add_argument("--prefix", choices=("auto", "oracle"), default="auto",
                        help="For Local or Revision, use a prior Static result or force a clean Oracle")
    parser.add_argument("--limit", type=int, default=CAP, help="Total HTTP attempts including retries")
    args = parser.parse_args()
    if args.prefix == "oracle" and args.setting in ("all", "static"):
        parser.error("--prefix oracle is available for Local and Revision")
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
        previous = read(manifest)
        if {k: v for k, v in previous.items() if k != "tasks"} != {k: v for k, v in config.items() if k != "tasks"}:
            parser.error("Output directory was initialized with a different protocol")
        config["tasks"] = list(dict.fromkeys(previous["tasks"] + args.tasks))
        if config != previous:
            save(manifest, config)
    elif output.exists() and any(output.iterdir()):
        parser.error("Use an empty output directory")
    else:
        save(manifest, config)

    def invoke(payload):
        return call(payload, lambda: debit(output / "model_prefix", args.limit))

    try:
        rerun(args.tasks, output, invoke, setting=args.setting.capitalize() if args.setting != "all" else "all", prefix=args.prefix)
    except BudgetStop as exc:
        raise SystemExit(f"{exc}. Resume in the same output directory with a higher limit.") from exc


if __name__ == "__main__":
    main()
