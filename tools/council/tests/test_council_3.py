"""The rented job council-3, the council with two files (docs/research/runs/council/next_version/council_3/): what its page refuses, the councils' names, what it costs, its program and its
sums on stand-ins (stand_ins_3.py), its settings, its reader's rules, and which leads buy the exam."""
import argparse
import glob
import importlib.util
import inspect
import io
import json
import os
import re
import subprocess
import sys
import threading
import time
import tokenize

import pytest

from tools.cloud import settings as cloud
from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import steps as S

NEXT = os.path.join(J.ROOT, "docs", "research", "runs", "council", "next_version")
FOLDER = os.path.join(NEXT, "council_3")
PLAY = os.path.join(FOLDER, "kit", "play.py")


def load(name, path, *also):
    """A page's own program, whose neighbours are called ``read`` and ``sums`` in more than one folder."""
    old, at = {k: sys.modules.pop(k, None) for k in ("read", "sums")}, list(sys.path)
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


kit = load("council_3_prepare", os.path.join(FOLDER, "prepare.py"))
read = load("council_3_read", os.path.join(FOLDER, "read.py"))
sums = read.sums

WHOLE = {"passed": "yes", "form": "V", "next council": "credit=5&agree=off&bluffs=agree", "practised with": "TD", "p": "0.2", "lab's c": "0.04", "lab's P": "0.2",
         "file": {"run": "second-file", "file": "practised.bps", "bytes": "16500000000", "sha256": "a" * 64},
         "attackers": {"fcpa6": "+7.5 ± 1.1", "off6": "+10.8 ± 1.1", "trap6": "-0.5 ± 1.1"}}


def page(**other):
    return {**json.loads(json.dumps(WHOLE)), **other}


def words(name):
    return dict(x.split("=", 1) for x in name.split("&"))


def test_the_page_as_it_stands_makes_no_job():
    now = kit.load("lab.json")
    assert set(now) == set(kit.FIELDS)
    if now["passed"] != "yes":
        assert "NOTHING CAN BE MADE YET" in kit.lab()
        with pytest.raises(SystemExit, match="passed"):
            kit.forms(now)


@pytest.mark.parametrize("name, value", [
    ("passed", "no"), ("form", ""), ("form", "S"), ("form", "V and T"), ("next council", "credit=5&clock=1"), ("next council", "credit=5&credit=6"), ("practised with", ""), ("practised with", "GTDR"), ("practised with", "GT"), ("p", ""), ("p", "1.5"),
    ("lab's c", ""), ("lab's c", "-1"), ("lab's c", "0.155"), ("lab's P", ""), ("lab's P", "0.51"), ("attackers", ""), ("attackers", {"fcpa6": "+7.5 ± 1.1"}), ("attackers", {**WHOLE["attackers"], "off6": "10.8"})])
def test_each_empty_or_wrong_field_is_named(name, value):
    assert kit.missing(WHOLE) == []
    wrong = kit.missing(page(**{name: value}))
    assert len(wrong) == 1 and wrong[0].startswith(name)
    with pytest.raises(SystemExit, match="lab.json"):
        kit.forms(page(**{name: value}))


@pytest.mark.parametrize("name, value", [("run", ""), ("file", "a b"), ("file", MC.our_files()["big-tree"]["file"]), ("bytes", "5900000000"), ("bytes", ""), ("sha256", "a" * 63)])
def test_a_file_that_isnt_ours_is_refused(name, value):
    wrong = kit.missing(page(file={**WHOLE["file"], name: value}))
    assert len(wrong) == 1 and wrong[0].startswith("file")


def test_three_tables_stay_honest_with_each_pair():
    assert kit.honest("GTDR") == ["gut"]
    assert kit.honest("TD") == ["formula", "amateur", "gut"] and kit.honest("GR") == ["learned", "folk", "gut"]
    assert all(len(kit.honest(x)) == 3 for x in kit.PAIRS)


def test_what_br6_wins_more():
    assert kit.br6_more((12.0, 0.5)) == pytest.approx((10.34, 0.666), abs=0.001)      # less the 1.66 ± 0.44 that it wins from five of ours


def test_the_councils_names():
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = json.load(f)["options"]
    v = kit.forms(WHOLE, "/x/practised.bps")
    assert list(v) == ["V0", "V2", "V"] and v["V0"] == today
    assert words(v["V2"]) == {**words(today), "credit": "5", "agree": "off", "bluffs": "agree"}
    assert words(v["V"]) == {**words(v["V2"]), "pays": "0.2", "second": "/x/practised.bps", "second-pays": "0.04"}
    t = kit.forms(page(form="T"))
    assert list(t) == ["V0", "T"] and words(t["T"]) == {**words(today), "pays": "0.2", "second": "{file:practised}", "second-pays": "0.04"}
    both = kit.forms(page(form="T and V"))
    assert list(both) == ["V0", "V2", "T", "V"] and both["T"] == t["T"] and words(both["V"]) == {**words(v["V"]), "second": "{file:practised}"}


def test_the_page_says_what_the_plan_costs():
    """The minutes in steps.json are those of README.md's table, and the cap holds for the planned job."""
    x = kit.load("steps.json")
    with open(os.path.join(FOLDER, "README.md"), encoding="utf-8") as f:
        text = f.read()
    for s in x["steps"]:
        row = next(line for line in text.splitlines() if line.startswith(f"| `{s['name']}` |"))
        assert row.split("|")[3:6] == [f" {s['expects']} ", f" {s['limit']} ", f" ${s['expects'] * kit.DOLLARS / 60:.2f} "], s["name"]
        assert 0 < s["expects"] <= s["minutes"] <= s["limit"], s["name"]
    end = kit.A.END
    minutes, more = x["start"] + end + sum(s["expects"] for s in x["steps"]), sum(x["both"].values())
    assert f"| **{minutes}** |" in text and f"together about {minutes} minutes" in kit.price()
    longest = x["start"] + end + sum(s["limit"] for s in x["steps"])
    assert f"it is {minutes + more} minutes and ${(minutes + more) * kit.DOLLARS / 60:.2f}. If every step ran into its limit, it would be {longest} minutes and ${longest * kit.DOLLARS / 60:.2f}." in text
    assert set(x["both"]) <= {s["name"] for s in x["steps"]} and minutes + more < 180 and (minutes + more) * kit.DOLLARS / 60 < kit.CAP == 5
    # The river's two aren't the council's and come last: without the time they don't start. Every other step at its limit still ends before the cap stops the machine, 15 minutes early.
    ours = [s for s in x["steps"] if not s["name"].startswith("river")]
    assert [s["name"] for s in x["steps"][len(ours):]] == ["river-truth", "river-truth-b"]
    assert x["start"] + end + sum(s["limit"] for s in ours) <= kit.CAP / kit.DOLLARS * 60 - 15


def module(name, *where):
    spec = importlib.util.spec_from_file_location(name, os.path.join(J.ROOT, "docs", "research", "runs", *where))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_leads_that_buy_the_exam():
    """The page's table of leads, played through the exam's own simulation: a bit more than the line says yes, a bit less says no."""
    m, look = module("exam_fourth_chances", "exam", "fourth", "chances.py"), module("council_3_look", "council", "next_version", "council_3", "look.py")
    with open(os.path.join(FOLDER, "README.md"), encoding="utf-8") as f:
        text = f.read()
    rows = {"**All three kinds alike**": lambda x: (x, x, x), "The weakest kind, with the two others at +5": lambda x: (5, x, 5), "The weakest kind, with the two others at +8": lambda x: (8, x, 8)}
    for name, leads in rows.items():
        cells = next(line for line in text.splitlines() if line.startswith(f"| {name} |")).split("|")[2:6]
        for cell, (chance, apart) in zip(cells, ((0.5, 42), (0.5, 55), (0.8, 42), (0.8, 55))):
            line, error = float(cell.strip().strip("*")), apart / 1200 ** 0.5
            with m.spread({"weak": apart}):
                low, high = (m.by_kind({k: (x, error) for k, x in zip(("formula", "amateur", "learned"), leads(line + more))}, 1500, m.random.Random(2))[1] for more in (-0.7, 0.7))
            assert low < chance < high, (name, chance, apart, low, high)
    # The short program that plays whole made-up jobs says the same as the exam's reader.
    for leads, apart in (((2.5, 2.5, 2.5), 55), ((8.0, 0.0, 8.0), 42)):
        error = apart / 1200 ** 0.5
        short = look.chance(look.np.array([leads]), error, apart, look.np.random.default_rng(1), 8000)[0]
        with m.spread({"weak": apart}):
            assert short == pytest.approx(m.by_kind({k: (x, error) for k, x in zip(("formula", "amateur", "learned"), leads)}, 3000, m.random.Random(2))[1], abs=0.05)


# --- the job on stand-ins ----------------------------------------------------------------------------------------------

STEPS = ("plain", "price", "trick", "fresh", "strong", "strong-b", "seats", "exam-kinds")
PROGRAMS = ("strike", "warm", "planner", "lone", "account", "gifts", "room", "exam")
SMALL = {"plain": {"deals": 90}, "price": {"sessions": 6, "slots": 4, "deals": 10, "payers": 5, "lone-deals": 20}, "trick": {"gave": 400, "acting": 4, "calling": 4}, "fresh": {"sessions": 90}, "strong": {"sessions": 210, "alone": 2000}, "strong-b": {"sessions": 210, "alone": 2000},
         "seats": {"sessions": 60, "turned": 40}, "exam-kinds": {"sessions": 300}}
PLAYED = {"plain": 90, "fresh": 90, "strong": 210, "strong-b": 210, "alone": 2000, "seats": 60, "turned": 40, "exam": 300}
GOOD = {"strike": 0.05, "formula": 14.0, "amateur": 14.0, "learned": 14.0, "folk": 14.0, "gut": 14.0, "exam formula": 9.0, "exam amateur": 8.0, "exam learned": 9.0, "share": 0.02, "share b": 0.02}

def with_page(monkeypatch, page):
    """What the lab has said, for one test."""
    monkeypatch.setattr(kit, "load", lambda n, load=kit.load: json.loads(json.dumps(page)) if n == "lab.json" else load(n))


class Machine:
    """The job's steps as the runner calls them, on stand-ins."""

    def __init__(self, tmp, skill=(), lab=WHOLE):
        self.tmp, self.skill, self.lab, self.results, self.second = tmp, {**GOOD, **dict(skill)}, lab, tmp / "results", "practised.bps"
        self.steps = kit.steps(lab)
        self.results.mkdir()
        with open(os.path.join(os.path.dirname(__file__), "stand_ins_3.py"), encoding="utf-8") as f:
            text = f.read()
        for p in PROGRAMS:
            (tmp / p).write_text(f"#!{sys.executable}\n{text}")
            (tmp / p).chmod(0o755)
        with open(os.path.join(J.ROOT, "engine", "crates", "council", "examples", "room.rs"), encoding="utf-8") as f:
            self.columns = re.search(r'"(table,tables,seed,session,hands,arm,[^"]*?)\\n"', f.read())[1]

    def step(self, name, *more, run=0, **env):
        s = next(s for s in self.steps if s["name"] == name)
        out = self.tmp / name
        out.mkdir(exist_ok=True)
        fill = {"{kit}/play.py": PLAY, "{out}": str(out), "{results}": str(self.results), "{threads}": "4", "{agent:big-tree-file}": "big.bps?tables=k&map=1", "{agent:second-file}": "second.bps?tables=k2&map=1",
                "{file:practised}": self.second, "plcp:{file:b}?tables={cards:b}": "plcp:b.plcp?tables=kb", "{scratch}/answer.bps": "answer.bps", "python3": sys.executable, **{f"{{program:{p}}}": str(self.tmp / p) for p in PROGRAMS}}
        small = [y for k, v in SMALL.get(name, {}).items() for y in ("--" + k, v)]
        words = [str(x) for x in [*s["runs"][run]["cmd"], *small, *more]]
        done = subprocess.run([fill.get(x, x.replace("{file:practised}", self.second)) for x in words], capture_output=True, text=True, env={**os.environ, "SKILL": json.dumps(self.skill), "COLUMNS_OF_ROOM": self.columns, **env})
        for at, _, files in os.walk(out):
            for f in files:     # as the runner names them in storage
                if not f.endswith(".part"):
                    p = os.path.join(at, f)
                    (self.results / (f"after-{name}--" + os.path.relpath(p, out).replace(os.sep, "--"))).write_bytes(open(p, "rb").read())
        return done

    def br6(self, wins=5.0):
        """BR6's own program isn't a stand-in: its answer's last line is all that is read."""
        (self.results / "after-br6--answer.jsonl").write_text(json.dumps({"value": {"bb_per_100": wins, "std_err": 0.4}}) + "\n")
        done = self.step("br6", "--sessions", 4, run=2)
        assert done.returncode == 0, done.stderr

    def all(self, br6=5.0, steps=STEPS):
        for name in steps:
            done = self.step(name)
            assert done.returncode == 0, done.stderr
            if name == "plain" and br6 is not None:
                self.br6(br6)
        return self

    def calls(self, program):
        return [a for p, a in map(json.loads, (self.tmp / "calls.log").read_text().splitlines()) if p == program]

    def page(self):
        return read.page(str(self.results), self.lab)


@pytest.fixture(autouse=True)
def small(monkeypatch):
    for k, v in PLAYED.items():
        monkeypatch.setitem(read.PLAYED, k, v)


@pytest.fixture(scope="module")
def good(tmp_path_factory):
    return Machine(tmp_path_factory.mktemp("good")).all()


def first(page):
    return page.splitlines()[2]


def test_a_good_form_gets_the_exam(good):
    said = good.page()
    assert first(said).startswith("**THE EXAM IS FOR V**"), said
    price = json.loads((good.results / "after-price--price.json").read_text())["forms"]
    assert list(price) == ["V0", "V2", "V"] and price["V"]["words"] in first(said) and price["V"]["bound"] <= price["V0"]["bound"]
    assert price["V0"]["words"] == kit.forms(WHOLE)["V0"] and price["V2"]["c"] is None
    # In the middle too, and at the upper bound attacker by attacker.
    assert price["V"]["middle"] <= price["V0"]["middle"] and list(price["V"]["by"]) == ["off6", "trap6"] and all(top <= price["V0"]["by"][k][1] for k, (_, top) in price["V"]["by"].items())
    assert len(read.Reader(str(good.results), WHOLE, []).checks) == 0 and said.count("| V | ") >= 10 and "these kinds are honest: formula, amateur, blind kind" in said
    assert "| **135** |" not in said and "Milliseconds a decision among strong strangers" in said


def test_both_forms_and_the_simpler_one_if_they_are_near(tmp_path):
    both = page(form="T and V")
    m = Machine(tmp_path, lab=both).all()
    assert list(json.loads((m.results / "after-price--price.json").read_text())["forms"]) == ["V0", "V2", "T", "V"]
    assert first(m.page()).startswith("**THE EXAM IS FOR T**")          # their leads lie within two errors of each other
    # One that is far ahead goes, if the exam's chance is better there too.
    m.skill.update({"formula V": 30.0, "amateur V": 30.0, "gut V": 30.0, "exam formula T": 4.0, "exam amateur T": 4.0, "exam learned T": 4.0})
    for name in ("fresh", "exam-kinds"):
        for p in (tmp_path / name).iterdir():
            p.unlink()
        assert m.step(name).returncode == 0
    assert first(m.page()).startswith("**THE EXAM IS FOR V**"), m.page()


@pytest.mark.parametrize("skill, why", [
    ({"lone": 0.09}, "one of it alone with weak players and an attacker"), ({"lone": 0.09, "who": "trap6"}, "one of it alone with weak players and an attacker"),
    ({"every hand": -30.0}, "among strong strangers the second file loses at most 0.4"), ({"every hand b": -30.0}, "among players with the outside bot's file the second file loses at most 0.4"),
    ({"formula": 1.5, "amateur": 1.5, "gut": 1.5}, "at the honest kinds at least 3 ahead"), ({"learned": -30.0}, "behind at: learned"), ({"turned": 20.0}, "behind five of it, and one such stranger"),
    ({"ours": -9.0}, "behind alone among five of our plain file"), ({"exam amateur": -12.0}, "the exam would adopt it with a chance of one half or more (0.0")])
def test_one_no_is_enough(good, tmp_path, skill, why):
    """Only the step that hangs on it is played again."""
    m = Machine(tmp_path, skill)
    for p in good.results.iterdir():
        (m.results / p.name).write_bytes(p.read_bytes())
    k = next(iter(skill))
    step = {"lone": "price", "every hand": "strong", "every hand b": "strong-b", "turned": "seats", "ours": "seats"}.get(k, "exam-kinds" if k.startswith("exam") else "fresh")
    if step == "price":         # its prices don't hang on it
        at = m.results / "after-price--price.json"
        got = json.loads(at.read_text())
        at.write_text(json.dumps({**got, "lone": {a: [skill[k] if a == skill.get("who", a) else 0.0, 0.01] for a in sums.ATTACKERS}}))
    else:
        assert m.step(step).returncode == 0
    assert first(m.page()).startswith("**NOBODY, today's bot stays.**") and why in first(m.page()), first(m.page())


def test_no_price_ends_it_early(tmp_path):
    """No pair as safe as today's bot: nothing is played any more, that isn't an error, and the page says so."""
    m = Machine(tmp_path, {"strike": 30.0}).all()
    price = json.loads((m.results / "after-price--price.json").read_text())["forms"]["V"]
    assert not price["holds"] and (price["P"], price["c"]) == (0.5, 0.15)
    assert not any(m.calls(p) for p in ("gifts", "room", "exam"))
    assert first(m.page()).startswith("**NOBODY, today's bot stays.**") and "no pair up to P 0.50 and c 0.15" in first(m.page())


def test_a_trick_puts_a_form_out(tmp_path):
    """What acting weak costs is little, so the trick pays against both. The new form is out where it is worth more than against today's bot, and isn't played any further."""
    m = Machine(tmp_path).all(steps=STEPS[:3])
    at = m.results / "after-trick--safe.json"
    got = json.loads(at.read_text())
    assert set(got) == {"V0", "V"} and got["V0"]["safe"] and got["V"]["bar"] == max(5.0, got["V0"]["bound"])
    at.write_text(json.dumps({**got, "V": {**got["V"], "safe": False, "bound": got["V"]["bar"] + 1}}))
    done = m.step("fresh")
    assert done.returncode == 0 and "nothing to play" in done.stderr and not m.calls("room")
    assert first(m.page()).startswith("**NOBODY, today's bot stays.**") and "the best trick on paper" in first(m.page())


def test_without_br6_the_answer_is_not_yet(tmp_path):
    m = Machine(tmp_path).all(br6=None)
    price = json.loads((m.results / "after-price--price.json").read_text())
    assert not price["br6"] and list(price["alone"]) == list(sums.ATTACKERS)
    enough = price["forms"]["V"]["br6 may win"]
    assert 0 < enough < 100 and first(m.page()).startswith("**NOT YET.**") and f"enough up to a win of {enough:.1f} bb/100" in first(m.page())


def test_br6_counts_as_the_fourth_attacker(good, tmp_path):
    """What it wins more than from ours, and what it is booked more. If it is the worst, c goes up."""
    price = json.loads((good.results / "after-price--price.json").read_text())
    wins, error, _, _ = price["alone"]["br6"]
    assert (100 * wins, 100 * error) == pytest.approx((5.0 - kit.BR6_OURS[0], (0.4 ** 2 + kit.BR6_OURS[1] ** 2) ** 0.5))
    assert kit.br6_more((5.0, 0.4)) == pytest.approx((100 * wins, 100 * error))
    m = Machine(tmp_path).all(br6=25.0, steps=STEPS[:2])
    assert json.loads((m.results / "after-price--price.json").read_text())["forms"]["V"]["c"] > price["forms"]["V"]["c"]


def test_nothing_is_said_before_everything_is_there_and_illegal_moves_come_first(good, tmp_path):
    folder = tmp_path / "results"
    folder.mkdir()
    assert read.page(str(folder), WHOLE).startswith("**NOT YET.** The prices aren't there.")
    for p in good.results.iterdir():
        (folder / p.name).write_bytes(p.read_bytes())
    assert first(read.page(str(folder), WHOLE)).startswith("**THE EXAM IS FOR V**")
    for name, what in (("after-fresh--gut-080.csv", "Fresh weak tables"), ("after-strong--alone.json", "Among strong strangers"), ("after-strong-b--strong-000.csv", "Among players with the outside bot's file"), ("after-seats--turned.json", "Among strong files, other seats"), ("after-exam-kinds--amateur.json", "Would the exam see it?")):
        (folder / name).rename(tmp_path / name)
        assert first(read.page(str(folder), WHOLE)).startswith("**NOT YET.**") and what in first(read.page(str(folder), WHOLE))
        (tmp_path / name).rename(folder / name)
    x = json.loads((folder / "after-seats--ours.json").read_text())
    (folder / "after-seats--ours.json").write_text(json.dumps({**x, "illegal": [0, 1]}))
    assert first(read.page(str(folder), WHOLE)).startswith("**ILLEGAL MOVES: 1.**")


def test_what_the_programs_are_asked(good):
    """The councils at each table, without the kinds of model that know its players, and the strikes on the same deals with the prices low."""
    forms = json.loads((good.results / "after-price--price.json").read_text().replace("FILE2", good.second))["forms"]
    strikes = good.calls("strike")
    assert [("five" in a, a["books"], a["deals"]) for a in strikes[:2]] == [(False, "1", "90"), (True, "1", "90")] and strikes[1]["five"] == "practised.bps"
    councils = {a["council"]: a for a in strikes[2:]}
    assert len(councils) == 4 and len({(a["seed"], a["deals"], a["count"]) for a in councils.values()}) == 1
    assert [a["settings"] for a in strikes] == ["fcpa6,off6,trap6"] * 2 + ["off6,trap6"] * 4
    struck = [sums.options(c) for c in councils if c != "plain"]
    assert all((x["pays"], x["credit"], x.get("second-pays", "0.01")) == ("0.06", "7.5", "0.01") for x in struck)
    notes = {("second" in sums.options(c)): a["notes"] for c, a in councils.items() if c != "plain"}
    assert len(set(notes.values())) == 2           # a player may be explained by the second file too, so its form has notes of its own
    kinds = {a["table"]: [sums.options(x).get("kinds") for x in a["arms"].split(",")] for a in good.calls("room") if a["table"] != "files"}
    assert kinds == {"formula": ["TDR"] * 2, "amateur": ["GTD"] * 2, "learned": ["GR"] * 2, "folk": ["GTDR"] * 2, "gut": ["GTDR"] * 2}
    assert all(a["price"] == "60" for a in good.calls("room")) and [a["first"] for a in good.calls("room") if a["table"] == "gut"] == ["0", "80"]
    arms = {a["table"]: a["arms"].split(",") for a in good.calls("exam") if a["arms"].startswith("council:")}
    assert arms["strong:blueprint:second.bps?tables=k2&map=1"] == [f"council:big.bps?tables=k&map=1&{forms[n]['words']}" for n in ("V0", "V")] == arms["formula"] == arms["lone:blueprint:second.bps?tables=k2&map=1"]
    alone = {a["table"]: a["arms"].split(",") for a in good.calls("exam") if a["arms"].startswith("blueprint:")}
    assert alone == dict.fromkeys(("strong:blueprint:second.bps?tables=k2&map=1", "strong:plcp:b.plcp?tables=kb"), ["blueprint:big.bps?tables=k&map=1", "blueprint:practised.bps?tables=k&map=1"])
    assert [a["five"] for a in good.calls("room") if a["table"] == "files" and a["first"] == "0"] == ["second.bps?tables=k2&map=1", "plcp:b.plcp?tables=kb"]
    plays = next(a for a in good.calls("planner") if a["who"].startswith("plays:"))
    assert (plays["who"], plays["five"]) == ("plays:answer.bps?tables=k&map=1", "practised.bps?tables=k&map=1")


def test_nothing_dear_is_paid_after_a_failed_first_step(tmp_path):
    m = Machine(tmp_path)
    assert m.step("br6").returncode != 0         # its first command, before BR6 learns anything
    assert kit.load("steps.json")["steps"][1]["runs"][0]["cmd"][2] == "ready"
    assert m.step("plain").returncode == 0 and m.step("br6").returncode == 0


def test_what_is_there_isnt_played_again(good, tmp_path):
    m = Machine(tmp_path)
    for p in good.results.iterdir():
        (m.results / p.name).write_bytes(p.read_bytes())
        step, _, name = p.name.removeprefix("after-").partition("--")
        if step in ("fresh", "price"):
            at = tmp_path / step / name.replace("--", "/")
            at.parent.mkdir(parents=True, exist_ok=True)
            at.write_bytes(p.read_bytes())
    (tmp_path / "fresh" / "gut-080.csv").unlink()
    assert m.step("fresh").returncode == 0 and [(a["table"], a["first"]) for a in m.calls("room")] == [("gut", "80")]
    assert m.step("price").returncode == 0 and not m.calls("warm") and not m.calls("planner")


def test_the_second_file_may_lie_elsewhere_on_the_next_machine(tmp_path):
    """The first machine is stopped after the trick. The next one has its files in another folder, and goes on with the same prices. Other words, or another order, it refuses."""
    m = Machine(tmp_path).all(steps=STEPS[:3])
    m.second = "elsewhere/practised.bps"
    done = m.step("fresh")
    assert done.returncode == 0, done.stderr
    price = json.loads((m.results / "after-price--price.json").read_text())["forms"]["V"]
    arms = m.calls("room")[0]["arms"].split(",")
    assert sums.options(price["words"])["second"] == "FILE2" and sums.options(arms[1])["second"] == m.second
    assert sums.options(arms[1])["pays"] == f"{price['P']:g}" and sums.options(arms[1])["second-pays"] == f"{price['c']:g}"
    m.steps = kit.steps(page(**{"next council": "credit=6&agree=off&bluffs=agree"}))
    done = m.step("seats")
    assert done.returncode != 0 and "the prices belong to other forms" in done.stderr


def test_no_half_finished_folder_travels_through_the_bucket(good):
    """What a step only needs until it ends is put elsewhere: a second machine would get it back, and the owner would download it."""
    kept = {p.name for p in good.results.iterdir()}
    assert {x for x in kept if x.startswith("after-plain--")} == {"after-plain--books.json"} and {x for x in kept if x.startswith("after-br6--")} == {"after-br6--answer.jsonl", "after-br6--booked.json"}
    assert not [x for x in kept if ".part" in x]


def test_one_program_for_every_two_threads_at_the_most():
    """Each holds several GB of its own: five at once were too many for a free container, and so were three."""
    play = load("council_3_play", PLAY)
    p, lock, now, most, shares = play.Play(argparse.Namespace(file="", out="", form=[], threads=4)), threading.Lock(), [0], [0], []

    def job(share):
        with lock:
            now[0] += 1
            most[0] = max(most[0], now[0])
            shares.append(share)
        time.sleep(0.02)
        with lock:
            now[0] -= 1
    p.together([job] * 5, 8)
    assert most == [2] and shares == [2] * 5
    p.a.threads = 1
    p.together([job])
    assert shares[5:] == [1]
    p.a.threads = 64
    p.together([job] * 5, 4)
    assert most == [5] and shares[6:] == [16] * 5


# --- its arithmetic ----------------------------------------------------------------------------------------------------

def test_the_sums_that_are_council_2s_are_the_same_word_for_word():
    old = load("council_2_sums", os.path.join(NEXT, "council_2", "kit", "sums.py"))
    for name in ("options", "with_words", "error", "fig", "councils", "opened", "slots", "deals", "gain"):
        assert inspect.getsource(getattr(sums, name)) == inspect.getsource(getattr(old, name)), name


def test_the_strikes_are_the_labs(good):
    """docs/research/runs/council/two_files/read.py counts them for the lab: the same rows give the same four numbers."""
    lab = load("two_files_read", os.path.join(J.ROOT, "docs", "research", "runs", "council", "two_files", "read.py"))
    assert lab
    told = sums.councils(str(good.results / "after-price--odds-V.txt"), 0.06)
    got = sums.strikes(str(good.tmp / "price" / "strikes"), "V", told, 4)
    assert list(got) == ["off6", "trap6"]
    wins, error, books, doubt = got["off6"]
    assert wins == pytest.approx(0.25, abs=0.1) and 0 < error < 0.1 and books == pytest.approx(0.01, abs=1e-6) and doubt == pytest.approx(0.002 * 2 ** 0.5 / 4 ** 0.5, rel=0.3)


def test_an_account_is_spent_in_the_best_way():
    # Open hands cost 0.3 and win 0.5, those of the second file cost 0.03 and win 0.1: with much time the cheap ones are the better buy, with little time the dear ones.
    council, alone = (True, 0.3, 3.0), (0.1, (0.1, 0.0))
    assert sums.bought(council, 1000, (0.5, 0.0), alone) == pytest.approx((10.0, 0, 100))
    assert sums.bought(council, 10, (0.5, 0.0), alone) == pytest.approx((5.0, 10, 0))
    best = max((n * 0.5 + m * 0.1, n, m) for n in range(41) for m in range(41 - n) if n * 0.3 + m * 0.03 <= 3.0 + 1e-9)
    assert sums.bought(council, 40, (0.5, 0.0), alone) == pytest.approx(best)
    assert sums.bought((False, 0.3, 3.0), 40, (0.5, 0.0), alone) == (0.0, 0, 0) == sums.bought((True, 0.3, -1.0), 40, (0.5, 0.0))
    assert sums.bought(council, 40, (0.5, 0.0)) == (5.0, 10, 0) and sums.bought(council, 40, (0.5, 0.0), None, 1.5) == (2.5, 5, 0)


# --- the job itself ----------------------------------------------------------------------------------------------------

def test_the_known_reading_holds_every_form_there_can_be(monkeypatch):
    known = kit.load("known.json")["councils"]
    councils = kit.named(("T", "V"), kit.load("lab.json")["next council"], "FILE2", "0.1", "0.05")
    assert known["forms"] == {n: kit.unpriced(w) for n, w in councils.items()} and len(known["sessions"]) == 30
    names = ["plain", *councils]
    assert all(sum(x[a] != x[b] for x in known["sessions"]) >= 15 for i, a in enumerate(names) for b in names[:i])       # it sees that each of them is another council
    assert len(kit.rows(kit.forms(page(form="T")))[0]) == 3 * 3 and len(kit.rows(kit.forms(page(form="T and V")))[0]) == 3 * 5
    with pytest.raises(SystemExit, match="other words"):
        kit.rows(kit.forms(page(**{"next council": "credit=6&agree=off&bluffs=agree"})))


def test_the_page_makes_a_whole_job(monkeypatch):
    with pytest.raises(SystemExit, match="lab.json"):
        kit.config()
    with_page(monkeypatch, WHOLE)
    cfg = kit.config()
    assert cfg["name"] == "council-3" and cfg["fetched"] == ["b"] and set(cfg["files"]) == {"big-tree", "second", "practised"}
    assert cfg["files"]["practised"] == {"file": "practised.bps", "bytes": 16500000000, "sha256": "a" * 64, "cards": "k200", "read": MC.READ}
    assert "second-file:practised.bps" in kit.A.reuse(cfg)
    text = json.dumps(cfg["steps"])
    assert "FORMS" not in text and '"WON"' not in text and text.count("--form") == 3 * 8 and "--won" in text and "fcpa6=+7.5\\u00b11.1" in text
    assert [s["name"] for s in cfg["steps"] if "b" in S.wants(s)] == ["strong-b", "river-truth-b"] and cfg["steps"][-1]["name"] == "river-truth-b"
    assert not S.sealed(text)


def test_the_seeds_are_the_plans(monkeypatch):
    with_page(monkeypatch, WHOLE)
    text = json.dumps([s for s in kit.config()["steps"] if not s["name"].startswith("river")]) + open(PLAY, encoding="utf-8").read()
    with open(os.path.join(J.ROOT, "docs", "research", "seeds.json"), encoding="utf-8") as f:
        ours = next(x["seeds"] for x in json.load(f)["allocations"] if x["name"] == "council-3")
    numbers = {int(n) for n in re.findall(r"\b131\d{4}\b", text)}
    assert ours == [1318741, 1318770] and {n for n in numbers if ours[0] <= n <= ours[1]} == {*range(1318741, 1318754), 1318757, 1318770}
    assert numbers - set(range(ours[0], ours[1] + 1)) == {1316627, 1316674, 1316676, 1316678, 1316682, 1316685, 1317853}


def test_the_settings_are_whole(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="lab.json"):
        kit.settings(str(tmp_path))
    with_page(monkeypatch, WHOLE)
    (tmp_path / kit.A.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s@p.iam.gserviceaccount.com\nRUN_NAME=old\n")
    assert kit.settings(str(tmp_path)) == "ready: plain, br6, price, trick, fresh, strong, strong-b, seats, exam-kinds, river-truth, river-truth-b"
    got = kit.A.env(str(tmp_path / kit.A.SETTINGS))
    assert (got["PROJECT"], got["RUN_NAME"], got["TRAINER_PYTHON_MODULE"]) == ("p", "council-3", "tools.exam.steps") and kit.A.SETTINGS == "cloud-council-3.env"
    s = cloud.load(str(tmp_path / kit.A.SETTINGS), environ={}, require_file=True)
    assert s.BUDGET_USD == 5 and s.DELETE_WHEN_FINISHED and s.DISK_SIZE_GB == 160


def test_the_result_names_each_step_and_the_rivers_never_hides_the_councils(good, monkeypatch):
    with_page(monkeypatch, WHOLE)
    monkeypatch.setattr(kit, "module", lambda name, path: read)
    assert "**THE EXAM IS FOR V**" in kit.result(str(good.results)) and "- **river-truth-b:** not reached yet" in kit.result(str(good.results))
    monkeypatch.setattr(kit.river, "page", lambda folder: 1 / 0)
    assert "**THE EXAM IS FOR V**" in kit.result(str(good.results)) and "THE RIVER'S RESULTS COULDN'T BE READ" in kit.result(str(good.results))


def test_what_the_exam_sees_among_strong_files():
    """Its four strong tables: our own file, two strangers of our own making, the outside bot. The page's sentence, the reader's weights and the exam's own pool say the same."""
    r = module("exam_fourth_chances_too", "exam", "fourth", "chances.py").row()
    assert r["pool"] == ["big-tree", *r["strangers"]] and r["strangers"] == ["stranger", "second", "bot"] and sum(read.POOL.values()) == 3 and list(read.POOL) == list(read.STRANGERS)
    with open(os.path.join(FOLDER, "README.md"), encoding="utf-8") as f:
        assert "so it is twice `strong` and once `strong-b`, over four" in f.read()
    assert read.pooled({"strong": (-0.4, 0.1), "strong-b": (-0.8, 0.2)}) == pytest.approx((-0.4, 0.2 * 2 ** 0.5 / 4))


def test_a_wide_bound_alone_is_no_easy_bar(tmp_path):
    """Two forms with the same upper bounds, one of them worth more in the middle: that one is held to the middle. BR6's room is worked out by the same bars."""
    play = load("council_3_play_bars", PLAY)
    p, asked = play.Play(argparse.Namespace(file="", out="", form=[], threads=1, br6_ours="+1.66±0.44")), []

    def account(folder, credit, opens, seconds, *ask):
        asked.append(ask)
        its = 100 * seconds["br6"][0]
        return {"at": [{"middle": its, "bound": its + 2, "by": [{"middle": its, "bound": its + 2}, {"middle": its - 1, "bound": its + 1}]}]}
    p.account = account
    alone, pair = {"fcpa6": (0.1, 0.01, 0.0, 0.0)}, {"P": 0.1, "c": 0.05}
    assert p.room_for_br6("", 7.5, {}, alone, pair, [(8.0, 30.0), (8.0, 30.0)]) == pytest.approx(8.0, abs=0.5)          # the middle stops it
    assert p.room_for_br6("", 7.5, {}, alone, pair, [(50.0, 30.0), (50.0, 11.0)]) == pytest.approx(10.0, abs=0.5)       # the second attacker's own bound
    assert set(asked) == {("--at", "0.1:0.05")}


def only_new_pythons(text):
    """The lines that Python 3.11 can't read and 3.12 can: inside the braces of an f-string, its own quotes again or a backslash."""
    compile(text, "a kit", "exec")          # Python 3.11 itself stops here
    if sys.version_info < (3, 12):
        return []
    open_ones, bad = [], []
    for x in tokenize.generate_tokens(io.StringIO(text).readline):
        if x.type in (tokenize.STRING, tokenize.FSTRING_START):
            quote = re.sub("^[a-zA-Z]*", "", x.string)
            quote = quote[:3] if quote[:3] in ('"""', "'''") else quote[:1]
            if open_ones and (quote in open_ones or x.type == tokenize.STRING and "\\" in x.string):
                bad.append(x.start[0])
            if x.type == tokenize.FSTRING_START:
                open_ones.append(quote)
        elif x.type == tokenize.FSTRING_END:
            open_ones.pop()
    return bad


def test_every_program_of_the_job_and_its_reader_runs_on_the_rented_machine_s_python():
    """Python 3.11. The fourth dry run's reader broke on one line of the exam's kits."""
    assert only_new_pythons("x = 1\nf'{x} {\"a\"}' + f'{x}'\n") == []
    if sys.version_info >= (3, 12):
        assert only_new_pythons("x = {}\nf\"{x[\"a\"]}\"\n") == [2]
        assert only_new_pythons("x = []\nf\"{'\\n'.join(x)}\"\n") == [2]
    exams, tools = os.path.join(J.ROOT, "docs", "research", "runs", "exam"), os.path.join(J.ROOT, "tools")
    ours = [y for x in (FOLDER, os.path.join(FOLDER, "kit"), os.path.join(exams, "*"), os.path.join(exams, "*", "kit"), os.path.join(tools, "exam"), os.path.join(tools, "council"), os.path.join(tools, "cloud")) for y in glob.glob(os.path.join(x, "*.py"))]
    assert len(ours) > 30
    for path in ours:
        with open(path, encoding="utf-8") as f:
            assert only_new_pythons(f.read()) == [], path
