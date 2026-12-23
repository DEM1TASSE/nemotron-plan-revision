"""Run Local and Revision from synthetic prefixes in a separate output tree."""

import argparse
import csv
import os
from copy import deepcopy

from generate import OUT
from sample import DEFAULT, S, Session, call, check_freeze, debit, dump, read, run, save
from history import unpack
from score import evaluate


def prepare(task, out=OUT):
    path = out / task / "Static.json"
    prefix = read(out / task / "Prefix.json")
    assert prefix["source"] == "oracle"
    env = Session(S[task])
    env.arm = "Static"
    for action in prefix["actions"]:
        env.step(action["tool"], action["args"])
    assert env.history == prefix["actions"]

    # The sampler checks its source Static log before forking. Provide an
    # explicitly synthetic confirmation in this directory, never in runs/.
    control = deepcopy(prefix)
    call_record, = prefix["pending"]
    response = env.step(*unpack(call_record))
    assert response["status"] == "confirmed" and env.score()["success"]
    control["messages"].append({
        "role": "tool",
        "tool_call_id": call_record["id"],
        "content": dump(response),
    })
    control["turns"].append({
        "source": "oracle",
        "history_length": len(control["messages"]),
        "reasoning_sent_indices": [],
        "finish": "stop",
        "history_field": None,
        "reasoning_fields": {},
        "attempts": [],
    })
    control["messages"].append({"role": "assistant", "content": "The draft was submitted."})
    control.update(arm="Static", stop="stop", actions=env.history, score=env.score())
    control.pop("pending")
    if path.exists():
        assert read(path) == control
    else:
        save(path, control)
    assert evaluate(task, "Static", out)["success"]


def export(tasks, out=OUT):
    results = []
    for task in tasks:
        for arm in ("Local", "Revision"):
            if (out / task / f"{arm}.json").exists():
                row = evaluate(task, arm, out)
                results.append({"prefix_source": "clean_oracle", **row})
    if not results:
        return
    index = {(row["task"], row["condition"]): row for row in results}
    paired = [
        task for task in tasks
        if all(index.get((task, arm), {}).get("included") for arm in ("Local", "Revision"))
    ]
    with (out / "paired_scores.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(row for row in results if row["task"] in paired)
    summary = {
        "prefix_source": "clean_oracle",
        "complete_pairs": len(paired),
        "paired_successes": {
            arm: sum(index[task, arm]["success"] for task in paired)
            for arm in ("Local", "Revision")
        },
        "paired_request_attempts": sum(
            index[task, arm]["attempts"] for task in paired for arm in ("Local", "Revision")
        ),
    }
    save(out / "paired_summary.json", summary)
    print(summary, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    check_freeze()
    tasks = [row["task"] for row in read(OUT / "manifest.json")["tasks"]]
    for task in tasks:
        prepare(task)
    if not args.run:
        print(f"Verified {len(tasks)} synthetic sources. No model requests.")
        export(tasks)
        return
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("Missing API key")
    try:
        for task in tasks:
            arms = ("Local", "Revision") if list(S).index(task) % 2 == 0 else ("Revision", "Local")
            for arm in arms:
                record = run(task, arm, lambda body: call(body, lambda: debit(DEFAULT)), OUT)
                print(task, arm, record["stop"], flush=True)
                if record["stop"] == "api_error":
                    raise SystemExit("Provider request failed. Inspect logs before resuming.")
    finally:
        export(tasks)


if __name__ == "__main__":
    main()
