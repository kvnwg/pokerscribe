"""What the rented machine plays for council-1 (../README.md), one step a call. What is there already isn't played again, and a file has its name only when it is whole::

    play.py price  --file F --form V0=WORDS --form V1=WORDS --out DIR --threads N --warm P --strike P [--sessions 60] [--slots 16] [--deals 300] [--plain 40]
    play.py trick  --file F --form ... --out DIR --results D --threads N --warm P --gifts P [--gave 4000] [--acting 60] [--calling 400]
    play.py exam-kinds --file F --form ... --out DIR --results D --threads N --exam P [--sessions 600] [--hands 300]
    play.py fresh  --file F --form ... --out DIR --results D --threads N --room P --seats P [--sessions 160] [--tables 600] [--hands 300]
    play.py strong --file F --form ... --out DIR --results D --threads N --lab P --stranger G [--sessions 2000] [--hands 300]
    play.py known  --form ... --room P --threads N        a few tables with a file by formula, as JSON lines for the runner's known reading

F: the strategy file as a council's name has it. A form's words hold a price. V0 keeps its own; every other form gets the one that ``price`` works out and writes into
``price.json`` (sums.py), which the later steps find among the job's results. ``trick`` writes ``safe.json``: a new form that fails there isn't played any further. Standard library only."""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List

import sums

# docs/research/seeds.json, council-next-version. Weak players: the exam's tuning range; who acts weak acts like an amateur of 1,316,627.
ACTS, DEALS, CALLS, STRONG, GAVE, PRACTICE = 1318256, 1318257, 1318258, 1318259, 1318266, 1318270
WEAK = {"formula": ("TDR", 1318262), "amateur": ("GTD", 1318263), "learned": ("GR", 1318264), "gut": ("", 1318265)}     # the kinds of model that aren't related to the players
PLAYERS, ACTORS, FOLK = 1316698, 1316627, 1317850
EXAM = ("formula", "amateur", "learned"), 1316679     # the exam's three weak kinds as the exam seats them, on a seed of its tuning range
WAYS = ("limps:1", "small:1", "small:3", "gives:6")     # the cheap ways to act weak; calling everything is counted by its chips
TODAY = "V0"
BLOCK = {"folk": 300, "strong": 1000}


def kinds(words: str) -> str:
    return next((x[6:] for x in words.split("&") if x.startswith("kinds=")), "GTDR")


def at_price(words: str, price: float) -> str:
    new, n = re.subn(r"(^|&)pays=[0-9.]+", lambda m: f"{m[1]}pays={price:g}", words)
    assert n == 1, f"one price in {words}"
    return new


def without(words: str, letters: str) -> str:
    """A form without the kinds of model that are related to the players at the table. A kind that these letters don't know (a sixth one) stays."""
    if not letters:
        return words
    left = "".join(k for k in kinds(words) if k in letters or k not in "GTDR")
    return re.sub(r"kinds=[A-Z]+", f"kinds={left}", words) if "kinds=" in words else f"{words}&kinds={left}"


class Play:
    def __init__(self, a) -> None:
        self.a, self.file, self.out = a, a.file, a.out
        self.forms: Dict[str, str] = dict(x.split("=", 1) for x in a.form)      # type: ignore[misc]
        assert list(self.forms)[0] == TODAY and len(self.forms) > 1, "today's council first, and a new form"

    def path(self, name: str) -> str:
        return os.path.join(self.out, name)

    def here(self, name: str) -> bool:
        return os.path.isfile(self.path(name))

    def run(self, cmd: List[str], threads: int) -> str:
        done = subprocess.run([*map(str, cmd), "--threads", str(max(1, threads))], capture_output=True, text=True)
        if done.returncode:
            sys.exit(f"{os.path.basename(str(cmd[0]))} failed with {done.returncode}: {done.stderr[-800:]}")
        return done.stdout

    def write(self, name: str, what: object) -> None:
        with open(self.path(name + ".part"), "w", encoding="utf-8") as f:
            json.dump(what, f, indent=1)
        os.replace(self.path(name + ".part"), self.path(name))

    def whole(self, cmd: List[str], threads: int, **files: str) -> None:
        """A command with result files (its option: the name). They get their names together, the one that says it is done last."""
        if all(self.here(n) for n in files.values()):
            return
        more = [x for k, n in files.items() for x in ("--" + k, self.path(n + ".part"))]
        self.run([*cmd, *more], threads)
        for n in files.values():
            os.replace(self.path(n + ".part"), self.path(n))

    def together(self, jobs: list, shares: int = 0) -> None:
        """Commands side by side, each with its share of the threads: a session is one thread's, so many small runs one after the other would leave most cores waiting at each end."""
        with ThreadPoolExecutor(len(jobs)) as pool:
            for f in [pool.submit(j, self.a.threads // (shares or len(jobs))) for j in jobs]:
                f.result()

    # --- step 1 ---
    def price(self) -> None:
        a = self.a
        sets: Dict[str, str] = {}
        for n, w in self.forms.items():         # notes hold what each kind of model makes of a player: one set of notes for the forms with the same kinds, made by a new form
            if kinds(w) not in sets or sets[kinds(w)] == TODAY:
                sets[kinds(w)] = n
        note = {k: (f"odds-{k}.txt", f"notes-{k}.txt", f"slots-{k}.txt") for k in sets}
        for k, maker in sets.items():
            odds, notes, slots = note[k]
            self.whole([a.warm, "--file", self.file, "--council", self.forms[maker], "--weak", "small:1", "--tables", ACTORS, "--seed", ACTS, "--sessions", a.sessions,
                        "--hands", ",".join(map(str, sums.AFTER)), "--write", a.sessions], a.threads, odds=odds, out=notes)
            got = sums.slots(sums.councils(self.path(odds), 0.06), a.slots)
            assert len(got) == a.slots, f"councils opened in {len(got)} sessions only"
            with open(self.path(slots), "w", encoding="utf-8") as f:
                f.writelines(f"{x} {s} {h}\n" for x, s, h in got)
        os.makedirs(self.path("strikes"), exist_ok=True)

        def strike(name: str, council: List[str], count: int):
            return lambda t: self.run([a.strike, "--file", self.file, "--council", *council, "--settings", ",".join(sums.ATTACKERS), "--seed", DEALS, "--deals", a.deals,
                                       "--first", 0, "--count", count, "--to", self.path(f"strikes/{name}")], t)
        self.together([strike("plain", ["plain"], a.plain)])
        self.together([strike(n, [w, "--notes", self.path(note[kinds(w)][1]), "--slots", self.path(note[kinds(w)][2])], a.slots) for n, w in self.forms.items()])
        out = {}
        for n, w in self.forms.items():
            lost = sums.loses(self.path("strikes"), n, sums.councils(self.path(note[kinds(w)][0]), 0.06), a.slots)
            loss = sums.worst(lost)
            safe = sums.safe_price(loss)
            price = float(re.search(r"pays=([0-9.]+)", w)[1]) if n == TODAY else safe       # type: ignore[index]
            out[n] = {"words": at_price(w, price), "price": price, "safe price": safe, "loses": list(loss), "attackers": lost}
        self.write("price.json", out)

    def priced(self) -> Dict[str, str]:
        """The forms' words with their prices, as the first step wrote them down."""
        with open(os.path.join(self.a.results, "after-price--price.json"), encoding="utf-8") as f:
            got = json.load(f)
        assert list(got) == list(self.forms) and all(at_price(self.forms[n], x["price"]) == x["words"] for n, x in got.items()), "the prices belong to other forms"
        return {n: x["words"] for n, x in got.items()}

    def playing(self) -> Dict[str, str]:
        """The forms that are still in it: today's, and every new one that the best trick on paper hasn't put out. Without that step's verdict everybody plays, and the reader waits for it."""
        forms, said = self.priced(), os.path.join(self.a.results, "after-trick--safe.json")
        if os.path.isfile(said):
            with open(said, encoding="utf-8") as f:
                safe = json.load(f)
            forms = {n: w for n, w in forms.items() if n == TODAY or safe[n]["safe"]}
        if len(forms) == 1:
            print("no new form is safe on paper, so there is nothing to play", file=sys.stderr)
            sys.exit(0)
        return forms

    # --- the best trick on paper ---
    def trick(self) -> None:
        a = self.a
        self.whole([a.gifts, "--file", self.file, "--who", ",".join(WAYS), "--tables", ACTORS, "--seed", GAVE, "--sessions", a.gave, "--hands", 20, "--price", 100, "--shown", 400], a.threads, out="gave.csv")
        for n, w in self.priced().items():
            for way in WAYS:
                k = way.replace(":", "")
                self.whole([a.warm, "--file", self.file, "--council", w, "--weak", way, "--tables", ACTORS, "--seed", ACTS, "--sessions", a.acting, "--hands", "3,5,10,20", "--write", 0,
                            "--out", os.devnull], a.threads, odds=f"odds-{n}-{k}.txt")
            self.whole([a.warm, "--file", self.file, "--council", w, "--weak", "calls", "--tables", ACTORS, "--seed", CALLS, "--sessions", a.calling, "--hands", "3,5,10", "--write", 0,
                        "--out", os.devnull], a.threads, chips=f"chips-{n}.txt", odds=f"odds-{n}-calls.txt")
        with open(os.path.join(a.results, "after-price--price.json"), encoding="utf-8") as f:
            price = json.load(f)
        every = {n: sums.tricks(self.path, price[n], n, a.gave, a.acting, a.calling) for n in self.forms}
        self.write("safe.json", {n: {"safe": sums.safe(x, a.bar), "bound": sums.bound(x), "best": max(x)} for n, x in every.items()})

    # --- the exam's weak tables, as the exam plays them ---
    def exam_kinds(self) -> None:
        """All four kinds of model in every form, also the one that is related to the players: it says what the exam would see, not which form is better."""
        a, arms = self.a, ",".join(f"council:{self.file}&{w}" for w in self.playing().values())

        def table(kind: str):
            def play(t: int) -> None:
                if not self.here(f"{kind}.json"):
                    self.write(f"{kind}.json", json.loads(self.run([a.exam, "play", "--table", kind, "--seed", EXAM[1], "--arms", arms, "--sessions", a.sessions, "--hands", a.hands, "--keep", a.sessions], t)))
            return play
        self.together([table(k) for k in EXAM[0]])

    # --- fresh tables ---
    def fresh(self) -> None:
        a, forms = self.a, self.playing()

        def table(kind: str):
            letters, cards = WEAK[kind]
            arms = ",".join(without(w, letters) for w in forms.values())
            return lambda t: self.whole([a.room, "--file", self.file, "--arms", arms, "--table", kind, "--tables", PLAYERS, "--seed", cards, "--sessions", a.sessions, "--hands", a.hands, "--price", 60], t, out=f"{kind}.csv")
        self.together([table(k) for k in WEAK], 3)      # one share more than there are: they don't end at the same time
        seats = [f"council:{self.file}&{w}" for w in forms.values()] + [f"blueprint:{self.file}"]
        for first in range(0, a.tables, BLOCK["folk"]):
            name = f"folk-{first:03d}.jsonl"
            if not self.here(name):
                got = self.run([a.seats, "--agent", ",".join(seats), "--seed", FOLK, "--first", first, "--sessions", min(BLOCK["folk"], a.tables - first), "--hands", a.hands], a.threads)
                with open(self.path(name + ".part"), "w", encoding="utf-8") as f:
                    f.write(got)
                os.replace(self.path(name + ".part"), self.path(name))

    # --- strong strangers ---
    def strong(self) -> None:
        a, arms = self.a, ",".join(self.playing().values())
        for first in range(0, a.sessions, BLOCK["strong"]):
            self.whole([a.lab, "--file", self.file, "--arms", arms, "--table", f"file:{a.stranger}", "--seed", STRONG, "--first", first,
                        "--sessions", min(BLOCK["strong"], a.sessions - first), "--hands", a.hands, "--price", 60], a.threads, out=f"strong-{first:04d}.csv")

    # --- the known reading ---
    def known(self) -> None:
        """Every form at two kinds of table with the small file by formula: chips and priced, a line a session."""
        for kind in ("formula", "gut"):
            path = f"known-{kind}.csv.part"
            self.run([self.a.room, "--file", "toy", "--arms", ",".join(without(w, WEAK[kind][0]) for w in self.forms.values()), "--table", kind, "--tables", PLAYERS, "--seed", PRACTICE,
                      "--sessions", self.a.sessions, "--hands", self.a.hands, "--price", 20, "--out", self.path(path)], self.a.threads)
            with open(self.path(path), newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            os.remove(self.path(path))
            for s in sorted({int(r["session"]) for r in rows}):
                print(json.dumps({"table": kind, "session": s, "bb_per_100": [float(r[x]) for r in rows if int(r["session"]) == s for x in ("played", "priced")]}))


SIZES = {"price": {"sessions": 60}, "trick": {}, "exam-kinds": {"sessions": 600}, "fresh": {"sessions": 160}, "strong": {"sessions": 2000}, "known": {"sessions": 10, "hands": 100}}


def main() -> None:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=list(SIZES))
    p.add_argument("--file", default="")
    p.add_argument("--form", action="append", required=True)
    p.add_argument("--threads", type=int, required=True)
    for x in ("out", "results", "warm", "strike", "gifts", "room", "seats", "lab", "exam", "stranger"):
        p.add_argument("--" + x, default=".")
    for x, n in {"sessions": 0, "slots": 16, "deals": 300, "plain": 40, "gave": 4000, "acting": 60, "calling": 400, "tables": 600, "hands": 0}.items():
        p.add_argument("--" + x, type=int, default=n)
    p.add_argument("--bar", type=float, default=sums.TRICK)     # another one only in a dry run, whose tiny sizes would put every form out
    a = p.parse_args()
    a.sessions, a.hands = a.sessions or SIZES[a.step].get("sessions", 0), a.hands or SIZES[a.step].get("hands", 300)
    getattr(Play(a), a.step.replace("-", "_"))()


if __name__ == "__main__":
    main()
