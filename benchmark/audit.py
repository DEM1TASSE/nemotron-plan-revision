"""Standalone deterministic audit. Never imports model code."""

from bench import *
from design import DESIGN, AHEAD, FAMILIES
from baselines import greedy, match, values
from fractions import Fraction
from math import prod
import csv, hashlib


def save(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(p)


def read(p):
    return json.loads(p.read_text())


def view(s, m):
    return {x: [offer(s, x, r) for r in items] for x, items in m.items()}


def compatible(a, b, f):
    # Independent reconstruction from the displayed fields, not internal catalog IDs.
    if f in ("chassis_inches", "power_profile", "storage_class"):
        low, high = b.split("..")
        return int(low) <= int(a) <= int(high)
    if f in ("data_port", "runner_api", "lane_class"):
        return a in [v.strip() for v in b.split(",")]
    return a == b


def valid_edge(r, q, f):
    left, right = LABELS[f][:2]
    return compatible(r[left], q[right], f)


def enumerate_public(s, m):
    out = []
    for choice in product(*m.values()):
        plan = dict(zip(m, choice))
        if all(valid_edge(plan[u], plan[v], f) for u, v, f in edges(s)):
            out.append({x: r["id"] for x, r in plan.items()})
    return out


def local_choices(s, m, g):
    # Include roots as well as leaves: an unbound root must itself be unique.
    correct = {x: next(o for o in rows if o["id"] == g[x]) for x, rows in m.items()}
    choices = {}
    for x in s["slots"]:
        args = [(u, f) for u, v, f in edges(s) if v == x]
        assert all(u in choices for u, _ in args)
        choices[x] = [
            r["id"] for r in m[x] if all(valid_edge(correct[u], r, f) for u, f in args)
        ]
        assert g[x] in choices[x]
    return choices


def random_ties(m, g, keys):
    prob = Fraction(1)
    seen = set()
    for k in keys:
        scores = {r["id"]: len(values(r) & seen) for r in m[k]}
        best = [q for q, v in scores.items() if v == max(scores.values())]
        prob *= Fraction(int(g[k] in best), len(best))
        seen |= values(next(r for r in m[k] if r["id"] == g[k]))
    return prob


def handoff(s):
    e = Session(s)
    q = e.names
    m = e.step(q[0], dict(categories=categories(s)))["offers"]
    e.step(q[1], {e.field: e.c["gold"]})
    return e, m


def inspect(s):
    k = s["code"]
    t = s["trigger"]
    e, initial = handoff(s)
    prefix = deepcopy(e.history)
    old = e.state.copy()
    assert enumerate_public(s, initial) == [old]
    assert all(len(v) == 1 for v in local_choices(s, initial, old).values())
    assert len(e.seen) == sum(map(len, initial.values()))
    assert len(e.seen) == len(set(e.seen))
    assert any(categories(s).index(u) > categories(s).index(v) for u, v, f in edges(s))
    output = dict(
        task=k,
        domain=s["domain"],
        setup=start(s),
        initial=initial,
        old=old,
        trigger=t,
        edges=edges(s),
        prefix_oracle=prefix,
        arms={},
    )
    for arm in ARMS:
        if arm == "Static":
            b = deepcopy(e)
            b.arm = arm
            public = initial
            assert b.step(b.names[6], {})["status"] == "confirmed"
            assert b.history[:2] == prefix and b.state == old
        elif arm == "Fresh":
            b = Session(s)
            b.arm = arm
            public = b.step(b.names[0], {"categories": categories(s)})["offers"]
            b.step(b.names[1], {b.field: b.c["gold"]})
            b.step(b.names[6], {})
        else:
            b = deepcopy(e)
            b.arm = arm
            event = b.step(b.names[6], {})
            assert set(event) == {
                "status",
                "category",
                "id",
                "alternative",
                "submitted",
            }
            assert (
                event["category"] == t
                and event["status"] == "unavailable"
                and not event["submitted"]
                and event["id"] == old[t]
            )
            assert set(event["alternative"]) == set(initial[t][0])
            assert event["alternative"]["id"] not in e.seen and b.state == old
            public = deepcopy(initial)
            public[t] = [event["alternative"]]
            assert (
                deepcopy(b).step(b.names[0], dict(categories=categories(s)))["offers"]
                == public
            )
            assert b.history[:2] == prefix
            change = {x: y for x, y in b.c["gold"].items() if old[x] != y}
            assert all(
                change[x] in [item["id"] for item in initial[x]]
                for x in change
                if x != t
            )
            assert (
                set(change) == {t}
                if arm == "Local"
                else len(change) > 1 and t in change
            )
            # No single call can both modify the invalid draft and confirm it.
            assert not b.done and not b.available(t, old[t])
            fixed = deepcopy(b)
            fixed.step(b.names[4], {b.field: {t: change[t]}})
            fixed.step(b.names[6], {})
            assert fixed.done and fixed.score()["success"] == (arm == "Local")
            for x in b.c["changed"]:
                stale = deepcopy(b)
                stale.step(
                    b.names[4], {b.field: {u: v for u, v in change.items() if u != x}}
                )
                stale.step(b.names[6], {})
                assert (
                    stale.done
                    and not stale.score()["success"]
                    and stale.score()["stale"] == [x]
                )
            b.step(b.names[4], {b.field: change})
            b.step(b.names[6], {})
        gold = b.c["gold"]
        assert b.score()["success"]
        assert public == view(s, b.c["menu"])
        assert enumerate_public(s, public) == [gold]
        assert enumerate_public(s, {x: public[x][::-1] for x in reversed(public)}) == [
            gold
        ]
        assert all(public[x] == initial[x] for x in initial if x != t)
        options = local_choices(s, public, gold)
        ahead = {x: ids for x, ids in options.items() if len(ids) > 1}
        expected = {AHEAD[k]: 2} if arm in ("Revision", "Fresh") and k in AHEAD else {}
        assert {x: len(ids) for x, ids in ahead.items()} == expected, (k, arm, ahead)
        if arm == "Revision":
            assert set(b.c["changed"]) == set(DESIGN[k][4].split())
            assert set(ahead) <= set(b.c["changed"])
        if arm in ("Static", "Local"):
            assert not b.c["changed"]
        keys = categories(s)
        choices, ties = greedy(public, keys)
        maxes = match(public)
        control = dict(
            greedy=choices == gold,
            greedy_topological=greedy(public, s["slots"])[0] == gold,
            greedy_ties=ties,
            greedy_shuffle_mean=str(random_ties(public, gold, keys)),
            maxima=len(maxes),
            global_unique=(maxes == [gold]),
            global_includes=gold in maxes,
            global_top_first=maxes[0] == gold,
            global_random=str(Fraction(int(gold in maxes), len(maxes))),
        )
        output["arms"][arm] = dict(
            menu=public,
            answer=gold,
            steps=b.history,
            lookahead=ahead,
            local_options=options,
            checks=control,
            changed=[] if arm in ("Static", "Fresh") else b.c["changed"],
            kept=(
                []
                if arm in ("Static", "Fresh")
                else [x for x in old if x != t and old[x] == gold[x]]
            ),
        )
    l, r, a, fresh = [output["arms"][x] for x in ARMS]
    assert r["menu"] == fresh["menu"] and r["answer"] == fresh["answer"]
    assert a["menu"] == initial and a["answer"] == old
    assert all(z["steps"][:2] == prefix for z in (a, l, r))
    assert all(
        z["steps"][2][field] == a["steps"][2][field]
        for z in (l, r)
        for field in ("tool", "args", "before")
    )
    assert len(l["steps"]) == len(r["steps"]) == 5 and len(a["steps"]) == 3
    el, er = [deepcopy(obj["steps"][2]["reply"]) for obj in (l, r)]
    assert el["alternative"]["id"] == er["alternative"]["id"]
    assert el.pop("alternative") != er.pop("alternative") and el == er
    return output


def main(write=False):
    rows = []
    for s in SPECS:
        obj = inspect(s)
        k = s["code"]
        path = ROOT / "tasks" / (k + ".json")
        if write:
            save(path, obj)
        else:
            assert obj == read(path)
        for arm in ARMS:
            c = obj["arms"][arm]
            rows.append(
                dict(
                    task=k,
                    condition=arm,
                    domain=s["domain"],
                    combinations=prod(map(len, c["menu"].values())),
                    lookahead=" ".join(c["lookahead"]),
                    changed=" ".join(c["changed"]),
                    kept=" ".join(c["kept"]),
                    **c["checks"]
                )
            )
    if write:
        with (ROOT / "audit.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0])
            w.writeheader()
            w.writerows(rows)
    for arm in ARMS:
        a = [x for x in rows if x["condition"] == arm]
        print(
            arm,
            {
                k: sum(bool(r[k]) for r in a)
                for k in (
                    "lookahead",
                    "changed",
                    "kept",
                    "greedy",
                    "greedy_topological",
                    "global_unique",
                    "global_includes",
                    "global_top_first",
                )
            },
            "shuffle",
            float(sum(Fraction(x["greedy_shuffle_mean"]) for x in a) / len(a)),
            "global random",
            float(sum(Fraction(x["global_random"]) for x in a) / len(a)),
        )
    print("Stale negative cases", sum(len(row["changed"].split()) for row in rows))
    assert {S[k]["domain"] for k in AHEAD} == set(NAMES)
    assert all(
        {s["domain"] for s in SPECS if s["code"].startswith(f)} == set(NAMES)
        for f in FAMILIES
    )
    assert len(AHEAD) == 5 and set(DESIGN) == set(S)
    assert len(rows) == 80 and len(S) == 20
    assert all(sum(k.startswith(f) for k in S) == 4 for f in "CFTDM")


if __name__ == "__main__":
    import sys

    main("--build" in sys.argv)
