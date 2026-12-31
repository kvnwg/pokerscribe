"""Two gears inside today's best bot (../README.md, step 3), both bots in one chair, by the exams' ruler. The bots, the files and the reading of a row are ../../three_in/programs/whole.py's.

    python3 gears.py names                      the bots word for word
    python3 gears.py files                      checks our file, its mend and the strong ones, and makes card tables that are missing
    python3 gears.py play TABLE FIRST COUNT     sessions of 300 hands, rows on the screen
    python3 gears.py share 1/3                  what this machine plays; with TABLES=bot,formula all pieces of these tables
    python3 gears.py on FILE...                 how often the high gear was on, and nothing else
    python3 gears.py read FILE...               the reading, once, when all rows are there
LAB=folder with base.bps, other.bps, mend.patch, and SPEC=another strong file; without it the real files. BIN: the folder of forks. SEED: practice.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "three_in", "programs"))
TABLES_ = os.environ.pop("TABLES", None)      # these are our tables, not the ones of whole.py
import whole as W
if TABLES_ is not None:
    os.environ["TABLES"] = TABLES_

SIGN = os.environ.get("SIGN", "unsure/3/50")
WORDS = {"doubt": "blind-river=0.05", "leaning": "anchor=4&floor=0.0001", "both": "blind-river=0.05&anchor=4&floor=0.0001", "soft": "blind-river=0.05&step=4", "doubt-all": "blind=0.05"}
WEAK = ("formula", "amateur", "learned")
if W.LAB:
    STRONG, FIRST, ARMS = ("other", "spec"), 1321943, "doubt,leaning,both"
else:       # the outside bot, our own strangers
    STRONG, FIRST, ARMS = ("bot", "second", "small"), 1321951, "soft,doubt"
ARMS = os.environ.get("ARMS", ARMS).split(",")
if W.LAB and ARMS == ["soft"]:      # its own look, on fresh cards
    FIRST = 1321966
SEEDS = {t: FIRST + i for i, t in enumerate(STRONG + WEAK)}
SESSIONS = {t: int(os.environ.get("SESSIONS", 200 if t in STRONG else 60)) for t in SEEDS}
PIECE = 10
TABLES = tuple(filter(None, os.environ.get("TABLES", "").split(",")))
if set(TABLES) - set(SESSIONS) or len(set(TABLES)) < len(TABLES):
    sys.exit(f"TABLES={os.environ['TABLES']}: each once, of {', '.join(SESSIONS)}")


def strong_file(table):
    if W.LAB:
        return "blueprint:" + {"other": W.file("second"), "spec": os.environ.get("SPEC", "") + "?map=1"}[table]
    at = W.K.place_of(W.CFG, table)
    return "plcp:{}?tables={}".format(*at) if at[0].endswith(".plcp") else "blueprint:" + W.file(table)


def pieces():
    """In an order that mixes the tables, so that a stop anywhere leaves some of each."""
    out = [((i + 0.5) / math.ceil(n / PIECE), t, i * PIECE, min(PIECE, n - i * PIECE)) for t, n in SESSIONS.items() for i in range(math.ceil(n / PIECE))]
    return [x[1:] for x in sorted(out)]


def today(page):
    """The best bot that this page writes out in full, on our files (or the lab's)."""
    with open(os.path.join(W.EXAM, *page), encoding="utf-8") as f:
        name = re.search(r"^both:.*$", f.read(), re.M)[0]
    name, n = re.subn(r"FILE\?tables=DIR&read=[a-z+-]+&map=1", lambda _: W.file("five"), name)
    mend = os.path.join(W.LAB, "mend.patch") if W.LAB else W.K.place_of(W.CFG, "patch")[0]
    assert n == 2 and name.count("MEND?from=1.6") == 2, page
    return name.replace("MEND", mend)


def bots():
    """Today's best (FROZEN_NEXT.md since 31 December, 05:12 UTC; BASE=braver: the one before) and the same with each form's high gear."""
    pages = {"braver": ("braver", "FROZEN_BRAVER.md"), "next": ("told", "FROZEN_NEXT.md")}
    best = today(pages[os.environ.get("BASE", "braver" if W.LAB else "next")])
    if os.environ.get("BASE") == "braver":
        assert best == W.bots()[0]
    head = "both:hands=posterior@river:" if best.startswith("both:hands=") else "both:"
    assert best.startswith(head + "council:")
    return best, {x: best.replace("both:", f"both:gear={SIGN}/{WORDS[x]}:", 1) for x in ARMS}


def play(table, first, count):
    best, new = bots()
    strong = table in STRONG
    cfg = W.CFG
    if best.startswith("both:hands="):      # the new best bot plans ahead at the weak tables, so the ruler is its own exam's: fewer pairs, and the dealt hand alone
        with open(os.path.join(W.EXAM, "told", "settings.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    words = [os.path.join(os.environ["BIN"], "forks"), "--plain", "blueprint:" + W.file("five"), "--arms", ",".join(f"more:{x} than {best}" for x in new.values()), "--table", f"strong:{strong_file(table)}" if strong else table,
             "--players", W.PLAYERS, "--seed", os.environ.get("SEED", SEEDS[table]), "--hands", cfg["session"], "--first", first, "--count", count, "--pairs", cfg["pairs"]["elsewhere" if strong else "weak"],
             "--ways", "own,all" if strong else "own", "--whole-from", cfg["whole_from"].get(table, cfg["whole_from"]["elsewhere"]), "--each", "no", "--rivers", "whole", "--threads", os.environ.get("T", 4), *(["--own-parts", cfg["own parts"]["weak"]] if "own parts" in cfg and not strong else [])]
    os.execv(words[0], [str(x) for x in words])


def on(files):
    for t in STRONG + WEAK:
        rows = [json.loads(x) for f in files if os.path.basename(f).startswith(t + "-") for x in open(f, encoding="utf-8")]
        asked, high = (sum(r["gears"][i] for r in rows if "gears" in r) for i in (0, 1))
        if asked:
            print(f"{t:8} {asked} questions to the thinking with one other in, the high gear answered {high / asked:.1%}; {sum('arms' in r for r in rows)} sessions")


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
        print(f"{t}: {len(rs)} sessions{'' if len(rs) == SESSIONS[t] or W.LAB else f' OF {SESSIONS[t]}'}, {sum(r['seconds'] for r in rs) / sum(r['hands'] for r in rs):.2f} core seconds a hand")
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
        best, new = bots()
        print("today:", best, *(f"{k}: {v}" for k, v in new.items()), sep="\n")
    elif what == "play":
        play(*rest)
    elif what == "files":
        os.makedirs(W.K.work(), exist_ok=True)
        for name in ("five", "patch", *(t for t in STRONG if t in (TABLES or STRONG))):
            W.K.ready(W.CFG, name, os.environ["BIN"])
    elif what == "share":
        i, n = map(int, rest[0].split("/"))
        for p in [p for p in pieces() if p[0] in TABLES] if TABLES else pieces()[i - 1::n]:
            print(*p)
    elif what == "on":
        on(rest)
    elif what == "read":
        read(rest)
