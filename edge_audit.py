"""Ablate compatibility checks, never hide a parent or remove its choices."""

from audit import *
from reference.inventory_v61 import DATA as ORIGINAL
from collections import Counter
from unittest.mock import patch
import bench

FIXED = {("C4", "warehouse", "hub"), ("T4", "factory", "warehouse")}


def check_edges(s, arm, case):
    m = view(s, case["menu"])
    g = case["gold"]
    assert enumerate_public(s, m) == [g]
    valid = local_choices(s, m, g)
    for e in edges(s):
        u, v, f = e
        joint = sum(b == v for a, b, _ in edges(s)) > 1
        fewer = {**s, "edges": [t for t in edges(s) if t != e]}
        opts = local_choices(fewer, m, g)[v]
        new_ids = set(opts) - set(valid[v])
        plans = enumerate_public(fewer, m)
        assert g in plans
        # Stronger check: keep every other selected item fixed where possible.
        witness = next(
            (
                z
                for z in plans
                if z[v] in new_ids
                and all(z[a] == g[a] for a, b, _ in edges(s) if b == v)
            ),
            None,
        )
        yield dict(
            task=s["code"],
            condition=arm,
            parent=u,
            child=v,
            field=f,
            joint=joint,
            fixed=(s["code"], u, v) in FIXED,
            local_extra=len(new_ids),
            solutions_after_drop=len(plans),
            global_redundant=len(plans) == 1,
            original_id=g[v],
            alternative_id=witness[v] if witness else "",
        )


def main():
    rows = []
    for version, items in [("6.1", ORIGINAL), ("6.1.1", bench.DATA)]:
        with patch.object(bench, "DATA", items):
            for k, s in S.items():
                for a, c in cases(s).items():
                    if a not in ARMS:
                        continue
                    for row in check_edges(s, a, c):
                        if version == "6.1.1":
                            assert row["global_redundant"] == row["fixed"], row
                            if row["joint"]:
                                assert row["alternative_id"] and row["local_extra"], row
                        rows.append(dict(version=version, **row))
        for a in ARMS:
            sub = [r for r in rows if r["version"] == version and r["condition"] == a]
            joint = [r for r in sub if r["joint"]]
            assert len(sub) == 81 and len(joint) == 17
            print(
                version,
                a,
                "global redundant",
                sum(r["global_redundant"] for r in sub),
                "joint",
                sum(r["global_redundant"] for r in joint),
                "joint local",
                sum(not r["local_extra"] for r in joint),
            )
    with (ROOT / "edges.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
