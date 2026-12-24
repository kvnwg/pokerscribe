"""The free check's reader (docs/research/runs/big_tree/free_check/read.py) on made-up nights: each of its rules stops, asks or
changes the discounts when it should, and a missing result is never a pass."""
import json
import os
import random
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.realpath(__file__))
READ = os.path.join(HERE, *[".."] * 3, "docs", "research", "runs", "big_tree", "free_check", "read.py")
TEN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247", "formula", "amateur", "learned"]
OFF = ["odd-S", "odd-MWI", "minraise", "raise"]
# A good night. Tables: MWI minus S and M minus S, each ± 0.5. Strangers: over today's tree, each ± 0.15. fcpa6: more than from today's tree.
GOOD = {"tables": {t: 4.0 for t in TEN + OFF}, "route_l": {t: 5.0 for t in TEN + OFF}, "illegal": 0, "off_tree": 0.02,
        "strangers": {"S": 0.0, "S-early": -0.5, "M": 0.0, "MWI": 0.2, "LONG": 0.3},
        "fcpa6": {"S": 0.0, "M": 6.5, "MWI": 0.0, "M-early": 7.0, "MWI-early": 0.5, "LONG": 0.0}, "long": 0.3, "searcher": [0, 0], "searched": 900}


def night(tmp, **change):
    g = {**GOOD, **{k: ({**GOOD[k], **v} if isinstance(v, dict) else v) for k, v in change.items()}}
    d = os.path.join(tmp, "lab", "r")
    os.makedirs(d)

    def put(name, x):
        with open(os.path.join(d, name), "w") as f:
            f.write("some words first\n" + json.dumps(x) + "\n")
    one = {"off_tree_share": g["off_tree"], "illegal_at_the_table": g["illegal"], "first_in_fold_limp_raise": [[0.5, 0.2, 0.3]] * 5}
    for t in TEN + OFF:
        a, b = g["tables"][t], g["route_l"][t]
        put(f"free-{t}.json", {"files": {n: {**one, "bb_per_100": [x, 0.5]} for n, x in (("S", 0), ("MWI", a), ("M", b))},
                               "minus": {"MWI minus S": [a, 0.5], "M minus S": [b, 0.5], "M minus MWI": [b - a, 0.5]}})
    put("search.json", {"report": {"results": [{"illegal_actions": x} for x in g["searcher"]]}, "other_seats": [
        {"decisions": 999, "searched": g["searched"], "solves": 9, "multiway": 9, "unsolved": 0, "fallback": 0}]})

    def match(a, among, x, se):
        put(f"m-{a}-among-{among}.json", {"report": {"results": [{}, {"seats": 1, "illegal_actions": 0, "bb_per_100": x, "se": se}]}})
    for f, x in g["strangers"].items():
        for among in ("Sb", "Mb"):
            match(f, among, x, 0.1)
    for a in ("LONG", "LONG2"):
        for b in ("MWI", "MWI2"):
            match(a, b, g["long"], 0.1)
            match(b, a, -g["long"], 0.1)
    for f, x in g["fcpa6"].items():
        rng = random.Random(f)
        with open(os.path.join(d, f"fcpa6-{f}.csv"), "w") as out:
            out.write("deal,hands,actual,all_in_equity,a6,averaged\n")
            out.writelines(f"{i},6,0,0,{6 * (x + rng.gauss(0, 20))},0\n" for i in range(4000))
    return d


def read(d):
    p = subprocess.run([sys.executable, "-I", READ, d], capture_output=True, text=True)
    lines = p.stdout.strip().splitlines()
    return p.returncode, next((x for x in lines if x.startswith("ANSWER")), p.stderr), lines[-1] if lines else "", p.stdout


def test_a_good_night(tmp_path):
    rc, answer, config, text = read(night(str(tmp_path)))
    assert (rc, answer) == (0, "ANSWER: nothing to stop for") and config.endswith("27%")
    assert sum(x.startswith("Rule, ") for x in text.splitlines()) == 11


@pytest.mark.parametrize("change, word, why", [
    ({"tables": {t: 0.0 for t in TEN}, "route_l": {t: 1.0 for t in TEN}}, "stop", "a gain at the weak tables"),
    ({"tables": {t: 0.1 for t in TEN[7:]}, "route_l": {t: 1.0 for t in TEN[7:]}}, "stop", "a gain at the weak tables"),
    ({"tables": {"nits": -2.0}}, "stop", "today's tree at the ten tables"),
    ({"illegal": 1}, "stop", "an illegal move"),
    ({"off_tree": 0.06}, "stop", "over 5% off the tree"),
    ({"strangers": {"S-early": 0.8}}, "stop", "today's early file among strangers"),
    ({"strangers": {"S-early": 0.4}}, "ask the owner", "today's early file among strangers"),
    ({"tables": {t: 1.0 for t in TEN}, "route_l": {t: 5.0 for t in TEN}, "fcpa6": {"M": 0.5}}, "stop", "Route L's tree ahead"),
    ({"strangers": {"M": 0.6}}, "ask the owner", "the price of the two raises"),
    ({"tables": {t: 2.0 for t in TEN}, "route_l": {t: 4.5 for t in TEN}}, "ask the owner", "the price of the two raises"),
    ({"fcpa6": {"M": 0.5}}, "stop", "fcpa6 again"),
    ({"strangers": {"M": 0.45}, "fcpa6": {"M": 2.5}}, "ask the owner", "the chances with these figures"),
    ({"tables": {"raise": -20.0}}, "ask the owner", "bets off the menu"),
    ({"searcher": [0, 3]}, "ask the owner", "search"),
    ({"searched": 0}, "ask the owner", "search"),
])
def test_each_rule_speaks(tmp_path, change, word, why):
    rc, answer, _, text = read(night(str(tmp_path), **change))
    assert rc == 0 and answer.startswith(f"ANSWER: {word}") and why in answer, text


@pytest.mark.parametrize("change", [{"long": -0.3}, {"fcpa6": {"LONG": 3.0}}, {"strangers": {"LONG": -0.2}}])
def test_the_ten_percent_config(tmp_path, change):
    rc, answer, config, _ = read(night(str(tmp_path), **change))
    assert (rc, answer) == (0, "ANSWER: nothing to stop for") and config.endswith("10%")


def test_the_reviewers_made_up_night_is_no_pass(tmp_path):
    """Level with today's tree at the tables, 0.29 behind Route L's among strangers and 1.9 at the tables, fcpa6 2.2 less."""
    rc, answer, _, text = read(night(str(tmp_path), tables={t: 0.0 for t in TEN}, route_l={t: 1.9 for t in TEN},
                                     strangers={"M": 0.49}, fcpa6={"M": 2.2}))
    assert rc == 0 and answer.startswith("ANSWER: stop") and "Rule, the chances with these figures: ASK" in text


@pytest.mark.parametrize("gone", ["fcpa6-MWI.csv", "fcpa6-LONG.csv", "m-LONG-among-Mb.json", "m-S-among-Sb.json", "free-raise.json", "search.json"])
def test_a_missing_result_is_never_a_pass(tmp_path, gone):
    d = night(str(tmp_path))
    os.remove(os.path.join(d, gone))
    rc, answer, _, text = read(d)
    assert rc == 1 and answer.startswith("ANSWER: NOT COMPLETE, so no launch") and gone in answer and "Rule" not in text


@pytest.mark.parametrize("where", ["r", "."])
def test_a_failed_step_is_never_a_pass(tmp_path, where):
    d = night(str(tmp_path))
    open(os.path.join(tmp_path, "lab", where, "failed.txt"), "w").close()
    rc, answer, _, _ = read(d)
    assert rc == 1 and "failed.txt is there" in answer
