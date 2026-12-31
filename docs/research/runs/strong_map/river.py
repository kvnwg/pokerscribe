"""Reads the rows of the river's other thinkers (README.md here, "The river").

    python3 river.py [--whole TWO.jsonl[,TWO.jsonl...]] ROWS.jsonl [ROWS.jsonl...]      several tables count the same each; --whole: the same decisions in the whole bot's rows

bb/100 over all hands, one decision at a time: the form's moves against those of today's river thinker (`b`), paid by the others at the table."""
import json, sys
from math import sqrt

FORMS = ["a: blind=0.05", "b: leaning=river", "c: both", "d: known=0", "e1: blind=0, known=0", "s4: step=4", "s16: step=16", "s4a: step=4, blind=0.05"]


SECOND = ["b: leaning=river", "c: both", "s4: step=4", "s4a: step=4, blind=0.05", "s4f: s4a, floor 0.0001"]  # river-a2, river-b2


def all_in(x, i):
    m = x["moves"][i]
    return m[0] == "r" and x["behind"] * 100 <= float(m[1:]) + 0.01


def errors(by_hand, hands):
    m = sum(by_hand.values()) / hands
    return 100 * m, 100 * sqrt(max(sum(x * x for x in by_hand.values()) / hands - m * m, 0) / hands)


def read(path, whole):
    out, count, hands = {}, {}, 0
    for line in open(path):
        x = json.loads(line)
        if x.get("done"):
            hands = x["hands"] if x["squares"] or x["hands"] != 1000 else 0  # old rows of `--again` didn't know it
            continue
        v = [0.0 if a is None else a for a in x["v"]]
        worth = lambda mix: sum(p * a for p, a in zip(mix, v))
        now = worth(x["b"])
        ours = x["bot"]["helped"][-1]
        got = {"the file": worth(x["p"]) - now, "e2: our file's idea, no thinking": v[x["y"][-1]] - now if ours and ours[0] > ours[1] else 0.0}
        got.update({name: worth(mix) - now for name, mix in zip(FORMS if len(x["c"]) == len(FORMS) else SECOND, x["c"])})
        # e3: fold or call by our file's idea of who bets like that, and raises as today.
        at = {m: i for i, m in enumerate(x["moves"])}
        if x.get("w"):
            got["e3: fold or call by our file's idea"] = 0.0
            w = x["w"][-1]
            if w and "f" in at and x["v"][at["f"]] is not None and x["v"][at["c"]] is not None:
                f, c = at["f"], at["c"]
                mix = list(x["b"])
                mix[f], mix[c] = (0.0, mix[f] + mix[c]) if w[c] > w[f] else (mix[f] + mix[c], 0.0)
                got["e3: fold or call by our file's idea"] = worth(mix) - now
            # e4: e2, but all in only where today's thinker goes all in too. e5: the move that both files' ideas put ahead of today's, by the smaller of the two leads.
            aims = [i for i in range(len(x["moves"])) if x["v"][i] is not None]
            lead = [[a[i] - sum(p * y for p, y in zip(x["b"], a)) for i in range(len(a))] if a else None for a in x["w"][-2:]]
            for name, of, ones in (("e4: e2 without its all-ins", lead[-1:], [i for i in aims if not all_in(x, i) or x["b"][i] >= 0.01]), ("e5: both files' ideas", lead, aims)):
                best = max(ones, key=lambda i: min(a[i] for a in of)) if all(of) and ones else None
                got[name] = v[best] - now if best is not None and min(a[best] for a in of) > 0 else 0.0
            # e6: the move that both files pick, each ahead of today's by more than one error, and never an all-in.
            same = all(s and s[0] > s[1] for s in x["bot"]["helped"][-2:]) and len(set(x["y"][-2:])) == 1 and not all_in(x, x["y"][-1])
            got["e6: two files agree, no all-in"] = v[x["y"][-1]] - now if same else 0.0
        old = whole.get((x["hand"], x["line"]))
        if old:
            got["the whole bot of today"] = worth([old.get(m, 0.0) for m in x["moves"]]) - now
        for part in ("all", "facing a bet" if x["call"] > 0 else "nothing to call"):
            count[part] = count.get(part, 0) + 1
            for name, d in got.items():
                its = out.setdefault((name, part), {})
                its[x["hand"]] = its.get(x["hand"], 0.0) + d
    return out, count, hands


def main():
    args = sys.argv[1:]
    whole = {}
    if args[0] == "--whole":
        for path in args[1].split(","):
            for x in map(json.loads, open(path)):
                if x.get("street") == 3:
                    whole[(x["hand"], x["line"])] = dict(zip(x["moves"], x["b"]))
        args = args[2:]
    tables = [read(path, whole) for path in args]
    hands = [h or HANDS for _, _, h in tables]
    parts = ["all", "facing a bet", "nothing to call"]
    print("river decisions in 100 hands:", ", ".join(f"{p} {sum(100 * c.get(p, 0) / h for (_, c, _), h in zip(tables, hands)) / len(tables):.1f}" for p in parts))
    print("| form, against today's | " + " | ".join(parts) + " | " + " | ".join(f"all, table {i + 1}" for i in range(len(tables))) + " |\n| --- |" + " ---: |" * (3 + len(tables)))
    for name in sorted({k[0] for t in tables for k in t[0]}):
        each = {p: [errors(t[0].get((name, p), {}), h) for t, h in zip(tables, hands)] for p in parts}
        cell = lambda es: f"{sum(e[0] for e in es) / len(es):+.2f} ± {sqrt(sum(e[1] ** 2 for e in es)) / len(es):.2f}"
        print(f"| {name} | " + " | ".join(cell(each[p]) for p in parts) + " | " + " | ".join(cell([e]) for e in each["all"]) + " |")


HANDS = 12000  # `--again` doesn't know how many hands its rows come from: those of two-a and two-b
if __name__ == "__main__":
    main()
