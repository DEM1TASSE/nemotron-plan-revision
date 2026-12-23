"""Robustness to within-category permutations. Never select production order from the results."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bench import *
from baselines import greedy, match
from audit import read
from collections import Counter
import csv, statistics

N = 200


def main():
    stats = {a: Counter() for a in ARMS[:2]}
    sweep = {a: [0] * N for a in stats}
    rows = []
    for k, s in S.items():
        o = read(ROOT / "tasks" / (k + ".json"))
        t = o["trigger"]
        for arm in stats:
            z = o["arms"][arm]
            m = z["menu"]
            gold = z["answer"]
            for x, opts in m.items():
                if len(opts) < 2:
                    continue
                i = next(i for i, r in enumerate(opts, 1) if r["id"] == gold[x])
                group = "changed" if x in o["arms"]["Revision"]["changed"] else "kept"
                rows.append(
                    dict(
                        task=k,
                        condition=arm,
                        category=x,
                        group=group,
                        choices=len(opts),
                        rank=i,
                    )
                )
                stats[arm].update(
                    dict(
                        n=1,
                        first=int(i == 1),
                        last=int(i == len(opts)),
                        expected_first=1 / len(opts),
                    )
                )
            idxs = list(range(len(sweep[arm])))
            wins = 0
            for seed in idxs:
                draw = {}
                for x, opts in m.items():
                    q = opts.copy()
                    random.Random(f"v6-order-audit-{k}-{x}-{seed}").shuffle(q)
                    draw[x] = q
                assert all(
                    sorted(q, key=dump) == sorted(m[x], key=dump)
                    for x, q in draw.items()
                )
                hit = greedy(draw, categories(s))[0] == gold
                sweep[arm][seed] += int(hit)
                wins += hit
            for r in rows:
                if r["task"] == k and r["condition"] == arm:
                    r["order_hits_for_task"] = wins
    for arm, v in sweep.items():
        print(
            arm,
            stats[arm],
            sum(v),
            len(v) * 20,
            min(v),
            max(v),
            Counter(r["rank"] for r in rows if r["condition"] == arm),
        )
        print(
            "changed only:",
            Counter(
                r["rank"]
                for r in rows
                if r["condition"] == arm and r["group"] == "changed"
            ),
        )
    for filename, records in [
        ("positions", rows),
        (
            "shuffle",
            [dict(seed=i, **{a: sweep[a][i] for a in sweep}) for i in range(N)],
        ),
    ]:
        with (ROOT / (filename + ".csv")).open(
            "w", encoding="utf-8-sig", newline=""
        ) as f:
            w = csv.DictWriter(f, fieldnames=records[0].keys())
            w.writeheader()
            w.writerows(records)


if __name__ == "__main__":
    main()
