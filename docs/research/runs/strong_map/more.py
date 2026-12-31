"""What two, three or four advisers win over the thinking bot, by each of the forms of README.md here, "More advisers".

    python3 -B more.py LEADS.jsonl [LEADS.jsonl...]      rows of `strong_map --leads yes`, the last two helpers `near` and ours, before them the others; several tables count the same each

bb/100 over all hands, one decision at a time, and each form less today's pair, hand by hand."""
import json
import sys
from collections import defaultdict
from math import sqrt

from read import kind


def rows(path):
    lines = [json.loads(line) for line in open(path)]
    (end,) = [x for x in lines if x.get("done")]
    return [x for x in lines if not x.get("done")], end["hands"]


def favourite(x, i, moves):
    """An adviser's favourite of these moves and whether it is ahead of the bot's mix by more than one error."""
    m = x["y"][i]
    return m, m in moves and x["leads"][i][m][0] > x["leads"][i][m][1]


def same(x, who, need, moves):
    """The favourite of at least `need` of them, each of those ahead by more than one error."""
    count = defaultdict(int)
    for i in who:
        m, ahead = favourite(x, i, moves)
        count[m] += ahead
    best = max(count, key=count.get)
    return best if count[best] >= need else None


def least(x, who, moves):
    good = [m for m in moves if all(x["leads"][i][m][0] > x["leads"][i][m][1] for i in who)]
    return max(good, key=lambda m: min(x["leads"][i][m][0] for i in who), default=None)


def average(x, who, moves):
    lead = {m: sum(x["leads"][i][m][0] for i in who) / len(who) for m in moves}
    best = max(lead, key=lead.get, default=None)
    return best if best is not None and lead[best] > sqrt(sum(x["leads"][i][best][1] ** 2 for i in who)) / len(who) else None


def forms(n):
    """Of n helpers the last two are today's pair."""
    all_, out = range(n), {}
    out["pair"] = lambda x, m: same(x, all_[-2:], 2, m)
    for k in range(3, n + 1):
        out[f"all {k}"] = lambda x, m, k=k: same(x, all_[-k:], k, m)
    if n > 3:
        out[f"{n - 1} of {n}"] = lambda x, m: same(x, all_, n - 1, m)
    for k in range(2, n + 1):
        out[f"least {k}"] = lambda x, m, k=k: least(x, all_[-k:], m)
    for k in range(2, n + 1):
        out[f"mean {k}"] = lambda x, m, k=k: average(x, all_[-k:], m)
    return out


def figure(by, hands):
    m = sum(by.values()) / hands
    return 100 * m, 100 * sqrt(max(sum(v * v for v in by.values()) / hands - m * m, 0) / hands)


def main(paths):
    tables = []
    for path in paths:
        lines, hands = rows(path)
        n = len(next(x for x in lines if None not in x["leads"])["leads"])
        won, often = defaultdict(lambda: defaultdict(float)), defaultdict(int)
        for x in lines:
            if None in x["leads"] or None in x["v"]:
                continue
            now = sum(p * v for p, v in zip(x["b"], x["v"]))
            moves = [m for m, a in enumerate(x["moves"]) if kind(a, x) != "all in"]
            for name, pick in forms(n).items():
                m = pick(x, moves)
                won[name][x["hand"]] += 0.0 if m is None else x["v"][m] - now
                often[name] += m is not None
        tables.append((won, often, hands, n))
    assert len({t[3] for t in tables}) == 1, "tables with other numbers of advisers"
    cell = lambda es: f"{sum(e[0] for e in es) / len(es):+.2f} ± {sqrt(sum(e[1] ** 2 for e in es)) / len(es):.2f}"
    print("| form | in 100 hands | over today's thinking | less the pair |" + "".join(f" table {i + 1} | less the pair |" for i in range(len(tables)) if len(tables) > 1))
    print("| --- | ---: | ---: | ---: |" + " ---: | ---: |" * (len(tables) if len(tables) > 1 else 0))
    for name in forms(tables[0][3]):
        each = [(figure(w[name], h), figure({k: v - w["pair"][k] for k, v in w[name].items()}, h)) for w, _, h, _ in tables]
        print(f"| {name} | {100 * sum(o[name] / h for _, o, h, _ in tables) / len(tables):.1f} | {cell([e[0] for e in each])} | {cell([e[1] for e in each])} |" +
              "".join(f" {cell([a])} | {cell([b])} |" for a, b in each if len(tables) > 1))


if __name__ == "__main__":
    main(sys.argv[1:])
