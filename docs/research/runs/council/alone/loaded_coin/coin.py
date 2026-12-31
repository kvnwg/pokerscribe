#!/usr/bin/env python3
"""The loaded coin (README.md): who plays which piece, and the one reading. Standard library only, $0, offline.

    coin.py plan bot:2 second:2 small:2     # what each machine of each group plays, and its hours. No figure
    coin.py machine bot:1/2                 # plays the share of machine 1 of the 2 that have the stranger `bot` (coin.sh builds the engine first and pushes the rows)
    coin.py whole FOLDER..                  # what is there of every table, and what is missing. No figure
    coin.py spread FOLDER..                 # for the plan: the seconds and how far a session's figure goes up and down. Never an average
    coin.py read FOLDER..                   # the tables and the rule's answer, once, when all of it is there. It says nothing before

W: the folder for rows and cards (~/loaded-coin). BIN: cargo's release folder. T: threads. PRACTICE=1: practice cards, SMALL sessions a table, and `read` says so.
FOLDER: *.json or machine-*.tar.xz.
"""
import collections
import csv
import glob
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "..", "..", "..")
os.environ.setdefault("W", os.path.expanduser("~/loaded-coin"))
W = os.environ["W"]
spec = importlib.util.spec_from_file_location("loaded_coin_kit", os.path.join(RUNS, "exam", "thinker", "kit", "kit.py"))
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)      # who has which file, its sha256 and its cards: the exams' own list and their checks

with open(os.path.join(RUNS, "exam", "braver", "settings.json"), encoding="utf-8") as f:
    EXAM = json.load(f)
PRACTICE = bool(os.environ.get("PRACTICE"))
KINDS = ("folk", "formula", "amateur", "learned", "gut")
STRANGERS = ("small", "second", "bot")
#: The arms by their names here: our best bot's council, the word that is judged, and one that is only shown.
NOW, COIN, BESIDE = "B", "coin=0.2", "coin=0.1"
#: set: how many of the five are weak, the cards of its first table (the next one for each further table), the first evening of its people, how many sessions of 300 hands with each
#: stranger at each table, core seconds a session (README.md, "The sizes").
SETS = {
    "two": {"weak": 2, "cards": 1321301, "first": 0, "sessions": 24, "seconds": 61},
    "three": {"weak": 3, "cards": 1321306, "first": 2000, "sessions": 24, "seconds": 61},
    "five": {"weak": 5, "cards": 1321311, "first": 4000, "sessions": 8, "seconds": 61},
    "strong": {"weak": 0, "cards": 1321316, "first": 0, "sessions": 200, "seconds": 61},
}
#: Tuning people and the folk's open ones, on evenings that nobody has played: the maker's seed and the first of ours.
PEOPLE = {"folk": (1317859, 210000), "other": (1316671, 230000)}
PRACTICE_CARDS, PRACTICE_EVENINGS, PRACTICE_SESSIONS = 1321331, 20000, int(os.environ.get("SMALL", 4))
CLEAR = 2.5             # standard errors
LEAST, MOST = 1.5, 0.2  # bb/100: what it must win at the mixed tables, and what it may lose among five strong ones
EACH = 12               # sessions a piece
DEALS, REDEAL = 60, 200
STREETS = ("before the flop", "flop", "turn", "river")


# --- who plays what ------------------------------------------------------------------------------

def tables():
    """Every table by its name, two.folk.small and so on, and strong.bot."""
    out = {}
    for name, s in SETS.items():
        for k, kind in enumerate(KINDS if s["weak"] else ("formula",)):
            for g, his in enumerate(STRANGERS):
                people, evening = PEOPLE["folk" if kind == "folk" else "other"]
                n = PRACTICE_SESSIONS if PRACTICE else s["sessions"]
                # At a table with weak ones each stranger has evenings of his own, so that no two rows share their people.
                first = evening + s["first"] + 500 * g + (PRACTICE_EVENINGS if PRACTICE else 0) if s["weak"] else 0
                cards = PRACTICE_CARDS + (k if s["weak"] else g) if PRACTICE else s["cards"] + (k if s["weak"] else g)
                out[f"{name}.{kind}.{his}" if s["weak"] else f"{name}.{his}"] = {**s, "set": name, "kind": kind, "his": his, "people": people, "cards": cards, "first": first, "sessions": n}
    return out


def shares(his, n):
    """What each of the n machines with this stranger's file plays: the pieces of his tables dealt out in turn."""
    all_ = [(name, k, min(EACH, t["sessions"] - k)) for name, t in tables().items() if t["his"] == his for k in range(0, t["sessions"], EACH)]
    # The first pieces of every table before the second ones, so that a stop leaves a little of everything.
    all_.sort(key=lambda x: (x[1] / tables()[x[0]]["sessions"], list(tables()).index(x[0])))
    return [all_[m::n] for m in range(n)]


def words():
    """The arms word for word: today's best council out of ../forms.txt, and the coin after it."""
    with open(os.path.join(HERE, "..", "forms.txt"), encoding="utf-8") as f:
        now = dict(line.rstrip("\n").split("\t") for line in f if "\t" in line)["trim-rise-0.02"]
    return {NOW: now, COIN: f"{now}&{COIN}", BESIDE: f"{now}&{BESIDE}"}


def ours():
    return "{}?tables={}&read={}&map=1&patch={}?from={:g}".format(*K.place_of(EXAM, "five"), EXAM["read"], K.place_of(EXAM, "patch")[0], EXAM["patch from"])


def stranger(name):
    at, cards = K.place_of(EXAM, name)
    return f"plcp:{at}?tables={cards}&map=1" if name == "bot" else f"{at}?tables={cards}&read={EXAM['strangers read']}&map=1"


def command(t, k, count, out):
    more = [] if t["weak"] else ["--redeal", REDEAL]
    return ["--file", ours(), "--strong", stranger(t["his"]), "--weak", t["weak"], "--table", t["kind"], "--tables", t["people"], "--seed", t["cards"], "--first", t["first"] + k,
            "--sessions", count, "--hands", 300, "--price", DEALS, "--homes", "all", *more, "--threads", os.environ.get("T", "4"), "--arms", ",".join(words().values()), "--out", out + ".csv", "--moves", out + ".moves"]


def packed(path):
    """One piece as it is kept: by session and arm the row, and of the changed moves only how many there were (each by the chance of its home move) and what they brought, by street, sort of change and who was still in."""
    names = {v: k for k, v in words().items()} | {"plain": "plain"}
    rows, arms = {}, {}
    with open(path + ".csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["illegal"]):
                raise SystemExit(f"{path}: an illegal move")
            keep = ("played", "priced", "priced_1", "priced_2", "priced_3", "redealt", "booked", "open", "moves", "changed")
            rows.setdefault(r["session"], {})[names[r["arm"]]] = {k: float(r[k]) for k in keep if k in r} | {"by": {}}
    with open(path + ".moves", encoding="utf-8") as f:
        lines = f.read().splitlines()
    for x in (x for x in lines if x.startswith("# ")):
        _, number, name = x.split(" ", 2)
        arms[number] = names[name]
    for m in csv.DictReader(x for x in lines if not x.startswith("#")):
        by = rows[m["session"]][arms[m["arm"]]]["by"]
        at = by.setdefault("|".join([m["street"], m["home"][0] + m["move"][0], "strong" if m["strong"] != "0" else "weak"]), [0.0, 0.0, 0.0])
        at[0] = round(at[0] + float(m["share"]), 4)
        at[1] = round(at[1] + float(m["bb"]), 4)
        at[2] = round(at[2] + float(m.get("bb_redealt") or 0), 4)
    return rows


def here(name, bins, said={}):
    """Whether this file is here and is the exam's own, to the byte. The cards that belong to it are made if they aren't here."""
    if name not in said:
        try:
            said[name] = bool(K.ready(EXAM, name, bins))
        except K.Waits as e:
            said[name] = False
            K.say(f"{name} WAITS: {e}")
    return said[name]


def machine(which):
    his, k, n = re.fullmatch(r"(\w+):(\d+)/(\d+)", which).groups()
    bins = os.environ.get("BIN") or os.path.join(K.ROOT, "engine", "target", "release")
    rows = os.path.join(W, "practice" if PRACTICE else "rows")
    os.makedirs(rows, exist_ok=True)
    if lacks := [x for x in ("five", "patch", his) if not here(x, bins)]:
        sys.exit("it lacks " + ", ".join(lacks))
    broken = []
    for name, first, count in shares(his, int(n))[int(k) - 1]:
        to = os.path.join(rows, f"{name}.{first}-{count}.json")
        if os.path.exists(to):
            continue
        K.say(f"{name}: sessions {first} to {first + count - 1}")
        for turn in (1, 2):
            with open(to + ".txt", "w") as out:
                bad = subprocess.run([os.path.join(bins, "examples", "room"), *map(str, command(tables()[name], first, count, to))], stdout=out, stderr=subprocess.STDOUT).returncode
            with open(to + ".txt") as out:
                said = out.read()
            if not bad:
                at = tables()[name]["first"]
                with open(to + ".new", "w") as f:
                    json.dump({"sessions": {str(int(s) - at): x for s, x in packed(to).items()}, "times": times(said), "took": float(re.search(r"([\d.]+) s$", said.splitlines()[0])[1])}, f)
                os.replace(to + ".new", to)
                break
            K.say(f"{name}, {first}: FAILED ({bad}) {said[-300:]}")
        else:
            broken.append(name)
        for x in (".csv", ".moves", ".txt"):
            if os.path.exists(to + x):
                os.remove(to + x)
    with open(os.path.join(W, "end.txt"), "w") as f:
        f.write("" if not broken else "A PIECE CRASHED TWICE: " + ", ".join(sorted(set(broken))))


def times(said):
    """By arm the milliseconds of one decision: the middle one, 95%, 99% and the slowest, without the notes after a hand, and how many decisions."""
    names, out = {v: k for k, v in words().items()}, {}
    part = said.split("one decision, in milliseconds")[1].split("the same by street")[0]
    for line in part.splitlines()[1:]:
        x = line.split()
        if x and x[0] in names:
            out[names[x[0]]] = [float(v) for v in x[1:5]] + [int(x[-2])]
    return out


# --- reading -------------------------------------------------------------------------------------

def load(folders):
    got, clocks = {}, []

    def take(name, text):
        found = re.fullmatch(r"(.+)\.(\d+)-\d+\.json", os.path.basename(name))
        if not found or found[1] not in tables():
            return
        piece = json.loads(text)
        clocks.append(piece)
        for number, row in piece["sessions"].items():
            if got.setdefault(found[1], {}).setdefault(int(number), row) != row:
                sys.exit(f"{name}: session {number} is here twice, and not the same")
    for folder in folders:
        for path in sorted(glob.glob(os.path.join(folder, "**", "*.json"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                take(path, f.read())
        for path in sorted(glob.glob(os.path.join(folder, "**", "machine-*.tar.xz"), recursive=True)):
            with tarfile.open(path) as tar:
                for x in tar:
                    if x.isfile() and x.name.endswith(".json"):
                        take(x.name, tar.extractfile(x).read().decode())
    return {name: {n: r for n, r in got.get(name, {}).items() if n < t["sessions"]} for name, t in tables().items()}, clocks


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.inf


def together(figs):
    return sum(m for m, _ in figs) / len(figs), math.sqrt(sum(e * e for _, e in figs)) / len(figs)


def show(fig):
    return "{:+.2f} ± {:.2f}".format(*fig)


def less(rows, what, a, b):
    """bb/100 by session: what arm a has more than arm b."""
    return [(r[a][what] - r[b][what]) / 3 for r in rows]


def whole(folders):
    got, lacks = load(folders)[0], 0
    for name, rows in got.items():
        n = tables()[name]["sessions"]
        lacks += n - len(rows)
        if len(rows) < n:
            print(f"{name}: {len(rows)} of {n} sessions")
    print("WHOLE" if not lacks else f"{lacks} sessions are missing")
    return not lacks


def spread(folders):
    got, clocks = load(folders)
    print("| Table | Sessions | A session's figure spreads by |\n| --- | ---: | ---: |")
    for name, rows in got.items():
        if len(rows) > 1:
            what = "priced" if tables()[name]["weak"] else "redealt"
            print(f"| `{name}` | {len(rows)} | {mean(less(rows.values(), what, COIN, NOW))[1] * math.sqrt(len(rows)):.1f} |")
    print(f"\nSeconds a session on the whole machine: {sum(x['took'] for x in clocks) / sum(len(x['sessions']) for x in clocks):.1f}")


def cells(got, set_, a, b, what=None):
    """{kind or stranger: bb/100 and its error}: of a set with weak ones by kind, all strangers' sessions together, of the strong ones by stranger."""
    t, out = tables(), {}
    for key in KINDS if SETS[set_]["weak"] else STRANGERS:
        rows = [r for name, x in got.items() if t[name]["set"] == set_ and key in name.split(".") for r in x.values()]
        out[key] = mean(less(rows, what or ("priced" if SETS[set_]["weak"] else "redealt"), a, b))
    return out


def answer(mixed, strong, five):
    """The rule of README.md. Each is a mean and its error."""
    wins, loses = mixed[0] - CLEAR * mixed[1] > 0 and mixed[0] >= LEAST, strong[0] - CLEAR * strong[1]
    if five[0] + CLEAR * five[1] < 0:
        return "NO: it clearly loses at the tables of five weak ones"
    if not wins:
        return f"NO: at the mixed tables it doesn't win {LEAST} clearly"
    if strong[0] + CLEAR * strong[1] < -MOST:
        return f"NO: among five strong ones it clearly loses more than {MOST}"
    return "YES: the second step comes next" if loses > -MOST else f"NOT YET: among five strong ones a loss of {MOST} isn't ruled out"


def read(folders):
    got, clocks = load(folders)
    if lacks := [f"{name} lacks {tables()[name]['sessions'] - len(x)}" for name, x in got.items() if len(x) < tables()[name]["sessions"]]:
        sys.exit("Not whole, so nothing is read: " + ", ".join(lacks))
    if PRACTICE:
        print("**PRACTICE: these figures count for nothing.**\n")
    print("## B with the coin less B, bb/100, priced, ± one standard error by session\n")
    for a, b in ((COIN, NOW), (BESIDE, NOW), (BESIDE, COIN)):
        by = {s: cells(got, s, a, b) for s in SETS}
        print(f"| `{a}` less `{b}` | " + " | ".join(KINDS) + " | **All** |\n| --- |" + " ---: |" * (len(KINDS) + 1))
        for s in ("two", "three", "five"):
            print(f"| {s.capitalize()} weak | " + " | ".join(show(by[s][k]) for k in KINDS) + f" | **{show(together(list(by[s].values())))}** |")
        both = together([*by["two"].values(), *by["three"].values()])
        print(f"| **Two and three** | " + " | ".join(show(together([by["two"][k], by["three"][k]])) for k in KINDS) + f" | **{show(both)}** |")
        strong = together(list(by["strong"].values()))
        print(f"\nFive strong ones: " + ", ".join(f"{k} {show(by['strong'][k])}" for k in STRANGERS) + f", **all {show(strong)}**\n")
        if (a, b) == (COIN, NOW):
            said = answer(both, strong, together(list(by["five"].values())))
    print("## Beside it, deciding nothing\n")
    figure = {s: "priced" if SETS[s]["weak"] else "redealt" for s in SETS}
    for a, b in ((NOW, "plain"), (COIN, "plain"), (COIN, NOW)):
        for what in ("priced", "played"):
            print(f"- {what} {a} less {b}: " + ", ".join(f"{s} {show(together(list(cells(got, s, a, b, what).values())))}" for s in SETS))
    print("- the strong tables once more with the cards that lay there: " + show(together(list(cells(got, "strong", COIN, NOW, "priced").values()))))
    print("- by hour of the evening (hands 1 to 30, 31 to 100, 101 to 300), in bb/100 of all 300: " + "; ".join(
        f"{s} " + ", ".join(show(together(list(cells(got, s, COIN, NOW, f'priced_{k}').values()))) for k in (1, 2, 3)) for s in SETS))
    t = tables()
    for s in SETS:
        def split(title, keys, part):
            def of(row, arm, key):
                return sum(x[2 if s == "strong" else 1] for k, x in row[arm]["by"].items() if part(k.split("|")) == key) / 3
            print(f"- {s}, by {title}: " + ", ".join(f"{key} " + show(together([mean([of(r, COIN, key) - of(r, NOW, key) for name, x in got.items() if t[name]["set"] == s and c in name.split('.') for r in x.values()])
                                                    for c in (KINDS if SETS[s]["weak"] else STRANGERS)])) for key in keys))
        split("street", STREETS, lambda k: STREETS[int(k[0])])
        split("change", ("RF", "RC", "RX", "RR", "CF", "CR", "XR", "FC", "FR"), lambda k: k[1])
        if s in ("two", "three"):
            split("who is still in", ("weak", "strong"), lambda k: k[2])
    for arm in (NOW, COIN, BESIDE):
        all_ = [x["times"][arm] for x in clocks]
        n = sum(x[4] for x in all_)
        changed = sum(r[arm]["changed"] for x in got.values() for r in x.values()) / sum(r[arm]["moves"] for x in got.values() for r in x.values())
        middle = [sorted(x[k] for x in all_)[len(all_) // 2] for k in range(3)]
        print(f"- `{arm}`: {100 * changed:.1f}% of its moves aren't the file's; one decision in ms, the middle piece's median, 95% and 99%: {middle[0]:.2f}, {middle[1]:.1f}, {middle[2]:.1f}; the slowest of {n:,}: {max(x[3] for x in all_):.0f}")
    print(f"\n**{said}.**")


def plan(groups):
    for g in groups:
        his, n = g.split(":")
        for m, work in enumerate(shares(his, int(n)), 1):
            hours = sum(tables()[name]["seconds"] * count for name, _, count in work) / 4 / 3600
            print(f"{his}:{m}/{n}: {60 * hours:.0f} minutes, {len(work)} pieces")


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    if what == "plan" and rest:
        plan(rest)
    elif what == "machine":
        machine(rest[0])
    elif what in ("whole", "spread", "read") and rest:
        {"whole": whole, "spread": spread, "read": read}[what](rest)
    else:
        sys.exit(__doc__)
