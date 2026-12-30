#!/usr/bin/env python3
"""Two small parts of our next bot, asked once more with the new council (README.md): who plays which piece, and the one reading. Standard library only, $0, offline.

    small.py names                   # the bots word for word, as the engine gets them
    small.py plan N                  # what each of N free machines plays, its hours and the files that it needs. No figure
    small.py machine K/N             # plays machine K's share (free.sh builds the engine first and pushes the rows)
    small.py whole FOLDER..          # what is there of every count, and what is missing. No figure
    small.py spread FOLDER..         # for the plan: the seconds and how far a session's figure goes up and down. Never an average
    small.py read FOLDER..           # the tables and the rule's answer, once, when all of it is there. It says nothing before

FORMS: the council's forms by their names in ../council/alone/forms.txt, joined by +. The first of them also plays question 2.
W: the folder for rows and cards (~/small-parts-rows). BIN: cargo's release folder. T: threads. PRACTICE=1: practice cards, a few sessions a table, and `read` says so.
FOLDER: *.jsonl or machine-*.tar.xz.
"""
import glob
import importlib.util
import io
import json
import math
import os
import re
import subprocess
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "..")
os.environ.setdefault("W", os.path.expanduser("~/small-parts-rows"))
W = os.environ["W"]
spec = importlib.util.spec_from_file_location("small_parts_kit", os.path.join(RUNS, "exam", "thinker", "kit", "kit.py"))
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)      # who has which file, its sha256 and its cards: the running exam's own list and its checks

with open(os.path.join(RUNS, "exam", "braver", "settings.json"), encoding="utf-8") as f:
    EXAM = json.load(f)
PRACTICE = bool(os.environ.get("PRACTICE"))
WEAK = ("formula", "amateur", "learned", "gut", "folk")
OLD_THREE = WEAK[:3]
STRANGERS = ("second", "small", "bot")
RAISERS = ("jam", "fourth")
#: The council's kinds of model that sit out because the table's players come from the same thing: as in ../council_guess.
KINDS = {"formula": "TDR", "amateur": "GTD", "learned": "GR"}
#: Whose people sit there: the ones of the first measurement (../council_guess), tuning people and open seeds alone.
PEOPLE = {"formula": 1316671, "amateur": 1316671, "learned": 1316671, "gut": 1317350, "folk": 1317849}
#: count: the cards of its tables in their order, how many sessions of how many hands, core seconds a session on a busy free machine (README.md, "The sizes").
COUNTS = {
    "river": {"tables": WEAK, "cards": 1321061, "sessions": 200, "hands": 300, "seconds": 100},
    "strong": {"tables": STRANGERS, "cards": 1321066, "sessions": 200, "hands": 300, "seconds": 120},
    "bot": {"tables": OLD_THREE, "cards": 1321069, "sessions": 60, "hands": 300, "seconds": 180},
    "moves": {"tables": OLD_THREE + STRANGERS, "cards": 1321072, "sessions": 12, "hands": 300, "seconds": 150},
    "sixty": {"tables": RAISERS, "cards": 1321078, "sessions": 300, "hands": 100, "seconds": 60},
}
PRACTICE_CARDS, PRACTICE_SESSIONS = 1321091, int(os.environ.get("SMALL", 4))
#: Who has the strangers' files, by the machine's number: as in the exam that ran before (../exam/braver/START.md).
HOSTS = {"bot": (1, 2), "second": (3, 4), "small": (5, 6)}
CLEAR, BEHIND = 2.5, 2.0
#: How exact a count has to be before its no loss counts, and what a gain has to be seen at, bb/100.
STRONG_ERROR, OLD_GAIN = 0.04, 0.24
MINUTES = 8         # a piece on four cores: a stop costs one


# --- names ---------------------------------------------------------------------------------------

def forms():
    with open(os.path.join(RUNS, "council", "alone", "forms.txt"), encoding="utf-8") as f:
        known = dict(line.rstrip("\n").split("\t") for line in f if "\t" in line)
    asked = [x for x in os.environ.get("FORMS", "").split("+") if x]
    if not asked or len(set(asked)) < len(asked) or not set(asked) <= set(known):
        sys.exit(f"FORMS={os.environ.get('FORMS', '')}: names of ../council/alone/forms.txt, joined by +")
    return {x: known[x] for x in asked}


def plain():
    return "{}?tables={}&read={}&map=1".format(*K.place_of(EXAM, "five"), EXAM["read"])


def mended():
    return f"patched:blueprint:{plain()}|{mend()}"


def mend():
    return f"{K.place_of(EXAM, 'patch')[0]}?from={EXAM['patch from']:g}"


def council(words, table=None):
    """The exam's council on our best file with its mend, with this form's words, and without the kinds of model that know the table's people from home."""
    usual = re.sub("^kinds=[A-Z]+", "kinds=" + KINDS.get(table, "GTDR"), EXAM["council"])
    own = [x for x in words.split("&") if x not in ("salt=1", "home=seat")]
    return f"council:{plain()}&patch={mend()}&{usual}&{'&'.join(own)}"


def bot(words, table=None, guess=False, lost=False):
    """Our bot with this council. guess: question 1's part. lost: question 2's."""
    search = EXAM["searchers"]["D"]["search"] + ("&unless=lost" if lost else "")
    return f"both:{'hands=posterior@river:' if guess else ''}{council(words, table)}|over:{search}@{mended()}"


def stranger(name):
    at, cards = K.place_of(EXAM, name)
    return f"plcp:{at}?tables={cards}" if name == "bot" else f"blueprint:{at}?tables={cards}&read={EXAM['strangers read']}&map=1"


# --- who plays what ------------------------------------------------------------------------------

def parts():
    """Every table of every count by its name: river.FORM.formula and so on. What doesn't hang on the form is played with the first."""
    out = {}
    for form, words in forms().items():
        for count, c in COUNTS.items():
            if count == "sixty" and form != next(iter(forms())):
                continue
            for place, table in enumerate(c["tables"]):
                out[f"{count}.{form}.{table}"] = {**c, "count": count, "form": form, "words": words, "table": table, "cards": PRACTICE_CARDS + place if PRACTICE else c["cards"] + place,
                                                  "sessions": PRACTICE_SESSIONS if PRACTICE else c["sessions"], "needs": ["five", "patch"] + ([table] if table in STRANGERS else [])}
    return out


def pieces(part):
    each = max(1, round(MINUTES * 60 * 4 / part["seconds"] / 4) * 4)
    return [(n, min(each, part["sessions"] - n)) for n in range(0, part["sessions"], each)]


def shares(n):
    """What each of n machines plays. The strangers' tables go where their files are, everything else to whoever has least to do."""
    todo, load = [[] for _ in range(n)], [0.0] * n
    all_ = [(p["seconds"] * count, name, first, count) for name, p in parts().items() for first, count in pieces(p)]
    at = lambda name: sorted({(h - 1) % n for h in HOSTS[parts()[name]["table"]]}) if parts()[name]["table"] in HOSTS else range(n)
    for cost, name, first, count in sorted(all_, key=lambda x: (len(at(x[1])) == n, -x[0], x[1], x[2])):
        who = min(at(name), key=lambda m: (load[m], m))
        todo[who].append((name, first, count))
        load[who] += cost
    order = list(parts())
    return [(sorted(x, key=lambda p: (list(COUNTS).index(p[0].split(".")[0]), p[1], order.index(p[0]))), s / 4 / 3600) for x, s in zip(todo, load)]


def command(part, first, count, bins):
    t, table, words = os.environ.get("T", "4"), part["table"], part["words"]
    common = ["--seed", part["cards"], "--first", first, "--count", count, "--hands", part["hands"], "--threads", t]
    if part["count"] == "river":        # the ruler of ../council_guess, word for word but for the file, its mend and the council
        return ["council_river", "--over", f"over:streets=river&blind=0.2&known=0.01@{mended()}", "--council", council(words, table), "--table", table, "--players", PEOPLE[table],
                "--mixes", "posterior", *common]
    now = bot(words, table)
    forks = ["forks", "--plain", "blueprint:" + plain(), "--each", "no", *common]
    if part["count"] == "sixty":
        habit = f"trick:{table}=60:blueprint:{plain()}"
        return [*forks, "--arms", f"{now},{bot(words, table, lost=True)}", "--table", "fcpa6", "--his", habit, "--pairs", 100, "--whole-from", 100, "--ways", "own,all"]
    who = ["--table", table, "--players", PEOPLE[table], "--ways", "own"] if table in WEAK else ["--table", "strong:" + stranger(table), "--ways", "own,all"]
    if part["count"] == "moves":        # every hand is looked at, and what a move is worth is only guessed at
        return [*forks, "--arms", f"more:{bot(words, table, lost=True)} than {now}", *who, "--pairs", 4]
    return [*forks, "--arms", f"more:{bot(words, table, guess=True)} than {now}", *who, "--rivers", "whole", "--pairs", 1, "--whole-from", 20]


def here(name, bins, said={}):
    """Whether this file is here and is the exam's own, to the byte. The cards that belong to it are made if they aren't here."""
    if name not in said:
        at = K.place_of(EXAM, name)[0]
        try:
            said[name] = os.path.exists(at) and bool(K.ready(EXAM, name, bins))
            why = f"it isn't at {at}"
        except K.Waits as e:
            said[name], why = False, str(e)
        if not said[name]:
            K.say(f"{name} WAITS: {why}")
    return said[name]


def machine(which):
    k, n = map(int, which.split("/"))
    bins = os.environ.get("BIN") or os.path.join(K.ROOT, "engine", "target", "release")
    rows = os.path.join(W, "practice" if PRACTICE else "rows")
    os.makedirs(rows, exist_ok=True)
    waits, broken = set(), []
    for name, first, count in shares(n)[k - 1][0]:
        part, to = parts()[name], os.path.join(rows, f"{name}.{first}-{count}.jsonl")
        if os.path.exists(to):
            continue
        if lacks := [x for x in part["needs"] if not here(x, bins)]:
            waits.update(lacks)
            continue
        K.say(f"{name}: sessions {first} to {first + count - 1}")
        program, *words = command(part, first, count, bins)
        for turn in (1, 2):
            with open(to + ".new", "w") as out, open(to + ".err", "w") as err:
                bad = subprocess.run([os.path.join(bins, "examples", program), *map(str, words)], stdout=out, stderr=err).returncode
            if not bad and sum(1 for _ in open(to + ".new")) == count:
                os.replace(to + ".new", to)
                os.remove(to + ".err")
                break
            with open(to + ".err") as err:
                K.say(f"{name}, {first}: FAILED ({bad}) {err.read()[-300:]}")
        else:
            broken.append(name)
    with open(os.path.join(W, "end.txt"), "w") as f:
        f.write(("" if not waits else "BUT FOR WHAT WAITS: " + ", ".join(sorted(waits)) + " " + ("isn't" if len(waits) == 1 else "aren't") + " here") + ("" if not broken else " A PIECE CRASHED TWICE: " + ", ".join(sorted(set(broken)))))


# --- reading -------------------------------------------------------------------------------------

def rows(folders):
    """Every session of every part. One that two machines played has to be the same but for its clocks."""
    got, all_ = {}, parts()
    def take(name, text):
        found = re.fullmatch(r"(.+)\.\d+-\d+\.jsonl", os.path.basename(name))
        if not found or found[1] not in all_:
            return
        for row in map(json.loads, text.splitlines()):
            old = got.setdefault(found[1], {}).setdefault(row["number"], row)
            if told(old) != told(row):
                sys.exit(f"{name}: session {row['number']} is here twice, and not the same")
    for folder in folders:
        for path in sorted(glob.glob(os.path.join(folder, "**", "*.jsonl"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                take(path, f.read())
        for path in sorted(glob.glob(os.path.join(folder, "**", "machine-*.tar.xz"), recursive=True)):
            with tarfile.open(path) as tar:
                for x in tar:
                    if x.isfile() and x.name.endswith(".jsonl"):
                        take(x.name, io.TextIOWrapper(tar.extractfile(x), encoding="utf-8").read())
    return {name: {n: r for n, r in got.get(name, {}).items() if n < p["sessions"]} for name, p in all_.items()}


def told(x):
    if isinstance(x, dict):
        return {k: told(v) for k, v in x.items() if k not in ("seconds", "thinking", "pricing")}
    return [told(v) for v in x] if isinstance(x, list) else x


def of(count, row):
    """A session's figure in bb/100 (a chip a hand): what the part wins more. For the raiser: what he wins less once the mend is in."""
    if count == "river":
        new, now = (row["ways"].index("council+" + x) for x in ("posterior", "guess"))
        return sum(r["values"][new] - r["values"][now] for r in row["rivers"]) / row["hands"]
    worth = [sum(a["streets"]) / row["hands"] for a in row["arms"]]      # at the raiser's table these are his winnings: from today's bot, and from the one with the mend
    return round(worth[0] - worth[1], 6) if count == "sixty" else worth[0]


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.inf


def together(figs):
    return sum(m for m, _ in figs) / len(figs), math.sqrt(sum(e * e for _, e in figs)) / len(figs)


def show(fig):
    return "{:+.2f} ± {:.2f}".format(*fig)


def whole(folders):
    lacks = 0
    for name, got in rows(folders).items():
        n = parts()[name]["sessions"]
        lacks += n - len(got)
        print(f"{name}: {len(got)} of {n} sessions")
    print("WHOLE" if not lacks else f"{lacks} sessions are missing")
    return not lacks


def spread(folders):
    print("| Count | Sessions | Core seconds each | A session's figure spreads by | The error that the plan's size gives |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for name, got in rows(folders).items():
        if len(got) > 1:
            c = COUNTS[name.split(".")[0]]
            s = mean([of(name.split(".")[0], r) for r in got.values()])[1] * math.sqrt(len(got))
            print(f"| `{name}` | {len(got)} | {sum(r['seconds'] for r in got.values()) / len(got):.0f} | {s:.2f} | {s / math.sqrt(c['sessions']):.3f} |")


def read(folders):
    got = rows(folders)
    if lacks := [f"{name} lacks {parts()[name]['sessions'] - len(x)}" for name, x in got.items() if len(x) < parts()[name]["sessions"]]:
        sys.exit("Not whole, so nothing is read: " + ", ".join(lacks))
    if PRACTICE:
        print("**PRACTICE: these figures count for nothing.**\n")
    if odd := [name for name, x in got.items() if any(a["odd"] for r in x.values() for a in r.get("arms", []))]:
        sys.exit("odd isn't 0, find out why first: " + ", ".join(odd))
    figs = lambda count, form, tables: {t: mean([of(count, r) for r in got[f"{count}.{form}.{t}"].values()]) for t in tables}
    behind = lambda x: x[0] < 0 and x[0] <= -BEHIND * x[1]
    answers = {}
    for form in forms():
        weak, strong, all_ = figs("river", form, WEAK), figs("strong", form, STRANGERS), figs("bot", form, OLD_THREE)
        rivers = [r for t in WEAK for s in got[f"river.{form}.{t}"].values() for r in s["rivers"]]
        failed = sum(s["failed"] for t in WEAK for s in got[f"river.{form}.{t}"].values())
        print(f"## Question 1, `{form}`: with the guess less without it, bb/100\n\n| Five of | On the ruler of before | As a whole bot | The council open |\n| --- | ---: | ---: | ---: |")
        for t in WEAK:
            some = [r for s in got[f"river.{form}.{t}"].values() for r in s["rivers"]]
            print(f"| `{t}` | {show(weak[t])} | {show(all_[t]) if t in all_ else ''} | {sum(r['open'] for r in some) / max(1, sum(r['asked'] for r in some)):.2f} |")
        m, s, b = together(list(weak.values())), together(list(strong.values())), together(list(all_.values()))
        print(f"| **Mean** | **{show(m)}** | {show(b)} | |")
        for t in STRANGERS:
            print(f"| Strangers: `{t}` | | {show(strong[t])} | |")
        print(f"| **Mean of the strangers** | | **{show(s)}** | |\n")
        lost = [t for t in WEAK if behind(weak[t])]
        gate = [("a", f"the five weak kinds together {show(m)}, {m[0] / m[1]:.1f} errors ({CLEAR} asked)", m[0] >= CLEAR * m[1]),
                ("b", f"weak kinds 2 errors behind: {', '.join(lost) or 'none'}", not lost),
                ("c", f"the strangers together {show(s)}: {'2 errors behind' if behind(s) else 'not 2 errors behind'}", not behind(s)),
                ("d", f"the whole bot at the three old kinds {show(b)}: {'2 errors behind' if behind(b) else 'not 2 errors behind'}", not behind(b))]
        for x, text, good in gate:
            print(f"1{x}. {text}: {'yes' if good else 'NO'}.")
        if failed > 0.01 * (failed + len(rivers)):
            answers[form] = f"NO ANSWER: {failed} rivers of {failed + len(rivers)} couldn't be worked out"
        elif not all(good for *_, good in gate):
            answers[form] = "THE GUESS STAYS OUT"
        elif s[1] > STRONG_ERROR:
            answers[form] = f"NO ANSWER YET: the strangers' error is above {STRONG_ERROR}, so a loss of 0.1 wouldn't show. More sessions, their number by the error alone"
        else:
            answers[form] = "THE GUESS GOES IN"
        print(f"\n**{answers[form]}.**\n")
    first = next(iter(forms()))
    raiser = figs("sixty", first, RAISERS)
    print("## Question 2: `unless=lost`\n\n| He raises to 60 | What he wins less with the mend, bb/100 |\n| --- | ---: |")
    for t, says in zip(RAISERS, ("where our file would go all in", "at every third raise, with any hand")):
        print(f"| {says} (`{t}=60`) | {show(raiser[t])} |")
    print("\n| At the same tables | Decisions | Played otherwise | Worth, bb/100 |\n| --- | ---: | ---: | ---: |")
    worth, other = [], 0
    for form in forms():
        for t in COUNTS["moves"]["tables"]:
            x = list(got[f"moves.{form}.{t}"].values())
            n, d = (sum(r["arms"][0][k] for r in x) for k in ("forks", "decisions"))
            worth.append(mean([of("moves", r) for r in x]))
            other += n
            print(f"| `{t}`, `{form}` | {d:,} | {n} | {show(worth[-1]) if n else 'nothing'} |")
    all_ = together(worth)
    gate = [("a", "he wins less, 2.5 errors, in at least one of the two ways", any(m >= CLEAR * e and m > 0 for m, e in raiser.values())),
            ("b", "he wins 2 errors more in neither", not any(behind(x) for x in raiser.values())),
            ("c", f"at the same tables {other} decisions are played otherwise" + (f", together {show(all_)}, not 2 errors behind" if other else ""), not other or not behind(all_))]
    print()
    for x, text, good in gate:
        print(f"2{x}. {text}: {'yes' if good else 'NO'}.")
    print("\n**THE MEND GOES IN.**" if all(good for *_, good in gate) else "\n**THE MEND STAYS OUT.**")


def plan(n):
    for k, (work, hours) in enumerate(shares(n), 1):
        needs = sorted({x for name, *_ in work for x in parts()[name]["needs"]})
        print(f"{k} of {n}: {60 * hours:.0f} minutes, {len(work)} pieces, {', '.join(needs)}")


def names():
    for form, words in forms().items():
        for what, x in (("without", {}), ("with the guess", {"guess": True}), ("with the mend", {"lost": True})):
            print(f"{form}, {what}:\n{bot(words, **x)}\n")


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    if what == "plan":
        plan(int(rest[0]))
    elif what == "machine":
        machine(rest[0])
    elif what in ("whole", "spread", "read") and rest:
        {"whole": whole, "spread": spread, "read": read}[what](rest)
    elif what == "names":
        names()
    else:
        sys.exit(__doc__)
