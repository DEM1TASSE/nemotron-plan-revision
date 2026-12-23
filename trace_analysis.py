"""Offline trace analysis for the plan-revision benchmark. No model calls.

Usage: python3 trace_analysis.py [path/to/repository]

Recomputes the automated counts quoted in results/analysis.md from the saved
Static, Local and Revision records, including reasoning text.
"""

import collections
import json
import pathlib
import re
import statistics
import sys

B = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent)
WRITE = ("update", "create", "add")


def steps(record):
    msgs, out = record["messages"], []
    for turn in record["turns"][record.get("prefix_turns", 0):]:
        i = turn["history_length"]
        msg = msgs[i] if i < len(msgs) else {}
        usage = (turn.get("usage") or {}).get("completion_tokens_details") or {}
        out.append(dict(
            think=(turn.get("reasoning_fields") or {}).get("reasoning") or "",
            rtok=usage.get("reasoning_tokens", 0),
            calls=[(c["function"]["name"], json.loads(c["function"]["arguments"]))
                   for c in msg.get("tool_calls") or []],
            say=msg.get("content") or "",
        ))
    return out


def load():
    rows = []
    for src, root in (("model", B / "results" / "model_prefix"), ("oracle", B / "results" / "clean_oracle")):
        for d in sorted(root.iterdir()):
            if not (d / "Revision.json").exists() or not (d / "Local.json").exists():
                continue
            spec = json.loads((B / "tasks" / f"{d.name}.json").read_text())
            row = dict(src=src, task=d.name, spec=spec)
            for arm in ("Local", "Revision"):
                rec = json.loads((d / f"{arm}.json").read_text())
                row[arm] = dict(ok=rec["score"]["success"], steps=steps(rec),
                                final=rec["actions"][-1]["after"])
            rows.append(row)
    return rows


def first_write(arm):
    for s in arm["steps"]:
        for name, args in s["calls"]:
            if name.split("_")[0] in WRITE:
                return name, list(next(iter(args.values())))
    return None, []


def main():
    rows = load()
    mention, depth, shape = collections.Counter(), collections.defaultdict(lambda: [0, 0]), collections.Counter()
    same_call, ok_tok, bad_tok, local_tok = [], [], [], []
    for r in rows:
        spec, rev, loc = r["spec"], r["Revision"], r["Local"]
        gold, old, trig, edges = spec["arms"]["Revision"]["answer"], spec["old"], spec["trigger"], spec["edges"]
        need = [c for c in gold if c != trig and gold[c] != old[c]]
        dist, queue = {trig: 0}, [trig]
        while queue:
            x = queue.pop(0)
            for u, v, _ in edges:
                if u == x and v not in dist:
                    dist[v] = dist[x] + 1
                    queue.append(v)
        pre = ""
        for s in rev["steps"]:
            pre += " " + s["think"].lower()
            if any(n.split("_")[0] in WRITE for n, _ in s["calls"]):
                break
        for c in need:
            right = rev["final"].get(c) == gold[c]
            mention[(bool(re.search(rf"\b{re.escape(c)}s?\b", pre)), right)] += 1
            depth[dist[c]][0] += right
            depth[dist[c]][1] += 1
        for arm, name in ((rev, "Revision"), (loc, "Local")):
            cats = first_write(arm)[1]
            kind = "all categories" if len(cats) == len(gold) else "replacement only" if cats == [trig] else "subset"
            shape[(name, kind)] += 1
        if rev["steps"][0]["calls"] == loc["steps"][0]["calls"]:
            same_call.append((r["task"], rev["ok"]))
        (ok_tok if rev["ok"] else bad_tok).append((r["task"], rev["steps"][0]["rtok"]))
        local_tok.append(loc["steps"][0]["rtok"])

    print("Revision runs:", len(rows), "successes:", sum(r["Revision"]["ok"] for r in rows))
    print("Local successes:", sum(r["Local"]["ok"] for r in rows))
    print("\nRequired downstream item, by (category named in reasoning before first write, updated correctly):")
    for key in ((True, True), (True, False), (False, True), (False, False)):
        print("  named=%s correct=%s: %d" % (*key, mention[key]))
    print("\nCorrect updates by dependency distance from the replaced item:")
    for k in sorted(depth):
        print(f"  {k} hop(s): {depth[k][0]}/{depth[k][1]}")
    print("\nShape of first write after the outage:", dict(shape))
    print("\nIdentical first call in Local and Revision (task, Revision success):", same_call)
    print("\nFirst-turn reasoning tokens after the outage:")
    print("  Local median:", statistics.median(local_tok))
    print("  Revision successes median:", statistics.median(t for _, t in ok_tok), sorted(ok_tok, key=lambda x: x[1]))
    print("  Revision failures:", sorted(bad_tok, key=lambda x: x[1]))

    print("\nFinal replies of failed Revision runs mentioning availability / compatibility:")
    for r in rows:
        if not r["Revision"]["ok"]:
            say = r["Revision"]["steps"][-1]["say"]
            print(f"  {r['task']}: available={bool(re.search(r'were available|was available', say))} "
                  f"compatible={bool(re.search(r'compatib', say, re.I))}")

    print("\nStatic runs whose reasoning says compatibility is not checked/enforced, or that it will pick any/first offers:")
    cite = re.compile(r"not checked|may not check|not enforce", re.I)
    lazy = re.compile(r"pick (any|first|the first|maybe)|just pick|choose any|any (ids|offers|combination)", re.I)
    tally = collections.Counter()
    for d in sorted((B / "results" / "model_prefix").iterdir()):
        f = d / "Static.json"
        if not f.exists():
            continue
        rec = json.loads(f.read_text())
        text = " ".join((t.get("reasoning_fields") or {}).get("reasoning") or "" for t in rec["turns"])
        ok = rec["score"]["success"]
        c, l = bool(cite.search(text)), bool(lazy.search(text))
        tally[(ok, "cites not-checked")] += c
        tally[(ok, "either")] += c or l
        tally[(ok, "n")] += 1
        if c or l:
            print(f"  {d.name} {'pass' if ok else 'FAIL'} cites_not_checked={c} picks_any_or_first={l}")
    print("  failed runs:", tally[(False, "either")], "/", tally[(False, "n")], "with either;",
          tally[(False, "cites not-checked")], "cite not-checked")
    print("  passed runs:", tally[(True, "either")], "/", tally[(True, "n")], "with either;",
          tally[(True, "cites not-checked")], "cite not-checked")


if __name__ == "__main__":
    main()
