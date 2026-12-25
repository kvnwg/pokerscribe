"""The rented job council-1 (docs/research/runs/council/next_version/council_1/): its arithmetic beside the pages' own, its program on stand-ins, its settings, and its reader's rules."""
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

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "council", "next_version", "council_1")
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


@pytest.fixture(scope="module")
def kit():
    return load("council_1_prepare", os.path.join(FOLDER, "prepare.py"))


@pytest.fixture(scope="module")
def cfg(kit):
    return json.loads(json.dumps(kit.config()))


@pytest.fixture(scope="module")
def pages():
    return load("room_safety_read", os.path.join(COUNCIL, "room_safety", "read.py"), COUNCIL)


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
def skill(words, where): return SKILL.get(where, 0.0) + ("bluffs=agree" in words) * SKILL.get(("exam" if "exam" in where else "") + "between", 0.0) * (where != "strike") if "agree=off" in words else 0.0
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
PROGRAMS = ("warm", "strike", "gifts", "room", "lab", "seats", "exam")


class Machine:
    """The job's steps as the runner calls them, on stand-ins."""

    def __init__(self, kit, tmp, skill):
        self.kit, self.tmp, self.skill, self.results = kit, tmp, skill, tmp / "results"
        self.results.mkdir()
        for p in PROGRAMS:
            (tmp / p).write_text(TOOL)
            (tmp / p).chmod(0o755)

    def step(self, name, *more, **env):
        s = next(s for s in self.kit.steps() if s["name"] == name)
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


GOOD = {"strike": 0.2, "formula": 20.0, "amateur": 6.0, "learned": 8.0, "gut": 60.0, "folk": 12.0, "file": 0.5, "exam formula": 9.0, "exam amateur": 4.0, "exam learned": 5.0, "between": -8.0, "exambetween": 0.0}       # `between`: what V1b wins more than V1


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
        (folder / "strikes" / f.name.replace("V1_", "nobluff_").replace("V0_", "today_")).write_bytes(f.read_bytes())
    (folder / "odds_small1.txt").write_bytes((good.tmp / "price" / "odds-GTDR.txt").read_bytes())
    P.PAYS = 0.06
    told, (base, behind) = P.councils(folder / "odds_small1.txt"), pages.plain(folder)
    for n, who in (("V0", "today"), ("V1", "nobluff")):
        both = [pages.loses(folder, who, a, told, base, behind)[:2] for a in pages.ATTACKERS]
        assert both == [pytest.approx(price[n]["attackers"][a]["loses"], abs=1e-9) for a in sums.ATTACKERS]
        worst = max(both, key=lambda x: x[0] + 2 * x[1])
        assert price[n]["loses"] == pytest.approx(worst) and price[n]["safe price"] == pages.safe_price(*worst)
    P.PAYS = price["V1"]["price"]
    for f in (good.tmp / "trick").iterdir():
        (folder / "paper" / f.name.replace("odds-V1-calls", "odds_calls-nobluff").replace("chips-V1", "chips_calls-nobluff")).write_bytes(f.read_bytes())
    loss, want = tuple(price["V1"]["loses"]), []
    truly = P.gave(folder / "paper" / "gave.csv")
    for who, sessions in truly.items():
        told = P.councils(folder / "paper" / f"odds-V1-{who}.txt")
        for hands in (3, 5, 10, 20):
            every = [c for (_, h), x in told.items() if h == hands for c in x]
            want.append(P.over_a_session(*loss, [sum(x[:hands]) for x in sessions], every, hands)[:2])
    want += [x[0] for x in pages.called(folder, "calls-nobluff", loss, P.PAYS).values()]
    got = kit.read.tricks(str(good.results), price["V1"], "V1")
    assert [x[:2] for x in got] == [pytest.approx(x) for x in want] and len(got) == 19


@pytest.mark.parametrize("loss, price", [((0.502, 0.107), 0.15), ((0.918, 0.125), 0.24), ((0.301, 0.020), 0.07), ((0.30, 0.0), 0.06), ((-0.4, 0.1), 0.01)])
def test_the_rule_of_the_price(kit, loss, price):
    assert kit.read.sums.safe_price(loss) == price


# --- the program on the machine ----------------------------------------------------------------------------------------

def test_the_price_of_the_first_step_is_what_the_later_ones_play(kit, good):
    price = json.loads((good.results / "after-price--price.json").read_text())
    today, new, between = (price[n]["words"] for n in ("V0", "V1", "V1b"))
    assert between == kit.forms()["V1b"].replace("pays=0.06", f"pays={price['V1b']['price']:g}") and price["V1b"]["price"] == price["V1b"]["safe price"]
    assert price["V0"]["price"] == 0.06 and today == kit.forms()["V0"]
    assert price["V1"]["price"] == price["V1"]["safe price"] != 0.06 and new == kit.forms()["V1"].replace("pays=0.06", f"pays={price['V1']['price']:g}")
    letters = {"formula": "TDR", "amateur": "GTD", "learned": "GR", "gut": "GTDR"}
    rooms = {a["table"]: a for a in good.calls("room")}
    assert set(rooms) == set(letters)
    for kind, k in letters.items():
        assert rooms[kind]["arms"].split(",") == [w.replace("kinds=GTDR", f"kinds={k}") for w in (today, new, between)]
    assert {k: (a["seed"], a["tables"], a["sessions"], a["hands"], a["price"]) for k, a in rooms.items()} == {
        k: (str(1318262 + i), "1316698", "160", "300", "60") for i, k in enumerate(letters)}
    seats = good.calls("seats")
    assert [(a["first"], a["sessions"], a["seed"], a["hands"]) for a in seats] == [("0", "300", "1317850", "300"), ("300", "300", "1317850", "300")]
    assert seats[0]["agent"].split(",") == [f"council:big.bps?tables=k&map=1&{today}", f"council:big.bps?tables=k&map=1&{new}", f"council:big.bps?tables=k&map=1&{between}", "blueprint:big.bps?tables=k&map=1"]
    exam = {a["table"]: a for a in good.calls("exam")}
    assert set(exam) == {"formula", "amateur", "learned"} and {(a["seed"], a["sessions"], a["hands"], a["keep"]) for a in exam.values()} == {("1316679", "600", "300", "600")}
    assert {a["arms"] for a in exam.values()} == {",".join(seats[0]["agent"].split(",")[:3])}      # all four kinds of model in both, as the exam seats them
    lab = good.calls("lab")
    assert [(a["first"], a["sessions"], a["seed"], a["table"]) for a in lab] == [("0", "1000", "1318259", "file:second.bps?tables=k&map=1"), ("1000", "1000", "1318259", "file:second.bps?tables=k&map=1")]


def test_the_strikes_are_step_ones_of_the_page(kit, good):
    warm, strikes = good.calls("warm")[0], good.calls("strike")
    assert (warm["council"], warm["weak"], warm["seed"], warm["hands"]) == (kit.forms()["V1"], "small:1", "1318256", "5,10,20,40")        # the new form's notes, as in room_safety/step1.sh
    assert strikes[0]["council"] == "plain" and int(strikes[0]["count"]) * int(strikes[0]["deals"]) == 12000
    assert {a["council"] for a in strikes[1:]} == set(kit.forms().values())
    assert {(a["seed"], a["deals"], a["count"], a["settings"]) for a in strikes[1:]} == {("1318257", "300", "16", "fcpa6,trap6")}
    gave = good.calls("gifts")[0]
    assert (gave["sessions"], gave["seed"], gave["hands"], gave["who"]) == ("4000", "1318266", "20", "limps:1,small:1,small:3,gives:6")
    assert {a["council"] for a in good.calls("warm")[1:]} == {x["words"] for x in json.loads((good.results / "after-price--price.json").read_text()).values()}


def test_what_is_there_isnt_played_again(kit, tmp_path):
    m = Machine(kit, tmp_path, GOOD)
    small = {"price": ("--sessions", 20, "--deals", 20, "--plain", 16), "trick": ("--gave", 5, "--acting", 5, "--calling", 5, "--bar", 1000), "exam-kinds": ("--sessions", 4), "fresh": ("--sessions", 4, "--tables", 4), "strong": ("--sessions", 4)}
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
    assert m.step("price", "--sessions", 20, "--deals", 20, "--plain", 16).returncode == 0
    (tmp_path / "room").write_text(f"#!{sys.executable}\nimport sys\nsys.exit('broken')\n")
    done = m.step("fresh", "--sessions", 4, "--tables", 4)
    assert done.returncode != 0 and "broken" in done.stderr and not [x for x in m.results.iterdir() if "fresh" in x.name]


# --- the settings ------------------------------------------------------------------------------------------------------

def test_the_file_is_our_best_bots_and_v0_is_today(kit, cfg):
    f = MC.our_files()["big-tree"]
    assert {k: cfg["files"]["big-tree"][k] for k in ("file", "bytes", "sha256")} == {k: f[k] for k in ("file", "bytes", "sha256")} and set(cfg["files"]) == {"big-tree", "second"}
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as x:
        today = json.load(x)["options"]
    assert kit.forms()["V0"] == today and all(w.startswith(today + "&agree=off") for n, w in kit.forms().items() if n != "V0")
    assert MC.council_on(MC.FILE % "big-tree", today).removeprefix("council:") == cfg["agents"]["big-tree-file"] + "&" + today
    assert all(s["on"] == "yes" for s in cfg["steps"]) and cfg["name"] == "council-1" and not cfg["fetched"]


def test_the_known_reading_belongs_to_these_forms(kit, monkeypatch):
    known = kit.load("known.json")
    assert [k.get("differ", 0) for k in kit.steps()[0]["known"]] == [0, 2]       # another processor may round one close decision the other way
    assert known["councils"]["forms"] == kit.forms() and len(known["councils"]["rows"]) == 20 and len(known["people"]["rows"]) == 20
    rows = known["councils"]["rows"]        # the plain file, V0, V1 and V1b, each played and priced: it sees every new word
    assert all(len(r) == 8 for r in rows) and sum(r[2:4] != r[4:6] for r in rows) >= 10 and sum(r[2:4] != r[6:8] for r in rows) >= 10 and sum(r[4:6] != r[6:8] for r in rows) >= 5
    monkeypatch.setattr(kit, "load", lambda n, load=kit.load: {**load(n), "forms": {"V0": "", "V1": "&agree=off", "V1b": "&agree=off&bluffs=agree"}} if n == "steps.json" else load(n))
    with pytest.raises(SystemExit, match="other forms"):
        kit.config()


def test_the_settings_are_whole(kit, tmp_path):
    (tmp_path / kit.A.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s@p.iam.gserviceaccount.com\nRUN_NAME=old\n")
    assert kit.settings(str(tmp_path)) == "ready: price, trick, exam-kinds, fresh, strong"
    got = kit.A.env(str(tmp_path / kit.A.SETTINGS))
    assert (got["PROJECT"], got["RUN_NAME"], got["TRAINER_PYTHON_MODULE"]) == ("p", "council-1", "tools.exam.steps") and kit.A.SETTINGS == "cloud-council-1.env"
    assert got["TRAINER_FILES"].split(",").count("docs/research/runs/council/next_version/council_1/kit") == 1
    s = cloud.load(str(tmp_path / kit.A.SETTINGS), environ={}, require_file=True)
    assert s.BUDGET_USD == 4 and s.DELETE_WHEN_FINISHED
    cost, cap = (float(x.split()[0].rstrip(",")) for x in kit.price().rsplit("$", 2)[1:])
    assert cost < cap == 4
    steps = kit.steps()
    assert all(0 < s["expects"] <= s["minutes"] <= s["limit"] for s in steps)
    # Even if every step runs into its limit, the cap ends the machine later.
    assert kit.A.START + sum(s["limit"] for s in steps) + kit.A.END <= cap / kit.A.PRICE * 60 - 15


def test_the_seeds_are_the_plans(cfg):
    text = json.dumps(cfg["steps"]) + open(PLAY, encoding="utf-8").read()
    with open(os.path.join(J.ROOT, "docs", "research", "seeds.json"), encoding="utf-8") as f:
        ours = next(x["seeds"] for x in json.load(f)["allocations"] if x["name"] == "council-next-version")
    assert not S.sealed(text)
    assert "--bar" not in json.dumps(cfg["steps"])
    numbers = {int(n) for n in __import__("re").findall(r"\b131\d{4}\b", text)}
    assert {n for n in numbers if ours[0] <= n <= ours[1]} == {*range(1318256, 1318260), *range(1318262, 1318267), 1318270}
    assert numbers - set(range(ours[0], ours[1] + 1)) == {1316627, 1316679, 1316698, 1317844, 1317850}


# --- the reader ------------------------------------------------------------------------------------------------------------

def test_a_good_form_goes_on(kit, good):
    said = kit.result(str(good.results))
    assert "**GO ON: V1" in said and "**Chosen: V1.** Why: V1 is the first new form that is safe; V1b's figure is " in said and "Does it go on? Yes" in said and "The exam would see it" in said and "Not yet" not in said
    at, illegal = kit.read.fresh(str(good.results), ["V0", "V1", "V1b"])
    d = kit.read.by_table(at, "V1", "V0", "priced")
    assert illegal == 0 and all(abs(d[k][0] - GOOD[k]) < 4 * d[k][1] for k in d)
    m, e = kit.read.together(d, kit.read.FIGURE)
    assert m == pytest.approx(sum(d[k][0] for k in kit.read.KINDS) / 8 + d["folk"][0] / 2) and abs(m - 17.75) < 4 * e


def test_every_place_is_in_bb_per_100(kit, good):
    """`room` writes the big blinds of a session of 300 hands: read as they stand, the four kinds would count three times as much as planned beside the real people."""
    assert "played_1" in header("room") and "priced_1" in header("room") and "_1" not in header("lab")
    assert kit.read.per_100({"hands": "300", "played": "60", "played_1": "6"}, "played") == 20 and kit.read.per_100({"hands": "300", "played": "20", "played_early": "6"}, "played") == 20
    at, _ = kit.read.fresh(str(good.results), ["V0", "V1", "V1b"])
    with open(good.results / "after-fresh--formula.csv", newline="", encoding="utf-8") as f:
        first = [r for r in csv.DictReader(f) if r["session"] == "0"]
    assert at["formula"]["V0"][0]["priced"] == pytest.approx(float(first[1]["priced"]) / 3) and at["formula"]["V0"][0]["played"] == pytest.approx((float(first[1]["played"]) - float(first[0]["played"])) / 3)


@pytest.mark.parametrize("skill, why", [
    ({**GOOD, "formula": 3.0, "gut": 3.0, "folk": 0.0}, "and 2.5 are asked"),
    ({**GOOD, "amateur": -9.0}, "behind today's council by 2.5 errors or more at: amateur"),
    ({**GOOD, "file": -20.0}, "doesn't hold among strong strangers")])
def test_what_stops_it(kit, tmp_path, skill, why):
    m = Machine(kit, tmp_path, skill)
    m.all()
    said = kit.read.page(str(m.results))
    assert "**STOP: today's council stays" in said and why in said.split("## ")[0]


def test_nothing_is_said_before_everything_is_there_and_illegal_moves_come_first(kit, tmp_path):
    m = Machine(kit, tmp_path, GOOD)
    assert "Nothing to read yet" in kit.read.page(str(m.results))
    m.all()
    (m.results / "after-fresh--gut.csv").unlink()
    said = kit.read.page(str(m.results))
    assert "**No answer yet.** Missing: Fresh weak tables" in said and "Chosen" not in said
    with open(m.results / "after-strong--strong-0000.csv", newline="") as f:
        assert len(list(csv.DictReader(f))) == 4000
    (tmp_path / "fresh" / "gut.csv").unlink()
    assert m.step("fresh", ILLEGAL="1").returncode == 0
    assert "ILLEGAL MOVES" in kit.read.page(str(m.results)).splitlines()[2]


def test_the_first_lines_name_the_known_sessions_that_differ(kit, tmp_path):
    for name, same, other in (("people", True, []), ("councils", True, [3, 17])):
        (tmp_path / f"after-price-known-{name}.json").write_text(json.dumps({"same": same, "different": other, "rows": [[0.0]] * 20}))
    said = kit.result(str(tmp_path)).split("# council-1: the next")[0]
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
    assert set(verdict) == {"V0", "V1", "V1b"} and verdict["V1"]["safe"] is verdict["V1b"]["safe"] is True
    price = json.loads((m.results / "after-price--price.json").read_text())
    def strikes_bring(form, x):       # far more than its price takes
        price[form]["loses"] = x
        for at in (m.results / "after-price--price.json", tmp_path / "price" / "price.json"):
            at.write_text(json.dumps(price))
        (tmp_path / "trick" / "safe.json").unlink()
        assert m.step("trick").returncode == 0 and json.loads(said.read_text())[form]["safe"] is False
    strikes_bring("V1b", [3.0, 0.1])
    assert m.step("exam-kinds", "--sessions", 4).returncode == 0 and all("bluffs=agree" not in a["arms"] and a["arms"].count("council:") == 2 for a in m.calls("exam"))     # V1 goes on alone
    strikes_bring("V1", [3.0, 0.1])
    n = len(m.calls("exam"))
    for name in ("exam-kinds", "fresh", "strong"):
        done = m.step(name)
        assert done.returncode == 0 and "nothing to play" in done.stderr
    assert len(m.calls("exam")) == n and not (m.calls("room") or m.calls("lab") or m.calls("seats"))
    page = kit.read.page(str(m.results))
    assert "**STOP: today's council stays" in page and "the best trick on paper may be worth more than 5 against V1; the best trick on paper may be worth more than 5 against V1b" in page.split("## ")[0] and "Not yet" not in page
