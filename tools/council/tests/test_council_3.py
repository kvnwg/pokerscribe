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
         "br6": {"file2": "+12.0 ± 0.5", "big-tree": "+1.66 ± 0.44"}, "dearer": "no"}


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
    ("passed", "no"), ("form", ""), ("form", "X"), ("next council", "credit=5&clock=1"), ("next council", "credit=5&credit=6"), ("practised with", ""), ("practised with", "TT"), ("p", ""), ("p", "1.5"),
    ("lab's c", ""), ("lab's c", "-1"), ("lab's P", ""), ("br6", ""), ("br6", {"file2": "12"}), ("br6", {"file2": "12", "big-tree": "+1.66 ± 0.44"}), ("dearer", "yes"), ("dearer", {"c": "0.1"})])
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


def test_a_file_that_practised_with_everybody_cant_be_judged():
    assert kit.honest("GTDR") == ["gut"]
    assert kit.honest("TD") == ["formula", "amateur", "gut"] and kit.honest("GR") == ["learned", "folk", "gut"]
    assert "only gut would be honest" in kit.missing(page(**{"practised with": "GTDR"}))[0]


def test_the_price_that_br6_asks_for():
    # 12.0 - 1.66 and twice the error of both, 0.666, are 11.672 bb/100 a hand; over five accounts that may win 0.65 a blind: 0.0359, and the next step up is 0.04.
    assert kit.br6_asks(WHOLE) == pytest.approx(0.04)
    assert kit.br6_asks(page(br6="later")) == 0
    assert kit.br6_asks(page(br6={"file2": "+1.0 ± 0.1", "big-tree": "+1.66 ± 0.44"})) <= 0.005


def test_the_councils_names():
    with open(kit.MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = json.load(f)["options"]
    v = kit.forms(WHOLE, "/x/practised.bps")
    assert list(v) == ["V0", "V2", "W"] and v["V0"] == today
    assert words(v["V2"]) == {**words(today), "credit": "5", "agree": "off", "bluffs": "agree"}
    assert words(v["W"]) == {**words(v["V2"]), "pays": "0.19", "second": "/x/practised.bps", "second-pays": "0.04"}
    t = kit.forms(page(form="T"))
    assert words(t["W"]) == {**words(today), "pays": "0.12", "second": "FILE2", "second-pays": "0.04"}
    s = words(kit.forms(page(form="S", **{"lab's P": ""}))["W"])
    assert s["moves"] == "off" and "pays" not in s and s["credit"] == "5"
    more = kit.forms(page(dearer={"c": "0.08", "P": "0.25"}))
    assert list(more) == ["V0", "V2", "W", "W-dearer"] and words(more["W-dearer"]) == {**words(v["W"]), "second": "FILE2", "second-pays": "0.08", "pays": "0.25"}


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
    assert (minutes + x["dearer"]) * x["dollars an hour"] / 60 < x["cap"]
