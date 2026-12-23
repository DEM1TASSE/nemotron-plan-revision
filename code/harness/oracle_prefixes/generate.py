"""Generate synthetic prefixes for failed Static tasks, without model calls."""

import hashlib
import sys
from copy import deepcopy
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1]
OUT = HARNESS.parents[1] / "results" / "clean_oracle"
sys.path.insert(0, str(HARNESS))

from history import request_messages
from sample import DEFAULT, ROOT, S, Session, check_freeze, dump, model, read, save, start
from score import evaluate


def oracle_prefix(task):
    spec = S[task]
    task_file = ROOT / "tasks" / f"{task}.json"
    reference = read(task_file)
    setup = start(spec)
    env = Session(spec)
    messages = setup["messages"]
    turns = []

    def append_call(name, args):
        call = {
            "id": f"oracle-{task}-{len(turns) + 1}",
            "type": "function",
            "function": {"name": name, "arguments": dump(args)},
        }
        turns.append({
            "source": "oracle",
            "history_length": len(messages),
            "reasoning_sent_indices": [],
            "finish": "tool_calls",
            "history_field": None,
            "reasoning_fields": {},
            "attempts": [],
        })
        messages.append({"role": "assistant", "content": None, "tool_calls": [call]})
        return call

    for expected in reference["prefix_oracle"]:
        name, args = expected["tool"], expected["args"]
        call = append_call(name, args)
        reply = env.step(name, args)
        assert env.history[-1] == expected
        messages.append({"role": "tool", "tool_call_id": call["id"], "content": dump(reply)})

    submit = env.names[-1]
    assert env.ready(submit, {})
    assert env.state == env.c["gold"] == reference["old"]
    assert all(row["id"] in env.seen for rows in env.c["menu"].values() for row in rows)
    pending = [append_call(submit, {})]
    for arm in ("Local", "Revision"):
        branch = deepcopy(env)
        branch.arm = arm
        reply = branch.step(submit, {})
        assert reply == reference["arms"][arm]["steps"][len(env.history)]["reply"]
        assert reply["status"] == "unavailable"
        branch_messages = messages + [
            {"role": "tool", "tool_call_id": pending[0]["id"], "content": dump(reply)}
        ]
        assert request_messages(branch_messages, turns, "preserve") == branch_messages

    return dict(
        task=task,
        arm="Prefix",
        source="oracle",
        model=model,
        case_digest=hashlib.sha256(task_file.read_bytes()).hexdigest(),
        tools=setup["tools"],
        prefix_turns=0,
        failed_requests=[],
        messages=messages,
        turns=turns,
        actions=env.history,
        stop="ready",
        score=env.score(),
        submission_turn=len(turns),
        initial_correct=True,
        covered=True,
        eligible=True,
        pending=pending,
    )


def main():
    check_freeze()
    tasks = []
    for task in S:
        static = read(DEFAULT / task / "Static.json")
        if static["stop"] in ("running", "api_error"):
            raise ValueError(f"{task}: Static must finish before generating oracle prefixes")
        if static.get("eligible"):
            continue
        record = oracle_prefix(task)
        path = OUT / task / "Prefix.json"
        save(path, record)
        replay = evaluate(task, "Prefix", OUT)
        assert replay["eligible"] and replay["turns"] == 3 and replay["attempts"] == 0
        tasks.append({
            "task": task,
            "path": str(path.relative_to(OUT)),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "original_static_success": static["score"]["success"],
        })
    save(OUT / "manifest.json", {
        "source": "oracle",
        "task_count": len(tasks),
        "model_requests": 0,
        "tasks": tasks,
    })
    print(f"Generated and replayed {len(tasks)} oracle prefixes.")
    print(" ".join(row["task"] for row in tasks))


if __name__ == "__main__":
    main()
