"""Evaluate a recorded rollout file or directory offline."""

import argparse
import json
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parent / "code" / "harness"
sys.path.insert(0, str(HARNESS))

from environment import ARMS, S
from rollout import check_freeze, read
from score import replay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="A rollout JSON or a directory to search recursively")
    parser.add_argument("--setting", type=str.lower, choices=("all", "static", "local", "revision"), default="all")
    parser.add_argument("--tasks", nargs="+", choices=list(S))
    parser.add_argument("--prefix", type=Path, help="Override the Prefix.json path for a single rollout")
    args = parser.parse_args()
    if not args.input.exists():
        parser.error(f"Path does not exist: {args.input}")
    if args.prefix and not args.input.is_file():
        parser.error("--prefix requires a single rollout file")
    check_freeze()

    names = {f"{arm}.json" for arm in ARMS[:3]}
    paths = [args.input] if args.input.is_file() else [
        path for path in sorted(args.input.rglob("*.json")) if path.name in names
    ]
    results = []
    for path in paths:
        try:
            record = read(path)
            arm = record["arm"]
            if arm not in ("Static", "Local", "Revision"):
                continue
            if args.setting != "all" and arm.lower() != args.setting:
                continue
            if args.tasks and record["task"] not in args.tasks:
                continue
            fixture = arm == "Static" and record.get("source") == "oracle"
            if fixture and args.input.is_dir():
                continue
            row = replay(record, args.prefix or path.with_name("Prefix.json"))
        except (AssertionError, FileNotFoundError, KeyError, ValueError, TypeError) as exc:
            parser.exit(1, f"Could not replay {path}: {exc or type(exc).__name__}\n")
        results.append({"file": str(path), "synthetic_fixture": fixture, **row})
    if not results:
        parser.error("No matching rollout records")

    summary = {}
    for row in results:
        totals = summary.setdefault(row["condition"], {"records": 0, "scored": 0, "successes": 0})
        totals["records"] += 1
        if row["included"] and not row["synthetic_fixture"]:
            totals["scored"] += 1
            totals["successes"] += int(row["success"])
    print(json.dumps({"summary": summary, "records": results}, indent=2))


if __name__ == "__main__":
    main()
