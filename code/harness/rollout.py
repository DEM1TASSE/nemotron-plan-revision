"""Model API calls, trace encoding and resumable rollout sampling."""

import argparse
import email.utils
import hashlib
import http.client
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request as u
from copy import deepcopy

from environment import ARMS, ROOT, S, Session, dump, start


model = "nvidia/nemotron-3.5-lightning:free"
_last = None


def retry_after(headers):
    value = (headers or {}).get("Retry-After")
    if not value:
        return 0
    try:
        return max(0, float(value))
    except ValueError:
        try:
            return max(
                0, email.utils.parsedate_to_datetime(value).timestamp() - time.time()
            )
        except (ValueError, TypeError, OverflowError):
            return 0


def call(payload, before_send):
    global _last
    key = os.environ["OPENROUTER_API_KEY"]
    req = u.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        json.dumps(
            dict(model=model, temperature=0, max_tokens=2048, **payload)
        ).encode(),
        {"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    attempts = []
    for i in range(4):
        if _last is not None:
            time.sleep(max(0, _last + 3.2 - time.monotonic()))
        before_send()
        _last = time.monotonic()
        delay = 0
        try:
            with u.urlopen(req, timeout=70) as r:
                result = json.load(r)
            if not isinstance(result, dict):
                raise ValueError("Invalid API response")
            status = 200
            if not result.get("choices") and isinstance(result.get("error"), dict):
                status = result["error"].get("code", 200)
        except urllib.error.HTTPError as e:
            status = e.code
            delay = retry_after(e.headers)
            try:
                detail = e.read().decode(errors="replace")
            except (OSError, http.client.HTTPException):
                detail = str(e.reason)
            result = dict(error=detail.replace(key, "***")[:400], status=status)
        except (OSError, http.client.HTTPException, ValueError) as e:
            status = "transport"
            result = dict(error=str(e).replace(key, "***")[:400])
        attempts.append(dict(status=status))
        error = str(result.get("error", "")).lower()
        if (
            i == 3
            or status not in (408, 429, 500, 502, 503, 504, "transport")
            or delay > 90
            or (
                status == 429
                and any(
                    word in error
                    for word in ("per day", "per-day", "daily", "free-models-per-day")
                )
            )
        ):
            result["attempts"] = attempts
            return result
        wait = max(delay, (10 if status == 429 else 3) * 2**i) + random.random()
        attempts[-1]["backoff_seconds"] = round(wait, 2)
        time.sleep(wait)


REASON_KEYS = ("reasoning_details", "reasoning", "reasoning_content")


def history_field(fields):
    # OpenRouter Chat Completions accepts the entire ordered array. Do not
    # duplicate it as plain text, or concatenate signatures or encrypted blocks.
    if fields.get("reasoning_details"):
        if not isinstance(fields["reasoning_details"], list):
            raise ValueError("Unexpected reasoning_details format")
        return "reasoning_details", fields["reasoning_details"]
    for key in REASON_KEYS[1:]:
        if fields.get(key):
            if not isinstance(fields[key], str):
                raise ValueError("Unexpected text reasoning format")
            return "reasoning", fields[key]
    return None, None


def request_messages(messages, turns, mode):
    """Build the wire history from the visible log and original response fields."""
    if mode not in ("preserve", "omit"):
        raise ValueError("Unknown reasoning mode")
    wire = deepcopy(messages)
    indices = [i for i, m in enumerate(wire) if m["role"] == "assistant"]
    if indices != [t["history_length"] for t in turns]:
        raise ValueError("Turn and assistant history mismatch")
    for i, turn in zip(indices, turns):
        if any(k in wire[i] for k in REASON_KEYS) or "reasoning_fields" not in turn:
            raise ValueError("Use original, unmodified checkpoints")
        key, value = history_field(turn["reasoning_fields"])
        if key != turn["history_field"]:
            raise ValueError("Incomplete reasoning checkpoint")
        if mode == "preserve" and key:
            wire[i][key] = deepcopy(value)
    return wire


def unpack(tc):
    f = tc.get("function") if isinstance(tc, dict) else None
    if not isinstance(f, dict):
        return "", None
    try:
        a = json.loads(f.get("arguments"))
    except (TypeError, ValueError):
        a = None
    return f.get("name"), a


def save(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(p)


def read(p):
    return json.loads(p.read_text())


INCOMPLETE = {"api_error", "running"}


def checkpoint_score(env, status):
    # Preserve full environment state separately for interrupted calls.
    return None if status in INCOMPLETE else env.score()


CAP = 450
DEFAULT = ROOT / "results" / "model_prefix"


class BudgetStop(Exception):
    pass


def debit(directory=DEFAULT, limit=CAP):
    """Durable, atomic reservation before each HTTP attempt, retries included."""
    tickets = directory / "requests"
    tickets.mkdir(parents=True, exist_ok=True)
    for number in range(1, min(limit, CAP) + 1):
        try:
            with (tickets / f"{number:03}.txt").open("x") as f:
                f.write(str(time.time()) + "\n")
            return
        except FileExistsError:
            pass
    raise BudgetStop("HTTP attempt ceiling reached")


def check_freeze():
    for line in (ROOT / "code" / "harness" / "FREEZE.sha256").read_text().splitlines():
        sha, filename = line.split("  ", 1)
        if hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() != sha:
            raise ValueError("Frozen file changed: " + filename)


def run(k, arm, invoke, out=DEFAULT):
    assert arm in ARMS
    s = S[k]
    d = out / k
    path = d / (arm + ".json")
    setup = start(s)
    dynamic = arm in ("Local", "Revision")
    e = Session(s)
    pre = None
    if dynamic:
        if not (d / "Static.json").exists():
            raise ValueError("Run Static first")
        source = read(d / "Static.json")
        if source["stop"] in ("running", "api_error"):
            raise ValueError("Finish Static first")
        if not source.get("eligible"):
            return None
        pre = read(d / "Prefix.json")
        for f in ("turns", "actions", "messages"):
            assert pre[f] == source[f][: len(pre[f])]
        assert source["actions"][len(pre["actions"])]["reply"]["status"] == "confirmed"
    if dynamic and (pre["stop"] != "ready" or not pre["eligible"]):
        return None
    if not dynamic:
        e.arm = arm
    cut = len(pre["turns"]) if dynamic else 0
    key = hashlib.sha256((ROOT / "tasks" / (k + ".json")).read_bytes()).hexdigest()
    initial = dict(
        task=k,
        arm=arm,
        model=model,
        case_digest=key,
        tools=setup["tools"],
        prefix_turns=cut,
        failed_requests=[],
        messages=setup["messages"],
        turns=[],
        actions=[],
        stop="running",
    )
    if dynamic:
        assert (
            pre["model"] == model
            and pre["case_digest"] == key
            and pre["tools"] == setup["tools"]
        )
        for f in ("turns", "actions", "messages"):
            initial[f] = deepcopy(pre[f])
    saved = path.exists()
    r = read(path) if saved else deepcopy(initial)
    for f in ("task", "arm", "model", "case_digest", "tools", "prefix_turns"):
        if r[f] != initial[f]:
            raise ValueError("Incompatible record")
    for f in ("turns", "actions", "messages"):
        if r[f][: len(initial[f])] != initial[f]:
            raise ValueError("History mismatch")
    h, m = r["turns"], r["messages"]
    for i, a in enumerate(r["actions"]):
        if dynamic and i == len(pre["actions"]):
            e.arm = arm
        e.step(a["tool"], a["args"])
        if e.history[-1] != a:
            raise ValueError("Replay mismatch")
    if saved and r["stop"] not in ("running", "api_error"):
        return r
    if dynamic:
        e.arm = arm

    def commit(status):
        r.update(actions=e.history, stop=status, score=checkpoint_score(e, status))
        if status in INCOMPLETE:
            r["partial_state"] = dict(submitted=e.done, selections=e.state.copy())
        else:
            r.pop("partial_state", None)
        save(path, r)
        return r

    def act(tc):
        reply = e.step(*unpack(tc))
        m.append(dict(role="tool", tool_call_id=tc["id"], content=dump(reply)))

    if dynamic and not saved:
        for tc in pre["pending"]:
            act(tc)
        assert e.history[len(pre["actions"])]["reply"]["status"] == "unavailable"
        commit("running")
    while len(h) - cut < (8 if dynamic else 2 * len(s["slots"]) + 6):
        wire = request_messages(m, h, "preserve")
        ids = [
            i for i, row in enumerate(wire) if any(key in row for key in REASON_KEYS)
        ]
        start_time = time.monotonic()
        res = invoke(dict(messages=wire, tools=setup["tools"], tool_choice="auto"))
        log = dict(
            history_length=len(m),
            reasoning_sent_indices=ids,
            seconds=round(time.monotonic() - start_time, 3),
            **{key: res.get(key) for key in ("id", "attempts", "usage", "provider")},
        )
        choices = res.get("choices")
        first = choices[0] if isinstance(choices, list) and choices else None
        if (
            res.get("error")
            or not isinstance(first, dict)
            or first.get("error")
            or first.get("finish_reason") == "error"
            or first.get("native_finish_reason") == "error"
            or not isinstance(first.get("message"), dict)
        ):
            log["error"] = (
                res.get("error")
                or (first.get("error") if isinstance(first, dict) else None)
                or "Missing or interrupted API response"
            )
            r["failed_requests"].append(log)
            return commit("api_error")
        ch = first
        msg = ch.get("message") or {}
        calls = msg.get("tool_calls") or []
        fields = {f: msg[f] for f in REASON_KEYS if msg.get(f) is not None}
        log.update(
            finish=ch.get("finish_reason"),
            history_field=history_field(fields)[0],
            reasoning_fields=fields,
        )
        h.append(log)
        m.append(
            dict(
                role="assistant",
                content=msg.get("content"),
                **({"tool_calls": calls} if calls else {}),
            )
        )
        if any(
            ch.get(k) in ("length", "max_tokens")
            for k in ("finish_reason", "native_finish_reason")
        ):
            return commit("truncated")
        if not calls:
            return commit(
                "stop" if (msg.get("content") or "").strip() else "empty_reply"
            )
        if not isinstance(calls, list) or any(
            not isinstance(tc, dict)
            or not tc.get("id")
            or not unpack(tc)[0]
            or not isinstance(tc["function"].get("arguments"), str)
            for tc in calls
        ):
            return commit("malformed_call")
        for j, tc in enumerate(calls):
            if arm == "Static" and e.ready(*unpack(tc)):
                # Check exposure across *all* catalog entries, blind to future treatment.
                covered = all(
                    o["id"] in e.seen for opts in e.c["menu"].values() for o in opts
                )
                valid = e.state == e.c["gold"]
                r.update(
                    submission_turn=len(h),
                    initial_correct=valid,
                    covered=covered,
                    eligible=valid and covered,
                )
                # Snapshot ends right before the first complete submission's reply.
                # Finish Static normally, even when this draft is incompatible.
                pre_record = deepcopy(r)
                pre_record.update(
                    arm="Prefix",
                    stop="ready",
                    actions=deepcopy(e.history),
                    pending=calls[j:],
                    score=e.score(),
                )
                save(d / "Prefix.json", pre_record)
            act(tc)
        commit("running")
    return commit("limit")


def schedule(keys, invoke, out=DEFAULT, mode="core"):
    phases = {"core": ["Static", "Paired"], "static": ["Static"], "fresh": ["Fresh"]}
    for phase in phases[mode]:
        for k in keys:
            order = (
                ("Local", "Revision")
                if list(S).index(k) % 2 == 0
                else ("Revision", "Local")
            )
            for arm in (order if phase == "Paired" else [phase]):
                r = run(k, arm, invoke, out)
                print(k, arm, r["stop"] if r else "ineligible", flush=True)
                if r and r["stop"] == "api_error":
                    raise RuntimeError(
                        "Provider request failed. Inspect logs before resuming."
                    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true", help="Send model requests")
    parser.add_argument("--limit", type=int, default=CAP)
    parser.add_argument("--phase", choices=["core", "static", "fresh"], default="core")
    parser.add_argument(
        "--tasks",
        nargs="+",
        choices=list(S),
        help="Optional task IDs; required for fresh",
    )
    args = parser.parse_args()
    if args.phase == "fresh" and not args.tasks:
        parser.error("Select diagnostic tasks explicitly with --tasks")
    check_freeze()
    if not args.run:
        print("Frozen definitions verified. Dry run: no API calls.")
        return
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("Missing API key")
    try:
        schedule(
            args.tasks or list(S),
            lambda body: call(body, lambda: debit(DEFAULT, args.limit)),
            mode=args.phase,
        )
    except BudgetStop as exc:
        raise SystemExit(str(exc))


if __name__ == "__main__":
    main()
