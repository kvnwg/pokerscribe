"""Do the two attackers find hidden holes? What fcpa6 and wide-T win more from `cut`, our best file without its rare moves, against the limits they have in the exam of a
bot that thinks: fcpa6 over the best file itself, wide-T over the fixed file R+. ../README.md, rule 15. Standard library only. About an hour on one machine with the
best file; it isn't part of an exam and is played once.

    BIN=engine/target/release python3 attackers.py play     # builds nothing: cargo build --release -p abstraction -p search first
    python3 attackers.py read                               # the page, once every row is there

R+'s rows for wide-T aren't played again: they lie in the exam of 25 December (`next/results/raw.tar.xz`), deal by deal. So the first step
plays 80 of that exam's own deals against the best file again, and stops if one comes out different in one digit.
W, SETTINGS, T: as in kit.py. DEALS=100: a dry run with that many deals a row, never packed.
"""
import csv
import io
import json
import math
import os
import subprocess
import sys
import tarfile

import kit

STORED = os.path.join(kit.HERE, "../../next/results/raw.tar.xz")
OUT = os.path.join(kit.HERE, "rows", "attackers.tar.xz")
# A row: the attacker, against whom, the seed, the deals and how many go at once. fcpa6's deals are the ones on which every exam repeats what is known
# about R+; neither of these two was read there. wide-T's are the exam's own.
ROWS = {
    "repeat-wide-t": ("wide-t", "file", 1316715, 80, 80),
    "wide-t-cut": ("wide-t", "cut", 1316715, 22000, 1000),
    "fcpa6-file": ("fcpa6", "file", 1316495, 100000, 20000),
    "fcpa6-cut": ("fcpa6", "cut", 1316495, 100000, 20000),
}
AGAIN = {"repeat-wide-t": "exam-attack-wide-t-big-tree-0.json"}
FIXED = [f"exam-attack-wide-t-r-plus-{k}.json" for k in range(5)]


def few():
    return int(os.environ.get("DEALS", 0))


def deals_of(name):
    return min(few() or ROWS[name][3], ROWS[name][3])


def command(cfg, name, first, count, program, threads, out):
    who, against, seed = ROWS[name][:3]
    file = "blueprint:{}?tables={}&read={}&map=1".format(*kit.place_of(cfg, cfg["file"]), cfg["read"])
    his = ["--play", file] if who == "fcpa6" else []        # his first round, the same one against both
    return [str(x) for x in [program, "lbr6", "--against", ("cut:0.1:" if against == "cut" else "") + file, "--settings", who, *his, "--load", "map",
                             "--deals", count, "--first-deal", first, "--seed", seed, "--threads", threads, "--a6", "off", "--deal-rows", out + ".csv", "--out", out + ".out"]]


def stored(names, tar=None):
    """The fixed file's or another agent's deals of the exam of 25 December, in order: (seed, bb/100 a deal)."""
    with tarfile.open(tar or STORED, "r:xz") as t:
        inside = {os.path.basename(m.name): m for m in t.getmembers()}
        got = sorted((json.load(t.extractfile(inside[n])) for n in names), key=lambda x: x["first"])
    values = []
    for x in got:
        if x["first"] != len(values) or x["seed"] != got[0]["seed"]:
            raise ValueError(f"{names}: the deals don't follow each other")
        values += x["deals"]
    return got[0]["seed"], values


def piece(path, first, count):
    with open(path + ".csv", newline="", encoding="utf-8") as f:
        got = [(int(x["deal"]), float(x["all_in_equity"]) / int(x["hands"])) for x in csv.DictReader(f)]
    if [d for d, _ in got] != list(range(first, first + count)):
        raise ValueError(f"{path}: not the deals asked for")
    return [v for _, v in got]


def played(name, dir_):
    path = os.path.join(dir_, name + ".json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []


def play(cfg):
    bins = os.path.abspath(os.path.expanduser(os.environ.get("BIN") or os.path.join(kit.ROOT, "engine/target/release")))
    dir_ = os.path.join(kit.work(), f"attackers-{few()}" if few() else "attackers")
    os.makedirs(dir_, exist_ok=True)
    kit.ready(cfg, cfg["file"], bins)
    for name in ROWS:
        got, want, at_once = played(name, dir_), deals_of(name), ROWS[name][4]
        while len(got) < want:
            first, count = len(got), min(at_once, want - len(got))
            kit.say(f"{name}: deals {first} to {first + count - 1}")
            out = os.path.join(dir_, name + ".now")
            subprocess.run(command(cfg, name, first, count, os.path.join(bins, "search"), os.environ.get("T", "4"), out), check=True, stdout=subprocess.DEVNULL)
            got += piece(out, first, count)
            with open(os.path.join(dir_, name + ".tmp"), "w", encoding="utf-8") as f:
                json.dump(got, f)
            os.replace(f.name, os.path.join(dir_, name + ".json"))
        if name in AGAIN and (n := others(name, got)):
            sys.exit(f"{name}: {n} of {len(got)} deals came out different from the exam's. Nothing else is played")
        kit.say(f"{name}: done")
    if not few():
        pack(cfg, dir_)
    kit.say("the attackers' rows: done")


def others(name, got):
    """How many deals differ from the exam's own rows, in any digit."""
    seed, then = stored([AGAIN[name]])
    if seed != ROWS[name][2]:
        raise ValueError(f"{name}: the exam's seed was {seed}")
    return sum(a != b for a, b in zip(got, then))


def pack(cfg, dir_, path=OUT):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with tarfile.open(path, "w:xz") as t:
        for name in ROWS:
            if got := played(name, dir_):
                data = json.dumps({"row": ROWS[name], "file": cfg["files"][cfg["file"]]["sha256"], "deals": got}).encode()
                info = tarfile.TarInfo(name + ".json")
                info.size = len(data)
                t.addfile(info, io.BytesIO(data))


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m = sum(d) / len(d)
    return kit.Fig(m, math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d)))


def read(cfg, path=OUT, tar=None):
    """The page. A row is read when it is whole, and only then."""
    with tarfile.open(path, "r:xz") as t:
        got = {m.name[:-5]: json.load(t.extractfile(m)) for m in t.getmembers()}

    def row(name):
        x = got.get(name)
        return x["deals"] if x and len(x["deals"]) == ROWS[name][3] and list(x["row"]) == list(ROWS[name]) else None

    lines = ["What the two attackers win more from `cut`, our best file without its rare moves, on the same deals (bb/100, one standard error):", "",
             "| Attacker | Deals | More than from | Figure | Limit, error included | |", "| --- | --- | --- | --- | --- | --- |"]
    figs = {}
    for who, other in (("fcpa6", row("fcpa6-file")), ("wide-t", stored(FIXED, tar)[1])):
        mine = row(who + "-cut")
        if mine and other:
            figs[who] = paired(mine, other)
        said = f"{figs[who]} | {cfg['limits'][who]:g} | {'refuses it' if kit.too_much(cfg, who, figs[who]) else 'lets it pass'}" if who in figs else f"not whole, not read | {cfg['limits'][who]:g} | "
        lines.append(f"| {who} | {ROWS[who + '-cut'][3]:,} | {kit.whom(cfg, who)} | {said} |")
    return "\n".join(lines + ["", "For settings.json: " + json.dumps({"cut and the attackers": {a: [round(f.mean, 2), round(f.se, 2)] for a, f in figs.items()}})])


if __name__ == "__main__":
    if sys.argv[1:] == ["play"]:
        play(kit.settings())
    elif sys.argv[1:] == ["read"]:
        print(read(kit.settings()))
    else:
        sys.exit(__doc__)
