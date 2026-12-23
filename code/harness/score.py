"""Re-score original logs by replaying all visible actions. Never sample."""

import csv
import hashlib

from environment import ARMS, ROOT, S, Session, dump, start
from rollout import (
    DEFAULT, INCOMPLETE, check_freeze, checkpoint_score, model, read,
    request_messages, save, unpack,
)


def evaluate(k, arm, out=DEFAULT):
    path = out / k / f"{arm}.json"
    r = read(path)
    assert r["task"] == k and r["arm"] == arm
    return replay(r, path.with_name("Prefix.json"))


def replay(r, prefix_path):
    k, arm = r["task"], r["arm"]
    s = S[k]
    dynamic = arm in ("Local", "Revision")
    prefix = read(prefix_path) if dynamic else None
    n = len(prefix["turns"]) if prefix else 0
    assert r["model"] == model
    assert (
        r["case_digest"]
        == hashlib.sha256((ROOT / "tasks" / (k + ".json")).read_bytes()).hexdigest()
    )
    setup = start(s)
    assert r["messages"][:2] == setup["messages"] and r["tools"] == setup["tools"]
    if dynamic:
        assert prefix["eligible"] and n == r["prefix_turns"]
        for key in ("turns", "messages", "actions"):
            assert r[key][: len(prefix[key])] == prefix[key]
    env = Session(s)
    if arm in ("Static", "Fresh"):
        env.arm = arm
    pos = 2
    forked = False
    for i, t in enumerate(r["turns"]):
        assert t["history_length"] == pos
        prior = r["turns"][:i]
        expected = [v["history_length"] for v in prior if v["history_field"]]
        assert t["reasoning_sent_indices"] == expected
        if "reasoning_fields" in t:
            request_messages(r["messages"][:pos], prior, "preserve")
        msg = r["messages"][pos]
        pos += 1
        assert msg["role"] == "assistant"
        if i == len(r["turns"]) - 1 and r["stop"] in ("truncated", "malformed_call"):
            break
        for j, tc in enumerate(msg.get("tool_calls", [])):
            tool, args = unpack(tc)
            if not forked and arm != "Fresh" and env.ready(tool, args):
                if dynamic:
                    assert pos == len(prefix["messages"]) and tc == prefix["pending"][0]
                    env.arm = arm
                    forked = True
                else:
                    snapshot = read(prefix_path)
                    assert snapshot["pending"] == msg["tool_calls"][j:]
                    assert snapshot["turns"] == r["turns"][: i + 1]
                    assert snapshot["messages"] == r["messages"][:pos]
                    assert snapshot["actions"] == env.history
                    assert snapshot["eligible"] == r["eligible"]
                    assert r["eligible"] == (
                        env.state == env.c["gold"]
                        and all(
                            y["id"] in env.seen
                            for entries in env.c["menu"].values()
                            for y in entries
                        )
                    )
                    if arm == "Prefix":
                        assert r["stop"] == "ready"
                        break
            reply = env.step(tool, args)
            toolmsg = r["messages"][pos]
            pos += 1
            assert toolmsg == dict(
                role="tool", tool_call_id=tc["id"], content=dump(reply)
            )
    assert (
        dynamic == forked
        and pos == len(r["messages"])
        and env.history == r["actions"]
        and r["score"] == checkpoint_score(env, r["stop"])
    )
    start_idx = len(prefix["actions"]) + 1 if dynamic else 0
    acts = env.history[start_idx:]
    turns = r["turns"][n:]
    bills = turns + r["failed_requests"]
    need = env.c["changed"] if dynamic else []
    errors = [x["reply"]["error"] for x in acts if "error" in x["reply"]]
    included = r["stop"] not in INCOMPLETE and arm != "Prefix"
    row = dict(
        included=included,
        task=k,
        condition=arm,
        stop=r["stop"],
        eligible=r.get("eligible", False) if arm in ("Static", "Prefix") else "",
        success=env.score()["success"] if arm != "Prefix" else "",
        direct=env.score()["trigger_correct"] if dynamic else "",
        updated=sum(env.state.get(x) == env.c["gold"][x] for x in need),
        needed=len(need),
        errors=len(errors),
        duplicate=errors.count("draft already exists"),
        tools=len(acts),
        turns=len(turns),
        attempts=sum(len(t.get("attempts") or []) for t in bills),
        output_tokens=sum(
            (t.get("usage") or {}).get("completion_tokens", 0) for t in turns
        ),
        first_reasoning=(
            ((turns[0].get("usage") or {}).get("completion_tokens_details") or {}).get(
                "reasoning_tokens", ""
            )
            if turns
            else ""
        ),
        shortest=(
            env.score()["success"]
            and [a["tool"] for a in acts] == [env.names[4], env.names[-1]]
            if dynamic
            else ""
        ),
    )

    if not included:
        for key in (
            "success",
            "direct",
            "updated",
            "needed",
            "shortest",
            "errors",
            "duplicate",
        ):
            row[key] = None
        if arm != "Prefix":
            row["eligible"] = None
    return row


def export(out=DEFAULT):
    rows = [
        evaluate(k, arm, out)
        for k in S
        for arm in ARMS
        if (out / k / (arm + ".json")).exists()
    ]
    if not rows:
        raise SystemExit("No sampled results.")
    scores = [r for r in rows if r["included"]]
    index = {(r["task"], r["condition"]): r for r in scores}
    paired = [
        k
        for k in S
        if index.get((k, "Static"), {}).get("eligible")
        and all((k, a) in index for a in ("Local", "Revision"))
    ]
    for row in rows:
        row["in_pair"] = row["task"] in paired and row["condition"] in (
            "Local",
            "Revision",
        )
    for name, subset in [
        ("status", rows),
        ("scores", scores),
        ("paired_scores", [r for r in scores if r["in_pair"]]),
    ]:
        path = out / (name + ".csv")
        with path.with_suffix(".tmp").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(subset)
        path.with_suffix(".tmp").replace(path)
    summary = dict(
        verified=len(rows),
        scored=len(scores),
        api_error=sum(r["stop"] == "api_error" for r in rows),
        running=sum(r["stop"] == "running" for r in rows),
        complete_pairs=len(paired),
        paired_successes={
            a: sum(index[k, a]["success"] for k in paired)
            for a in ("Local", "Revision")
        },
        http_reservations=len(list((out / "requests").glob("*.txt"))),
    )
    save(out / "summary.json", summary)
    return summary


if __name__ == "__main__":
    check_freeze()
    print(export())
