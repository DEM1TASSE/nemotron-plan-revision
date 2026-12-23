from itertools import product


def values(row):
    return {v for f, v in row.items() if f != "id"}


def match(menu):
    # No graph, field names or semantics. Rank menus by repeated values.
    def score(rows):
        seen = set()
        total = 0
        for row in rows:
            vs = values(row)
            total += len(vs & seen)
            seen.update(vs)
        return total

    best = -1
    winners = []
    for rows in product(*menu.values()):
        z = score(rows)
        if z > best:
            winners = []
            best = z
        if z == best:
            winners.append(dict(zip(menu, (r["id"] for r in rows))))
    return winners


def greedy(menu, categories):
    # Follow only the order in the public search schema. Break ties by list order.
    seen = set()
    chosen = {}
    ties = 0
    for k in categories:
        scores = [len(values(r) & seen) for r in menu[k]]
        ties += scores.count(max(scores)) > 1
        row = menu[k][scores.index(max(scores))]
        chosen[k] = row["id"]
        seen.update(values(row))
    return chosen, ties
