"""The rented job council-1 (docs/research/runs/council/next_version/council_1/): its arithmetic beside the pages' own, its program on stand-ins, its settings, and its reader's rules."""
import csv
import importlib.util
import json
import os
import random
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

TOOL = f"""#!{sys.executable}
import json, os, random, sys
me = os.path.basename(sys.argv[0])
words = sys.argv[1 + (me == "exam"):]
a = dict(zip([x[2:] for x in words[::2]], words[1::2]))
with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "calls.log"), "a") as f:
    f.write(json.dumps([me, a]) + "\\n")
SKILL = json.loads(os.environ.get("SKILL", "{{}}"))
def skill(words, where): return SKILL.get(where, 0.0) if "agree=off" in words else 0.0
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
    first, out = int(a.get("first", 0)), ["table,session,arm,played,priced,moves,changed,illegal\\n"]
    for s in range(first, first + int(a["sessions"])):
        luck = random.Random(s).gauss(0, 100); out.append(f"{{a['table']}},{{s}},plain,{{luck:.3f}},0.000,1000,0,0\\n")
        for i, arm in enumerate(a["arms"].split(",")):
            own = random.Random(f"{{a['table']}} {{s}} {{i}}"); top = 3.0 + skill(arm, a["table"].split(":")[0])
            out.append(f"{{a['table']}},{{s}},{{arm}},{{luck + top + own.gauss(0, 30):.3f}},{{top + own.gauss(0, 10):.3f}},1000,{{20 + 30 * i}},{{os.environ.get('ILLEGAL', 0)}}\\n")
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


GOOD = {"strike": 0.2, "formula": 20.0, "amateur": 6.0, "learned": 8.0, "gut": 60.0, "folk": 12.0, "file": 0.5, "exam formula": 9.0, "exam amateur": 4.0, "exam learned": 5.0}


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
    today, new = (price[n]["words"] for n in ("V0", "V1"))
    assert price["V0"]["price"] == 0.06 and today == kit.forms()["V0"]
    assert price["V1"]["price"] == price["V1"]["safe price"] != 0.06 and new == kit.forms()["V1"].replace("pays=0.06", f"pays={price['V1']['price']:g}")
    letters = {"formula": "TDR", "amateur": "GTD", "learned": "GR", "gut": "GTDR"}
    rooms = {a["table"]: a for a in good.calls("room")}
    assert set(rooms) == set(letters)
    for kind, k in letters.items():
        assert rooms[kind]["arms"].split(",") == [w.replace("kinds=GTDR", f"kinds={k}") for w in (today, new)]
    assert {k: (a["seed"], a["tables"], a["sessions"], a["hands"], a["price"]) for k, a in rooms.items()} == {
        k: (str(1318262 + i), "1316698", "160", "300", "60") for i, k in enumerate(letters)}
    seats = good.calls("seats")
    assert [(a["first"], a["sessions"], a["seed"], a["hands"]) for a in seats] == [("0", "300", "1317850", "300"), ("300", "300", "1317850", "300")]
    assert seats[0]["agent"].split(",") == [f"council:big.bps?tables=k&map=1&{today}", f"council:big.bps?tables=k&map=1&{new}", "blueprint:big.bps?tables=k&map=1"]
    exam = {a["table"]: a for a in good.calls("exam")}
    assert set(exam) == {"formula", "amateur", "learned"} and {(a["seed"], a["sessions"], a["hands"], a["keep"]) for a in exam.values()} == {("1316679", "600", "300", "600")}
    assert {a["arms"] for a in exam.values()} == {",".join(seats[0]["agent"].split(",")[:2])}      # all four kinds of model in both, as the exam seats them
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
    assert sum(r[2:4] != r[4:6] for r in known["councils"]["rows"]) >= 10       # plain, V0 and V1, each played and priced: it sees the new words
    monkeypatch.setattr(kit, "load", lambda n, load=kit.load: {**load(n), "forms": {"V0": "", "V1": "&agree=off"}} if n == "steps.json" else load(n))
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
    assert "**GO ON: V1" in said and "**Chosen: V1.** Does it go on? Yes" in said and "Not yet" not in said
    at, illegal = kit.read.fresh(str(good.results), ["V0", "V1"])
    d = kit.read.by_table(at, "V1", "V0", "priced")
    assert illegal == 0 and all(abs(d[k][0] - GOOD[k]) < 4 * d[k][1] for k in d)
    m, e = kit.read.together(d, kit.read.FIGURE)
    assert m == pytest.approx(sum(d[k][0] for k in kit.read.KINDS) / 8 + d["folk"][0] / 2) and abs(m - 17.75) < 4 * e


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
        assert len(list(csv.DictReader(f))) == 3000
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
        assert kit.read.chosen(at, ["V0", "V1", "V2"]) == ("V2" if ahead >= 1 else "V1") and (who is None or who == "V2" and ahead > 1)


def differences(**means):
    rng = random.Random(5)
    return {k: [rng.gauss(means[k], 55) for _ in range(600)] for k in ("formula", "amateur", "learned")}


def test_the_chance_that_the_exam_sees_it(kit):
    R = kit.read
    n = R.needed(differences(formula=0, amateur=0, learned=0), 0.75)
    assert abs(n - 55 ** 2 / 3 / 0.75 ** 2) < 200
    (sure, passes), (never, _) = (R.chance(differences(formula=x, amateur=x, learned=x), n, 4000) for x in (12.0, 0.0))
    assert sure > 0.99 and passes > 0.9 and never < 0.2
    win, passes = R.chance(differences(formula=30.0, amateur=-9.0, learned=6.0), n, 4000)
    assert win > 0.9 and passes < 0.1       # a clear win together, but the exam refuses who loses at a single kind
    some = differences(formula=4.0, amateur=4.0, learned=4.0)
    assert R.chance(some, 100, 4000)[0] < R.chance(some, n, 4000)[0]
    # Known truth: 2.5 errors asked of each of two tests, and a lead of 3.2 errors is seen in both with a chance of a little over one half.
    sharp = {k: [3.2 * 0.75 + (1 if i % 2 else -1) * 55 for i in range(600)] for k in some}
    monte, m = R.chance(sharp, n, 20000)[0], sum(sum(x) / len(x) for x in sharp.values()) / 3
    assert m == pytest.approx(2.4) and 0.3 < monte < 0.65


def test_a_form_that_the_trick_puts_out_isnt_played_any_further(kit, tmp_path):
    m = Machine(kit, tmp_path, GOOD)
    assert m.step("price").returncode == 0 and m.step("trick").returncode == 0
    said = m.results / "after-trick--safe.json"
    verdict = json.loads(said.read_text())
    assert set(verdict) == {"V0", "V1"} and verdict["V1"]["safe"] is True
    price = json.loads((m.results / "after-price--price.json").read_text())
    price["V1"]["loses"] = [3.0, 0.1]       # a strike that brings far more than the price takes
    for at in (m.results / "after-price--price.json", tmp_path / "price" / "price.json"):
        at.write_text(json.dumps(price))
    (tmp_path / "trick" / "safe.json").unlink()
    assert m.step("trick").returncode == 0 and json.loads(said.read_text())["V1"]["safe"] is False
    for name in ("exam-kinds", "fresh", "strong"):
        done = m.step(name)
        assert done.returncode == 0 and "nothing to play" in done.stderr
    assert not (m.calls("exam") or m.calls("room") or m.calls("lab") or m.calls("seats"))
    page = kit.read.page(str(m.results))
    assert "**STOP: today's council stays" in page and "the best trick on paper may be worth more than 5 against V1" in page.split("## ")[0] and "Not yet" not in page
