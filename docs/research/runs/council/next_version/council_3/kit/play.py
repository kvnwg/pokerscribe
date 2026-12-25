"""What the rented machine plays for council-3 (../README.md), one step a call. What is there already isn't played again, and a file has its name only when it is whole::

    play.py plain  --file F --second G --out DIR --threads N --strike P [--deals 20000]
    play.py ready  --results D --threads N               ends with an error if `plain` left nothing: BR6 costs a dollar, and nothing would come after it
    play.py br6    --file F --second G --out DIR --results D --threads N --planner P --answer A [--sessions 600]
    play.py price  --file F --second G --form V0=WORDS --form T=WORDS --won fcpa6=+7.5±1.1 ... --out DIR --results D --threads N --warm P --strike P --planner P --lone P --account P
    play.py trick  --file F --form ... --out DIR --results D --threads N --warm P --gifts P [--gave 4000] [--acting 60] [--calling 400]
    play.py fresh  --file F --form ... --out DIR --results D --threads N --room P [--sessions 240]
    play.py strong --file F --second G --form ... --out DIR --results D --threads N --room P --exam P --stranger S [--sessions 400] [--alone 100000]
    play.py seats  --file F --form ... --out DIR --results D --threads N --exam P --stranger S [--sessions 750] [--turned 300]
    play.py exam-kinds --file F --form ... --out DIR --results D --threads N --exam P [--sessions 1200]
    play.py known  --form ... --room P --threads N       a few tables with two files by formula, as JSON lines for the runner's known reading

F, G, S: strategy files as a council's name has them; S may be the outside bot's (``plcp:``), then the step is ``strong-b``. A form's words hold prices. V0, today's bot, keeps its own. Every
other form gets the pair that ``price`` works out and writes into ``price.json``: **the lowest one at which somebody who knows everything and plans a whole session wins no more than from
today's bot,** in the middle and at the upper bound. V2, if it is there, has no second file: it gets a price and plays no further. ``trick`` writes ``safe.json``. A new form that finds no pair, or fails there, isn't played any further. Standard library only."""
import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from statistics import mean
from typing import Dict, List, Optional, Tuple

import sums

# docs/research/seeds.json, council-3. Weak players: the exam's tuning range; who acts weak acts like an amateur of 1,316,627, and that kind of formula players sits beside `lone`.
BOOKS, ACTS, DEALS, CALLS, GAVE, PAYS, LONE, BR6, PRACTICE = 1318741, 1318742, 1318743, 1318744, 1318745, 1318746, 1318747, 1318757, 1318770
KINDS = "GTDRP"         # the kinds of model we know. At the learned players the single people (P) are relatives too
# The kinds of model that aren't related to the players, the cards, the players
WEAK = {"formula": ("TDRP", 1318748, 1316682), "amateur": ("GTDP", 1318749, 1316682), "learned": ("GR", 1318750, 1316682), "gut": ("", 1318751, 1316682), "folk": ("", 1318752, 1317853)}
ACTORS, STRONG = 1316627, 1318753
EXAM, IN_THE_EXAM = 1316674, ("formula", "amateur", "learned")      # the exam's three weak kinds as the exam seats them, on a seed of its tuning range
ALONE, MIXED, TURNED = 1316685, 1316676, 1316678                    # plain files and councils at the exam's strong tables, on seeds of the same range
WAYS = ("limps:1", "small:1", "small:3", "gives:6")     # the cheap ways to act weak; calling everything is counted by its chips
PAYERS = ("trap6", "books:trap6:0.5", "books:trap6:1")  # the planner's ways of paying: it only plays its best, or a booked blind counts as so many blinds
TODAY = "V0"
ACCOUNT, CHOICE = ("pays", "credit", "debts", "second-pays", "second-gate"), ("agree", "bluffs", "folds", "calls", "weak", "moves")     # words that no model's answer and no note depends on
CHEAP = {"pays": "0.06", "credit": "7.5", "second-pays": "0.01"}     # while the strikes are measured every account covers every hand
HIGHEST = {"P": 0.50, "c": 0.15}        # as in engine/crates/council/examples/account/sums.rs
TIGHT = {"pays": "0.3", "second-pays": "0.1"}     # the known reading's prices of the new forms: there the accounts run dry, so it sees what an account does
KNOWN = "loose"                         # and its second file: a small one by formula (engine/crates/council/tests/common/loose.rs)
BLOCK = {"weak": 80, "strong": 200}


def kinds(words: str) -> str:
    return next((x[6:] for x in words.split("&") if x.startswith("kinds=")), "GTDR")


def without(words: str, letters: str) -> str:
    """A form without the kinds of model that are related to the players at the table. A kind that these letters don't know (a sixth one) stays."""
    if not letters:
        return words
    left = "".join(k for k in kinds(words) if k in letters or k not in KINDS)
    return re.sub(r"kinds=[A-Z]+", f"kinds={left}", words) if "kinds=" in words else f"{words}&kinds={left}"


def models(words: str) -> str:
    """What the notes of a form depend on: its kinds of model, what they answer (``shy``, or any word that isn't known here), and the second file, which may explain a player too."""
    return "&".join(sorted([f"kinds={kinds(words)}", *(x for x in words.split("&") if x.split("=")[0] not in ("kinds", "salt", "home", *ACCOUNT, *CHOICE))]))


def has_second(words: str) -> bool:
    return "second" in sums.options(words)


def set_words(words: str, new: Dict[str, str]) -> str:
    """Only words that are there already get another value: a form without a second file has no price for it."""
    return sums.with_words(words, {k: v for k, v in new.items() if k in sums.options(words)})


def at_price(words: str, whole: float, small: Optional[float]) -> str:
    return set_words(words, {"pays": f"{whole:g}", **({} if small is None else {"second-pays": f"{small:g}"})})


def written(words: str) -> str:
    """A form as the results write it down. The second file may lie in another folder on the machine that goes on after a stop."""
    return set_words(words, {"second": "FILE2"})


def won(text: str) -> Dict[str, sums.Fig]:
    """``fcpa6=+7.5±1.1``: what an attacker wins more from five of the second file, bb/100, as the training's own result says it. In blinds a hand."""
    who, _, x = text.partition("=")
    m, _, e = x.partition("±")
    return {who: (float(m) / 100, float(e) / 100)}


class Play:
    def __init__(self, a) -> None:
        self.a, self.file, self.out = a, a.file, a.out
        self.forms: Dict[str, str] = dict(x.split("=", 1) for x in a.form)      # type: ignore[misc]
        assert not self.forms or (list(self.forms)[0] == TODAY and any(has_second(w) for w in self.forms.values())), "today's council first, and a form with a second file"

    def path(self, name: str) -> str:
        return os.path.join(self.out, name)

    def here(self, name: str) -> bool:
        return os.path.isfile(self.path(name))

    def run(self, cmd: List[object], threads: int) -> str:
        done = subprocess.run([*map(str, cmd), "--threads", str(max(1, threads))], capture_output=True, text=True)
        if done.returncode:
            sys.exit(f"{os.path.basename(str(cmd[0]))} failed with {done.returncode}: {done.stderr[-800:]}")
        return done.stdout

    def write(self, name: str, what: object) -> None:
        with open(self.path(name + ".part"), "w", encoding="utf-8") as f:
            json.dump(what, f, indent=1)
        os.replace(self.path(name + ".part"), self.path(name))

    def whole(self, cmd: List[object], threads: int, said: str = "", **files: str) -> None:
        """A command with result files (its option: the name). They get their names together, the one that says it is done last. ``said``: a file for what it prints."""
        if all(self.here(n) for n in files.values()):
            return
        more = [x for k, n in files.items() for x in ("--" + k, self.path(n + ".part"))]
        printed = self.run([*cmd, *more], threads)
        if said:
            with open(self.path(said), "w", encoding="utf-8") as f:
                f.write(printed)
        for n in files.values():
            os.replace(self.path(n + ".part"), self.path(n))

    def together(self, jobs: list, shares: int = 0) -> None:
        """Commands side by side, each with its share of the threads: a session is one thread's, so many small runs one after the other would leave most cores waiting at each end.
        One for every two threads at the most: each holds several GB of its own, which is nothing on the rented machine and too much on a free one with 4 cores."""
        at_once = min(len(jobs), max(1, self.a.threads // 2))
        share = self.a.threads // (at_once if at_once < len(jobs) else shares or len(jobs))
        with ThreadPoolExecutor(at_once) as pool:
            for f in [pool.submit(j, share) for j in jobs]:
                f.result()

    def earlier(self, step: str, name: str, must: bool = True) -> Optional[dict]:
        """What an earlier step has worked out. Without ``must`` it may be missing."""
        at = os.path.join(self.a.results, f"after-{step}--{name}")
        if not os.path.isfile(at):
            if must:
                sys.exit(f"the step {step} left no {name}, so there is nothing to go on with")
            return None
        with open(at, encoding="utf-8") as f:
            return json.load(f)

    # --- what the attackers are booked at the plain files ---
    def plain(self) -> None:
        a, out = self.a, {}
        with tempfile.TemporaryDirectory() as rows:
            for who, five in (("ours", []), ("second", ["--five", a.second])):
                self.run([a.strike, "--file", self.file, *five, "--books", 1, "--settings", ",".join(sums.ATTACKERS), "--seed", BOOKS, "--deals", a.deals, "--count", 1, "--to", f"{rows}/{who}"], a.threads)
            for x in sums.ATTACKERS:
                ours, second = (f"{rows}/{who}_{x}_0" for who in ("ours", "second"))
                one, two = sums.deals(ours + ".csv"), sums.deals(second + ".csv")
                assert one.keys() == two.keys(), f"{x}: other deals"
                out[x] = {"booked": {"ours": sums.booked(ours + ".books"), "second": sums.booked(second + ".books")}, "wins more here": sums.fig([two[k] - one[k] for k in one]), "deals": len(one)}
        self.write("books.json", out)

    def ready(self) -> None:
        self.earlier("plain", "books.json")

    def br6(self) -> None:
        """What BR6's answer is booked when it sits down with five of the second file, against councils that never open."""
        a, options = self.a, self.file.partition("?")[2]
        with tempfile.TemporaryDirectory() as to:
            self.run([a.planner, "--file", self.file, "--who", f"plays:{a.answer}?{options}", "--five", f"{a.second}?{options}", "--books", 0, "--seed", BR6, "--sessions", a.sessions, "--hands", sums.HANDS,
                      "--to", to], a.threads)
            names = os.listdir(to)
            assert len(names) == 1, f"one player's rows, not {names}"
            by = payer(os.path.join(to, names[0]))
        self.write("booked.json", {"booked": sums.fig([mean(b for _, b in x) for x in by.values()]), "won": sums.fig([mean(w for w, _ in x) for x in by.values()]), "sessions": len(by)})

    # --- the prices ---
    def struck(self) -> Dict[str, Dict[str, sums.Strike]]:
        """What five open councils of every form lose a hand to each attacker, and what he is booked more there."""
        a = self.a
        cheap = {n: set_words(w, CHEAP) for n, w in self.forms.items()}
        # Notes hold how well each model has foretold a player, and with a second file also how well that one has. So forms that differ there have notes of their own; the others share.
        maker = {n: next(m for m, v in cheap.items() if models(v) == models(w)) for n, w in cheap.items()}
        note = {n: tuple(f"{what}-{m}.txt" for what in ("odds", "notes", "slots")) for n, m in maker.items()}
        for m in dict.fromkeys(maker.values()):
            odds, notes, slots = note[m]
            self.whole([a.warm, "--file", self.file, "--council", cheap[m], "--weak", "small:1", "--tables", ACTORS, "--seed", ACTS, "--sessions", a.sessions,
                        "--hands", ",".join(map(str, sums.AFTER)), "--write", a.sessions], a.threads, odds=odds, out=notes)
            got = sums.slots(sums.councils(self.path(odds), 0.06), a.slots)
            assert len(got) == a.slots, f"councils opened in {len(got)} sessions only"
            with open(self.path(slots), "w", encoding="utf-8") as f:
                f.writelines(f"{x} {s} {h}\n" for x, s, h in got)
        os.makedirs(self.path("strikes"), exist_ok=True)

        def strike(name: str, council: List[str]):
            return lambda t: self.run([a.strike, "--file", self.file, "--council", *council, "--books", 1, "--settings", ",".join(sums.OPENERS), "--seed", DEALS, "--deals", a.deals,
                                       "--first", 0, "--count", a.slots, "--to", self.path(f"strikes/{name}")], t)
        self.together([strike("plain", ["plain"])])
        self.together([strike(n, [w, "--notes", self.path(note[n][1]), "--slots", self.path(note[n][2])]) for n, w in cheap.items()])
        return {n: sums.strikes(self.path("strikes"), n, sums.councils(self.path(note[n][0]), 0.06), a.slots) for n in cheap}

    def payers(self) -> str:
        """What each way of paying is booked, hand by hand, among five councils that never open, and what it wins. The same sessions for all of them, and for every form's account. A folder."""
        a, folder, names = self.a, self.path("payers"), [n.replace(":", "_") + ".csv" for n in PAYERS]
        if not all(self.here(f"payers/{n}") for n in names):
            os.makedirs(folder, exist_ok=True)
            with tempfile.TemporaryDirectory() as to:
                self.run([a.planner, "--file", self.file, "--who", ",".join(PAYERS), "--books", 0, "--seed", PAYS, "--sessions", a.payers, "--hands", sums.HANDS, "--to", to], a.threads)
                for n in names:     # the three columns that the sums need, or it would be 25 MB
                    with open(f"{folder}/{n}.part", "w", encoding="utf-8") as f:
                        f.write("session,won,booked\n" + "".join(f"{s},{w:.3f},{b:.4f}\n" for s, x in payer(f"{to}/{n}").items() for w, b in x))
                    os.replace(f"{folder}/{n}.part", f"{folder}/{n}")
        return folder

    def alone(self) -> Tuple[Dict[str, sums.Strike], bool]:
        """What a hand of the second file wins each attacker more than one of our plain file, and what he is booked more; and whether BR6 is among them."""
        books: dict = self.earlier("plain", "books.json")      # type: ignore[assignment]
        out = {}
        for who, x in {k: v for t in self.a.won for k, v in won(t).items()}.items():
            out[who] = (*x, *sums.less(books[who]["booked"]["second"], books[who]["booked"]["ours"]))
        assert set(out) == set(sums.ATTACKERS), "--won: every attacker once"
        its, answer = self.earlier("br6", "booked.json", must=False), os.path.join(self.a.results, "after-br6--answer.jsonl")
        if its and os.path.isfile(answer):
            with open(answer, encoding="utf-8") as f:
                x = json.loads(f.read().strip().splitlines()[-1])["value"]
            theirs = won(f"br6={self.a.br6_ours}")["br6"]
            # Nobody has BR6's answer to our own file any more, so its bookings are set beside those of trap6 there: the payers' rows are trap6's.
            out["br6"] = (*sums.less((x["bb_per_100"] / 100, x["std_err"] / 100), theirs), *sums.less(its["booked"], books["trap6"]["booked"]["ours"]))
        return out, "br6" in out

    def account(self, folder: str, credit: float, opens: Dict[str, sums.Strike], seconds: Dict[str, sums.Strike], *ask: object) -> dict:
        strike = lambda x: ",".join(":".join(f"{v:.6f}" for v in y) for y in x.values())      # noqa: E731
        return json.loads(self.run([self.a.account, "--payers", folder, "--credit", credit, "--open", strike(opens), *(["--second", strike(seconds)] if seconds else []), *ask], self.a.threads))

    def price(self) -> None:
        a = self.a
        alone, br6 = self.alone()
        struck, folder = self.struck(), self.payers()
        credit = {n: float(sums.options(w)["credit"]) for n, w in self.forms.items()}
        today = self.account(folder, credit[TODAY], struck[TODAY], {}, "--at", sums.options(self.forms[TODAY])["pays"])["at"][0]
        # The lab's rule (../../../two_files/PLAN.md, "The prices"). No attacker's best plan wins more in the middle than the best one of all wins from today's bot, and at the upper bound none
        # wins more than the same attacker there: few strikes make a bound wide, and that alone mustn't make the bar easy.
        bars = [(today["middle"], x["bound"]) if a.bar is None else (math.inf, a.bar) for x in today["by"]]
        told, out = ",".join(f"{m:.6f}:{x:.6f}" for m, x in bars), {}
        for n, w in self.forms.items():
            seconds = alone if has_second(w) else {}
            got = today if n == TODAY else self.account(folder, credit[n], struck[n], seconds, "--bars", told)["lowest"]
            under = self.account(folder, credit[n], struck[n], seconds, "--bar", sums.TRICK)["lowest"]
            at = got or {"P": HIGHEST["P"], "c": HIGHEST["c"] if seconds else None, "bound": None, "middle": None, "by": []}
            out[n] = {"words": written(at_price(w, at["P"], at["c"])), "P": at["P"], "c": at["c"], "credit": credit[n], "holds": bool(got), "bound": at["bound"], "middle": at["middle"], "attackers": struck[n],
                      "by": {k: [x["middle"], x["bound"]] for k, x in zip(struck[n], at["by"])}, "open": worst(struck[n]), "alone": worst(alone) if seconds else None, "under the old bar": under and [under["P"], under["c"]]}
            if got and seconds and not br6:
                out[n]["br6 may win"] = self.room_for_br6(folder, credit[n], struck[n], alone, got, bars)
        self.whole([a.lone, "--file", self.file, "--one", a.second, "--kind", "formula", "--tables", ACTORS, "--seed", LONE, "--strikes", LONE, "--sessions", 8, "--deals", a.lone_deals,
                    "--settings", ",".join(sums.ATTACKERS)], a.threads, out="lone.csv")
        by: Dict[str, List[float]] = {}
        with open(self.path("lone.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                by.setdefault(r["attacker"], []).append((float(r["with_second"]) - float(r["with_file"])) / 6)
        self.write("price.json", {"forms": out, "alone": alone, "br6": br6, "lone": {k: sums.fig(x) for k, x in by.items()}, "payers": a.payers})

    def room_for_br6(self, folder: str, credit: float, opens: dict, alone: dict, pair: dict, bars: List[Tuple[float, float]]) -> float:
        """BR6 hasn't ended. Up to which win over our own file would these prices still hold? bb/100, if its error is that of two such trainings and it is booked like the most dangerous other one."""
        books, doubt = max(x[2:] for x in alone.values())
        low, high, theirs = 0.0, 1.0, won(f"br6={self.a.br6_ours}")["br6"][1]
        for _ in range(8):
            at = (low + high) / 2
            x = self.account(folder, credit, opens, {"br6": (at, theirs * math.sqrt(2), books, doubt)}, "--at", f"{pair['P']:g}:{pair['c']:g}")["at"][0]["by"]
            low, high = (at, high) if all(y["middle"] <= m and y["bound"] <= top for y, (m, top) in zip(x, bars)) else (low, at)
        return 100 * low

    # --- who plays on ---
    def priced(self) -> Dict[str, dict]:
        got: dict = self.earlier("price", "price.json")        # type: ignore[assignment]
        here = {n: {**x, "words": at_price(self.forms[n], x["P"], x["c"])} for n, x in got["forms"].items() if n in self.forms}
        assert list(got["forms"]) == list(self.forms) and all(written(x["words"]) == got["forms"][n]["words"] for n, x in here.items()), "the prices belong to other forms"
        return here

    def playing(self) -> Dict[str, str]:
        """The forms that are still in it: today's, and every one with a second file that found its pair and that no trick has put out. Without that step's verdict they play on, and the reader
        waits for it."""
        said = self.earlier("trick", "safe.json", must=False) or {}
        forms = {n: x["words"] for n, x in self.priced().items() if n == TODAY or has_second(x["words"]) and x["holds"] and said.get(n, {"safe": True})["safe"]}
        if len(forms) == 1:
            print("no form with a second file is as safe as today's bot, so there is nothing to play", file=sys.stderr)
            sys.exit(0)
        return forms

    # --- the best trick on paper ---
    def trick(self) -> None:
        a, forms, on = self.a, self.priced(), self.playing()
        self.whole([a.gifts, "--file", self.file, "--who", ",".join(WAYS), "--tables", ACTORS, "--seed", GAVE, "--sessions", a.gave, "--hands", 20, "--price", 100, "--shown", 400], a.threads, out="gave.csv")

        def acts(n: str, way: str):
            return lambda t: self.whole([a.warm, "--file", self.file, "--council", on[n], "--weak", way, "--tables", ACTORS, "--seed", ACTS, "--sessions", a.acting, "--hands", "3,5,10,20", "--write", 0,
                                         "--out", os.devnull], t, odds=f"odds-{n}-{way.replace(':', '')}.txt")

        def calls(n: str):
            return lambda t: self.whole([a.warm, "--file", self.file, "--council", on[n], "--weak", "calls", "--tables", ACTORS, "--seed", CALLS, "--sessions", a.calling, "--hands", "3,5,10", "--write", 0,
                                         "--out", os.devnull], 4 * t, chips=f"chips-{n}.txt", odds=f"odds-{n}-calls.txt")
        for n in on:        # side by side, because each is a small run that first opens its files with one thread
            self.together([*(acts(n, way) for way in WAYS), calls(n)], 8)
        got = {n: sums.tricks(self.path, forms[n], n, a.gave, a.acting, a.calling) for n in on}
        bar = max(sums.TRICK if a.bar is None else a.bar, sums.bound(got[TODAY][0]))
        self.write("safe.json", {n: {"safe": n == TODAY or sums.bound(x) <= bar, "bound": sums.bound(x), "best": max(x), "short": max(short), "bar": bar} for n, (x, short) in got.items()})

    # --- the tables ---
    def exam(self, name: str, table: str, seed: int, arms: List[str], sessions: int):
        """One table of the exam's own program, with every session kept."""
        def play(t: int) -> None:
            if not self.here(name):
                self.write(name, json.loads(self.run([self.a.exam, "play", "--table", table, "--seed", seed, "--arms", ",".join(arms), "--sessions", sessions, "--hands", self.a.hands, "--keep", sessions], t)))
        return play

    def seated(self) -> List[str]:
        return [f"council:{self.file}&{w}" for w in self.playing().values()]

    def exam_kinds(self) -> None:
        """All the kinds of model that a form has, also the one that is related to the players: it says what the exam would see, not which form is better."""
        arms = self.seated()
        self.together([self.exam(f"{k}.json", k, EXAM, arms, self.a.sessions) for k in IN_THE_EXAM])

    def seats(self) -> None:
        """Today's bot and the new form one after the other in one seat, among five of our plain file and among five strong strangers; and one such stranger among five of each."""
        a, arms, stranger = self.a, self.seated(), f"blueprint:{self.a.stranger}"
        self.together([self.exam("ours.json", f"strong:blueprint:{self.file}", MIXED, arms, a.sessions), self.exam("strangers.json", f"strong:{stranger}", MIXED, arms, a.sessions)])
        self.together([self.exam("turned.json", f"lone:{stranger}", TURNED, arms, a.turned)])

    def fresh(self) -> None:
        """Five kinds of weak players. Every change is priced, and so is the switch to the second file: played out against the very players at the table."""
        a, forms = self.a, self.playing()

        def table(kind: str):
            letters, cards, players = WEAK[kind]
            arms = ",".join(without(w, letters) for w in forms.values())

            def play(t: int) -> None:
                for first in range(0, a.sessions, BLOCK["weak"]):
                    self.whole([a.room, "--file", self.file, "--arms", arms, "--table", kind, "--tables", players, "--seed", cards, "--first", first, "--sessions", min(BLOCK["weak"], a.sessions - first),
                                "--hands", a.hands, "--price", 60], t, out=f"{kind}-{first:03d}.csv")
            return play
        self.together([table(k) for k in WEAK], 4)      # a quarter of the threads for each of the five: they don't end at the same time

    def strong(self) -> None:
        """Five strong strangers: what the second file loses in every hand, and in how many hands the new form takes it."""
        a, forms = self.a, self.playing()
        five = a.stranger if a.stranger.startswith("plcp:") else f"blueprint:{a.stranger}"
        self.together([self.exam("alone.json", f"strong:{five}", ALONE, [f"blueprint:{self.file}", f"blueprint:{a.second}?{self.file.partition('?')[2]}"], a.alone)])
        for first in range(0, a.sessions, BLOCK["strong"]):
            self.whole([a.room, "--file", self.file, "--arms", ",".join(forms.values()), "--table", "files", "--five", a.stranger, "--tables", 0, "--seed", STRONG, "--first", first,
                        "--sessions", min(BLOCK["strong"], a.sessions - first), "--hands", a.hands, "--price", 60], a.threads, said=f"strong-{first:03d}.txt", out=f"strong-{first:03d}.csv")

    # --- the known reading ---
    def known(self) -> None:
        """Every form at three kinds of table with two small files by formula: chips, the moves and the switch priced, a line a session. The new ones at high prices, so that their accounts run dry."""
        forms = [w if n == TODAY else set_words(w, {**TIGHT, "second": KNOWN}) for n, w in self.forms.items()]
        for kind in ("formula", "gut", "folk"):
            path = f"known-{kind}.csv.part"
            self.run([self.a.room, "--file", "toy", "--arms", ",".join(without(w, WEAK[kind][0]) for w in forms), "--table", kind, "--tables", WEAK[kind][2], "--seed", PRACTICE,
                      "--sessions", self.a.sessions, "--hands", self.a.hands, "--price", 20, "--out", self.path(path)], self.a.threads)
            with open(self.path(path), newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            os.remove(self.path(path))
            for s in sorted({int(r["session"]) for r in rows}):
                print(json.dumps({"table": kind, "session": s, "bb_per_100": [float(r[x]) for r in rows if int(r["session"]) == s for x in ("played", "priced", "switched")]}))


def payer(path: str) -> Dict[str, List[Tuple[float, float]]]:
    """``planner``: by session, what each hand won and what it was booked."""
    by: Dict[str, List[Tuple[float, float]]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by.setdefault(r["session"], []).append((float(r["won"]), float(r["booked"])))
    return by


def worst(some: Dict[str, sums.Strike]) -> list:
    """The one that the trick on paper takes: what it wins with two errors on top, and what it is booked beside it (the lab's ``danger``). With its name."""
    who = max(some, key=lambda n: (some[n][0] + 2 * some[n][1]) / (5 * 0.65) + max(0.0, some[n][2]) / 5)
    return [some[who][0], some[who][1], who]


SIZES = {"plain": {"deals": 20000}, "ready": {}, "br6": {"sessions": 600}, "price": {"sessions": 60}, "trick": {}, "fresh": {"sessions": 240}, "strong": {"sessions": 400}, "seats": {"sessions": 750},
         "exam-kinds": {"sessions": 1200}, "known": {"sessions": 10, "hands": 100}}


def main() -> None:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=list(SIZES))
    p.add_argument("--file", default="")
    for x in ("form", "won"):
        p.add_argument("--" + x, action="append", default=[])
    p.add_argument("--threads", type=int, required=True)
    for x in ("out", "results", "warm", "strike", "planner", "gifts", "room", "lone", "account", "exam", "stranger", "second", "answer"):
        p.add_argument("--" + x, default=".")
    p.add_argument("--br6-ours", default="+1.66±0.44", help="what BR6 wins from five of our own file (docs/research/runs/exam/after/RESULTS.md)")
    for x, n in {"sessions": 0, "slots": 24, "deals": 300, "payers": 600, "lone-deals": 3000, "gave": 4000, "acting": 60, "calling": 400, "alone": 100000, "turned": 300, "hands": 0}.items():
        p.add_argument("--" + x, type=int, default=n)
    p.add_argument("--bar", type=float, help="for a dry run, whose few sessions prove nothing: another bar than today's bot, in bb/100")
    a = p.parse_args()
    size = SIZES[a.step]
    a.sessions, a.hands = a.sessions or size.get("sessions", 0), a.hands or size.get("hands", 300)
    a.deals = size.get("deals", a.deals) if a.deals == 300 else a.deals
    getattr(Play(a), a.step.replace("-", "_"))()


if __name__ == "__main__":
    main()
