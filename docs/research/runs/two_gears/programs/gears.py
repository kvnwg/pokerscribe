"""Two gears inside today's best bot (../README.md, step 3), both bots in one chair, by the exams' ruler. The bots, the files and the reading of a row are ../../three_in/programs/whole.py's.

    python3 gears.py names                      the bots word for word
    python3 gears.py play TABLE FIRST COUNT     sessions of 300 hands, rows on the screen
    python3 gears.py read FILE...               the reading, once, when all rows are there
LAB=folder with base.bps, other.bps, mend.patch, and SPEC=another strong file. BIN: the folder of forks. SEED: practice.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "three_in", "programs"))
import whole as W

SIGN = os.environ.get("SIGN", "unsure/3/50")
WORDS = {"doubt": "blind-river=0.05", "leaning": "anchor=4&floor=0.0001", "both": "blind-river=0.05&anchor=4&floor=0.0001", "doubt-all": "blind=0.05"}
ARMS = os.environ.get("ARMS", "doubt,leaning,both,doubt-all").split(",")
SEEDS = {"other": 1321943, "spec": 1321944, "formula": 1321945, "amateur": 1321946, "learned": 1321947}
STRONG, WEAK = ("other", "spec"), ("formula", "amateur", "learned")


def bots():
    today = W.bots()[0]
    return today, {x: today.replace("both:", f"both:gear={SIGN}/{WORDS[x]}:", 1) for x in ARMS}


def play(table, first, count):
    today, new = bots()
    file = {"other": W.file("second"), "spec": os.environ.get("SPEC", "") + "?map=1"}
    strong = table in STRONG
    cfg = W.CFG
    words = [os.path.join(os.environ["BIN"], "forks"), "--plain", "blueprint:" + W.file("five"), "--arms", ",".join(f"more:{x} than {today}" for x in new.values()), "--table", f"strong:blueprint:{file[table]}" if strong else table,
             "--players", W.PLAYERS, "--seed", os.environ.get("SEED", SEEDS[table]), "--hands", cfg["session"], "--first", first, "--count", count, "--pairs", cfg["pairs"]["elsewhere" if strong else "weak"],
             "--ways", "own,all" if strong else "own", "--whole-from", cfg["whole_from"].get(table, cfg["whole_from"]["elsewhere"]), "--each", "no", "--rivers", "whole", "--threads", os.environ.get("T", 4)]
    os.execv(words[0], [str(x) for x in words])


def read(files):
    rows = {}
    for f in files:
        table = re.match(r"[a-z]+", os.path.basename(f))[0]
        for r in map(json.loads, open(f, encoding="utf-8")):
            if "arms" in r:
                assert r["number"] not in rows.setdefault(table, {}), (table, r["number"])
                rows[table][r["number"]] = r
    got = {}
    for t in [t for t in STRONG + WEAK if t in rows]:
        rs, way = list(rows[t].values()), 2 if t in STRONG else 1
        print(f"{t}: {len(rs)} sessions, {sum(r['seconds'] for r in rs) / sum(r['hands'] for r in rs):.2f} core seconds a hand")
        for i, arm in enumerate(ARMS):
            a = [r["arms"][i] for r in rs]
            h = rs[0]["hands"]
            got[t, arm] = W.mean([x["ways"][way] / h for x in a])
            gap = W.mean([(x["chips"] - x["ways"][way]) / h for x in a])
            print("  {:9} {:+.2f} ± {:.2f}; {:.2f} forks in 100 hands; odd {}; chips less forks {:+.2f} ± {:.2f}".format(arm, *got[t, arm], sum(x["forks"] for x in a) / len(a) / h * 100, sum(x["odd"] for x in a), *gap))
    for name, tables in (("strong", STRONG), ("weak", WEAK)):
        if all((t, ARMS[0]) in got for t in tables):
            for arm in ARMS:
                m = [got[t, arm] for t in tables]
                x, e = sum(a for a, _ in m) / len(m), math.sqrt(sum(b * b for _, b in m)) / len(m)
                print(f"{name}, the tables alike, {arm}: {x:+.2f} ± {e:.2f}" + (f", {x / e:.1f} errors" if e else ""))


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "names":
        today, new = bots()
        print("today:", today, *(f"{k}: {v}" for k, v in new.items()), sep="\n")
    elif what == "play":
        play(*rest)
    elif what == "read":
        read(rest)
