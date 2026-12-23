"""The trial's own pass rule (docs/research/runs/exam/trial/prepare.py), on made-up results at its own rows."""
import json
import os
import sys

import pytest

from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M

sys.path.insert(0, MC.RUN)
import prepare  # noqa: E402


def exam(**change):
    """The trial, whole, with every row as it should be; ``change``: what good_exam's row says instead."""
    cfg = MC.trial()
    is_ = {"m2048": {"all": 1.0}, "r4": {"all": 1.5}, "l4096": {"all": 3.0},
           "thinker": {"r-plus": 33.0, "stranger": -6.4, "weak": 8.6}, "big-pot": {"small": -10.0},
           "twin": {}, "fcpa6": {"likeliest": 30.0, "l4096": 14.0}, "br6": {"likeliest": 254.0, "cut": 12.0}, **change}
    got, k = {}, cfg["known"]
    cfg["attack"] = {"fcpa6": 1000, "wide-t": 1000}
    got[R.attack_name(k["setting"], k["agent"], 0, True)] = {"deals": [3.81, -3.81] * 5}        # +0.00 and its error 1.27
    got[R.attack_name(k["setting"], k["fixed"], 0, True)] = {"deals": [0.0] * 10}
    for name in ("m2048", "r4", "l4096"):       # one group: the arms' figures are made one version at a time
        M.played({**cfg, "rows": {**cfg["rows"], **{n: {**cfg["rows"][n], "group": n} for n in ("r-plus", "m2048", "r4", "l4096")}}},
                 name, is_[name], 0.35, got)
    cfg["rows"].update({n: {**cfg["rows"][n], "group": n} for n in ("r-plus", "m2048", "r4", "l4096")})
    M.played(cfg, "r-plus", {}, 0.0, got)
    M.played(cfg, "thinker", is_["thinker"], 1.0, got)
    M.played(cfg, "big-pot", is_["big-pot"], 1.7, got)
    M.played(cfg, "twin", is_["twin"], 0.0, got)
    for agent in ("m2048", "r4", "l4096", "likeliest", "cut"):
        for s in R.LIMITS:
            M.attacked(cfg, s, agent, is_["fcpa6"].get(agent, 0.0) if s == "fcpa6" else 0.0, 40.0, got)
    for who in ("r-plus", "m2048", "r4", "likeliest", "cut"):
        got[R.br6_name(who)] = {"value": is_["br6"].get(who, 0.0), "se": 0.4}
    got["exam-sources.json"] = {"trees": {n: "limps" if n == "l4096" else "lean" for n in cfg["files"]}}
    return prepare.outcome(R.reading(cfg, got)), R.reading(cfg, got)


def test_a_trial_that_passes():
    wrong, got = exam()
    assert wrong == [] and got["faults"] == []
    assert got["rows"]["r4"]["verdict"] == R.READY and got["rows"]["l4096"]["verdict"] == "don't adopt"


@pytest.mark.parametrize("change, word", [
    ({"r4": {"all": 0.0}}, "r4: the rule must say adopt, and says don't adopt"),
    ({"m2048": {"all": 1.0, "amateur": -4.0}}, "m2048: it fails weak"),
    ({"l4096": {"all": 3.0, "stranger": -4.0}}, "l4096: it fails strangers"),
    ({"fcpa6": {}}, "likeliest: it must fail fcpa6 too, and didn't"),
    ({"br6": {"likeliest": 254.0, "cut": 4.0}}, "cut: it must be refused by br6, and wasn't"),
    ({"br6": {"likeliest": 254.0, "cut": 12.0, "r4": 6.0}}, "r4: it fails br6"),
    ({"thinker": {"r-plus": 33.0, "stranger": 0.0}}, "thinker: it must be refused by strangers, and wasn't"),
    ({"big-pot": {"small": 0.0}}, "big-pot: it must be refused by strong, and wasn't"),
    ({"twin": {"formula": (0.0, 0.01)}}, "twin: the same file under a second name didn't read exactly 0"),
])
def test_everything_that_goes_wrong_is_told(change, word):
    assert exam(**change)[0] == [word]


def test_the_settings_of_every_run(tmp_path):
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=s\nBUDGET_USD=99\n")
    seen = {}
    for run in prepare.CAPS:
        assert prepare.settings(run, str(tmp_path)) == "ready"
        assert prepare.settings(run, str(tmp_path)).endswith("already exists: stop")
        seen[run] = dict(x.split("=", 1) for x in (tmp_path / f"cloud-exam-{run}.env").read_text().splitlines()
                         if "=" in x and not x.startswith("#"))
    assert {r: x["BUDGET_USD"] for r, x in seen.items()} == {"trial": "4.00", "second": "2.00", "br6": "2.00", "br6-long": "3.00"}
    assert {x["BUCKET"] for x in seen.values()} == {"b"} and len({x["RUN_NAME"] for x in seen.values()}) == 4
    assert seen["trial"]["TRAINER_CONFIG"].endswith("trial.json") and seen["second"]["TRAINER_CONFIG"].endswith("second.json")
    assert "exam-trial-1:exam-stranger.bps" in seen["second"]["REUSE_ARTIFACTS"] and "exam-stranger" not in seen["trial"]["REUSE_ARTIFACTS"]
    assert os.path.exists(os.path.join(MC.RUN, "trial.json")) and prepare.config()["name"] == "trial-1"
    json.dumps(prepare.config())


def test_a_longer_br6_is_read_by_the_same_rule(tmp_path, monkeypatch):
    (tmp_path / "made.json").write_text(json.dumps({n: {"sha256": "0" * 64, "cards": {}} for n in ("stranger", "small")}))
    monkeypatch.setattr(MC, "KEPT", str(tmp_path / "made.json"))
    cfg = MC.longer_br6(2400000000)
    for hole, wrong in ((12.0, []), (4.0, ["cut: it must be refused by br6, and wasn't"])):
        got = {R.attack_name("fcpa6", "r4", 0, True): {"deals": [3.81, -3.81] * 5}, R.attack_name("fcpa6", "r-plus", 0, True): {"deals": [0.0] * 10},
               R.br6_name("r-plus"): {"value": 0.0, "se": 0.4}, R.br6_name("cut"): {"value": hole, "se": 0.4},
               "exam-sources.json": {"trees": {"r-plus": "lean", "r4": "lean"}}}
        assert prepare.outcome(R.reading(cfg, got)) == wrong
