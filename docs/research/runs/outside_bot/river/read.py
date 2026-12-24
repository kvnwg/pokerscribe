"""Reads the river match (PLAN.md here): python3 -I read.py lines.jsonl [more...]. The rule is the plan's, fixed before the match."""
import json
import math
import sys

STRONG, WEAK = {"ours": 2200, "copies": 2200}, {"formula": 1600, "amateur": 1600, "learned": 3200}


def tables(lines):
    """By table: the sessions, `river` minus `file` in bb/100 with its error, both arms, and the illegal moves."""
    kept, illegal = {}, {}
    for x in lines:
        a, b = x["kept"]
        if len(a) != x["sessions"] or len(b) != x["sessions"]:
            raise ValueError(f"{x['round']}: not every session was kept")
        for i, pair in enumerate(zip(a, b)):
            if kept.setdefault(x["table"], {}).setdefault(x["first"] + i, pair) != pair:
                raise ValueError(f"{x['round']}: session {x['first'] + i} is there twice, and not the same")
        illegal[x["table"]] = illegal.get(x["table"], 0) + sum(x["illegal"])
    out = {}
    for t, sessions in kept.items():
        n, d = len(sessions), [b - a for a, b in sessions.values()]
        mean = sum(d) / n
        se = math.sqrt(sum((v - mean) ** 2 for v in d) / (n - 1) / n) if n > 1 else math.inf
        out[t] = {"n": n, "d": mean, "se": se, "file": sum(a for a, _ in sessions.values()) / n, "illegal": illegal[t]}
    return out


def verdict(got):
    """The plan's word, and why."""
    if any(t["illegal"] for t in got.values()):
        return "stopped", ["illegal moves: explain them first"]
    missing = [t for t, n in {**STRONG, **WEAK}.items() if got.get(t, {}).get("n", 0) < n]
    if missing:
        return "not finished", [f"{t}: {got.get(t, {}).get('n', 0)} sessions" for t in missing]
    d, se = together(got)
    why = []
    if d < 2.5 * se:
        why.append(f"strong tables together: {d:+.2f} is less than 2.5 errors")
    if got["ours"]["d"] <= 0:
        why.append("not ahead among files that aren't copies")
    why += [f"{t}: {got[t]['d']:+.2f} minus two errors isn't above -1" for t in WEAK if got[t]["d"] - 2 * got[t]["se"] <= -1]
    return ("fails", why) if why else ("passes", [])


def together(got):
    a, b = got["ours"], got["copies"]
    return (a["d"] + b["d"]) / 2, math.hypot(a["se"], b["se"]) / 2


if __name__ == "__main__":
    got = tables([json.loads(line) for path in sys.argv[1:] for line in open(path, encoding="utf-8")])
    for t in [*STRONG, *WEAK]:
        if t in got:
            g = got[t]
            print(f"{t:8} {g['n']:5} sessions  file {g['file']:+7.2f}  river minus file {g['d']:+.2f} +- {g['se']:.2f}  spread {g['se'] * math.sqrt(g['n']):.0f}  illegal {g['illegal']}")
    if STRONG.keys() <= got.keys():
        print("strong tables together: {:+.2f} +- {:.2f}".format(*together(got)))
    word, why = verdict(got)
    print(word, *why, sep="\n  ")
