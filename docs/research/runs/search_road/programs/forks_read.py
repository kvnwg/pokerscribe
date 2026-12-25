#!/usr/bin/env python3
"""Reads the lines of `forks` (engine/crates/exam/examples/forks.rs): what each arm wins more than the file, bb/100 at the seat.

    python3 forks_read.py LINES.jsonl [...]      several files are one test; a number that comes twice is refused

The unit is the hand among strong players, and the table number (its hands share their five players) at a weak table: `--by number`.
"""
import argparse, json, math

BB = 100  # chips

def read(paths):
    rows = {}
    for p in paths:
        for line in open(p):
            r = json.loads(line)
            if r["number"] in rows: raise SystemExit(f"number {r['number']} comes twice")
            rows[r["number"]] = r
    return [rows[n] for n in sorted(rows)]

def mean(sums, square, n):
    """Of n units with this sum and sum of squares."""
    m = sums / n
    return m, math.sqrt(max(square / n - m * m, 0) / (n - 1))

def arms(rows, by="hand"):
    """By arm after the first: (gain, error) in bb/100, by the first street of two players as well."""
    hands = sum(r["hands"] for r in rows)
    k = len(rows[0]["whole"]) if "whole" in rows[0] else next(len(r["forks"][0]["won"]) for r in rows if r["forks"])
    out = []
    for a in range(1, k):
        if "whole" in rows[0]:
            s, q, n = sum(r["whole"][a][0] for r in rows), sum(r["whole"][a][1] for r in rows), hands
            out.append({"all": mean(s, q, n)})
            continue
        one = {}
        for street in (None, 3, 4, 5):
            of = lambda f: f["won"][a] - f["won"][0] if street in (None, f["street"]) else 0.0
            if by == "hand":
                d = [of(f) for r in rows for f in r["forks"]]
                one["all" if street is None else street] = mean(sum(d), sum(x * x for x in d), hands)
            else:
                d = [sum(of(f) for f in r["forks"]) / r["hands"] for r in rows]
                one["all" if street is None else street] = mean(sum(d), sum(x * x for x in d), len(d))
        out.append(one)
    return hands, out

def main():
    p = argparse.ArgumentParser(); p.add_argument("lines", nargs="+"); p.add_argument("--by", choices=("hand", "number"), default="hand")
    a = p.parse_args(); rows = read(a.lines); hands, out = arms(rows, a.by)
    seconds = sum(r["seconds"] for r in rows); forks = [f for r in rows for f in r.get("forks", [])]
    print(f"{hands} hands, {len(forks)} forks, {seconds:.0f} thread seconds" + (f", {sum(r['alone'] for r in rows)} not dealt anew" if forks else ""))
    per = 100 / BB
    for i, one in enumerate(out, 1):
        show = lambda k: f"{one[k][0] * per:+.2f} ± {one[k][1] * per:.2f}"
        parts = "".join(f"; first two on the {n} {show(s)}" for s, n in ((3, "flop"), (4, "turn"), (5, "river")) if s in one)
        inside = ""
        if forks:
            # What is left of the luck inside a fork, as a share of the error's square.
            v = sum(f["spread"][i] / f["plays"] for f in forks); t = sum((f["won"][i] - f["won"][0]) ** 2 for f in forks)
            inside = f"; luck inside the forks {v / t:.0%} of the error's square" if t else ""
        print(f"arm {i}: {show('all')} bb/100{parts}{inside}")

if __name__ == "__main__": main()
