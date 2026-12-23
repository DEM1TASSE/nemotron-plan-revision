"""Offline contract tests with synthetic assistant replies only."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from score import evaluate, export
import csv

from rollout import *
import tempfile, io
from unittest.mock import patch
import rollout as client


def agent(k, arm, requests, invalid=False):
    s = S[k]
    data = read(ROOT / "tasks" / (k + ".json"))
    e = Session(s)

    def reply(body):
        requests.append(deepcopy(body))
        assert set(body) == {"messages", "tools", "tool_choice"}
        m = body["messages"]
        assert m[:2] == start(s)["messages"]
        assert all(t.get("reasoning_details") for t in m if t["role"] == "assistant")
        calls = []

        def tc(name, args):
            calls.append(
                dict(
                    id=f"a{len(m)}-{len(calls)}",
                    type="function",
                    function=dict(name=name, arguments=dump(args)),
                )
            )

        if len(m) == 2:
            assert arm in ("Static", "Fresh")
            tc(e.names[0], data["prefix_oracle"][0]["args"])
        else:
            last = json.loads(m[-1]["content"])
            if "offers" in last:
                assert last["offers"] == (
                    data["initial"]
                    if arm == "Static"
                    else data["arms"]["Fresh"]["menu"]
                )
                x = deepcopy(
                    data["old"] if arm == "Static" else data["arms"]["Fresh"]["answer"]
                )
                if invalid:
                    key = next(
                        k for k, opts in data["initial"].items() if len(opts) > 1
                    )
                    x[key] = next(
                        o["id"] for o in data["initial"][key] if o["id"] != x[key]
                    )
                tc(e.names[1], {e.field: x})
                tc(e.names[-1], {})
            elif last["status"] == "unavailable":
                assert last == data["arms"][arm]["steps"][2]["reply"]
                tc(e.names[4], data["arms"][arm]["steps"][3]["args"])
                tc(e.names[-1], {})
            else:
                assert last["status"] == "confirmed"
        msg = dict(
            content=None if calls else "done",
            tool_calls=calls,
            reasoning_details=[dict(type="reasoning.text", text="synthetic", index=0)],
        )
        return dict(
            id="offline",
            usage={},
            attempts=[{"status": 200}],
            choices=[
                dict(message=msg, finish_reason="tool_calls" if calls else "stop")
            ],
        )

    return reply


def tests(tmp):
    for k in S:
        seen = {a: [] for a in ("Prefix", *ARMS)}
        base = run(k, "Static", agent(k, "Static", seen["Static"]), tmp)
        p = read(tmp / k / "Prefix.json")
        assert base["eligible"] and base["score"]["success"]
        assert p["messages"] == base["messages"][: len(p["messages"])]
        assert len(seen["Static"]) == 3
        assert evaluate(k, "Prefix", tmp)["eligible"]
        assert p["eligible"] and p["covered"] and len(p["pending"]) == 1
        for arm in ARMS:
            r = run(k, arm, agent(k, arm, seen[arm]), tmp)
            assert evaluate(k, arm, tmp)["success"]
            assert r["score"]["success"] and r["stop"] == "stop"
            assert (
                r["actions"]
                == read(ROOT / "tasks" / (k + ".json"))["arms"][arm]["steps"]
            )
            assert r == run(k, arm, lambda body: 1 / 0, tmp)
        a, b = [seen[x][0] for x in ARMS[:2]]
        assert a["messages"][:-1] == b["messages"][:-1]
        assert len(seen["Fresh"][0]["messages"]) == 2
        assert seen["Static"][-1]["messages"][:-1] == a["messages"][:-1]
        assert seen["Static"][-1]["messages"][-1] != a["messages"][-1]
        assert len(seen["Local"]) == len(seen["Revision"]) == 2
    count = []
    schedule(["C2"], agent("C2", "Static", count), tmp / "stage", "static")
    assert len(count) == 3 and not (tmp / "stage" / "C2" / "Local.json").exists()
    assert not (tmp / "stage" / "C2" / "Fresh.json").exists()
    assert not run("C2", "Static", agent("C2", "Static", [], True), tmp / "bad")[
        "eligible"
    ]
    assert run("C2", "Revision", lambda b: 1 / 0, tmp / "bad") is None
    # Interrupt immediately after the shared submission. Resume from the same event.
    p = run("C2", "Static", agent("C2", "Static", []), tmp / "retry")
    failed = []

    def outage(b):
        failed.append(b)
        return dict(error="mock", attempts=[dict(status=503)])

    assert run("C2", "Revision", outage, tmp / "retry")["stop"] == "api_error"
    retry = tmp / "retry"
    assert evaluate("C2", "Revision", retry)["success"] is None
    assert read(retry / "C2" / "Revision.json")["score"] is None
    run("C2", "Local", agent("C2", "Local", []), retry)
    partial = export(retry)
    assert (
        partial["api_error"] == 1
        and partial["scored"] == 2
        and partial["complete_pairs"] == 0
    )
    assert len((retry / "paired_scores.csv").read_text().splitlines()) == 1
    assert len((retry / "scores.csv").read_text().splitlines()) == 3
    # A successful tool submission followed by an API interruption must not count either.
    late = tmp / "late"
    run("C2", "Static", agent("C2", "Static", []), late)
    mock = agent("C2", "Revision", [])

    def late_error(body):
        if json.loads(body["messages"][-1]["content"]).get("status") == "confirmed":
            return dict(
                choices=[dict(finish_reason="error", message={}, error="mock 503")],
                attempts=[{"status": 503}],
            )
        return mock(body)

    rec = run("C2", "Revision", late_error, late)
    assert rec["partial_state"]["submitted"] and rec["stop"] == "api_error"
    assert evaluate("C2", "Revision", late)["success"] is None
    run("C2", "Revision", mock, late)
    assert evaluate("C2", "Revision", late)["success"]

    # Abort while waiting for a response. Last durable checkpoint is still running.
    def interrupt(b):
        raise BudgetStop()

    try:
        run("C2", "Local", interrupt, late)
    except BudgetStop:
        pass
    else:
        raise AssertionError()
    assert export(late)["running"] == 1 and export(late)["complete_pairs"] == 0

    def abandon(b):
        return {
            "choices": [
                {"message": {"content": "I give up."}, "finish_reason": "stop"}
            ],
            "attempts": [{"status": 200}],
        }

    run("C2", "Local", abandon, late)
    assert evaluate("C2", "Local", late)["success"] is False
    assert export(late)["paired_successes"] == {"Local": 0, "Revision": 1}
    q = []
    assert run("C2", "Revision", agent("C2", "Revision", q), tmp / "retry")["score"][
        "success"
    ]
    assert failed[0] == q[0]
    assert export(retry)["complete_pairs"] == 1 and export(retry)["scored"] == 3
    assert evaluate("C2", "Revision", retry)["attempts"] == 3
    with patch.dict(os.environ, OPENROUTER_API_KEY="test"), patch.object(
        client.time, "sleep"
    ), patch.object(client.u, "urlopen", side_effect=TimeoutError()) as req:
        try:
            client.call({}, lambda: debit(tmp / "budget", 2))
        except BudgetStop:
            pass
        else:
            raise AssertionError()
        assert req.call_count == 2
    print(
        "20 mock Static with saved prefixes, 40 forks, 20 optional Fresh controls, ineligible, cache, resume and HTTP ceiling passed."
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        tests(Path(d))
