"""The enemy who steers us (../README.md, part 3): real rivers of two worked out over every hand.

    python3 enemy.py play TABLE FIRST COUNT     thousands of hands, a line each, on the screen
    python3 enemy.py all DIR THOUSANDS          every piece that isn't in DIR yet, the tables in turn
    python3 enemy.py read DIR
W, BIN, T, SEED as in weigh.py; BIN holds truth. The ways in a river: the plain file, today's thinking, today's told the real hands, equal weights, and each file with all but the floors.
"""
import json
import os
import re
import subprocess
import sys

from weigh import LIBRARY, STRANGERS, W, file, mean

SEEDS = {"A": 1322706, "B": 1322707, "C": 1322708}
THINKS = "streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
ONLY = [f"only:{k}" for k in range(len(LIBRARY) + 1)]
WAYS = ["the plain file", "today", None, "equal", *ONLY]


def play(table, first, count):
    ours = f"blueprint:{file('ours')}&map=1&read=never-all-in+near-all-in+tiny-first"
    lean = "&lean=0.5" + "".join(f"&lean-on={file(x)}" for x in LIBRARY)
    also = [f"over:{THINKS}{lean}{w}@{ours}" for w in ("", *(f"&lean-weigh={k}" for k in ONLY))]
    words = [os.path.join(os.environ["BIN"], "truth"), "attack", f"over:{THINKS}@{ours}", f"strong:blueprint:{file(table)}&map=1&read=never-all-in+near-all-in",
             os.environ.get("SEED", SEEDS[table]), first, count, 1000, os.environ.get("T", 4), "also", *also]
    return [str(x) for x in words]


def all_of(folder, thousands):
    os.makedirs(folder, exist_ok=True)
    for first in range(0, thousands, 4):
        for table in SEEDS:
            to = os.path.join(folder, f"{table}-{first}.jsonl")
            if not os.path.exists(to):
                with open(to + ".new", "w") as out, open(to + ".err", "w") as err:
                    subprocess.run(play(table, first, 4), stdout=out, stderr=err, check=True)
                os.rename(to + ".new", to)
                os.remove(to + ".err")
                print(subprocess.check_output(["date", "-u", "+%T"], text=True).strip(), table, first, flush=True)
    print("all", flush=True)


def read(folder):
    for what in ("what we win more than today's thinking from who sits there", "what an enemy who knows everything wins more from us than from today's thinking"):
        enemy = what.startswith("what an")
        print(f"\n{what}, bb/100 over all hands\n| | " + " | ".join(STRANGERS) + " | alike |\n| --- |" + " ---: |" * 4)
        cells = {}
        for t in STRANGERS:
            lines, seen = [], set()
            for f in sorted(os.listdir(folder)):
                if re.fullmatch(t + r"-\d+\.jsonl", f):
                    lines += map(json.loads, open(os.path.join(folder, f), encoding="utf-8"))
            assert len({x["number"] for x in lines}) == len(lines)
            # By thousand hands, so that the error is by independent hands.
            of = lambda r, w: r["attack"][w][0] if enemy else r["values"][w]
            by = {w: [] for w in (*filter(None, WAYS), "worst for each river", "best for each river")}
            for line in lines:
                sums = dict.fromkeys(by, 0.0)
                for r in line["rivers"]:
                    assert len(r["values"]) == len(WAYS)
                    x = {w: of(r, i) - of(r, 1) for i, w in enumerate(WAYS) if w}
                    x["worst for each river"], x["best for each river"] = max(x[k] for k in ONLY), min(x[k] for k in ONLY)
                    if not enemy:
                        x["worst for each river"], x["best for each river"] = x["best for each river"], x["worst for each river"]
                    for w in by:
                        sums[w] += x[w]
                for w in by:
                    by[w].append(sums[w] / line["hands"])      # chips a hand are bb/100 at a big blind of 100
            print(f"<!-- {t}: {sum(x['hands'] for x in lines)} hands, {sum(len(x['rivers']) for x in lines)} rivers, {sum(x['failed'] for x in lines)} left out -->")
            for w in by:
                cells[w, t] = mean(by[w])
                cells[w + " less equal", t] = mean([a - b for a, b in zip(by[w], by["equal"])])
        for w in dict.fromkeys(k[0] for k in cells):
            if w in ("today", "equal less equal", "today less equal", "the plain file less equal"):
                continue
            m = [cells[w, t] for t in STRANGERS]
            both = (sum(a for a, _ in m) / 3, sum(b * b for _, b in m) ** 0.5 / 3)
            print(f"| {w} | " + " | ".join("{:+.2f} ± {:.2f}".format(*x) for x in (*m, both)) + " |")


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "play":
        words = play(rest[0], int(rest[1]), int(rest[2]))
        os.execv(words[0], words)
    elif what == "all":
        all_of(rest[0], int(rest[1]))
    elif what == "read":
        read(rest[0])
