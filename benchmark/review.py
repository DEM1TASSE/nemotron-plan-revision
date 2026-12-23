from audit import *

titles = """Airport shuttle|机场接驳
Camera filters|相机滤镜
Application stack|应用部署
Warehouse dispatch|仓库发货
Arrival itinerary|抵达行程
Laptop & accessories|电脑与配件
Runtime tools|运行时工具
Freight services|货物运输
Rail excursion|铁路旅行
Camera kit|摄影套件
Build environment|构建环境
Factory dispatch|工厂出货
Transfer voucher|接送凭证
Workstation power|工作站电源
Database connector|数据库连接器
Loading equipment|装卸设备
Hotel parking|酒店停车
Desktop assembly|台式机组装
Runtime adapter|运行时适配
Loading appointment|装卸预约""".splitlines()
from edge_audit import check_edges

records = []
for s, title in zip(SPECS, titles, strict=True):
    d = read(ROOT / "tasks" / (s["code"] + ".json"))
    d["title"] = title.split("|")
    d["slots"] = dict(zip(s["slots"], s["zhslots"]))
    k = d["task"]
    d["goal"] = goals[k][1]
    d["feature"] = DESIGN[k][:2]
    d["explain"] = DESIGN[k][2:4]
    d["ahead"] = AHEAD.get(k)
    d["labels"] = {
        LABELS[f][i]: LABELS[f][i + 2] for u, v, f in edges(s) for i in (0, 1)
    }
    d["links"] = [[u, v, *LABELS[f][:2], relation(f)] for u, v, f in edges(s)]
    for a, z in d["arms"].items():
        z["reject"] = {}
        z["ablation"] = [
            row
            for row in check_edges(s, a, cases(s)[a])
            if row["joint"] or row["fixed"]
        ]
        for x, rows in z["menu"].items():
            for row in rows:
                if row["id"] == z["answer"][x]:
                    continue
                plan = {
                    y: next(r for r in opts if r["id"] == z["answer"][y])
                    for y, opts in z["menu"].items()
                }
                mismatches = [
                    u
                    for u, v, f in edges(s)
                    if v == x and not valid_edge(plan[u], row, f)
                ]
                if mismatches:
                    z["reject"][row["id"]] = dict(up=mismatches)
                else:
                    # Walk in graph order, restricting the chosen parents and this option;
                    # find the first category with no extension.
                    locked = {u for u, v, f in edges(s) if v == x}
                    paths = [{}]
                    for y in s["slots"]:
                        opts = (
                            [row]
                            if y == x
                            else [plan[y]] if y in locked else z["menu"][y]
                        )
                        paths = [
                            {**p, y: q}
                            for p in paths
                            for q in opts
                            if all(
                                valid_edge(p[u], q, f) for u, v, f in edges(s) if v == y
                            )
                        ]
                        if not paths:
                            z["reject"][row["id"]] = dict(dead=y)
                            break
                    assert not paths
    records.append(d)
payload = dump(dict(cases=records, system=SYSTEM_ZH, tools=[z[1] for z in DESCS]))
(ROOT / "review.html").write_text(
    (ROOT / "review.tpl")
    .read_text()
    .replace("__RESULTS__", payload.replace("</", "<\\/"))
)

rows = []
for d in records:
    z = d["arms"]["Revision"]
    k = d["task"]
    zh = lambda xs: "、".join(d["slots"][x] for x in xs)
    rows.append(
        dict(
            ID=k,
            任务=d["title"][1],
            图结构=FAMILIES[k[0]],
            领域=d["domain"],
            机制=d["feature"][0],
            初始前瞻=len(d["arms"]["Static"]["lookahead"]),
            局部前瞻=len(d["arms"]["Local"]["lookahead"]),
            修订前瞻=len(z["lookahead"]),
            前瞻位置=zh(z["lookahead"]),
            故障=d["slots"][d["trigger"]],
            下游修改数=len(z["changed"]),
            需更换=zh(z["changed"]),
            保留原项=zh(z["kept"]),
            解释=d["explain"][0],
        )
    )
with (ROOT / "distribution.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0])
    w.writeheader()
    w.writerows(rows)
