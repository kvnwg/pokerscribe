"""The rented job council-2 (docs/research/runs/council/next_version/council_2/): its arithmetic beside the pages' own, its program on stand-ins, its settings, and its reader's rules.
A copy of test_council_1.py for the second job. New: the page of V2 and V2P, notes of its own for a form with other models, the planner's bound, and decision speed."""
import csv
import importlib.util
import json
import os
import random
import re
import subprocess
import sys

import pytest

from tools.cloud import settings as cloud
from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import steps as S

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "council", "next_version", "council_2")
COUNCIL = os.path.join(J.ROOT, "docs", "research", "runs", "council")
PLAY = os.path.join(FOLDER, "kit", "play.py")


def load(name, path, *also):
    """A page's own program, whose neighbours are called ``read`` and ``pays`` in more than one folder."""
    old = {k: sys.modules.pop(k, None) for k in ("read", "pays", "sums")}
    at = list(sys.path)
    sys.path[:0] = [os.path.dirname(path), *also]
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path[:] = at
        for k, v in old.items():
            sys.modules.pop(k, None)
            if v is not None:
                sys.modules[k] = v


STAND_INS = {"final": "no", "forms": {"V2": "agree=off&bluffs=agree&debts=on", "V2P": "agree=off&bluffs=agree&debts=on&kinds=GTDRP"}}


@pytest.fixture(scope="module")
def real():
    """The kit as it stands, with whatever V2 is today."""
    return load("council_2_prepare", os.path.join(FOLDER, "prepare.py"))


@pytest.fixture(scope="module")
def kit():
    """The kit with a V2 and a V2P that stay the same, so that no test hangs on what somebody writes into v2.json up to the launch."""
    m = load("council_2_with_stand_ins", os.path.join(FOLDER, "prepare.py"))
    theirs = m.load
    m.load = lambda n: json.loads(json.dumps(STAND_INS)) if n == "v2.json" else theirs(n)
    forms = m.forms()
    m.load = lambda n: json.loads(json.dumps(STAND_INS)) if n == "v2.json" else {**(x := theirs(n)), "councils": {**x["councils"], "forms": forms}} if n == "known.json" else theirs(n)
    return m


@pytest.fixture(scope="module")
def cfg(kit):
    return json.loads(json.dumps(kit.config()))


@pytest.fixture(scope="module")
def pages():
    return load("room_safety_read", os.path.join(COUNCIL, "room_safety", "read.py"), COUNCIL)


def with_v2(kit, monkeypatch, words, final="no"):
    """Another V2 on its page, and no V2P, for one test. No words: no V2."""
    monkeypatch.setattr(kit, "load", lambda n, load=kit.load: {"forms": {"V2": words} if words else {}, "final": final} if n == "v2.json" else load(n))


# --- stand-ins for the engine's programs ---------------------------------------------------------------------------

def header(program):
    """The columns `room` or `lab` really writes, from its own source."""
    with open(os.path.join(J.ROOT, "engine", "crates", "council", "examples", f"{program}.rs"), encoding="utf-8") as f:
        return re.search(r'"(table,tables,seed,session,hands,arm,[^"]*?)\\n"', f.read())[1]


TOOL = f"""#!{sys.executable}
import json, os, random, sys
me = os.path.basename(sys.argv[0])
words = sys.argv[1 + (me == "exam"):]
a = dict(zip([x[2:] for x in words[::2]], words[1::2]))
with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "calls.log"), "a") as f:
    f.write(json.dumps([me, a]) + "\\n")
SKILL = json.loads(os.environ.get("SKILL", "{{}}"))
HEADERS = {json.dumps({p: header(p) for p in ("room", "lab")})}
def skill(words, where): return SKILL.get(where, 0.0) + ("debts=on" in words or "GTDRP" in words) * SKILL.get(("exam" if "exam" in where else "strike" if where == "strike" else "") + "between", 0.0) if "agree=off" in words else 0.0
if me == "warm":
    odds = []
    for s in range(int(a["sessions"])):
        for h in map(int, a["hands"].split(",")):
            for c in range(1, 6):
                rng = random.Random(1000 * s + 10 * h + c)
                odds.append(f"{{s}} {{h}} {{c}} 0 {{4.0 if h > 3 or c < 4 else 1.0}} {{7.5 + rng.random() * h / 5:.4f}}\\n")
                odds += [f"{{s}} {{h}} {{c}} {{o}} -1.0 7.5\\n" for o in range(1, 6) if o != c]
    open(a["odds"], "w").write("".join(odds))
    if a["out"] != os.devnull: open(a["out"], "w").write("notes of " + a["council"] + "\\n")
    if "chips" in a: open(a["chips"], "w").write("".join(f"{{s}} {{-10 + s % 7}} {{-20 + s % 5}} {{-40 + s % 9}}\\n" for s in range(int(a["sessions"]))))
elif me == "strike":
    for k in range(int(a["count"])):
        slot = "" if a["council"] == "plain" else "_" + "_".join(next(x for x in open(a["slots"]) if x.startswith(f"{{k}} ")).split()[1:])
        for t, base in (("fcpa6", 1.0), ("trap6", 0.9)):
            path = f"{{a['to']}}_{{t}}_{{k}}{{slot}}.csv"
            if os.path.exists(path): continue
            more = 0.0 if a["council"] == "plain" else 0.2 + skill(a["council"], "strike")
            n = int(a["deals"]); rng = random.Random(k); own = random.Random(k * 7 + len(a["council"]) % 5)
            rows = [f"{{d}},6,0,{{600 * (base + more + rng.gauss(0, 1) + own.gauss(0, 0.2)):.3f}},0,0\\n" for d in range(k * n, k * n + n)]
            open(path, "w").write("deal,hands,actual,all_in_equity,a6,averaged\\n" + "".join(rows))
elif me == "planner":
    for who in a["who"].split(","):
        rows, more = [], float(who.rpartition(":")[2]) if ":" in who else 0.0       # who pays on purpose gives up a little and is booked more
        for s in range(int(a["sessions"])):
            rng = random.Random(s)
            rows += [f"{{s}},{{h}},0,0,0,{{rng.gauss(0.4, 2) - 0.03 * more:.3f}},1,{{rng.gauss(-0.03, 1) + 0.12 * more:.4f}},,,\\n" for h in range(int(a["hands"]))]
        open(os.path.join(a["to"], who.replace(":", "_") + ".csv"), "w").write("session,hand,seat,class,tenth,won,shown,booked,sure,open,account\\n" + "".join(rows))
elif me == "gifts":
    rng = random.Random(3)
    open(a["out"], "w").write("who,session,hand,gift,error,strict,clear,gain,shown,won\\n" + "".join(f"{{w}},{{s}},{{h}},{{rng.gauss(0.4, 1):.4f}},0,0,0,0,1,0\\n" for w in a["who"].split(",") for s in range(int(a["sessions"])) for h in range(int(a["hands"]))))
elif me in ("room", "lab"):
    first, out = int(a.get("first", 0)), [HEADERS[me] + "\\n"]
    size = int(a["hands"]) / 100 if me == "room" else 1       # `room` writes the big blinds of the whole session, `lab` bb/100
    def row(s, arm, played, priced, changed, illegal=0):
        known = dict(table=a["table"], session=s, hands=a["hands"], arm=arm, played=round(played * size, 3), priced=round(priced * size, 3), moves=1000, changed=changed, illegal=illegal)
        out.append(",".join(str(known.get(c, 0)) for c in HEADERS[me].split(",")) + "\\n")
    for s in range(first, first + int(a["sessions"])):
        luck = random.Random(s).gauss(0, 100); row(s, "plain", luck, 0.0, 0)
        for i, arm in enumerate(a["arms"].split(",")):
            own = random.Random(f"{{a['table']}} {{s}} {{i}}"); top = 3.0 + skill(arm, a["table"].split(":")[0])
            row(s, arm, luck + top + own.gauss(0, 30), top + own.gauss(0, 10), 20 + 30 * i, os.environ.get("ILLEGAL", 0))
    open(a["out"], "w").write("".join(out))
    if me == "lab":     # what it prints beside the rows: the plain file first, one block for all decisions and one by street
        who = ["plain", *a["arms"].split(",")]
        print("file:x, tables 0, cards 1: 9 sessions, 300 hands an arm, 5 s\\nplain   played   +1.00 ±  1.00  priced   +0.00 ±  0.00  changed  0.00%    0.010 ms a move")
        print("one decision, in milliseconds: the middle one, 95%, 99%, the slowest; how many above 250; how often the time was up; the notes")
        for i, x in enumerate(who): print(f"{{x:60}} {{i + 0.001:8.3f}} {{i + 1.5:8.2f}} {{i + 2.5:8.2f}} {{i + 300.5 + first:8.2f}}  {{i}} and 0 of {{1000 + i}}  0.250")
        print("the same by street, and how many decisions")
        for i, x in enumerate(who):
            for k, s in enumerate(("preflop", "flop", "turn", "river")): print(f"{{x:60}} {{s:7}} {{i + k / 10:8.3f}} {{i + 1.5:8.2f}} {{i + 2.5:8.2f}} {{i + 90.5:8.2f}}  {{100 * k + i}}")
elif me == "exam":
    n, arms = int(a["sessions"]), a["arms"].split(",")
    luck = [random.Random(s).gauss(0, 100) for s in range(n)]
    kept = [[round(luck[s] + random.Random(f"{{a['table']}} {{s}} {{i}}").gauss(0, 30) + skill(x, "exam " + a["table"]), 3) for s in range(n)] for i, x in enumerate(arms)]
    print(json.dumps({{"sessions": n, "kept": kept, "illegal": [int(os.environ.get("ILLEGAL", 0))] * len(arms)}}))
elif me == "seats":
    first, arms = int(a["first"]), a["agent"].split(",")
    for s in range(first, first + int(a["sessions"])):
        luck = random.Random(s).gauss(0, 100); own = random.Random(s + 9)
        print(json.dumps({{"session": s, "bb_per_100": [luck + own.gauss(0, 30) + skill(x, "folk") for x in arms], "illegal": [0] * len(arms)}}))
"""
PROGRAMS = ("warm", "strike", "planner", "gifts", "room", "lab", "seats", "exam")


class Machine:
    """The job's steps as the runner calls them, on stand-ins."""

    def __init__(self, kit, tmp, skill):
        self.kit, self.tmp, self.skill, self.results = kit, tmp, skill, tmp / "results"
        self.steps = kit.steps()
        self.results.mkdir()
        for p in PROGRAMS:
            (tmp / p).write_text(TOOL)
            (tmp / p).chmod(0o755)

    def step(self, name, *more, **env):
        s = next(s for s in self.steps if s["name"] == name)
        out = self.tmp / name
        out.mkdir(exist_ok=True)
        fill = {"{kit}/play.py": PLAY, "{out}": str(out), "{results}": str(self.results), "{threads}": "4", "{agent:big-tree-file}": "big.bps?tables=k&map=1", "{agent:second-file}": "second.bps?tables=k&map=1",
                "python3": sys.executable, **{f"{{program:{p}}}": str(self.tmp / p) for p in PROGRAMS}}
        done = subprocess.run([fill.get(x, x) for x in s["runs"][0]["cmd"]] + list(map(str, more)), capture_output=True, text=True, env={**os.environ, "SKILL": json.dumps(self.skill), **env})
        for at, _, files in os.walk(out):
            for f in files:     # as the runner names them in storage
                if not f.endswith(".part"):
                    p = os.path.join(at, f)
                    (self.results / (f"after-{name}--" + os.path.relpath(p, out).replace(os.sep, "--"))).write_bytes(open(p, "rb").read())
        return done

    def all(self):
        for name in ("price", "trick", "exam-kinds", "fresh", "strong"):
            done = self.step(name)
            assert done.returncode == 0, done.stderr

    def calls(self, program):
        return [a for p, a in map(json.loads, (self.tmp / "calls.log").read_text().splitlines()) if p == program]


GOOD = {"strike": 0.2, "formula": 20.0, "amateur": 6.0, "learned": 8.0, "gut": 60.0, "folk": 12.0, "file": 0.5, "exam formula": 9.0, "exam amateur": 4.0, "exam learned": 5.0, "between": 9.0, "exambetween": 1.0, "strikebetween": 0.1}       # `between`: what V2 wins more than V1b


@pytest.fixture(scope="module")
def good(kit, tmp_path_factory):
    m = Machine(kit, tmp_path_factory.mktemp("good"), GOOD)
    m.all()
    return m


# --- the arithmetic ------------------------------------------------------------------------------------------------

def test_the_sums_are_the_pages_own(kit, good, pages, tmp_path):
    """What the machine and the reader work out is what room_safety/read.py makes of the same rows."""
    P, folder = pages.P, tmp_path
    sums = kit.read.sums
    (folder / "strikes").mkdir()
    (folder / "paper").mkdir()
    price = json.loads((good.results / "after-price--price.json").read_text())
    for f in (good.tmp / "price" / "strikes").iterdir():
        (folder / "strikes" / f.name.replace("V1b_", "nobluff_").replace("V0_", "today_")).write_bytes(f.read_bytes())
    (folder / "odds_small1.txt").write_bytes((good.tmp / "price" / "odds-V1b.txt").read_bytes())
    P.PAYS = 0.06
    told, (base, behind) = P.councils(folder / "odds_small1.txt"), pages.plain(folder)
    for n, who in (("V0", "today"), ("V1b", "nobluff")):
        both = [pages.loses(folder, who, a, told, base, behind)[:2] for a in pages.ATTACKERS]
        assert both == [pytest.approx(price[n]["attackers"][a]["loses"], abs=1e-9) for a in sums.ATTACKERS]
        worst = max(both, key=lambda x: x[0] + 2 * x[1])
        assert price[n]["loses"] == pytest.approx(worst) and price[n]["safe price"] == pages.safe_price(*worst)
    P.PAYS = price["V1b"]["price"]
    for f in (good.tmp / "trick").iterdir():
        (folder / "paper" / f.name.replace("odds-V1b-calls", "odds_calls-nobluff").replace("chips-V1b", "chips_calls-nobluff")).write_bytes(f.read_bytes())
    loss, want = tuple(price["V1b"]["loses"]), []
    truly = P.gave(folder / "paper" / "gave.csv")
    for who, sessions in truly.items():
        told = P.councils(folder / "paper" / f"odds-V1b-{who}.txt")
        for hands in (3, 5, 10, 20):
            every = [c for (_, h), x in told.items() if h == hands for c in x]
            want.append(P.over_a_session(*loss, [sum(x[:hands]) for x in sessions], every, hands)[:2])
    want += [x[0] for x in pages.called(folder, "calls-nobluff", loss, P.PAYS).values()]
    got = kit.read.acting(str(good.results), price["V1b"], "V1b")
    assert [x[:2] for x in got] == [pytest.approx(x) for x in want] and len(got) == 19
    # Another credit: only what it holds beyond its own credit pays for a later round. Seen where a later round pays at all.
    dear = {**price["V1b"], "loses": [9.0, 0.1]}
    got, more = (kit.read.acting(str(good.results), {**dear, "words": sums.with_words(dear["words"], {"credit": c})}, "V1b") for c in ("7.5", "5"))
    assert all(a[0] >= b[0] for a, b in zip(more, got)) and more != got and more[-3:] == got[-3:]


ACCOUNTS = (("as it is", ""), ("debts", "&debts=on"), ("credit 5", "&credit=5"), ("debts, credit 5", "&credit=5&debts=on"))


@pytest.mark.parametrize("strike, error", [(0.623, 0.077), (0.3, 0.02), (1.4, 0.1)])
def test_the_planners_bound_is_the_accounts_pages_own(kit, tmp_path, capsys, strike, error):
    """planner/read.py shapes, which chose the forms of the account, on the same rows: the lowest cent, and at every cent the highest bound, its share of open hands and its plan."""
    planner, sums = load("planner_read", os.path.join(COUNCIL, "planner", "read.py")), kit.read.sums
    (tmp_path / "planner").write_text(TOOL)
    subprocess.run([sys.executable, str(tmp_path / "planner"), "--who", "trap6,books:trap6:0.5,books:trap6:1", "--sessions", "12", "--hands", "300", "--to", str(tmp_path)], check=True)
    payers = {n: sums.booked(str(tmp_path / (n.replace(":", "_") + ".csv"))) for n in ("trap6", "books:trap6:0.5", "books:trap6:1")}
    planner.shapes(str(tmp_path), strike, error)
    said = capsys.readouterr().out
    today = kit.forms()["V0"]
    for name, more in ACCOUNTS:
        words = sums.with_words(today, dict(x.split("=") for x in more.strip("&").split("&") if x))
        part = said.split(f"\n{name}: the lowest cent that holds: ")[1]
        low = sums.lowest(payers, words, (strike, error))
        assert part.splitlines()[0] == ("none" if low is None or low > 0.25 else f"{low:.2f}")      # that page looks no further than 0.25
        cells = re.findall(r"0\.(\d\d) [+-][\d.]+ \(([+-][\d.]+); (\d+)% (\S+)\)", part.split("holds:")[0])
        assert [int(c[0]) for c in cells] == list(range(6, 26))
        for cent, top, share, who in cells:
            rows = sums.plans(payers, words, int(cent) / 100, (strike, error))
            best = max(rows, key=lambda x: x[0] + sums.Z95 * x[1])
            assert abs(sums.bound(rows) - float(top)) < 0.0501 and f"in the {share}% of" in best[2] and ("best" in best[2]) == (who == "trap6") and (who == "trap6" or f"as {who[2:]})" in best[2])


def test_the_planners_cent_is_looked_for_from_the_safe_price_on(kit):
    sums, words = kit.read.sums, kit.forms()["V0"]
    payers = {"trap6": {str(s): {"won": 0.4, "booked": [-0.03] * 300} for s in range(5)}}
    low = sums.lowest(payers, words, (0.8, 0.05))
    assert low == 0.09 and sums.bound(sums.plans(payers, words, 0.08, (0.8, 0.05))) >= 5 > sums.bound(sums.plans(payers, words, low, (0.8, 0.05)))
    assert sums.lowest(payers, words, (0.8, 0.05), start=15) == 0.15 and sums.lowest(payers, words, (0.8, 0.05), start=60) == 0.6        # also above 0.50, if the old rule asks for that
    assert sums.lowest(payers, words, (50.0, 0.05)) is None


@pytest.mark.parametrize("loss, price", [((0.502, 0.107), 0.15), ((0.918, 0.125), 0.24), ((0.301, 0.020), 0.07), ((0.30, 0.0), 0.06), ((-0.4, 0.1), 0.01)])
def test_the_rule_of_the_price(kit, loss, price):
    assert kit.read.sums.safe_price(loss) == price


# --- the program on the machine ----------------------------------------------------------------------------------------

def test_the_price_of_the_first_step_is_what_the_later_ones_play(kit, good):
    price = json.loads((good.results / "after-price--price.json").read_text())
    today, between, new, people = (price[n]["words"] for n in ("V0", "V1b", "V2", "V2P"))
    assert price["V0"]["price"] == 0.06 and today == kit.forms()["V0"]
    # Every new form at the higher of the two prices, with its own account, its models and its kinds: they go together into every later step.
    for n in ("V1b", "V2", "V2P"):
        x = price[n]
        assert x["price"] == max(x["safe price"], x["planner's price"]) > x["safe price"] and x["holds"] is True and kit.read.sums.bound(x["plans"]) < 5
        assert x["words"] == kit.forms()[n].replace("pays=0.06", f"pays={x['price']:g}")
    assert all(w in people for w in ("credit=7.5", "debts=on", "kinds=GTDRP", "bluffs=agree")) and "debts" not in between and price["V1b"]["price"] > price["V2"]["price"]      # without debts it costs more
    assert new == people.replace("kinds=GTDRP", "kinds=GTDR").replace(f"pays={price['V2P']['price']:g}", f"pays={price['V2']['price']:g}") and price["V2"]["loses"] == price["V1b"]["loses"]
    letters = {"formula": "TDR", "amateur": "GTD", "learned": "GR", "gut": "GTDR"}
    rooms = {a["table"]: a for a in good.calls("room")}
    assert set(rooms) == set(letters)
    for kind, k in letters.items():     # the single people (P) sit out at the learned players, whose relatives they are
        assert rooms[kind]["arms"].split(",") == [*(w.replace("kinds=GTDR", f"kinds={k}") for w in (today, between, new)), people.replace("kinds=GTDRP", f"kinds={k}" + "P" * (kind != "learned"))]
    assert {k: (a["seed"], a["tables"], a["sessions"], a["hands"], a["price"]) for k, a in rooms.items()} == {
        k: (str(1318626 + i), "1316682", "160", "300", "60") for i, k in enumerate(letters)}
    seats = good.calls("seats")
    assert [(a["first"], a["sessions"], a["seed"], a["hands"]) for a in seats] == [("0", "300", "1317853", "300"), ("300", "300", "1317853", "300")]
    assert seats[0]["agent"].split(",") == [*(f"council:big.bps?tables=k&map=1&{w}" for w in (today, between, new, people)), "blueprint:big.bps?tables=k&map=1"]
    exam = {a["table"]: a for a in good.calls("exam")}
    assert set(exam) == {"formula", "amateur", "learned"} and {(a["seed"], a["sessions"], a["hands"], a["keep"]) for a in exam.values()} == {("1316674", "600", "300", "600")}
    assert {a["arms"] for a in exam.values()} == {",".join(seats[0]["agent"].split(",")[:4])}      # all the kinds of model that a form has, as the exam seats them
    lab = good.calls("lab")
    assert [(a["first"], a["sessions"], a["seed"], a["table"]) for a in lab] == [("0", "1000", "1318624", "file:second.bps?tables=k&map=1"), ("1000", "1000", "1318624", "file:second.bps?tables=k&map=1")]
    assert {a["arms"] for a in lab} == {",".join((today, between, new, people))}
    assert {a["council"] for a in good.calls("warm") if a["write"] == "0"} == {today, between, new, people}


def test_a_form_with_other_models_has_notes_of_its_own(kit, good):
    """council-1 made one set of notes for all forms with the same kinds. Notes hold how well each model foretold a player, so a form with other models, or with models that answer something
    else, would have got its price from another form's notes."""
    made = [a for a in good.calls("warm") if a["write"] != "0"]
    forms = kit.forms()
    people = forms["V2P"].replace("&debts=on", "")
    assert [a["council"] for a in made] == [forms["V1b"], people] and all((a["weak"], a["seed"], a["hands"], a["tables"]) == ("small:1", "1318621", "5,10,20,40", "1316627") for a in made)
    mine = {a["council"]: (os.path.basename(a["notes"]), os.path.basename(a["slots"])) for a in good.calls("strike") if a["council"] != "plain"}
    # V2 differs from V1b in its account alone, so it isn't struck a second time.
    assert mine == {forms["V0"]: ("notes-V1b.txt", "slots-V1b.txt"), forms["V1b"]: ("notes-V1b.txt", "slots-V1b.txt"), people: ("notes-V2P.txt", "slots-V2P.txt")} and len(good.calls("strike")) == 4
    price = json.loads((good.results / "after-price--price.json").read_text())
    assert {n: x["notes"] for n, x in price.items()} == {"V0": "V1b", "V1b": "V1b", "V2": "V1b", "V2P": "V2P"}
    for name, slots in (("V0", "V1b"), ("V1b", "V1b"), ("V2P", "V2P")):        # each strike at the very councils of its own notes
        with open(good.tmp / "price" / f"slots-{slots}.txt") as f:
            assert {tuple(map(int, x.split())) for x in f} == {tuple(map(int, f_.name[:-4].split("_")[2:])) for f_ in (good.tmp / "price" / "strikes").iterdir() if f_.name.startswith(name + "_trap6")}


@pytest.mark.parametrize("words, whose, account", [
    ("agree=off&bluffs=agree&debts=on", "V1b", (7.5, "debts")), ("agree=off&bluffs=agree&credit=5", "V1b", (5.0, "")), ("agree=off&bluffs=agree&credit=5&debts=on", "V1b", (5.0, "debts")),
    ("agree=off&bluffs=agree&kinds=GTDRP", "V2", (7.5, "")), ("agree=off&bluffs=agree&shy=1:1:1:1:1:1", "V2", (7.5, ""))])
def test_only_what_the_models_say_asks_for_other_notes(kit, tmp_path, monkeypatch, words, whose, account):
    """Another account alone doesn't. And what an open hand loses is measured with today's account in every form: with debts some councils would be shut, and would lose nothing."""
    with_v2(kit, monkeypatch, words)
    m = Machine(kit, tmp_path, GOOD)
    assert m.step("price", "--sessions", 20, "--deals", 20, "--plain", 16, "--payers", 4).returncode == 0
    price = json.loads((m.results / "after-price--price.json").read_text())
    assert price["V2"]["notes"] == whose and len([a for a in m.calls("warm")]) == (2 if whose == "V2" else 1)
    assert all("debts" not in a["council"] and ("credit=7.5" in a["council"] or a["council"] == "plain") for a in [*m.calls("strike"), *m.calls("warm")])
    credit, floor = kit.read.sums.account(price["V2"]["words"])
    assert credit == account[0] and (floor < 0) == (account[1] == "debts") and len(m.calls("strike")) == (4 if whose == "V2" else 3) and len(m.calls("planner")) == 1


def test_the_strikes_and_the_payers(kit, good):
    strikes = good.calls("strike")
    assert strikes[0]["council"] == "plain" and int(strikes[0]["count"]) * int(strikes[0]["deals"]) == 12000
    assert {(a["seed"], a["deals"], a["count"], a["settings"]) for a in strikes[1:]} == {("1318622", "300", "16", "fcpa6,trap6")}
    gave = good.calls("gifts")[0]
    assert (gave["sessions"], gave["seed"], gave["hands"], gave["who"]) == ("4000", "1318625", "20", "limps:1,small:1,small:3,gives:6")
    (pays,) = good.calls("planner")     # once, for every form: what a player books has nothing to do with the council's words
    assert (pays["who"], pays["seed"], pays["sessions"], pays["hands"]) == ("trap6,books:trap6:0.5,books:trap6:1", "1318630", "600", "300") and "council" not in pays and pays["books"] == "0"
    payers = json.loads((good.results / "after-price--payers.json").read_text())
    assert list(payers) == pays["who"].split(",") and {len(x) for x in payers.values()} == {600} and not (good.tmp / "price" / "payers.part").exists()


def test_what_is_there_isnt_played_again(kit, tmp_path):
    m = Machine(kit, tmp_path, GOOD)
    small = {"price": ("--sessions", 20, "--deals", 20, "--plain", 16, "--payers", 4, "--bar", 1000), "trick": ("--gave", 5, "--acting", 5, "--calling", 5, "--bar", 1000), "exam-kinds": ("--sessions", 4), "fresh": ("--sessions", 4, "--tables", 4), "strong": ("--sessions", 4)}
    for name, x in small.items():
        assert m.step(name, *x).returncode == 0
    before = {p: len(m.calls(p)) for p in PROGRAMS if p != "strike"}        # `strike` itself leaves alone what is there
    (tmp_path / "fresh" / "gut.csv").unlink()
    for name, x in small.items():
        assert m.step(name, *x).returncode == 0
    assert {p: len(m.calls(p)) for p in before} == {**before, "room": before["room"] + 1}


def test_a_step_without_its_price_or_with_a_broken_program_fails_and_leaves_nothing_half(kit, tmp_path):
    m = Machine(kit, tmp_path, GOOD)
    assert m.step("fresh").returncode != 0 and not list((tmp_path / "fresh").iterdir())
    assert m.step("price", "--sessions", 20, "--deals", 20, "--plain", 16, "--payers", 4).returncode == 0
    (tmp_path / "room").write_text(f"#!{sys.executable}\nimport sys\nsys.exit('broken')\n")
    done = m.step("fresh", "--sessions", 4, "--tables", 4)
    assert done.returncode != 0 and "broken" in done.stderr and not [x for x in m.results.iterdir() if "fresh" in x.name]


# --- the settings ------------------------------------------------------------------------------------------------------

def test_the_file_is_our_best_bots_and_v0_is_today(kit, cfg):
    f = MC.our_files()["big-tree"]
    assert {k: cfg["files"]["big-tree"][k] for k in ("file", "bytes", "sha256")} == {k: f[k] for k in ("file", "bytes", "sha256")} and set(cfg["files"]) == {"big-tree", "second"}
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as x:
        today = json.load(x)["options"]
    forms, options = kit.forms(), kit.read.sums.options
    new = kit.load("v2.json")["forms"]
    assert list(forms) == ["V0", "V1b", *new] and forms["V0"] == today and forms["V1b"] == today + "&agree=off&bluffs=agree"
    assert all(options(forms[n]) == {**options(today), **options(w)} for n, w in new.items())
    assert MC.council_on(MC.FILE % "big-tree", today).removeprefix("council:") == cfg["agents"]["big-tree-file"] + "&" + today
    assert all(s["on"] == "yes" for s in cfg["steps"]) and cfg["name"] == "council-2" and cfg["fetched"] == ["b"]
    # The outside bot's file is for the last step only: the council's own steps never wait for it.
    assert [s["name"] for s in cfg["steps"] if "b" in S.wants(s)] == ["river-truth-b"] == [cfg["steps"][-1]["name"]]


def test_the_page_of_today_makes_a_whole_job(real):
    """Whatever V2 is on this day: allowed words, a config with them in every command of the council's five steps, and a page that says whether they are final."""
    page, cfg = real.load("v2.json"), real.config()
    assert page["final"] in ("yes", "no") and list(real.forms()) == ["V0", "V1b", *page["forms"]]
    assert all(s["runs"][0]["cmd"].count("--form") == 2 + len(page["forms"]) and all(f"{n}={w}" in s["runs"][0]["cmd"] for n, w in real.forms().items()) for s in cfg["steps"][:-2]) and len(cfg["steps"]) == 7


def test_the_known_reading_belongs_to_these_forms(real, monkeypatch):
    kit = real
    known = kit.load("known.json")
    assert [k.get("differ", 0) for k in kit.steps()[0]["known"]] == [0, 2]       # another processor may round one close decision the other way
    assert known["councils"]["forms"] == kit.forms() and len(known["councils"]["rows"]) == 20 and len(known["people"]["rows"]) == 20
    rows, n = known["councils"]["rows"], 1 + len(kit.forms())        # the plain file and the forms, each played and priced: it sees that each of them is another council
    assert all(len(r) == 2 * n for r in rows) and all(sum(r[2 * i:2 * i + 2] != r[2 * j:2 * j + 2] for r in rows) >= (10 if j == 1 else 5) for i in range(1, n) for j in range(1, i))
    for words in ("agree=off&bluffs=agree&credit=6", ""):
        with_v2(kit, monkeypatch, words)
        with pytest.raises(SystemExit, match="other forms"):
            kit.config()


@pytest.mark.parametrize("words, why", [("agree=off&bluffs=agree&pays=0.2", "pays=0.2 isn't allowed"), ("agree=off&margin=0", "margin=0 isn't allowed"), ("agree=off&agree=off", "named twice"),
                                        ("agree=off&shy=1:2", "shy=1:2 isn't allowed"), ("bluffs=agree&agree=off", "another one, word for word"), ("none", "isn't allowed")])
def test_what_v2_may_not_say(kit, monkeypatch, words, why):
    with_v2(kit, monkeypatch, words)
    with pytest.raises(SystemExit, match=why):
        kit.forms()


def test_v2s_page_is_the_only_place_and_nothing_is_launched_before_it(real, tmp_path, monkeypatch):
    """`prepare.py v2 BIN V2=WORDS` writes the page, plays the known reading, and every step's command has the new words. V2P may come later, or never, and V2 may come to nothing."""
    kit, page = real, {"final": "no", "forms": {"V2": "agree=off&bluffs=agree&debts=on"}}
    for n in ("steps.json", "known.json"):
        (tmp_path / n).write_text(open(os.path.join(FOLDER, n), encoding="utf-8").read())
    (tmp_path / "v2.json").write_text(json.dumps(page))
    monkeypatch.setattr(kit, "HERE", str(tmp_path))
    with pytest.raises(SystemExit, match="its words are still open"):
        kit.settings(str(tmp_path))
    with pytest.raises(SystemExit, match="other forms"):
        kit.config()
    os.symlink(os.path.join(FOLDER, "kit"), tmp_path / "kit")
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "room").write_text(TOOL)
    (tmp_path / "examples" / "room").chmod(0o755)
    bins, words = str(tmp_path), "agree=off&bluffs=agree&credit=5"

    def commands():
        return [json.dumps(s["runs"][0]["cmd"]) for s in kit.config()["steps"][:-2]]        # the last two are the river's, without a council
    for wrong in ((), ("open",), ("V2=",), ("V2P=" + words, "V2=" + words + "&debts=on"), ("V3=" + words,), ("V2=pays=0.2",), ("V2=" + words, "V2P=" + words)):
        with pytest.raises(SystemExit):
            kit.v2(bins, *wrong)
        assert json.loads((tmp_path / "v2.json").read_text()) == page      # what stood there stays
    # Words under test: everything is ready with them, and nothing can be launched.
    assert "Still open, so nothing can be launched. 20 sessions written." in kit.v2(bins, "V2=" + words, "open") and json.loads((tmp_path / "v2.json").read_text())["final"] == "no"
    assert len(commands()) == 5 and all("credit=5&agree=off&bluffs=agree" in c for c in commands())
    with pytest.raises(SystemExit, match="its words are still open"):
        kit.settings(str(tmp_path))
    assert kit.v2(bins, "V2=&" + words).startswith(f"V2 is {words}. 20 sessions written.")
    assert json.loads((tmp_path / "v2.json").read_text()) == {"final": "yes", "forms": {"V2": words}} and kit.load("known.json")["councils"]["forms"]["V2"].endswith("credit=5&agree=off&bluffs=agree")
    assert len(commands()) == 5 and all(c.count("--form") == 3 and "credit=5&agree=off&bluffs=agree" in c for c in commands())
    more = words + "&kinds=GTDRP"
    assert kit.v2(bins, "V2=" + words, "V2P=" + more).startswith(f"It was: {{'V2': '{words}'}}. V2 is {words}. V2P is {more}. 20 sessions written.")
    assert list(kit.forms()) == ["V0", "V1b", "V2", "V2P"] and all(c.count("--form") == 4 and "V2P=kinds=GTDRP&notes=on" in c for c in commands())
    # V2 may also come to nothing. Then V1b goes alone, at the price that holds.
    assert "There is no V2, V1b goes alone. 20 sessions written." in kit.v2(bins, "none") and list(kit.forms()) == ["V0", "V1b"]
    assert all(c.count("--form") == 2 and "V2" not in c for c in commands())


def test_the_settings_are_whole(kit, tmp_path, monkeypatch):
    monkeypatch.setattr(kit, "load", lambda n, load=kit.load: {**load(n), "final": "yes"} if n == "v2.json" else load(n))
    (tmp_path / kit.A.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s@p.iam.gserviceaccount.com\nRUN_NAME=old\n")
    assert kit.settings(str(tmp_path)) == "ready: price, trick, exam-kinds, fresh, strong, river-truth, river-truth-b"
    got = kit.A.env(str(tmp_path / kit.A.SETTINGS))
    assert (got["PROJECT"], got["RUN_NAME"], got["TRAINER_PYTHON_MODULE"]) == ("p", "council-2", "tools.exam.steps") and kit.A.SETTINGS == "cloud-council-2.env"
    assert got["TRAINER_FILES"].split(",").count("docs/research/runs/council/next_version/council_2/kit") == 1
    s = cloud.load(str(tmp_path / kit.A.SETTINGS), environ={}, require_file=True)
    assert s.BUDGET_USD == 4 and s.DELETE_WHEN_FINISHED
    cost, cap = (float(x.split()[0].rstrip(",")) for x in kit.price().rsplit("$", 2)[1:])
    assert cost < cap == 4
    steps = kit.steps()
    assert all(0 < s["expects"] <= s["minutes"] <= s["limit"] for s in steps)
    # Even if every step of the council runs into its limit, the cap ends the machine later. The river's two come last: without the time they don't start.
    ours, more = steps[:-2], steps[-2:]
    assert [s["name"] for s in more] == ["river-truth", "river-truth-b"] and not any(s["name"].startswith("river") for s in ours)
    assert kit.A.START + sum(s["limit"] for s in ours) + kit.A.END <= cap / kit.A.PRICE * 60 - 15
    assert sum(s["expects"] for s in more) <= 6 and sum(s["expects"] for s in more) * kit.A.PRICE / 60 <= 0.20


def test_the_rivers_steps_never_hide_the_councils_answer(kit, good, monkeypatch):
    plain = kit.result(str(good.results))
    assert "**GO ON: V2" in plain and plain.index("GO ON") < plain.index("Search on the river") and plain.rstrip().endswith("Nothing to read yet.")
    monkeypatch.setattr(kit.river, "page", lambda folder: 1 / 0)
    broken = kit.result(str(good.results))
    assert "**GO ON: V2" in broken and "THE RIVER'S RESULTS COULDN'T BE READ" in broken


def test_the_river_plays_the_tables_of_its_page(kit, cfg):
    """docs/research/runs/search_next/river/truth/BIG_TREE.md: the step plays the tables and the numbers that its reader asks for."""
    played = {}
    for s in cfg["steps"][-2:]:
        cmd = s["runs"][0]["cmd"]
        for x in (cmd[i + 1] for i, w in enumerate(cmd) if w == "--table"):
            played[x.partition("=")[0]] = (s["name"], int(x.rpartition("=")[2]))
    assert played == {n: x[:2] for n, x in kit.river.TABLES.items()}


def test_the_seeds_are_the_plans(cfg):
    text = json.dumps(cfg["steps"][:-2]) + open(PLAY, encoding="utf-8").read()
    with open(os.path.join(J.ROOT, "docs", "research", "seeds.json"), encoding="utf-8") as f:
        ours = next(x["seeds"] for x in json.load(f)["allocations"] if x["name"] == "council-2")
    assert not S.sealed(text)
    assert "--bar" not in json.dumps(cfg["steps"])
    numbers = {int(n) for n in re.findall(r"\b131\d{4}\b", text)}
    assert ours == [1318621, 1318640] and {n for n in numbers if ours[0] <= n <= ours[1]} == {*range(1318621, 1318631), 1318640}
    assert numbers - set(range(ours[0], ours[1] + 1)) == {1316627, 1316674, 1316682, 1317844, 1317853}


# --- the reader ------------------------------------------------------------------------------------------------------------

def test_a_good_form_goes_on(kit, good):
    said = kit.result(str(good.results))
    assert "**GO ON: V2 (`kinds=GTDR&" in said and "**Chosen: V2.** Why: V2's figure is +" in said and "ahead of V1b's" in said and "Does it go on? Yes" in said and "The exam would see it" in said and said.count(", no stop |") >= 3 and "a stop**" not in said and "Not yet" not in said
    assert "A new form plays at the higher of the two prices" in said and "V2 (7.5, yes)" in said and "V1b (7.5, no)" in said and all(f"| {x} |" in said for x in ("V2 minus V1b", "V2P minus V1b", "V2P minus V2"))
    at, illegal = kit.read.fresh(str(good.results), ["V0", "V1b", "V2", "V2P"])
    d = kit.read.by_table(at, "V2", "V0", "priced")
    assert illegal == 0 and all(abs(d[k][0] - GOOD[k] - GOOD["between"]) < 4 * d[k][1] for k in d)
    m, e = kit.read.together(d, kit.read.FIGURE)
    assert m == pytest.approx(sum(d[k][0] for k in kit.read.KINDS) / 8 + d["folk"][0] / 2) and abs(m - 17.75 - GOOD["between"]) < 4 * e
    assert kit.read.playing(str(good.results), kit.read.prices(str(good.results))) == ["V0", "V1b", "V2", "V2P"]


def test_every_place_is_in_bb_per_100(kit, good):
    """`room` writes the big blinds of a session of 300 hands: read as they stand, the four kinds would count three times as much as planned beside the real people."""
    assert "played_1" in header("room") and "priced_1" in header("room") and "_1" not in header("lab")
    assert kit.read.per_100({"hands": "300", "played": "60", "played_1": "6"}, "played") == 20 and kit.read.per_100({"hands": "300", "played": "20", "played_early": "6"}, "played") == 20
    at, _ = kit.read.fresh(str(good.results), ["V0", "V1b", "V2", "V2P"])
    with open(good.results / "after-fresh--formula.csv", newline="", encoding="utf-8") as f:
        first = [r for r in csv.DictReader(f) if r["session"] == "0"]
    assert at["formula"]["V0"][0]["priced"] == pytest.approx(float(first[1]["priced"]) / 3) and at["formula"]["V0"][0]["played"] == pytest.approx((float(first[1]["played"]) - float(first[0]["played"])) / 3)


@pytest.mark.parametrize("skill, why", [
    ({**GOOD, "formula": -8.0, "amateur": -6.0, "learned": -6.0, "gut": -8.0, "folk": -9.0}, "and 2.5 are asked"),
    ({**GOOD, "amateur": -18.0}, "behind today's council by 2.5 errors or more at: amateur"),
    ({**GOOD, "file": -29.0}, "doesn't hold among strong strangers")])
def test_what_stops_it(kit, tmp_path, skill, why):
    m = Machine(kit, tmp_path, skill)
    m.all()
    said = kit.read.page(str(m.results))
    assert "**STOP: today's council stays" in said and why in said.split("## ")[0]


def test_every_kind_says_what_counts_as_a_stop(kit):
    """2.5 errors behind today's council at one kind, as in rule 1 of V2's own lab test: not at 2.4, and at 2.5 whatever the other kinds say. The page says it for every new form."""
    R = kit.read
    assert [R.stops(x) for x in ((-2.4, 1.0), (-2.5, 1.0), (-60.0, 25.0), (3.0, 1.0))] == [False, True, False, False]
    with open(os.path.join(COUNCIL, "planner", "V2_TEST.md"), encoding="utf-8") as f:
        assert "at none of them behind V0 by 2.5 errors" in f.read()

    def level(x, e):
        """Sessions with exactly this mean and error."""
        return [x + e * (1 if s % 2 else -1) * (99 ** 0.5) for s in range(100)]
    at = {k: {"V0": dict.fromkeys(range(100), {"priced": 0.0, "played": 0.0, "changed": 0.0}),
              **{n: {s: {"priced": v, "played": v, "changed": 0.0} for s, v in enumerate(level(x, 1.0))} for n, x in (("V1b", -2.4 if k == "learned" else 20.0), ("V2", -2.6 if k == "learned" else 30.0))}} for k in (*R.KINDS, "folk")}
    said = R.stop_lines(at, ["V0", "V1b", "V2"])
    row = {x.split(" | ")[0][2:]: x.strip("| ").split(" | ") for x in said if x.startswith("| V")}
    assert row["V1b"][1:6] == ["+20.0, no stop", "+20.0, no stop", "-2.4, no stop", "+20.0, no stop", "+20.0, no stop"] and row["V1b"][7] == "Yes"
    assert row["V2"][3] == "-2.6, **a stop**" and row["V2"][7] == "**No**" and "2.5 errors or more behind today's council" in said[0]
    assert R.goes_on(at, "V2") == (False, [R.goes_on(at, "V2")[1][0], "it is behind today's council by 2.5 errors or more at: learned"]) and R.goes_on(at, "V1b")[0]


def test_nothing_is_said_before_everything_is_there_and_illegal_moves_come_first(kit, tmp_path):
    m = Machine(kit, tmp_path, GOOD)
    assert "Nothing to read yet" in kit.read.page(str(m.results))
    m.all()
    (m.results / "after-fresh--gut.csv").unlink()
    said = kit.read.page(str(m.results))
    assert "**No answer yet.** Missing: Fresh weak tables" in said and "Chosen" not in said
    with open(m.results / "after-strong--strong-0000.csv", newline="") as f:
        assert len(list(csv.DictReader(f))) == 5000
    (tmp_path / "fresh" / "gut.csv").unlink()
    assert m.step("fresh", ILLEGAL="1").returncode == 0
    assert "ILLEGAL MOVES" in kit.read.page(str(m.results)).splitlines()[2]


def test_the_first_lines_name_the_known_sessions_that_differ(kit, tmp_path):
    for name, same, other in (("people", True, []), ("councils", True, [3, 17])):
        (tmp_path / f"after-price-known-{name}.json").write_text(json.dumps({"same": same, "different": other, "rows": [[0.0]] * 20}))
    said = kit.result(str(tmp_path)).split("# council-2: the next")[0]
    assert "`people`: 20 sessions, all the same to the last digit" in said and "**2 of 20 sessions came out different** (rows 3, 17" in said
    (tmp_path / "after-price-known-councils.json").write_text(json.dumps({"same": False, "different": [1, 3, 17], "rows": [[0.0]] * 20}))
    assert "That ended the job" in kit.result(str(tmp_path))


def made_up(kit, **gains):
    """V1 (and V2) ahead of today's by so much at each place, every session a little different."""
    rng, out = random.Random(5), {}
    for k in (*kit.read.KINDS, "folk"):
        out[k] = {"V0": {s: {"priced": 0.0, "played": 0.0, "changed": 0.0} for s in range(200)}}
        for n, x in gains.items():
            out[k][n] = {s: {"priced": x[k] + rng.gauss(0, 20), "played": x[k] + rng.gauss(0, 40), "changed": 0.1} for s in range(200)}
    return out


def test_a_second_form_has_to_be_an_error_ahead(kit):
    level = dict.fromkeys((*kit.read.KINDS, "folk"), 20.0)
    far = {k: v + 15 for k, v in level.items()}
    for v2, who in ((level, None), (far, "V2")):
        at = made_up(kit, V1=level, V2=v2)
        ahead = kit.read.z(kit.read.together(kit.read.by_table(at, "V2", "V1", "priced"), kit.read.FIGURE))
        assert kit.read.chosen(at, ["V0", "V1", "V2"])[0] == ("V2" if ahead >= 1 else "V1") and (who is None or who == "V2" and ahead > 1)


def test_the_form_in_between_may_also_win_by_the_exams_chance(kit):
    """Written down before any figure of the job: V1b only if it is an error ahead, or if the exam wouldn't see V1, would see V1b, and V1b's figure isn't behind."""
    R, places = kit.read, (*kit.read.KINDS, "folk")

    def tables(more):
        rng, out = random.Random(1), {}
        for k in places:
            both = [rng.gauss(20, 30) for _ in range(200)]
            out[k] = {n: {s: {"priced": x + d, "played": x + d, "changed": 0.0} for s, x in enumerate(both)} for n, d in (("V0", -20.0), ("V1", 0.0))}
            out[k]["V1b"] = {s: {w: v + more + (2 if s % 2 else -2) * 10 for w, v in x.items()} for s, x in out[k]["V1"].items()}
        return out
    little, behind, far = tables(0.1), tables(-0.1), tables(3.0)
    d = [R.z(R.together(R.by_table(x, "V1b", "V1", "priced"), R.FIGURE)) for x in (little, behind, far)]
    assert 0 < d[0] < 1 and -1 < d[1] < 0 and d[2] > 1
    names, sees = ["V0", "V1", "V1b"], {"V1": 0.26, "V1b": 0.6}
    assert [R.chosen(x, names, sees)[0] for x in (little, behind, far)] == ["V1b", "V1", "V1b"]
    for chances in ({"V1": 0.5, "V1b": 0.9}, {"V1": 0.2, "V1b": 0.49}, None):       # the exam would see V1 too, or neither, or nobody knows
        assert R.chosen(little, names, chances)[0] == "V1"
    assert "wouldn't see V1 (0.26) and would see V1b (0.60)" in R.chosen(little, names, sees)[1]


def differences(formula, amateur, learned, n=400, apart=42.0):
    """Sessions with exactly these means and this spread."""
    rng, out = random.Random(5), {}
    for k, m in (("formula", formula), ("amateur", amateur), ("learned", learned)):
        x = [rng.gauss(0, 1) for _ in range(n)]
        a = sum(x) / n
        b = (sum((v - a) ** 2 for v in x) / (n - 1)) ** 0.5
        out[k] = [m + (v - a) / b * apart for v in x]
    return out


def test_the_chance_that_the_exam_adopts_it_is_counted_by_kind(kit):
    """Beside the fourth exam's own program (claude/exam-four-1, chances.py by-kind, 25 December 2026), which sends the same figures through the exam's reader."""
    for leads, theirs in (((8.8, -2.1, 11.6), 0.26), ((8.8, 0, 11.6), 0.61), ((8.8, 2, 11.6), 0.86), ((3, 3, 3), 0.75), ((1, 1, 1), 0.24), ((5, 5, 5), 0.96)):
        assert abs(kit.read.chance(differences(*leads), repeats=8000)[1] - theirs) < 0.04, leads
    wins, passes = kit.read.chance(differences(8.8, -2.1, 11.6), repeats=8000)
    assert wins > 0.98 and passes < 0.3     # the three together win clearly, and the amateurs alone decide


def test_the_fourth_exams_program_decides_where_it_is_there(kit, tmp_path, monkeypatch):
    got = {"V1": differences(8.8, -2.1, 11.6), "V1b": differences(3, 3, 3)}
    monkeypatch.setattr(kit.read, "FOURTH", str(tmp_path / "chances.py"))
    ours, whose = kit.read.chances(got)
    assert "this page's own sum" in whose and ours["V1"] < 0.5 <= ours["V1b"]
    (tmp_path / "chances.py").write_text("import sys\nassert sys.argv[1] == 'by-kind' and sys.argv[2].startswith('formula=+') and '\u00b1' in sys.argv[4]\n"
                                         "print('Adopted, if the leads are truly so: 0.90')\nprint('Adopted, with their errors: 0.44')\n", encoding="utf-8")
    theirs, whose = kit.read.chances(got)
    assert theirs == {"V1": 0.44, "V1b": 0.44} and "fourth exam's own program" in whose
    assert "**0.44, no**" in "\n".join(kit.read.chance_lines(got, theirs, whose))


def test_a_form_that_the_trick_puts_out_isnt_played_any_further(kit, tmp_path):
    m = Machine(kit, tmp_path, GOOD)
    assert m.step("price").returncode == 0 and m.step("trick").returncode == 0
    said = m.results / "after-trick--safe.json"
    verdict = json.loads(said.read_text())
    assert set(verdict) == {"V0", "V1b", "V2", "V2P"} and all(verdict[n]["safe"] is verdict[n]["holds"] is True for n in ("V1b", "V2", "V2P"))
    price = json.loads((m.results / "after-price--price.json").read_text())
    def strikes_bring(form, x):       # far more than its price takes
        price[form]["loses"] = x
        for at in (m.results / "after-price--price.json", tmp_path / "price" / "price.json"):
            at.write_text(json.dumps(price))
        (tmp_path / "trick" / "safe.json").unlink()
        assert m.step("trick").returncode == 0 and json.loads(said.read_text())[form]["safe"] is False
    assert m.step("exam-kinds", "--sessions", 4).returncode == 0 and all(a["arms"].count("council:") == 4 for a in m.calls("exam"))
    for f in (tmp_path / "exam-kinds").iterdir():
        f.unlink()
    strikes_bring("V1b", [90.0, 0.1])
    assert m.step("exam-kinds", "--sessions", 4).returncode == 0 and all("debts=on" in a["arms"] and a["arms"].count("council:") == 3 for a in m.calls("exam")[3:])     # V2 and V2P go on
    strikes_bring("V2", [90.0, 0.1])
    strikes_bring("V2P", [90.0, 0.1])
    n = len(m.calls("exam"))
    for name in ("exam-kinds", "fresh", "strong"):
        done = m.step(name)
        assert done.returncode == 0 and "nothing to play" in done.stderr
    assert len(m.calls("exam")) == n and not (m.calls("room") or m.calls("lab") or m.calls("seats"))
    page = kit.read.page(str(m.results))
    assert "**STOP: today's council stays" in page and "the best way to act weak first may be worth more than 5 against V1b; the best way to act weak first may be worth more than 5 against V2; the best way to act weak first may be worth more than 5 against V2P" in page.split("## ")[0] and "Not yet" not in page


def test_no_price_against_the_planner_puts_a_form_out(kit, tmp_path, monkeypatch):
    """If the planner may win more than the bar at every price up to 0.50, a form is played nowhere. The other one goes on alone, and if both are out the job ends."""
    small = "--sessions", 20, "--deals", 20, "--plain", 16, "--payers", 4
    (tmp_path / "none").mkdir()
    m = Machine(kit, tmp_path / "none", GOOD)
    assert m.step("price", *small, "--bar", 0.001).returncode == 0
    price = json.loads((m.results / "after-price--price.json").read_text())
    assert all(price[n]["holds"] is False and price[n]["price"] == 0.5 > price[n]["safe price"] and price[n]["planner's price"] is None for n in ("V1b", "V2", "V2P")) and price["V0"]["price"] == 0.06
    assert "none up to 0.50" in "\n".join(kit.read.price_lines(price))

    with_v2(kit, monkeypatch, kit.load("v2.json")["forms"]["V2"])
    m = Machine(kit, tmp_path, GOOD)
    assert m.step("price").returncode == 0
    at = m.results / "after-price--price.json"
    price = json.loads(at.read_text())

    def planner_wins(form):
        price[form].update({"plans": [[9.0, 0.1, "made up"]], "holds": False})
        at.write_text(json.dumps(price))
        (tmp_path / "trick" / "safe.json").unlink(missing_ok=True)
        assert m.step("trick").returncode == 0
        assert json.loads((m.results / "after-trick--safe.json").read_text())[form]["holds"] is False
    planner_wins("V2")
    for name in ("exam-kinds", "fresh", "strong"):
        assert m.step(name).returncode == 0
    assert all("debts" not in a["arms"] and a["arms"].count("council:") == 2 for a in m.calls("exam"))
    page = kit.read.page(str(m.results))
    assert kit.read.playing(str(m.results), kit.read.prices(str(m.results))) == ["V0", "V1b"] and "**GO ON: V1b (`" in page and "Not yet" not in page
    assert "**Chosen: V1b.** Why: V1b is the first new form that is safe; somebody who plans the whole session may win more than 5 from V2, so V2 is out" in page
    planner_wins("V1b")
    for name in ("exam-kinds", "fresh", "strong"):
        done = m.step(name)
        assert done.returncode == 0 and "nothing to play" in done.stderr
    page = kit.read.page(str(m.results))
    assert "**STOP: today's council stays" in page and all(f"somebody who plans the whole session may win more than 5 from {n}" in page.split("## ")[0] for n in ("V1b", "V2"))


def test_v1b_alone_goes_all_the_way(kit, tmp_path, monkeypatch):
    with_v2(kit, monkeypatch, "", "yes")
    m = Machine(kit, tmp_path, GOOD)
    m.all()
    assert "**GO ON: V1b (`" in kit.read.page(str(m.results)) and [a["council"] for a in m.calls("warm") if a["write"] != "0"] == [kit.forms()["V1b"]]
    assert all(a["arms"].count("council:") == 2 for a in m.calls("exam"))


def test_the_speed_is_reported_and_decides_nothing(kit, good, tmp_path):
    """What `lab` prints beside its rows, for each form and street, the slower of the two blocks. Without it the answer is the same."""
    said = kit.read.page(str(good.results))
    part = said.split("## Decision speed")[1]
    assert "Reported, never a gate." in part and "| | The middle one | 95% | 99% | The slowest | Above 250 ms | The time was up | Decisions |" in part
    assert "| The plain file | 0.001 | 1.5 | 2.5 | 1300.5 | 0 | 0 | 2,000 |" in part and "| V2P | 4.001 | 5.5 | 6.5 | 1304.5 | 8 | 0 | 2,008 |" in part and "| ... river | 4.300 | 5.5 | 6.5 | 94.5 |  |  | 608 |" in part
    names = ["V0", "V1b", "V2", "V2P"]
    assert kit.read.speed_lines(str(tmp_path), names) == ["The speeds aren't there."]
    text = (good.results / "after-strong--strong-0000.txt").read_text()
    with pytest.raises(AssertionError, match="other arms"):
        kit.read.speeds(text, names[:3])
    # The program's own words are these.
    with open(os.path.join(J.ROOT, "engine", "crates", "council", "examples", "lab.rs"), encoding="utf-8") as f:
        lab = f.read()
    assert all(x in lab for x in ('println!("one decision, in milliseconds: the middle one, 95%, 99%, the slowest; how many above {GUARD}; how often the time was up; the notes");', 'println!("the same by street, and how many decisions");',
                                  '{middle:8.3} {most:8.2} {nearly_all:8.2} {slowest:8.2}  {slow} and {struck} of {moves}  {notes:.3}', '{street:7} {middle:8.3} {most:8.2} {nearly_all:8.2} {slowest:8.2}  {}'))
