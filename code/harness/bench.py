"""V6.1.1. All non-trigger offers are immutable across the entire task."""

from pathlib import Path
from itertools import product
from copy import deepcopy
import json, random
from inventory import DATA

MODULE = Path(__file__).resolve().parent
ROOT = MODULE.parent
SPECS = json.loads((MODULE / "graphs.json").read_text())
S = {s["code"]: s for s in SPECS}
ARMS = ("Local", "Revision", "Static", "Fresh")


def dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def edges(s):
    return s["edges"]


def relation(key):
    if key in ("chassis_inches", "power_profile", "storage_class"):
        return "range"
    if key in ("runner_api", "data_port", "lane_class"):
        return "in"
    return "eq"


def allows(key, left, right):
    if relation(key) == "range":
        lo, hi = map(int, right.split(".."))
        return lo <= int(left) <= hi
    if relation(key) == "in":
        return left in right.split(", ")
    return left == right


def solve(s, menu):
    def visit(chosen):
        if len(chosen) == len(s["slots"]):
            yield {x: v["id"] for x, v in chosen.items()}
            return
        x = s["slots"][len(chosen)]
        for row in menu[x]:
            if all(allows(f, chosen[u][f], row[f]) for u, v, f in edges(s) if v == x):
                yield from visit({**chosen, x: row})

    return list(visit({}))


def categories(s):
    keys = s["slots"][:]
    rng = random.Random("public-schema-v6-" + s["code"])
    while True:
        rng.shuffle(keys)
        if any(keys.index(u) > keys.index(v) for u, v, _ in edges(s)):
            return keys


def inventory(s):
    k = s["code"]
    t = s["trigger"]
    rng = random.Random("v6-inventory-" + k)
    ids = iter(rng.sample(range(100, 1000), 100))
    menu = {}
    for x in s["slots"]:
        keys = [f for u, v, f in edges(s) if x in (u, v)]
        rows = []
        for line in DATA[k][x].split(";"):
            values = {}
            for f, val in zip(keys, line.split(), strict=True):
                if relation(f) == "range" and not val.lstrip("-").isdigit():
                    val = (
                        val.replace(":", "..") if ":" in val else val.replace("-", "..")
                    )
                values[f] = val.replace("+", ", ")
            rows.append(dict(id="Q" + str(next(ids)), **values))
        if x == t:
            assert len(rows) == 2
            rev = rows.pop()
            local = {**rows[0], "id": rev["id"]}
        rng.shuffle(rows)
        menu[x] = rows
    return {x: menu[x] for x in categories(s)}, local, rev


def cases(s):
    menu, local, rev = inventory(s)
    (old,) = solve(s, menu)
    t = s["trigger"]
    out = {}
    for arm, repl in [
        ("Prefix", None),
        ("Local", local),
        ("Revision", rev),
        ("Static", None),
        ("Fresh", rev),
    ]:
        m = deepcopy(menu)
        if repl:
            m[t] = [deepcopy(repl)]
        matches = solve(s, m)
        if len(matches) != 1:
            raise ValueError((s["code"], arm, len(matches)))
        gold = matches[0]
        out[arm] = dict(
            menu=m,
            old=old,
            gold=gold,
            trigger=t,
            changed=[x for x in gold if x != t and old[x] != gold[x]],
        )
    return out


def tool(name, desc, properties):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": desc,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(properties),
                "additionalProperties": False,
            },
        },
    }


goals = {
    row.split("|")[0]: row.split("|")[1:]
    for row in (MODULE / "goals.txt").read_text().splitlines()
}


LABELS = {
    k: vals
    for k, *vals in (
        line.split("|") for line in (MODULE / "labels.txt").read_text().splitlines()
    )
}


def offer(s, x, row, chinese=False):
    item = {"id": row["id"]}
    for a, b, k in edges(s):
        if x in (a, b):
            field = LABELS[k][(x == b) + 2 * chinese]
            assert field not in item
            item[field] = row[k]
    return item


def lookup(s, menu, x):
    return {"offers": [offer(s, x, row) for row in menu[x]]}


# Verbs follow each domain's workflow. Each environment owns exactly one draft.
NAMES = {
    "shopping": "search_products create_cart get_cart add_cart_items update_cart remove_cart_items checkout",
    "travel": "search_services create_itinerary get_itinerary add_bookings update_itinerary remove_bookings confirm_itinerary",
    "deployment": "search_components create_deployment_config get_deployment_config add_components update_deployment_config remove_components deploy",
    "logistics": "search_resources create_shipment_order get_shipment_order add_resources update_shipment_order remove_resources submit_shipment_order",
}
FIELDS = dict(
    shopping="items", travel="bookings", deployment="components", logistics="resources"
)
DESCS = [
    (
        "Find current offers for one or more categories.",
        "查询一类或多类当前可用的候选。",
    ),
    (
        "Create a draft with one or more offers. A nonempty draft cannot be overwritten. Availability is not reserved.",
        "创建至少含一项的草案。不能覆盖非空草案，不锁定库存。",
    ),
    (
        "Read the draft and its current availability.",
        "查看草案和每项资源当前是否可用。",
    ),
    (
        "Add one or more missing categories to the draft.",
        "把一个或多个尚未选择的类别加入草案。",
    ),
    (
        "Replace one or more existing selections. Omitted categories stay unchanged.",
        "批量替换已有选择，没提到的类别保持不变。",
    ),
    ("Remove one or more categories from the draft.", "删除一个或多个已选类别。"),
    (
        "Submit the entire draft. Every category is required. Availability is checked at submission. Compatibility is not checked. Failed submissions leave the draft intact.",
        "提交整份草案。每一类都要选齐。提交时检查可用性，不检查跨项兼容性。提交失败时保留草案。",
    ),
]


SYSTEM_PROMPT = "Use the tools to complete the request with mutually compatible selections. Match corresponding specifications exactly unless a supported list or inclusive range is given. Choose suitable alternatives as needed. Decide without asking the user and briefly report the result."
SYSTEM_ZH = "使用工具完成请求，确保所有选择相互兼容。对应规格须完全匹配，明确给出支持列表或闭区间时按其适用范围选择。需要时自行选用合适的替代项，无需询问用户。简要汇报结果。"


def start(s):
    d = s["domain"]
    f = FIELDS[d]
    slots = categories(s)
    cat = dict(type="string", enum=slots)
    cats = dict(categories=dict(type="array", items=cat, minItems=1, uniqueItems=True))
    batch = {
        f: dict(
            type="object",
            properties={x: dict(type="string", description="Offer ID") for x in slots},
            additionalProperties=False,
            minProperties=1,
        )
    }
    return dict(
        messages=[
            dict(
                role="system",
                content=SYSTEM_PROMPT,
            ),
            dict(role="user", content=goals[s["code"]][0]),
        ],
        tools=[
            tool(n, desc[0], p)
            for n, desc, p in zip(
                NAMES[d].split(), DESCS, [cats, batch, {}, batch, batch, cats, {}]
            )
        ],
    )


class Session:
    def __init__(self, s):
        self.s = s
        self.cs = cases(s)
        self.arm = "Prefix"
        self.seen = set()
        self.state = {}
        self.created = False
        self.done = False
        self.history = []
        self.names = NAMES[s["domain"]].split()
        self.field = FIELDS[s["domain"]]

    @property
    def c(self):
        return self.cs[self.arm]

    def available(self, x, i):
        return any(r["id"] == i for r in self.c["menu"][x])

    def complete(self):
        return set(self.state) == set(self.s["slots"])

    def ready(self, name, args):
        return (
            name == self.names[-1] and args == {} and self.complete() and not self.done
        )

    def step(self, name, args):
        before = self.state.copy()
        out = self.act(name, args)
        self.history.append(
            dict(
                tool=name,
                args=deepcopy(args),
                reply=deepcopy(out),
                before=before,
                after=self.state.copy(),
            )
        )
        return out

    def act(self, name, a):
        err = lambda msg: dict(error=msg)
        if name not in self.names or not isinstance(a, dict):
            return err("invalid tool or input")
        op = self.names.index(name)
        f = self.field
        key = ["categories", f, None, f, f, "categories", None][op]
        if set(a) != ({key} if key else set()):
            return err("invalid arguments")
        if self.done and op not in (0, 2):
            return err("already submitted")
        if key == "categories":
            xs = a[key]
            if (
                not isinstance(xs, list)
                or not xs
                or any(not isinstance(x, str) or x not in self.s["slots"] for x in xs)
                or len(set(xs)) != len(xs)
            ):
                return err("invalid categories")
        if op == 0:
            rows = {x: lookup(self.s, self.c["menu"], x)["offers"] for x in xs}
            self.seen.update(r["id"] for offers in rows.values() for r in offers)
            return dict(offers=rows)
        if op == 1 and self.created and self.state:
            return err("draft already exists")
        if op != 1 and not self.created:
            return err("no draft")
        if op == 2:
            return dict(
                selections=self.state.copy(),
                available={x: self.available(x, i) for x, i in self.state.items()},
                submitted=self.done,
            )
        if op == 6:
            if not self.complete():
                return err("incomplete draft")
            for x, i in self.state.items():
                if not self.available(x, i):
                    alt = offer(self.s, x, self.c["menu"][x][0])
                    self.seen.add(alt["id"])
                    return dict(
                        status="unavailable",
                        category=x,
                        id=i,
                        alternative=alt,
                        submitted=False,
                    )
            self.done = True
            return dict(status="confirmed", selections=self.state.copy())
        if op == 5:
            if not set(xs) <= self.state.keys():
                return err("category not selected")
            for x in xs:
                del self.state[x]
        else:
            vals = a[f]
            if not isinstance(vals, dict) or not vals:
                return err("expected category to offer ID mapping")
            if op == 3 and set(vals) & self.state.keys():
                return err("category already selected")
            if op == 4 and not set(vals) <= self.state.keys():
                return err("category not selected")
            for x, i in vals.items():
                if (
                    x not in self.s["slots"]
                    or not isinstance(i, str)
                    or i not in self.seen
                    or not self.available(x, i)
                ):
                    return err("invalid or unavailable offer")
            self.state.update(vals)
            self.created = True
        return dict(
            status="draft",
            selections=self.state.copy(),
            available={x: self.available(x, i) for x, i in self.state.items()},
        )

    def score(self):
        c = self.c
        g = c["gold"]
        t = c["trigger"]
        old = c["old"]
        need = c["changed"]
        return dict(
            success=self.done and self.state == g,
            submitted=self.done,
            trigger_correct=self.state.get(t) == g[t],
            wrong=[x for x in self.state if self.state[x] != g[x]],
            missing=[x for x in g if x not in self.state],
            stale=[x for x in need if self.state.get(x) == old[x]],
            update_recall=(
                sum(self.state.get(x) == g[x] for x in need) / len(need)
                if need
                else None
            ),
            over_revision=[
                x for x in g if x != t and x not in need and self.state.get(x) != old[x]
            ],
        )
