"""The whole bot with thinking for three and more against today's best, both in one chair (../INSIDE.md). The exams' own kit and settings (../../exam/braver/settings.json): files by sha256, the council's words, the ruler.

    python3 whole.py files                      checks five, its mend, second, small and big-tree, and makes the card tables that are missing
    python3 whole.py play TABLE FIRST COUNT     FIRST and COUNT: session numbers, 300 hands each; the rows go to the screen
    python3 whole.py share 3/10                 what the third of ten machines plays, a line TABLE FIRST COUNT each
                                                with TABLES=second,amateur: all pieces of these tables, whatever its number, and `files` checks only what they need
    python3 whole.py read FILE...               the reading, once, when all rows are there
LAB=folder: base.bps, other.bps, mend.patch if it is there, and practice seeds in place of the real files. MANY=1000/2000. BIN: the folder of forks.
"""
import importlib.util
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXAM = os.path.join(HERE, "..", "..", "exam")
spec = importlib.util.spec_from_file_location("three_in_kit", os.path.join(EXAM, "thinker", "kit", "kit.py"))
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)
K.say = lambda text: print(text, file=sys.stderr)
with open(os.path.join(EXAM, "braver", "settings.json"), encoding="utf-8") as f:
    CFG = json.load(f)
LAB, MANY = os.environ.get("LAB"), os.environ.get("MANY", "1000/2000")
STRONG, WEAK = ("second", "small", "big-tree"), ("formula", "amateur", "learned")
SESSIONS = {"second": 100, "small": 100, "big-tree": 100, "formula": 250, "amateur": 250, "learned": 250}
PIECE = 10              # sessions a piece
if LAB:
    SESSIONS = dict.fromkeys(SESSIONS, int(os.environ.get("LAB_SESSIONS", 1)))
SEEDS = {t: 1321157 + i for i, t in enumerate(STRONG + WEAK)}
TABLES = tuple(filter(None, os.environ.get("TABLES", "").split(",")))
if set(TABLES) - set(SESSIONS) or len(set(TABLES)) < len(TABLES):
    sys.exit(f"TABLES={os.environ['TABLES']}: each once, of {', '.join(SESSIONS)}")
PLAYERS = 1316700       # who sits at the weak tables, as in the exams


def file(name):
    if LAB:
        return f"{LAB}/{'base' if name == 'five' else 'other'}.bps?map=1"
    return "{}?tables={}&read={}&map=1".format(*K.place_of(CFG, name), CFG["read" if name == "five" else "strangers read"])


def bots():
    """Today's best (../../exam/braver/FROZEN_BRAVER.md) and the same with `many=`."""
    ours, thinking = file("five"), CFG["searchers"]["D"]["search"]
    mend = os.path.join(LAB, "mend.patch") if LAB else K.place_of(CFG, "patch")[0]
    mend = f"{mend}?from={CFG['patch from']:g}" if not LAB or os.path.exists(mend) else None
    council = f"council:{ours}" + (f"&patch={mend}" if mend else "") + f"&{CFG['council']}&{CFG['words B']}"
    under = f"patched:blueprint:{ours}|{mend}" if mend else f"blueprint:{ours}"
    return [f"both:{council}|over:{thinking}{more}@{under}" for more in ("", f"&many={MANY}")]


def command(table, first, count):
    today, new = bots()
    strong = table in STRONG
    return [str(x) for x in [os.path.join(os.environ["BIN"], "forks"), "--plain", "blueprint:" + file("five"), "--arms", f"more:{new} than {today}", "--table", f"strong:blueprint:{file(table)}" if strong else table,
                             "--players", PLAYERS, "--seed", 1321180 if LAB else SEEDS[table], "--hands", os.environ.get("LAB_HANDS", CFG["session"]) if LAB else CFG["session"], "--first", first, "--count", count,
                             "--pairs", CFG["pairs"]["elsewhere" if strong else "weak"], "--ways", "own,all" if strong else "own", "--whole-from", CFG["whole_from"].get(table, CFG["whole_from"]["elsewhere"]),
                             "--each", "no", "--rivers", "whole", "--threads", os.environ.get("T", 4)]]


def pieces():
    """In an order that mixes the tables, so that a stop anywhere leaves some of each."""
    out = [((i + 0.5) / math.ceil(n / PIECE), t, i * PIECE, min(PIECE, n - i * PIECE)) for t, n in SESSIONS.items() for i in range(math.ceil(n / PIECE))]
    return [x[1:] for x in sorted(out)]


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)) if len(x) > 1 else float("nan")


def read(files):
    rows = {}
    for f in files:
        table = re.match(r"[a-z-]+?(?=-\d)", os.path.basename(f))[0]
        for x in open(f, encoding="utf-8"):
            r = json.loads(x)
            if "arms" in r:
                assert r["number"] not in rows.setdefault(table, {}), (table, r["number"])
                rows[table][r["number"]] = r
    got = {}
    for t in [t for t in SESSIONS if t in rows]:
        rs, way = list(rows[t].values()), 2 if t in STRONG else 1
        h = rs[0]["hands"]
        got[t] = [r["arms"][0]["ways"][way] / h for r in rs]
        gap, a = mean([(r["arms"][0]["chips"] - r["arms"][0]["ways"][way]) / h for r in rs]), [r["arms"][0] for r in rs]
        print("{:9} {:+.2f} ± {:.2f} over {} sessions{}; odd {}; chips less forks {:+.2f} ± {:.2f}; {:.2f} forks in 100 hands; {:.2f} core seconds a hand, {:.2f} of them thinking".format(
            t, *mean(got[t]), len(rs), "" if len(rs) == SESSIONS[t] else f" OF {SESSIONS[t]}", sum(x["odd"] for x in a), *gap, sum(x["forks"] for x in a) / len(a) / h * 100, sum(r["seconds"] for r in rs) / len(rs) / h, sum(x["thinking"] for x in a) / len(a) / h))
    for name, tables in (("strong", STRONG), ("weak", WEAK)):
        if all(t in got for t in tables):
            m = [mean(got[t]) for t in tables]
            x, e = sum(a for a, _ in m) / 3, math.sqrt(sum(b * b for _, b in m)) / 3
            print(f"{name}, the three tables alike: {x:+.2f} ± {e:.2f}, {x / e:.1f} errors; two errors off {x - 2 * e:+.2f}, on {x + 2 * e:+.2f}")


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "files":
        os.makedirs(K.work(), exist_ok=True)
        for name in ("five", "patch", *(t for t in STRONG if t in (TABLES or STRONG))):
            K.ready(CFG, name, os.environ["BIN"])
    elif what == "play":
        c = command(*rest)
        os.execv(c[0], c)
    elif what == "share":
        i, n = map(int, rest[0].split("/"))
        for p in [p for p in pieces() if p[0] in TABLES] if TABLES else pieces()[i - 1::n]:
            print(*p)
    elif what == "read":
        read(rest)
