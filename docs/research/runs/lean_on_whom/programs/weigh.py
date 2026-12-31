"""Whole sessions of our best bot leaning on six files, weighed in three ways against equal weights (../README.md, part 2).

    python3 weigh.py names TABLE                the bots word for word
    python3 weigh.py play TABLE FIRST COUNT     sessions of 300 hands, rows on the screen
    python3 weigh.py all DIR                    every piece that isn't in DIR yet, the tables in turn
    python3 weigh.py read DIR                   the reading, once, when all rows are there
W: the folder with the files (files.sh). BIN: the folder of forks. T: cores. SEED: practice. SESSIONS: a table's. ARMS: some of hand,notes,roof,none (none: equal weights less no leaning, the other way round)
"""
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ["W"]
CARDS = {"ours": "k60", "A": "k60s", "A2": "k60u", "B": "k40t", "B2": "k40u", "C": "c20", "C2": "c20u", "L1": "l25", "L2": "l15", "L3": "l30", "L4": "l40", "L5": "l10"}
LIBRARY = ("L1", "L2", "L3", "L4", "L5")
TABLES = {"A": 1322701, "B": 1322702, "C": 1322703, "ours": 1322704}
STRANGERS = ("A", "B", "C")
ARMS = os.environ.get("ARMS", "hand,notes,roof").split(",")
SESSIONS = int(os.environ.get("SESSIONS", 0))
PIECE = 5


def file(name):
    return f"{W}/{name}.bps?tables={W}/{CARDS[name]}"


def bot(weigh, more=()):
    """Today's best bot to the letter (../exam/told/FROZEN_NEXT.md) on our lab file, leaning; `None`: not leaning."""
    with open(os.path.join(HERE, "..", "..", "exam", "told", "FROZEN_NEXT.md"), encoding="utf-8") as f:
        name = re.search(r"^both:.*$", f.read(), re.M)[0]
    name, n = re.subn(r"FILE\?tables=DIR", lambda _: file("ours"), name)
    assert n == 2 and name.count("MEND?from=1.6") == 2 and name.count("&unless=lost@") == 1
    name = name.replace("MEND", f"{W}/mend.patch")
    if weigh is None:
        return name
    lean = "&lean=0.5&lean-streets=turn+river" + "".join(f"&lean-on={file(x)}" for x in (*LIBRARY, *more)) + ("" if weigh == "same" else f"&lean-weigh={weigh}")
    return name.replace("&unless=lost@", f"&unless=lost{lean}@")


def arms(table):
    same = bot("same")
    out = {"hand": (bot("hand"), same), "notes": (bot("notes"), same), "none": (bot(None), same)}
    if table != "ours":
        out["roof"] = (bot("notes", [table + "2"]), same)
    return {a: out[a] for a in ARMS if a in out}


def play(table, first, count):
    words = [os.path.join(os.environ["BIN"], "forks"), "--plain", f"blueprint:{file('ours')}&map=1&read=never-all-in+near-all-in+tiny-first", "--arms", ",".join(f"more:{x} than {y}" for x, y in arms(table).values()),
             "--table", f"strong:blueprint:{file(table)}&map=1&read=never-all-in+near-all-in", "--seed", os.environ.get("SEED", TABLES[table]), "--hands", 300, "--first", first, "--count", count, "--pairs", 300,
             "--ways", "own,all", "--whole-from", 20, "--each", "no", "--rivers", "whole", "--threads", os.environ.get("T", 4)]
    return [str(x) for x in words]


def all_of(folder):
    os.makedirs(folder, exist_ok=True)
    for first in range(0, SESSIONS, PIECE):
        for table in TABLES:
            to = os.path.join(folder, f"{table}-{first}.jsonl")
            if os.path.exists(to):
                continue
            with open(to + ".new", "w") as out, open(to + ".err", "w") as err:
                subprocess.run(play(table, first, PIECE), stdout=out, stderr=err, check=True)
            os.rename(to + ".new", to)
            os.remove(to + ".err")
            print(subprocess.check_output(["date", "-u", "+%T"], text=True).strip(), table, first, flush=True)
    print("all", flush=True)


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def read(folder):
    got, won = {}, {}
    for t in TABLES:
        rows = {}
        for f in sorted(os.listdir(folder)):
            if re.fullmatch(t + r"-\d+\.jsonl", f):
                for r in map(json.loads, open(os.path.join(folder, f), encoding="utf-8")):
                    if "arms" in r:
                        assert r["number"] not in rows, (t, r["number"])
                        rows[r["number"]] = r
        if not rows:
            continue
        rs = [rows[n] for n in sorted(rows)]
        print(f"{t}: {len(rs)} sessions{'' if not SESSIONS or len(rs) == SESSIONS else f' OF {SESSIONS}'}, {sum(r['seconds'] for r in rs) / len(rs):.0f} core seconds each")
        for i, arm in enumerate(arms(t)):
            a = [r["arms"][i] for r in rs]
            won[t, arm] = [x["ways"][2] / r["hands"] for x, r in zip(a, rs)]
            got[t, arm] = mean(won[t, arm])
            streets = [mean([x["streets"][s] / r["hands"] for x, r in zip(a, rs)]) for s in (2, 3)]
            print("  {:6} {:+.2f} ± {:.2f}; turn {:+.2f} ± {:.2f}, river {:+.2f} ± {:.2f}; odd {}".format(arm, *got[t, arm], *streets[0], *streets[1], sum(x["odd"] for x in a)))
        if (t, "hand") in won and (t, "notes") in won:
            won[t, "notes less hand"] = [a - b for a, b in zip(won[t, "notes"], won[t, "hand"])]
            got[t, "notes less hand"] = mean(won[t, "notes less hand"])
            print("  notes less hand {:+.2f} ± {:.2f}".format(*got[t, "notes less hand"]))
    for arm in (*ARMS, "notes less hand"):
        m = [got[t, arm] for t in STRANGERS if (t, arm) in got]
        if len(m) == 3:
            x, e = sum(a for a, _ in m) / 3, math.sqrt(sum(b * b for _, b in m)) / 3
            print(f"the three strangers alike, {arm}: {x:+.3f} ± {e:.3f}, {x / e if e else 0:.1f} errors")


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "names":
        for a, (x, y) in arms(rest[0]).items():
            print(f"{a}: {x}\n  than {y}")
    elif what == "play":
        words = play(rest[0], int(rest[1]), int(rest[2]))
        os.execv(words[0], words)
    elif what == "all":
        all_of(rest[0])
    elif what == "read":
        read(rest[0])
