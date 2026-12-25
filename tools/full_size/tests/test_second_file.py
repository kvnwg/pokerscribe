"""The full-size training of a second file for open hands (tools/full_size/second_job.py, second_file.py): the config, the whole run on a stand-in
program, what still ends it and what no longer does, and the launch's small steps. The training itself is tested in test_weak_seats.py and
test_next_tree.py."""
import importlib.util
import json
import os
import shutil

import pytest

from tools.big_tree.tests import test_big_tree as T
from tools.cloud import settings as cloud
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size import second_file as MC
from tools.full_size import second_job as S
from tools.full_size import weak_seats as W
from tools.full_size.tests import test_weak_seats as TW

FOLDER = os.path.join(T.ROOT, "docs", "research", "runs", "trainer_hands", "second_file_full")
FORM = {"chance": 0.2, "kinds": "TD", "reading": "a page"}
WEAK = "plain=10,p1=28,p2=31,p3=33"


class Machine(TW.Machine):
    module, plan, python = "tools.full_size.second_job", staticmethod(lambda: MC.plan(FORM)), staticmethod(S.python_sources)


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


# --- the plan ----------------------------------------------------------------------------------

@pytest.mark.parametrize("chance", MC.CHANCES)
def test_the_training_is_the_weak_seats_kits_but_for_its_length_and_the_end_of_the_discounts(chance):
    a, b = MC.plan({**FORM, "chance": chance}), W.plan({**FORM, "chance": 0.1})
    new, old = a["training"], b["training"]
    seats = new["trainer"]["spec"]["training"].pop("weak_seats")
    assert seats == {**old["trainer"]["spec"]["training"].pop("weak_seats"), "chance": chance}
    first, end = new["trainer"]["spec"]["training"].pop("linear")
    old["trainer"]["spec"]["training"].pop("linear")
    assert new["trainer"] == old["trainer"] and a["tables"] == b["tables"] and a["files"] == b["files"] and a["read"] == b["read"]
    assert end == 40 * first and end / new["at"][-1] == pytest.approx(370 / 1190, abs=0.02) and end <= new["at"][1]


def test_nothing_that_strong_players_or_attackers_win_is_a_stop():
    cfg = MC.plan(FORM)
    assert "stop" not in cfg and "stop" not in cfg["attack"] and sorted(cfg["matches"]) == ["p3c", "p3d"]
    assert cfg["attack"]["attackers"] == ["fcpa6", "off6", "trap6"] and cfg["weak"]["tables"] == ["formula", "amateur", "learned"]


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "second-file-full.json")) as f:
        assert json.load(f) == MC.plan()


def test_no_launch_without_a_form_that_a_reading_chose():
    cfg = MC.launch(FORM)
    assert MC.same_plan(cfg, MC.plan(FORM)) and {"tools/full_size/second_job.py", "tools/full_size/job.py"} <= set(cfg["sources"]["python"])
    for f in ({"chance": None, "kinds": None, "reading": None}, {**FORM, "reading": None}):
        with pytest.raises(SystemExit, match="isn't chosen yet"):
            MC.launch(f)
    for f in ({**FORM, "chance": 0.05}, {**FORM, "kinds": "RG"}):
        with pytest.raises(SystemExit, match="the weak seats: a chance"):
            MC.launch(f)


# --- the run -----------------------------------------------------------------------------------

def test_the_whole_run(machine):
    """It loses 9 alone among strong players and attackers win 40 more from it, and it still runs to its end."""
    at = MC.plan(FORM)["training"]["at"]
    r = machine.run(FAKE_WEAK=WEAK, FAKE_TIES="plain=0,p3=-9", FAKE_ATTACK="plain=20,p3=60", FAKE_LAST="plain=30,p3=75", FAKE_LBR6_SD=2)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["points"]["at"] == at and s["complete"] and s["outcome"] == {"end": "trained", "exam": f"second-file-{at[-1]}.bps"}
    n = str(machine.cfg["weak"]["sessions"])
    assert sorted(machine.calls("exam")) == sorted([k, "1316632", str(i), n, "4", f"{p},plain"] for p in J.LABELS for i, k in enumerate(S.KINDS))
    assert [x["weak"]["all"]["more"]["bb100"] for x in s["curve"]] == pytest.approx([18, 21, 23]) and [x["label"] for x in s["curve"]] == list(J.LABELS)
    assert s["curve"][0]["weak"]["formula"]["file"]["bb100"] == pytest.approx(28) and s["curve"][0]["weak"]["all"]["more"]["se"] == pytest.approx(3 ** -0.5, rel=0.01)
    # The attackers and the strong players meet the last file only, and big-tree on the same deals.
    assert sorted(machine.calls("lbr6")) == sorted([f, a, "1318282", k] for f in ("hands-file-1438500000", f"second-file-{at[-1]}") for a in S.ATTACKERS for k in ("0", "20"))
    assert len(machine.calls("arena")) == 4
    x = s["curve"][-1]
    assert [x[a]["more"]["bb100"] for a in S.ATTACKERS] == pytest.approx([40, 45, 45], abs=1) and x["plain"]["alone"]["bb100"] == pytest.approx(-9)
    assert not set(S.ATTACKERS) & set(s["curve"][0]) and "plain" not in s["curve"][0]
    text = steps_of(FORM).result(machine.dir)
    assert f"DONE. The second file: second-file-{at[-1]}.bps" in text and "ASK THE MANAGER" not in text and "never sits down alone" in text
    assert "from weak players it wins +23.00 ± 0.58 more than big-tree (formula +23.00" in text and f"trap6 wins {x['trap6']['wins']['bb100']:+.2f}" in text
    assert "HONEST, tables whose makers it never met (formula, amateur): +23.00 ± 0.71" in text and "today's bot has" in text
    assert f"by the rule for under +5 an open hand costs at least {MC.price([x[a]['more'] for a in S.ATTACKERS]):.3f} big blinds" in text
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n        # a second start does nothing again


def test_the_honest_tables_stand_apart_and_decide_whether_to_ask():
    def beside(**more):
        weak = {k: {"more": {"bb100": m, "se": 1.0}} for k, m in more.items()}
        return {"weak": {**weak, "all": {"more": {"bb100": sum(more.values()) / 3, "se": 3 ** -0.5}}}}
    x = beside(formula=9, amateur=5, learned=30)
    trained = {"label": "p3", "iterations": MC.LAST}
    td, gr, all_four = (steps_of({**FORM, "kinds": k}) for k in ("TD", "GR", "GTDR"))
    assert td.at_honest(x) == {"bb100": 7, "se": pytest.approx(0.5 ** 0.5)} and gr.at_honest(x) == {"bb100": 30, "se": 1} and all_four.at_honest(x) is None
    assert td.doubts(trained, {"p3": x}) == []
    x = beside(formula=1, amateur=0, learned=30)        # ahead only where it met relatives of the players
    assert ["honest" in d for d in td.doubts(trained, {"p3": x})] == [True]
    assert gr.doubts(trained, {"p3": x}) == all_four.doubts(trained, {"p3": x}) == []


def test_the_price_of_an_open_hand_comes_from_the_worst_attacker_with_two_errors_on_top():
    assert MC.price([{"bb100": 7.48, "se": 1.35}, {"bb100": 13.67, "se": 1.38}]) == pytest.approx(0.1643 / 3.25)     # the lab's a10
    assert MC.price([{"bb100": -9, "se": 1}]) == 0


def test_every_attacker_takes_r4s_play_before_the_flop(machine):
    assert machine.run(FAKE_WEAK=WEAK).returncode == 0
    plays = {}
    for x in os.listdir(machine.dir):
        if x.startswith("s1b-bp2-attack-") and not x.endswith(".done.json") and x.endswith(".json"):
            with open(os.path.join(machine.dir, x)) as f:
                rep = json.load(f)
            plays.setdefault(rep["settings"]["name"], set()).add(rep["plays"].split("?")[0])
    assert plays == {a: {"blueprint:strategy-4096000000.bps"} for a in S.ATTACKERS}


def test_a_file_that_wins_nothing_from_weak_players_is_broken(machine):
    r = machine.run(FAKE_WEAK="plain=10,p1=11")        # one more, with an error of 0.6
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    o = s["outcome"]
    assert (o["end"], o["at"], o["seat"]) == ("stopped early", "p1", "weak") and o["bb100"] == pytest.approx(1) and len(machine.calls("train")) == 1
    text = steps_of(FORM).result(machine.dir)
    assert "STOPPED EARLY at p1: it wins +1.00 ± 0.58 more than big-tree from weak players, not clearly above 0, so something is broken" in text


def test_an_early_file_that_cant_be_played_ends_the_run_and_the_last_one_is_only_asked_about(machine):
    r = machine.run(FAKE_WEAK=WEAK, FAKE_WEAK_FAILS="amateur")
    assert r.returncode == 1 and "the weak table amateur exited with status 1: no such file" in r.err and len(machine.calls("train")) == 1
    assert machine.run(FAKE_WEAK=WEAK).returncode == 0      # started again, it goes on after the one table that is there
    assert [x[0] for x in machine.calls("exam")][:3] == ["formula", "amateur", "amateur"]
    os.remove(os.path.join(machine.dir, "s1b-bp2-weak-p3-learned.json"))
    os.remove(os.path.join(machine.dir, "s1b-bp2-summary.json"))        # as if the machine had gone before that table
    assert machine.run(FAKE_WEAK=WEAK, FAKE_WEAK_FAILS="learned").returncode == 0
    s = machine.read("summary")
    assert s["complete"] and "weak" not in s["curve"][-1] and "learned exited" in s["curve"][-1]["weak_failed"] and "trap6" in s["curve"][-1]
    text = steps_of(FORM).result(machine.dir)
    assert "DONE" in text and "ASK THE MANAGER before it plays: no reading of weak: the weak table learned exited with status 1" in text


def test_an_attacker_that_fails_doesnt_take_the_run_with_it(machine):
    r = machine.run(FAKE_WEAK=WEAK, FAKE_ILLEGAL="lbr6:1318282:0")
    s = machine.read("summary")
    assert r.returncode == 0 and s["complete"], r.err
    assert all(f"{a}_failed" in s["curve"][-1] for a in S.ATTACKERS) and "plain" in s["curve"][-1]
    assert steps_of(FORM).result(machine.dir).count("ASK THE MANAGER") == 3


def test_too_slow_and_out_of_time_still_end_it(machine):
    machine.speed = 60000
    assert machine.run(FAKE_WEAK=WEAK).returncode == 0
    assert machine.read("summary")["outcome"] == {"end": "stopped early", "at": "the start", "speed": pytest.approx(60000, rel=0.01), "slowest": 91000}


def test_a_last_file_that_the_time_cut_off_is_asked_about():
    curve = {"p3": {"weak": {k: {"more": {"bb100": 20, "se": 1}} for k in (*S.KINDS, "all")}}}
    whole = MC.LAST
    assert steps_of(FORM).doubts({"label": "p3", "iterations": int(0.65 * whole)}, curve) == []
    assert steps_of(FORM).doubts({"label": "p3", "iterations": int(0.55 * whole)}, curve) == ["it has only 55% of the planned rounds"]


@pytest.mark.parametrize("change", [
    lambda c: c["weak"].update(seed=1316701),               # a judging seed
    lambda c: c["weak"].update(tables=["formula"]),
    lambda c: c["weak"].pop("least"),
    lambda c: c["attack"].update(attackers=[]),
    lambda c: c["attack"].update(attackers=["br6"]),
    lambda c: c["attack"].update(stop={"p1": 8.0}),         # this job has no such stop, so nobody may believe it does
    lambda c: c["matches"].update(p1c=c["matches"]["p3c"]),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(weak_seats=None),
    lambda c: c.update(format="full-size/1"),
])
def test_a_config_that_makes_no_sense_is_refused(machine, change):
    S.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(J.Refused):
        S.check_config(machine.cfg)


# --- the launch's small steps --------------------------------------------------------------------

def prepare():
    spec = importlib.util.spec_from_file_location("second_file_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def steps_of(f):
    """prepare.py's steps after step 0 with this form."""
    steps = prepare().STEPS

    class Kit:
        form = staticmethod(lambda: f)
    steps.kit = Kit
    return steps


@pytest.fixture
def steps(tmp_path, monkeypatch):
    prep = prepare()
    monkeypatch.setattr(MC, "FORM", str(tmp_path / "form.json"))
    (tmp_path / "form.json").write_text(json.dumps({"chance": None, "kinds": None, "reading": None}))        # as before step 0
    shutil.copy(os.path.join(FOLDER, "cloud-second-file-1.env.example"), tmp_path)
    prep.HERE = prep.STEPS.b.HERE = str(tmp_path)
    prep.conf = tmp_path / "conf"
    prep.conf.mkdir()
    (prep.conf / "cloud-fast64.env").write_text("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    return prep


def test_the_form_goes_in_once_a_reading_is_named(steps):
    assert "NOTHING WRITTEN" in steps.form("0.2", "TD", " ") and MC.form()["chance"] is None
    assert steps.form("0.4", "GR", "two_files/PLAN.md") == f"wrote a second file, weak seats with a chance of 0.4 and the kinds GR, the last file after {MC.LAST:,} rounds"
    with open(os.path.join(steps.HERE, "second-file-full.json")) as f:
        assert json.load(f) == MC.plan()
    assert MC.launch()["training"]["trainer"]["spec"]["training"]["weak_seats"] == {"chance": 0.4, "kinds": "GR", "people": 1318281}


def test_no_form_without_an_honest_table_unless_it_is_meant(steps):
    assert [MC.honest(k) for k in ("GR", "TD", "GTDR")] == [["learned"], ["formula", "amateur"], []]
    said = steps.form("0.2", "GTDR", "a page")
    assert said.startswith("NOTHING WRITTEN") and "only `gut` could judge it" in said and MC.ANYWAY in said and MC.form()["chance"] is None
    assert steps.form("0.2", "GTDR", "a page", "yes").startswith("NOTHING WRITTEN")
    assert steps.form("0.2", "GTDR", "a page", MC.ANYWAY).startswith("wrote") and MC.form()["kinds"] == "GTDR"


def test_the_settings_pass_the_cloud_tools_own_check(steps):
    with pytest.raises(SystemExit, match="isn't chosen yet"):
        steps.STEPS.settings(str(steps.conf))
    steps.form("0.2", "TD", "a page")
    assert steps.STEPS.settings(str(steps.conf)) == "ready: a second file, weak seats with a chance of 0.2 and the kinds TD, cap $5.00, from a page"
    s = cloud.load(str(steps.conf / "cloud-second-file-1.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME, s.BUDGET_USD) == ("p", "bucket-b", "s", "second-file-1", 5.0)
    assert s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot and s.TERMINATION_ACTION == "STOP" and s.DELETE_WHEN_FINISHED is True
    assert s.TRAINER_PYTHON_MODULE == S.__name__ and (s.TRAINER_CARGO_BIN, s.TRAINER_CARGO_PACKAGE) == ("trainer", "trainer")
    assert {"log.jsonl", "stages.jsonl", "second-file-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    S.check_config(json.load(open(s.TRAINER_CONFIG)))
    assert "stop" in steps.STEPS.settings(str(steps.conf))       # never written over


def test_the_disk_the_time_and_the_price():
    s = cloud.load(os.path.join(FOLDER, "cloud-second-file-1.env.example"), environ={}, require_file=True)
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB <= 500 and s.CHECKPOINT_GB * 1000 / s.DISK_THROUGHPUT_MBPS < 0.6 * s.PREEMPTION_NOTICE_SECONDS
    cap = 60 * s.BUDGET_USD / (s.SPOT_PRICE_PER_HOUR + s.SPOT_IP_PRICE_PER_HOUR + s.disk_price_per_hour)
    assert MC.END_BY + J.AFTER / 60 < cap - s.BUDGET_MARGIN_MINUTES < 180        # it fits under the cap, and three hours hold it all
    # Before the last training is over: the build and the files, four starts, two files with their weak tables.
    for_training = 60 * (MC.END_BY - 19 - 13 - 3)
    assert MC.LAST < 198613 * 0.70 * for_training       # the slowest reading of a chance of 0.2, against big-tree's speed (README.md, "The length")
    assert MC.LAST * K.ENOUGH == pytest.approx(MC.SLOWEST * for_training, rel=0.03)      # what the stop for speed stands for
    assert MC.discounts(MC.LAST)[1] <= MC.EARLY[1] < MC.LAST
    assert MC.SLOWEST_START / MC.SLOWEST == pytest.approx(227144 / 198613, rel=0.02)
