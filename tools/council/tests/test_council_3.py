"""The plan of the rented job council-3, the council with two files (docs/research/runs/council/next_version/council_3/): what its page refuses, the councils' names, the price that BR6 asks for."""
import importlib.util
import json
import os

import pytest

from tools.exam import job as J

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "council", "next_version", "council_3")
spec = importlib.util.spec_from_file_location("council_3_prepare", os.path.join(FOLDER, "prepare.py"))
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)

WHOLE = {"passed": "yes", "form": "V", "next council": "credit=5&agree=off&bluffs=agree", "practised with": "TD", "p": "0.2", "lab's c": "0.04", "lab's P": "0.2",
         "file": {"name": "practised", "run": "second-file", "file": "practised.bps", "bytes": "16500000000", "sha256": "a" * 64},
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
    ("lab's c", ""), ("lab's c", "-1"), ("lab's P", ""), ("attackers", ""), ("attackers", {"fcpa6": "+7.5 ± 1.1"}), ("attackers", {**WHOLE["attackers"], "off6": "10.8"})])
def test_each_empty_or_wrong_field_is_named(name, value):
    assert kit.missing(WHOLE) == []
    wrong = kit.missing(page(**{name: value}))
    assert len(wrong) == 1 and wrong[0].startswith(name)
    with pytest.raises(SystemExit, match="lab.json"):
        kit.forms(page(**{name: value}))


@pytest.mark.parametrize("name, value", [("name", "big-tree"), ("name", ""), ("run", ""), ("file", "a b"), ("bytes", "5900000000"), ("bytes", ""), ("sha256", "a" * 63)])
def test_a_file_that_isnt_ours_is_refused(name, value):
    wrong = kit.missing(page(file={**WHOLE["file"], name: value}))
    assert len(wrong) == 1 and wrong[0].startswith("file")


def test_three_tables_stay_honest_with_each_pair():
    assert kit.honest("GTDR") == ["gut"]
    assert kit.honest("TD") == ["formula", "amateur", "gut"] and kit.honest("GR") == ["learned", "folk", "gut"]
    assert all(len(kit.honest(x)) == 3 for x in kit.PAIRS)


def test_the_price_of_the_second_file():
    # 10.8 bb/100 and twice the error, 13.0 in all, over five accounts that may win 0.65 a blind each: 0.04 exactly. Booked 0.05 more a hand: 0.01 on top. The worst attacker counts.
    assert kit.least((10.8, 1.1)) == pytest.approx(0.04) and kit.least((10.8, 1.1), 0.05) == pytest.approx(0.05) and kit.least((10.8, 1.1), -1) == pytest.approx(0.04)
    assert kit.floor(WHOLE) == pytest.approx(0.04) and kit.least((-3.0, 0.4)) == pytest.approx(0.005)
    # BR6: 12.0 less 1.66 from ours, and twice the error of both, 1.33: 11.67, which is 0.0359, and the next step up is 0.04.
    assert kit.br6_more((12.0, 0.5)) == pytest.approx((10.34, 0.666), abs=0.001) and kit.least(kit.br6_more((12.0, 0.5))) == pytest.approx(0.04)
    dear = page(attackers={**WHOLE["attackers"], "off6": "+47.0 ± 1.1"})
    assert kit.floor(dear) > kit.HIGHEST


def test_the_councils_names():
    with open(kit.MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = json.load(f)["options"]
    v = kit.forms(WHOLE, "/x/practised.bps")
    assert list(v) == ["V0", "V2", "V"] and v["V0"] == today
    assert words(v["V2"]) == {**words(today), "credit": "5", "agree": "off", "bluffs": "agree"}
    assert words(v["V"]) == {**words(v["V2"]), "pays": "0.2", "second": "/x/practised.bps", "second-pays": "0.04"}
    t = kit.forms(page(form="T"))
    assert list(t) == ["V0", "T"] and words(t["T"]) == {**words(today), "pays": "0.12", "second": "FILE2", "second-pays": "0.04"}
    both = kit.forms(page(form="T and V"))
    assert list(both) == ["V0", "V2", "T", "V"] and both["T"] == t["T"] and words(both["V"]) == {**words(v["V"]), "second": "FILE2"}


def test_the_page_says_what_the_plan_costs():
    """The minutes in steps.json are those of README.md's table, and the cap holds for the planned job."""
    x = kit.load("steps.json")
    with open(os.path.join(FOLDER, "README.md"), encoding="utf-8") as f:
        text = f.read()
    for s in x["steps"]:
        row = next(line for line in text.splitlines() if line.startswith("| ") and f"`{s['name']}`" in line)
        assert row.split("|")[3:5] == [f" {s['minutes']} ", f" {s['limit']} "], s["name"]
    minutes = x["start"] + x["end"] + sum(s["minutes"] for s in x["steps"])
    assert f"| **{minutes}** |" in text and f"together about {minutes} minutes" in kit.price()
    assert minutes + x["both forms"] < 180 and (minutes + x["both forms"]) * x["dollars an hour"] / 60 < x["cap"] <= 5
    # Every step at its limit still ends inside the cap, and the river's, which isn't the council's, comes last.
    longest = x["start"] + x["end"] + sum(s["limit"] for s in x["steps"])
    assert x["steps"][-1]["name"] == "river" and longest * x["dollars an hour"] / 60 < x["cap"]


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
