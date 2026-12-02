"""Tests for the Phase 7 Slumbot job (``tools/slumbot/job.py``) and its parts: the engine client,
the search bot, the luck measures, and both runs (the checks, and the match) against a fake
``search`` binary (``fake_engine.py``) and a fake Slumbot (``fake_slumbot.py``). No real
Slumbot request is made here, and no real engine runs."""
from __future__ import annotations

import io
import json
import os
import signal
import stat
import subprocess
import sys
import time

import pytest

from tools.slumbot import job as jobmod
from tools.slumbot import luck
from tools.slumbot.bots import BotState, SearchBot, draw
from tools.slumbot.engine import Engine, EngineError, codes
from tools.slumbot.protocol import parse_action

from fake_engine import lbr_x  # this folder (pytest puts it on the path)
from fake_slumbot import FakeSlumbot, rank7

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE_ENGINE = os.path.join(HERE, "fake_engine.py")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


@pytest.fixture
def engine_bin(tmp_path, monkeypatch):
    path = tmp_path / "search"
    path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE_ENGINE}" "$@"\n')
    path.chmod(0o755)
    for k in ("FAKE_PARTS", "FAKE_GOOD_PARTS", "FAKE_NEUTRAL", "FAKE_SLOW", "FAKE_PF_PARTS",
              "FAKE_PF_SLOW", "FAKE_OLD_ENGINE", "FAKE_BENCH_CHANGE", "FAKE_F16_EDGE",
              "FAKE_F16_SE", "FAKE_F16_LBR", "FAKE_H_EDGE", "FAKE_H_SE", "FAKE_H_LBR",
              "FAKE_NO_PRECISION"):
        monkeypatch.delenv(k, raising=False)
    return str(path)


AGENT = ["--leaf-choice", "both", "--play", "average", "--flop-iterations", "400"]
LEAF = {"deals": 1000, "seed": 7, "lanes": 16, "part_nodes": 256, "parts": 3}
PF_TABLES = {"start": "flop", "deals": 1000, "seed": 7, "lanes": 16}
STRATEGY = "strategy-512000000.bps"


GATE_LBR = {"fcpa14": 7300, "b56_14": 7400}
GATE_LBR_RUNS = 2


def put_parts(folder, n=3, lbr=True, lbr_seed=0):
    """The leaf table's parts, and the gate run's LBR deals against the gate agent (run k of a
    setting on its seed + k), as REUSE_ARTIFACTS brings them (``lbr_seed`` moves their seeds:
    other deals)."""
    os.makedirs(folder, exist_ok=True)
    for k in range(1, n + 1):
        with open(os.path.join(folder, f"part-{k:05d}.leafpart"), "wb") as f:
            f.write(b"part" * 10)
    for setting, base in GATE_LBR.items():
        for k in range(1, GATE_LBR_RUNS + 1) if lbr else ():
            with open(os.path.join(folder, f"lbr-search-{setting}-{k}.deals"), "w") as f:
                json.dump({"x": lbr_x(base + k), "se": 90.0, "seed": base + k + lbr_seed}, f)


def reference(tmp_path, engine_bin, seed=7601, change=None, bench_change=None):
    """Phase 7's match-01.json, bench.json and pilot.json, as the fake engine plays them on
    a build without PR #60 (as the gate run's was); the path of match-01.json."""
    env = dict(os.environ, FAKE_OLD_ENGINE="1")
    out = tmp_path / "match-01.json"
    for name, cmd in (("match-01.json", ["match", "--deals", "2000", "--seed", str(seed)]),
                      ("pilot.json", ["match", "--deals", "2000", "--seed", "7501"])):
        subprocess.run([engine_bin] + cmd + ["--threads", "0", "--against", "blueprint",
                                             "--out", str(tmp_path / name)] + AGENT,
                       check=True, capture_output=True, env=env)
    subprocess.run([engine_bin, "bench", "--hands", "200", "--seed", "7581", "--threads", "4",
                    "--out", str(tmp_path / "bench.json")] + AGENT, check=True,
                   capture_output=True, env=env)
    for path, fix in ((out, change), (tmp_path / "bench.json", bench_change)):
        if fix:
            rep = json.loads(path.read_text())
            fix(rep)
            path.write_text(json.dumps(rep))
    return str(out)


PLAN = os.path.join(REPO, "docs", "research", "runs", "phase7_slumbot")
with open(os.path.join(PLAN, "pr60_slots.json"), encoding="utf-8") as _f:
    PR60 = json.load(_f)     # PR #60's slots, as checks.json has them, played here as they are
F16 = dict(PR60["f16"], lbr=dict(PR60["f16"]["lbr"], chunks=GATE_LBR_RUNS))
with open(os.path.join(REPO, "docs", "research", "runs", "a3_solver", "no_worse_slot.json"),
          encoding="utf-8") as _f:
    A3_SLOT = json.load(_f)["a3"]      # A3's no-worse check (DCFR+ and f32), pre-registered
NW = dict(A3_SLOT, lbr=dict(A3_SLOT["lbr"], chunks=GATE_LBR_RUNS))


def checks_config(ref, **over):
    gate = os.path.dirname(ref)
    lay = PR60["layout"]
    cfg = {"stage": "checks", "strategy": "/files/strategy-512000000.bps", "tables": "/files/k200",
           "leaf": LEAF, "agent": AGENT, "threads": 0,
           "reproduce": {"deals": 2000, "seed": 7601, "reference": ref},
           "layout": {"bench": dict(lay["bench"], reference=os.path.join(gate, "bench.json")),
                      "pilot": dict(lay["pilot"], reference=os.path.join(gate, "pilot.json"))},
           "preflop": {"args": ["--preflop", "on"], "pass_z": -2.5, "leaf_tables": PF_TABLES,
                       "lbr": {"setting": "b56_14", "hands": 1000, "seeds": [7401, 3],
                               "repeat_seeds": [7421, 3]}},
           "f16": F16}
    cfg.update(over)
    return cfg


def run_job(cfg, folder, engine, resume=False, **kw):
    out = io.StringIO()
    j = jobmod.Job(cfg, str(folder), resume=resume, engine=engine, out=out, **kw)
    rc = j.run()
    lines = [json.loads(x) for x in out.getvalue().splitlines()]
    return rc, lines, j


def read(folder, name):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return json.load(f)


# --- the parts ----------------------------------------------------------------------------------

def test_engine_codes_are_street_totals():
    h = parse_action("b200c/kb300b900c/k")
    assert codes(h) == ["r200", "c", "k", "r300", "r900", "c", "k"]
    assert codes(parse_action("b250f")) == ["r250", "f"]


def test_engine_process_answers_and_fails_cleanly(engine_bin):
    with Engine([engine_bin, "serve", "--threads", "2"]) as e:
        assert e.info["agent"] == "search" and e.info["settings"]["threads"] == 2
        a = e.act(1, ["As", "Kd"], [], [])
        assert abs(sum(p for _, p in a["probs"]) - 1) < 1e-9
        with pytest.raises(EngineError, match="not seat 0"):
            e.act(0, ["As", "Kd"], [], [])
        assert e.equity([["As", "Ad"], ["Kc", "Kd"]], ["2h", "7d", "9c", "Js", "3s"],
                        ["r20000", "c"], seed=11) == [1000.0, -1000.0]
        assert e.equity([["As", "Ad"], ["Kc", "Kd"]], ["2h", "7d", "9c", "Js", "3s"],
                        ["c", "k"], seed=11) is None
    with pytest.raises(EngineError, match="exited"):
        Engine([sys.executable, "-c", "import sys; sys.exit(3)"])
    slow = Engine([sys.executable, "-c",
                   "import sys, time\nfor l in sys.stdin:\n print('{}', flush=True); "
                   "time.sleep(30)"], answer_seconds=0.5)
    with pytest.raises(EngineError, match="no answer"):
        slow.ask({"cmd": "act"})
    assert slow.proc.poll() is not None              # a stuck engine is killed


class FakeEngine:
    def __init__(self, probs):
        self.probs = probs
        self.asked = []
        self.cleared = 0

    def new_hand(self):
        self.cleared += 1

    def act(self, seat, hole, board, actions):
        self.asked.append((seat, list(actions)))
        return {"probs": self.probs, "ms": 2.0, "solves": [{"street": "flop"}]}

    def equity(self, holes, board, actions, seed):
        return [123.0, -123.0]


def state_at(action, me=1, hand=5):
    return BotState(me=me, hole_cards=["As", "Kd"], board=[], history=parse_action(action),
                    hand_number=hand)


def test_search_bot_draws_from_the_engines_chances_repeatably():
    assert draw(9, 5, 0) == draw(9, 5, 0) and draw(9, 5, 0) != draw(9, 5, 1)
    assert 0 <= draw(1, 1, 1) < 1
    bot = SearchBot(FakeEngine([["c", 0.5], ["r300", 0.5]]), seed=9)
    picks = set()
    for hand in range(1, 40):
        s = state_at("", hand=hand)
        bot.start_hand(s)
        d = bot.act(s)
        picks.add((d.kind, d.to))
        expect = ("call", None) if draw(9, hand, 0) < 0.5 else ("raise", 300)
        assert (d.kind, d.to) == expect
    assert picks == {("call", None), ("raise", 300)}
    assert bot.fixes == {"clamped": 0, "check_call": 0}


def test_search_bot_fixes_what_slumbot_would_refuse_and_counts_it():
    for probs, action, want, fix in (
            ([["r150", 1.0]], "", ("raise", 200), "clamped"),        # under the minimum raise
            ([["r30000", 1.0]], "", ("raise", 20000), "clamped"),    # over the stack
            ([["k", 1.0]], "", ("call", None), "check_call"),        # a check facing the blind
            ([["c", 1.0]], "b200c/", ("check", None), "check_call"),  # a call with nothing to call
            ([["f", 1.0]], "b200c/", ("check", None), "check_call")):  # a free fold
        bot = SearchBot(FakeEngine(probs), seed=1)
        me = 1 if action == "" else 0
        s = state_at(action, me=me)
        bot.start_hand(s)
        d = bot.act(s)
        assert (d.kind, d.to) == want and s.is_legal(d)
        assert bot.fixes[fix] == 1


def test_search_bot_records_the_engine_and_the_all_in_equity():
    bot = SearchBot(FakeEngine([["r20000", 1.0]]), seed=1)
    s = state_at("")
    bot.start_hand(s)
    bot.act(s)
    rec = {"action": "b20000c///", "seat": 1, "hole_cards": ["As", "Kd"],
           "bot_hole_cards": ["Qc", "Qd"], "board": ["2h", "7d", "9c", "Js", "3s"]}
    bot.end_hand(s, rec)
    assert rec["engine"][0]["chosen"] == "r20000" and rec["all_in_equity"] == [123.0, -123.0]
    rec2 = {"action": "b200c/kk/kk/kk", "seat": 1, "hole_cards": ["As", "Kd"],
            "bot_hole_cards": ["Qc", "Qd"], "board": ["2h", "7d", "9c", "Js", "3s"]}
    bot.end_hand(s, rec2)
    assert rec2["all_in_equity"] is None


def hand(seat, won, base=None, eq=None):
    return {"type": "hand", "seat": seat, "winnings": won, "baseline_winnings": base,
            "all_in_equity": eq}


def test_luck_measures_are_seat_balanced():
    hands = [hand(0, 100, 50), hand(0, -300, -100), hand(0, 200, 0),
             hand(1, 1000, 100, [400.0, -400.0][::-1]), hand(1, -100, -50), hand(1, 0, 0)]
    v = luck.values(hands[3])
    assert v["raw"] == 1000 and v["equity"] == 400.0 and v["baseline_equity"] == 100 - 600
    r = luck.measure(hands, "raw")
    bb, sb = r["BB"]["bb_per_100"], r["SB"]["bb_per_100"]
    assert bb == pytest.approx(0.0)        # (100 - 300 + 200) / 3 = 0 chips a hand
    assert sb == pytest.approx(300.0)      # 900 / 3 = 300 chips = 3 bb a hand = 300 bb/100
    assert r["bb_per_100"] == pytest.approx((bb + sb) / 2)
    assert r["se"] == pytest.approx(0.5 * (r["BB"]["se"] ** 2 + r["SB"]["se"] ** 2) ** 0.5)
    rep = luck.report(hands)
    assert rep["all_in_equity_hands"] == 1
    assert luck.choose(rep) == min(luck.MEASURES, key=lambda m: rep[m]["se"])
    # A measure some hand lacks is never chosen.
    hands[0]["baseline_winnings"] = None
    rep = luck.report(hands)
    assert rep["baseline"]["missing"] == 1 and luck.choose(rep) not in ("baseline",
                                                                        "baseline_equity")
    j = luck.judge(rep, "raw", -2.5)
    assert j["passes"] == (rep["raw"]["z"] > -2.5) and j["ahead"] == (rep["raw"]["z"] >= 2.5)
    z = rep["raw"]["z"]
    assert luck.judge(rep, "raw", z)["passes"] is False      # above, not at


def test_same_play_allows_aivat_noise_only():
    rep = {"deals": 2, "hands": 4, "agents": ["search", "blueprint"],
           "config": {"seed": 1, "stack": 20000},
           "results": [{"agent": a, "hands": 4, "illegal_actions": 0, "bb_per_100": 5.0,
                        "se": 2.0, "actual_bb_per_100": 4.0,
                        "by_seat": [{"seat": 0, "hands": 2, "bb_per_100": 1.0, "se": 1.0}],
                        "aivat": {"bb_per_100": 3.0, "se": 1.0, "corrected_decisions": 7}}
                       for a in ("search", "blueprint")]}
    same = json.loads(json.dumps(rep))
    same["results"][0]["aivat"]["bb_per_100"] += 1e-9
    assert jobmod.same_play(rep, same) == []
    for path, value in ((("aivat", "bb_per_100"), 3.01), (("bb_per_100",), 5.01),
                        (("aivat", "corrected_decisions"), 8), (("illegal_actions",), 1)):
        other = json.loads(json.dumps(rep))
        d = other["results"][1]
        for p in path[:-1]:
            d = d[p]
        d[path[-1]] = value
        assert jobmod.same_play(rep, other), path
    other = json.loads(json.dumps(rep))
    other["config"]["seed"] = 2
    assert jobmod.same_play(rep, other) == ["config.seed: 1 then 2"]
    # Results are named by their agent; exact asks for the last digit, and the type.
    other = json.loads(json.dumps(rep))
    other["results"][0]["bb_per_100"] = 5
    assert jobmod.same_play(rep, other) == []
    assert jobmod.same_play(rep, other, exact=True) == ["results[search].bb_per_100: 5.0 then 5"]
    assert jobmod.same_play(rep, same, exact=True) == [
        f"results[search].aivat.bb_per_100: 3.0 then {3.0 + 1e-9}"]


def test_same_play_reads_a_bench_as_layout_check_does():
    bench = {"hands": 200, "seed": 7581, "threads": 4, "decisions": 502, "seconds": 778.1,
             "flop": {"decisions": 140, "solves": 115, "mean_iterations": 122.7,
                      "mean_exploitability": 0.009133911681623974, "decision_ms_p95": 4493.3}}
    new = json.loads(json.dumps(bench))
    new.update(seconds=600.0, leaf_values="f32", leaf_value_bytes=1, peak_resident_bytes=2,
               method={"family": "dcfr", "alpha": 1.5, "beta": 0.0, "gamma": 2.0},
               precision="f64")
    new["flop"]["decision_ms_p95"] = 1200.0
    new["flop"]["mean_exploitability"] *= 1 + 1e-12
    # Times and the fields added since (PR #60's, and A3's update rule and storage) are left
    # out; a solve's exploitability may move in its last bits, but not to the last digit.
    assert jobmod.same_play(bench, new) == []
    assert jobmod.same_play(bench, new, exact=True) == [
        f"flop.mean_exploitability: {bench['flop']['mean_exploitability']} then "
        f"{new['flop']['mean_exploitability']}"]
    new["flop"]["mean_iterations"] += 1     # a change of play
    assert jobmod.same_play(bench, new) == ["flop.mean_iterations: 122.7 then 123.7"]
    del new["flop"]["solves"]
    new["leaf_choice"] = "both"
    assert jobmod.same_play(bench, new)[:2] == ["flop.mean_iterations: 122.7 then 123.7",
                                                 "flop.solves: only in the reference"]
    assert "leaf_choice: only in the new report" in jobmod.same_play(bench, new)
    # A field the gate run's bench had too is compared.
    bench["leaf_values"] = "f16"
    assert "leaf_values: f16 then f32" in jobmod.same_play(bench, new)
    bench.update(method=dict(new["method"], family="dcfr+"), precision="f32")
    diffs = jobmod.same_play(bench, new)
    assert "method.family: dcfr+ then dcfr" in diffs and "precision: f32 then f64" in diffs


def test_f16_size_and_reading_follow_pr60s_rules():
    def report(h, se, deals=2000, unexplained=0):
        a = {"agent": "search", "bb_per_100": -h, "se": 9.0,
             "aivat": {"bb_per_100": -h, "se": se, "unexplained_decisions": 0}}
        b = {"agent": "search-b", "bb_per_100": h, "se": 9.0,
             "aivat": {"bb_per_100": h, "se": se, "unexplained_decisions": unexplained}}
        return {"deals": deals, "config": {"seed": 1}, "results": [a, b]}

    size = {"z": 3.34, "step": 2000, "min": 4000, "max": 30000}
    # sd 21 a deal (PR #60's 20bb AIVAT figure): 1,230 deals wanted, so the floor of 4,000.
    s = jobmod.f16_size(report(0.1, 21 / 2000 ** 0.5), size, 2.0)
    assert s["sd_per_deal"] == pytest.approx(21) and s["deals"] == 4000
    s = jobmod.f16_size(report(0.1, 50 / 2000 ** 0.5), size, 2.0)       # 6,972 wanted
    assert s["deals"] == 8000
    s = jobmod.f16_size(report(0.1, 104 / 2000 ** 0.5), size, 2.0)      # 30,165 wanted: the cap
    assert s["deals"] == 30000
    # Not plain: unexplained decisions put the reading on the plain figure (SE 9).
    s = jobmod.f16_size(report(0.1, 0.5, unexplained=1), size, 2.0)
    assert s["measure"] == "plain" and s["sd_per_deal"] == pytest.approx(9 * 2000 ** 0.5)
    # H passes when its bb/100 minus 2.5 SE is above -2.0.
    r = jobmod.f16_reading([report(-0.5, 0.5)] * 4, 2.0)      # SE 0.25: -1.125
    assert r["measure"] == "aivat" and r["h_bb_per_100"] == pytest.approx(-0.5)
    assert r["se"] == pytest.approx(0.25) and r["passes"]
    r = jobmod.f16_reading([report(-1.5, 0.5)] * 4, 2.0)      # -2.125
    assert not r["passes"] and r["lower_bound"] == pytest.approx(-2.125)
    lbr = jobmod.f16_lbr_reading({"fcpa14": [{"a_minus_b": 150.0, "se": 60.0,
                                              "a_bb_per_100": 1, "b_bb_per_100": 1}],
                                  "b56_14": [{"a_minus_b": 149.0, "se": 60.0,
                                              "a_bb_per_100": 1, "b_bb_per_100": 1}]}, 2.5)
    assert lbr["fcpa14"]["worse"] and not lbr["b56_14"]["worse"]        # z 2.5 is worse


def test_a_no_worse_checks_bench_must_show_its_options_and_its_name_names_its_files():
    expect = NW["bench"]["expect"]
    bench = {"method": {"family": "dcfr+", "alpha": 1.5, "beta": 0.0, "gamma": 2.0},
             "precision": "f32", "seconds": 1.0}
    assert jobmod.expected_fields(bench, expect) == []      # a dict's other keys are free
    assert jobmod.expected_fields(dict(bench, precision="f64"), expect) == [
        "precision: 'f64', 'f32' expected"]
    # A build without the options says nothing of them, or the defaults.
    assert jobmod.expected_fields({"method": {"family": "dcfr"}}, expect) == [
        "method.family: 'dcfr', 'dcfr+' expected", "precision: missing, 'f32' expected"]
    assert jobmod.expected_fields({"method": "dcfr+"}, expect)[0] == \
        "method.family: missing, 'dcfr+' expected"
    for good in ("a3", "dcfr_plus_f32", "x"):
        assert jobmod.check_name(good) is None
    for bad in ("", "A3", "3a", "_a", "a-3", "a3.x", "a 3", "\u00e9t\u00e9", None, 3):
        assert "a lower-case letter" in jobmod.check_name(bad), bad
    for taken in ("f16", "preflop", "pilot", "layout", "blueprint", "reproduce", "fresh"):
        assert "names another step's files" in jobmod.check_name(taken), taken


# --- the checks run -------------------------------------------------------------------------------

def test_the_plans_slots_are_pr60s_pre_registered_ones():
    """pr60_slots.json against PR #60's pre-registration (experiments.md, "Phase 7: the leaf
    tables' layout and f16", with its amendment of Part B's seeds out of Phase 8's ranges), and
    checks.json's slots filled with the same values now that #60 has merged."""
    lay, f16 = PR60["layout"], PR60["f16"]
    assert (lay["bench"]["seed"], lay["bench"]["hands"], lay["bench"]["threads"]) == (7581, 200, 4)
    assert (lay["pilot"]["seed"], lay["pilot"]["deals"]) == (7501, 2000)
    assert [os.path.basename(lay[k]["reference"]) for k in ("bench", "pilot")] == [
        "bench.json", "pilot.json"]
    assert f16["args"] == ["--leaf-values", "f16"]
    assert f16["bench"] == {k: v for k, v in lay["bench"].items() if k != "reference"}
    assert (f16["pilot"]["seed"], f16["pilot"]["deals"]) == (6801, 2000)
    assert f16["size"] == {"z": 3.34, "step": 2000, "min": 4000, "max": 30000}
    assert (f16["seed"], f16["repeat_seed"], f16["margin_bb_per_100"]) == (6810, 6850, 2.0)
    assert f16["lbr"] == {"hands": 1000, "chunks": 10, "z": 2.5,
                          "settings": {"fcpa14": 7300, "b56_14": 7400}}
    assert f16["blueprint"] == {"deals": 2000, "seed": 6891}
    assert set(GATE_LBR) == set(f16["lbr"]["settings"])
    with open(os.path.join(PLAN, "checks.json"), encoding="utf-8") as f:
        plan = json.load(f)
    for slot in ("layout", "f16"):
        assert plan[slot] == PR60[slot], slot
    # Part B's own seeds (the pilot, the chunks, the repeat's, the blueprint's) stay in the 68xx
    # block the amendment moved them to, clear of Phase 7's (71xx to 79xx) and Phase 8's (80xx
    # to 87xx).
    top = f16["repeat_seed"] + f16["size"]["max"] // f16["size"]["step"]
    for seed in (f16["pilot"]["seed"], f16["seed"] + 1, top, f16["blueprint"]["seed"]):
        assert 6800 < seed < 6900, seed
    # The repeat's seeds never meet the match's (at most 15 chunks each).
    assert f16["seed"] + f16["size"]["max"] // f16["size"]["step"] < f16["repeat_seed"]


def test_a3s_no_worse_slot_is_the_planned_one_on_its_own_seeds():
    """runs/a3_solver/no_worse_slot.json against the plan (experiments.md, "A3", "The no-worse
    check on the cloud"): the gate agent with DCFR+ and f32 storage, which its bench must show;
    the layout check's bench; Part B's size, bar and LBR (paired with the gate run's); its own
    seeds in a 69xx block, clear of Part B's (68xx), Phase 7's (71xx to 79xx) and Phase 8's
    (80xx to 87xx)."""
    s = A3_SLOT
    assert s["args"] == ["--method", "dcfr+", "--precision", "f32"]
    assert s["bench"]["expect"] == {"method": {"family": "dcfr+"}, "precision": "f32"}
    lay = PR60["layout"]["bench"]
    assert {k: v for k, v in s["bench"].items() if k != "expect"} == \
        {k: v for k, v in lay.items() if k != "reference"}
    for k in ("size", "margin_bb_per_100", "lbr"):
        assert s[k] == PR60["f16"][k], k
    assert s["margin_bb_per_100"] == 2.0 and s["size"]["z"] == 3.34
    top = s["repeat_seed"] + s["size"]["max"] // s["size"]["step"]
    for seed in (s["pilot"]["seed"], s["seed"] + 1, top, s["blueprint"]["seed"]):
        assert 6900 < seed < 7000, seed
    assert s["seed"] + s["size"]["max"] // s["size"]["step"] < s["repeat_seed"]
    assert top < s["blueprint"]["seed"]
    assert jobmod.check_name("a3") is None


def test_the_checks_run_judges_each_slot_and_writes_the_decision(tmp_path, engine_bin, monkeypatch):
    monkeypatch.setenv("FAKE_NEUTRAL", "--preflop")
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin))
    rc, lines, _ = run_job(cfg, ck, engine_bin)
    assert rc == 0
    d = read(ck, "decision.json")
    assert d["reproduced"] is True
    # Part A: the bench, the pilot and the chunk play as the gate run's did; not to the last
    # digit (AIVAT's and the exploitability's last bits); the times beside the gate run's.
    lay = d["layout"]
    assert lay["passes"] and not lay["bit_identical"] and lay["rule"] == "same_play"
    assert sorted(lay["files"]) == ["bench.json", "match-01.json", "pilot.json"]
    assert all(f["same"] for f in lay["files"].values())
    assert lay["times"]["flop"]["decision_ms_p95"]["faster"] == pytest.approx(3.7)
    assert lay["times"]["pilot.json hands_per_second"]["faster"] == pytest.approx(2.0)
    assert lay["leaf_values"] == "f32" and lay["bench_peak_resident_bytes"] > 22e9
    assert read(ck, "check-layout.json") == lay
    pre = d["preflop"]
    assert pre["no_harm"]["passes"] and pre["passes"]
    assert pre["lbr"]["runs"] == 3 and pre["lbr"]["a_minus_b"] == pytest.approx(-250)
    assert pre["lbr"]["seeds"] == [7401, 7403] and pre["repeat"]["seeds"] == [7421, 7423]
    assert d["slumbot_agent"] == AGENT + ["--preflop", "on"]
    # Part B: H's bench in f16; the pilot's sd (AIVAT SE 1.0 on 2,000 deals: 44.7 a deal)
    # gives 5,578 deals, so 3 chunks of 2,000; H at -0.45 (AIVAT: 0.9 x -0.5) passes, twice.
    f16 = d["f16"]
    assert f16["passes"] and f16["error"] is None and f16["bench"]["leaf_values"] == "f16"
    assert f16["size"]["sd_per_deal"] == pytest.approx(2000 ** 0.5)
    assert f16["size"]["deals"] == 6000
    assert f16["main"]["measure"] == "aivat" and f16["main"]["chunks"] == 3
    assert f16["main"]["h_bb_per_100"] == pytest.approx(-0.45)
    assert f16["main"]["seeds"] == [6811, 6812, 6813]
    assert f16["repeat"]["passes"] and f16["repeat"]["seeds"] == [6851, 6852, 6853]
    assert f16["lbr"]["fcpa14"]["a_minus_b"] == 0 and f16["lbr"]["fcpa14"]["seeds"] == [7301, 7302]
    assert not f16["lbr"]["b56_14"]["worse"] and f16["lbr"]["b56_14"]["runs"] == 2
    assert f16["blueprint"]["peak_resident_bytes"] > 0
    assert read(ck, "check-f16.json") == f16
    assert read(ck, "end.json")["end"] == "checks done"
    names = set(os.listdir(ck))
    for k in (7401, 7402, 7403, 7421, 7422, 7423):
        assert {f"lbr-gate-b56_14-{k}.deals", f"lbr-preflop-b56_14-{k}.json",
                f"compare-preflop-{k}.json"} <= names
    assert {"bench.json", "match-pilot.json", "bench-f16.json", "match-f16-pilot.json",
            "match-f16-01.json", "match-f16-03.json", "match-f16-repeat-03.json",
            "lbr-f16-fcpa14-7302.deals", "compare-f16-b56_14-2.json",
            "match-f16-blueprint.json"} <= names
    f = read(ck, "match-f16-01.json")
    assert f["agents"] == ["search", "search-b"] and f["config"]["shared_randomness"] is True
    assert read(ck, "match-reproduce.json")["config"]["shared_randomness"] is False
    peaks = read(ck, "peaks.json")
    assert peaks["match-reproduce.json"] > 0 and peaks["bench-f16.json"] > 0
    assert not [n for n in names if n.endswith(".tmp")]
    # The tables beside a link to the strategy file, under the names search looks for; the
    # preflop tables' parts kept at the top as artifacts.
    assert os.readlink(ck / "leaf" / STRATEGY) == "/files/" + STRATEGY
    assert os.path.exists(ck / "leaf" / (STRATEGY + ".leaf"))
    assert os.path.exists(ck / "leaf" / (STRATEGY + ".pfleaf"))
    assert {"preflop-part-00000.leafpart", "preflop-part-00001.leafpart"} <= names
    assert sorted(d["slumbot_slots"]) == ["preflop"]
    assert d["no_harm_rule"] == "same_play"
    assert read(ck, "check-reproduce.json")["bit_identical"] is False     # AIVAT's last bits
    assert lines[0]["event"] == "started" and lines[-1]["event"] == "done"
    # Done: a restart with --resume ends at once.
    rc, lines, _ = run_job(cfg, ck, engine_bin, resume=True)
    assert rc == 0 and lines == [{"end": "checks done", "event": "done"}]
    # Another config is refused, and a checkpoint without --resume too.
    assert run_job(dict(cfg, threads=4), ck, engine_bin, resume=True)[0] == 2
    assert run_job(cfg, ck, engine_bin)[0] == 2


def test_a_failed_reproduction_ends_the_checks_and_bars_the_match(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    put_parts(str(ck))

    def change(rep):
        rep["results"][0]["actual_bb_per_100"] += 0.5

    cfg = checks_config(reference(tmp_path, engine_bin, change=change))
    rc, _, _ = run_job(cfg, ck, engine_bin)
    assert rc == 0
    d = read(ck, "decision.json")
    assert d["reproduced"] is False and d["slumbot_agent"] is None
    assert "results[search].actual_bb_per_100" in \
        read(ck, "check-reproduce.json")["differences"][0]
    assert "reproduction failed" in read(ck, "end.json")["end"]
    assert not os.path.exists(ck / "bench.json")


def test_a_layout_check_that_differs_ends_the_checks_and_bars_the_match(tmp_path, engine_bin,
                                                                         monkeypatch):
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin))
    monkeypatch.setenv("FAKE_BENCH_CHANGE", "1")      # the bench plays differently
    assert run_job(cfg, ck, engine_bin)[0] == 0
    d = read(ck, "decision.json")
    assert d["reproduced"] is True and d["layout"]["passes"] is False
    assert d["layout"]["files"]["bench.json"]["differences"][0].startswith(
        "flop.mean_iterations")
    assert d["layout"]["files"]["pilot.json"]["same"]
    assert d["slumbot_agent"] is None and d["preflop"] is None
    end = read(ck, "end.json")
    assert "layout check failed" in end["end"] and list(end["differences"]) == ["bench.json"]
    assert not os.path.exists(ck / "match-preflop.json")


def test_a_build_without_pr60_is_refused_by_the_layout_check(tmp_path, engine_bin, monkeypatch):
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin))
    monkeypatch.setenv("FAKE_OLD_ENGINE", "1")
    assert run_job(cfg, ck, engine_bin)[0] == 0
    end = read(ck, "end.json")
    assert end["end"] == "refused" and "not built from PR #60" in end["why"]
    assert not os.path.exists(ck / "decision.json")
    # Without the layout slot, the f16 check finds the option missing and says so.
    ck = tmp_path / "ck2"
    put_parts(str(ck))
    assert run_job(dict(cfg, layout=None, preflop=None), ck, engine_bin)[0] == 0
    f16 = read(ck, "decision.json")["f16"]
    assert not f16["passes"] and "doesn't have PR #60's option" in f16["error"]
    assert read(ck, "end.json")["end"] == "checks done"
    assert not os.path.exists(ck / "match-f16-pilot.json")


def test_f16_that_loses_too_much_or_feeds_lbr_fails_and_is_reported(tmp_path, engine_bin,
                                                                    monkeypatch):
    ref = reference(tmp_path, engine_bin)
    cfg = checks_config(ref, layout=None, preflop=None)
    monkeypatch.setenv("FAKE_F16_EDGE", "-3")       # H loses 3 bb/100 (2.7 on AIVAT)
    ck = tmp_path / "loses"
    put_parts(str(ck))
    assert run_job(cfg, ck, engine_bin)[0] == 0
    f16 = read(ck, "decision.json")["f16"]
    assert not f16["passes"] and not f16["main"]["passes"] and f16["repeat"] is None
    assert f16["main"]["h_bb_per_100"] == pytest.approx(-2.7)
    assert f16["lbr"] is not None and f16["blueprint"] is not None      # reported anyway
    assert not [n for n in os.listdir(ck) if n.startswith("match-f16-repeat")]
    # The match passes but LBR wins 200 bb/100 more against H (z 4.7): it fails.
    monkeypatch.setenv("FAKE_F16_EDGE", "-0.5")
    monkeypatch.setenv("FAKE_F16_LBR", "200")
    ck = tmp_path / "lbr"
    put_parts(str(ck))
    assert run_job(cfg, ck, engine_bin)[0] == 0
    f16 = read(ck, "decision.json")["f16"]
    assert f16["main"]["passes"] and f16["repeat"]["passes"]
    assert f16["lbr"]["fcpa14"]["worse"] and f16["lbr"]["b56_14"]["worse"]
    assert not f16["passes"]
    # The pilot's sd sets the size: the floor and the cap.
    monkeypatch.delenv("FAKE_F16_LBR")
    for se, deals in (("0.1", 4000), ("5", 30000)):
        monkeypatch.setenv("FAKE_F16_SE", se)
        ck = tmp_path / f"se{se}"
        put_parts(str(ck))
        assert run_job(cfg, ck, engine_bin)[0] == 0
        f16 = read(ck, "decision.json")["f16"]
        assert f16["size"]["deals"] == deals and f16["main"]["chunks"] == deals // 2000


def reader_agrees(tmp_path, cfg, ck, tag="configs"):
    """The reader run on a checks folder: its exit code and summary.json."""
    configs = tmp_path / tag
    configs.mkdir(exist_ok=True)
    (configs / "checks.json").write_text(json.dumps(cfg, sort_keys=True))
    r = subprocess.run([sys.executable, READER, "--checks", str(ck), "--configs", str(configs),
                        "--phase7", str(tmp_path)], capture_output=True, text=True)
    return r.returncode, json.loads((ck / "summary.json").read_text()), r.stdout + r.stderr


def test_a_no_worse_check_plays_part_bs_design_under_its_own_name(tmp_path, engine_bin):
    """Beside f16: H the gate agent with the check's options (side B), its bench showing them
    and its times beside the gate agent's bench; the pilot's size, the match, its repeat, LBR
    paired with the gate run's, a chunk against the blueprint; every file named after the
    check. The gate run's bench (before A3) has no method or precision, and the layout check
    still passes. The reader works it all out the same."""
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin), preflop=None, no_worse={"a3": NW})
    assert run_job(cfg, ck, engine_bin)[0] == 0
    d = read(ck, "decision.json")
    assert d["layout"]["passes"] and d["f16"]["passes"]
    assert "method" not in read(tmp_path, "bench.json")
    assert read(ck, "bench.json")["method"]["family"] == "dcfr"
    nw = d["no_worse"]["a3"]
    assert nw["passes"] and nw["error"] is None and nw["args"] == NW["args"]
    b = nw["bench"]
    assert b["file"] == "bench-a3.json" and b["expect"] == NW["bench"]["expect"]
    assert b["method"]["family"] == "dcfr+" and b["precision"] == "f32"
    assert set(b["times"]) == {"flop", "turn", "river", "bench_seconds"}
    assert b["times"]["bench_seconds"]["gate"] == read(ck, "bench.json")["seconds"]
    assert b["times"]["turn"]["decision_ms_p95"]["check"] == \
        read(ck, "bench-a3.json")["turn"]["decision_ms_p95"]
    # AIVAT SE 1.0 on the pilot's 2,000 deals: 6,000 deals; H at -0.45 passes, twice.
    assert nw["size"]["deals"] == 6000 and nw["main"]["chunks"] == 3
    assert nw["main"]["h_bb_per_100"] == pytest.approx(-0.45)
    assert nw["main"]["seeds"] == [6911, 6912, 6913]
    assert nw["repeat"]["passes"] and nw["repeat"]["seeds"] == [6951, 6952, 6953]
    for setting, base in GATE_LBR.items():
        r = nw["lbr"][setting]
        assert r["paired_with"] == "the gate run's deals" and r["a_minus_b"] == 0
        assert r["seeds"] == [base + 1, base + 2] and not r["worse"]
    assert nw["blueprint"]["file"] == "match-a3-blueprint.json"
    assert nw["blueprint"]["peak_resident_bytes"] > 0
    assert read(ck, "check-a3.json") == nw
    names = set(os.listdir(ck))
    assert {"bench-a3.json", "match-a3-pilot.json", "match-a3-01.json", "match-a3-03.json",
            "match-a3-repeat-03.json", "lbr-a3-fcpa14-7302.deals", "compare-a3-b56_14-2.json",
            "match-a3-blueprint.json"} <= names
    f = read(ck, "match-a3-01.json")
    assert f["agents"] == ["search", "search-b"] and f["config"]["shared_randomness"] is True
    assert f["config"]["seed"] == 6911
    # f16's files and figures are its own still.
    assert read(ck, "check-f16.json") == d["f16"]
    assert d["f16"]["main"]["seeds"] == [6811, 6812, 6813]
    assert read(ck, "end.json")["end"] == "checks done"
    rc, s, out = reader_agrees(tmp_path, cfg, ck)
    assert rc == 0, out
    assert s["differences"] == []
    r = s["checks"]["no_worse"]["a3"]
    assert r["passes"] and r["deals"] == 6000 and r["error"] is None
    assert "no-worse check a3 (`--method dcfr+ --precision f32`, Kevin's no-worse bar)**: " \
           "not worse" in (ck / "summary.md").read_text()
    # A pass the rules don't give is flagged.
    dec = read(ck, "decision.json")
    dec["no_worse"]["a3"]["passes"] = False
    jobmod.write_json(str(ck), "decision.json", dec)
    rc, s, _ = reader_agrees(tmp_path, cfg, ck)
    assert rc == 1 and s["differences"] == ["a3: the rules say True, the job False"]


def test_a_no_worse_check_that_loses_feeds_lbr_or_isnt_in_the_build_fails(tmp_path, engine_bin,
                                                                          monkeypatch):
    cfg = checks_config(reference(tmp_path, engine_bin), layout=None, preflop=None, f16=None,
                        no_worse={"a3": NW})

    def run(tag):
        ck = tmp_path / tag
        put_parts(str(ck))
        assert run_job(cfg, ck, engine_bin)[0] == 0
        assert read(ck, "end.json")["end"] == "checks done"
        rc, s, out = reader_agrees(tmp_path, cfg, ck)
        assert rc == 0 and s["differences"] == [], out
        return ck, read(ck, "decision.json")["no_worse"]["a3"]

    monkeypatch.setenv("FAKE_H_EDGE", "-3")     # H loses 3 bb/100 (2.7 on AIVAT)
    ck, nw = run("loses")
    assert not nw["passes"] and not nw["main"]["passes"] and nw["repeat"] is None
    assert nw["main"]["h_bb_per_100"] == pytest.approx(-2.7)
    assert nw["lbr"] is not None and nw["blueprint"] is not None      # reported anyway
    assert nw["bench"]["times"] is None         # no layout slot: no gate agent's bench here
    assert not [n for n in os.listdir(ck) if n.startswith("match-a3-repeat")]
    # The match passes but LBR wins 200 bb/100 more against H (z 4.7): it fails.
    monkeypatch.setenv("FAKE_H_EDGE", "-0.5")
    monkeypatch.setenv("FAKE_H_LBR", "200")
    ck, nw = run("lbr")
    assert nw["main"]["passes"] and nw["repeat"]["passes"]
    assert nw["lbr"]["fcpa14"]["worse"] and nw["lbr"]["b56_14"]["worse"] and not nw["passes"]
    # A build without A3(a) ignores --precision (search ignores options it doesn't know) and
    # its bench doesn't report it: the check stops after the bench, and says why.
    monkeypatch.delenv("FAKE_H_LBR")
    monkeypatch.setenv("FAKE_NO_PRECISION", "1")
    ck, nw = run("old")
    assert not nw["passes"] and nw["size"] is None and nw["main"] is None
    assert nw["error"] == "H's bench says precision: missing, 'f32' expected: this build " \
                          "doesn't have these options, or ignores them"
    assert nw["bench"]["method"]["family"] == "dcfr+" and nw["bench"]["precision"] is None
    assert not os.path.exists(ck / "match-a3-pilot.json")


def test_a_no_worse_check_named_like_another_steps_files_is_refused(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin), no_worse={"f16": NW, "A3": NW})
    assert run_job(cfg, ck, engine_bin)[0] == 0
    end = read(ck, "end.json")
    assert end["end"] == "refused"
    assert "'f16' names another step's files" in end["why"] and "'A3': a lower-case" in end["why"]
    assert not os.path.exists(ck / "leaf" / (STRATEGY + ".leaf"))
    assert not os.path.exists(ck / "match-reproduce.json")


def test_a_missing_input_ends_the_checks_before_anything_is_played(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin))
    os.unlink(tmp_path / "pilot.json")      # TRAINER_FILES without the gate run's pilot
    os.unlink(tmp_path / "bench.json")      # and its bench
    assert run_job(cfg, ck, engine_bin)[0] == 0
    end = read(ck, "end.json")
    assert end["end"] == "refused" and "2 files the checks read are missing" in end["why"]
    assert "pilot.json" in end["why"] and "bench.json" in end["why"]
    assert not os.path.exists(ck / "leaf" / (STRATEGY + ".leaf"))


def test_f16_lbr_without_the_gate_runs_deals_is_paired_with_lbr_played_here(tmp_path,
                                                                            engine_bin):
    """PR #60's fallback: the gate run's LBR deals missing, or not on the same deals, and LBR
    against L is played here on the same seeds; the report says which. On b56_14 the preflop
    check's runs against the gate agent are the same runs, and are not played twice."""
    cfg = checks_config(reference(tmp_path, engine_bin))
    ck = tmp_path / "missing"
    put_parts(str(ck), lbr=False)      # REUSE_ARTIFACTS without the gate run's LBR deals
    assert run_job(cfg, ck, engine_bin)[0] == 0
    assert read(ck, "end.json")["end"] == "checks done"
    lbr = read(ck, "decision.json")["f16"]["lbr"]
    for setting, base in GATE_LBR.items():
        assert lbr[setting]["paired_with"] == "LBR against L played here"
        assert set(lbr[setting]["played_here"]) == {"1", "2"}
        assert "is not here" in lbr[setting]["played_here"]["1"]
        for k in (1, 2):
            assert (ck / f"lbr-gate-{setting}-{base + k}.deals").exists()
            assert (ck / f"compare-f16-fresh-{setting}-{k}.json").exists()
            assert not (ck / f"compare-f16-{setting}-{k}.json").exists()
        # LBR against L here is the gate run's: the same figures as pairing with its deals.
        assert lbr[setting]["a_minus_b"] == pytest.approx(0.0)
    assert read(ck, "lbr-gate-b56_14-7401.json")["hands"] == F16["lbr"]["hands"]
    assert read(ck, "decision.json")["f16"]["passes"]
    configs = tmp_path / "configs"
    configs.mkdir()
    (configs / "checks.json").write_text(json.dumps(cfg, sort_keys=True))
    r = subprocess.run([sys.executable, READER, "--checks", str(ck), "--configs", str(configs),
                        "--phase7", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "played in this run in runs 1, 2" in (ck / "summary.md").read_text()
    # The gate run's deals are here but on other deals: compare refuses them, and the same.
    ck = tmp_path / "other"
    put_parts(str(ck), lbr_seed=50)
    assert run_job(cfg, ck, engine_bin)[0] == 0
    lbr = read(ck, "decision.json")["f16"]["lbr"]
    assert lbr["fcpa14"]["paired_with"] == "LBR against L played here"
    assert "not played on the same deals" in lbr["fcpa14"]["played_here"]["2"]
    # A resume keeps the reason.
    rc, _, _ = run_job(cfg, ck, engine_bin, resume=True)
    assert rc == 0
    assert "not played on the same deals" in \
        read(ck, "decision.json")["f16"]["lbr"]["b56_14"]["played_here"]["1"]


def test_a_preflop_option_that_changes_play_is_not_used(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin), f16=None)
    assert run_job(cfg, ck, engine_bin)[0] == 0
    d = read(ck, "decision.json")
    assert d["layout"]["passes"]
    assert d["preflop"]["no_harm"]["passes"] is False and d["preflop"]["lbr"] is None
    assert d["slumbot_agent"] == AGENT and d["f16"] is None
    assert not [n for n in os.listdir(ck) if n.startswith(("lbr-gate", "lbr-preflop"))]


def test_the_exact_rule_fails_on_the_last_bits_the_same_play_rule_allows(tmp_path, engine_bin):
    def change(rep):
        rep["results"][0]["aivat"]["bb_per_100"] += 1e-9

    ref = reference(tmp_path, engine_bin, change=change)
    for rule, reproduced in (("same_play", True), ("exact", False)):
        ck = tmp_path / rule
        put_parts(str(ck))
        cfg = checks_config(ref, layout=None, preflop=None, f16=None, no_harm_rule=rule)
        assert run_job(cfg, ck, engine_bin)[0] == 0
        assert read(ck, "decision.json")["reproduced"] is reproduced, rule
        c = read(ck, "check-reproduce.json")
        assert c["rule"] == rule and c["bit_identical"] is False
    ck = tmp_path / "other"
    put_parts(str(ck))
    cfg = checks_config(ref, no_harm_rule="close enough")
    assert run_job(cfg, ck, engine_bin)[0] == 2


def test_without_its_tables_the_preflop_option_fails_and_with_them_they_are_built_once(
        tmp_path, engine_bin, monkeypatch):
    monkeypatch.setenv("FAKE_NEUTRAL", "--preflop")
    ref = reference(tmp_path, engine_bin)
    pre = checks_config(ref)["preflop"]
    # No leaf_tables: the engine refuses --preflop on without <strategy>.pfleaf.
    ck = tmp_path / "none"
    put_parts(str(ck))
    cfg = checks_config(ref, layout=None, f16=None, preflop=dict(pre, leaf_tables=None))
    assert run_job(cfg, ck, engine_bin)[0] == 1
    assert not os.path.exists(ck / "match-preflop.json")
    # With them: built in tables-preflop/, parts kept at the top. A restart after a part was
    # lost from tables-preflop/ (a new machine) puts it back from the top, builds nothing.
    ck = tmp_path / "built"
    put_parts(str(ck))
    cfg = checks_config(ref, layout=None, f16=None)
    assert run_job(cfg, ck, engine_bin)[0] == 0
    assert read(ck, "decision.json")["preflop"]["passes"]
    built = [x for x in os.listdir(ck / "tables-preflop") if x.endswith(".leafpart")]
    assert sorted(built) == ["part-00000.leafpart", "part-00001.leafpart"]
    import shutil
    shutil.rmtree(ck / "tables-preflop")
    os.unlink(ck / "leaf" / (STRATEGY + ".pfleaf"))
    os.unlink(ck / "end.json")
    _, lines, j = run_job(cfg, ck, engine_bin, resume=True)
    ready = [x for x in lines if x.get("event") == "leaf tables ready"]
    assert ready and os.path.exists(ck / "leaf" / (STRATEGY + ".pfleaf"))
    for k in range(2):      # the same files as the artifacts: put back, not built again
        assert os.path.samefile(ck / "tables-preflop" / f"part-{k:05d}.leafpart",
                                ck / f"preflop-part-{k:05d}.leafpart")


def test_slots_left_empty_are_skipped(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin), layout=None, preflop=None, f16=None)
    assert run_job(cfg, ck, engine_bin)[0] == 0
    d = read(ck, "decision.json")
    assert d["reproduced"] and d["slumbot_agent"] == AGENT
    assert sorted(n for n in os.listdir(ck) if n.startswith("match-")) == ["match-reproduce.json"]


def test_the_job_never_builds_leaf_parts(tmp_path, engine_bin, monkeypatch):
    ck = tmp_path / "ck"
    put_parts(str(ck), n=2)
    cfg = checks_config(reference(tmp_path, engine_bin))
    assert run_job(cfg, ck, engine_bin)[0] == 0
    assert "2 leaf table parts on the disk, 3 expected" in read(ck, "end.json")["why"]
    # The parts are there but don't match: the leaf job would build, so it is stopped.
    ck2 = tmp_path / "ck2"
    put_parts(str(ck2))
    monkeypatch.setenv("FAKE_GOOD_PARTS", "1")
    t0 = time.time()
    assert run_job(cfg, ck2, engine_bin)[0] == 0
    assert time.time() - t0 < 30
    assert "only 1 of 3 reused leaf parts match" in read(ck2, "end.json")["why"]


def test_sigterm_stops_a_check_with_75_and_the_restart_goes_on(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfgfile = tmp_path / "checks.json"
    cfgfile.write_text(json.dumps(checks_config(reference(tmp_path, engine_bin), layout=None,
                                                preflop=None, f16=None)))
    env = dict(os.environ, FAKE_SLOW="20", PYTHONPATH=REPO)
    cmd = [sys.executable, "-m", "tools.slumbot.job", "--config", str(cfgfile),
           "--checkpoint-dir", str(ck), "--engine", engine_bin]
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    deadline = time.time() + 30
    while time.time() < deadline and not (ck / "leaf" / ".assembled").exists():
        time.sleep(0.1)
    time.sleep(1.0)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=30)
    assert p.returncode == 75, err
    assert json.loads(out.splitlines()[-1])["event"] == "saved on SIGTERM"
    assert not (ck / "match-reproduce.json").exists()
    env["FAKE_SLOW"] = "0"
    p = subprocess.run(cmd + ["--resume"], env=env, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    assert read(ck, "decision.json")["reproduced"] is True


# --- the Slumbot run ----------------------------------------------------------------------------

def slumbot_config(**over):
    sc = {"seed": 9100, "threads": 8, "min_interval": 1.0, "segment_hands": 20,
          "pilot": {"hands": 30}, "match": {"hands": 50, "pass_if_z_above": -2.5},
          "outage": {"waits_minutes": [1, 2], "pause_after_minutes": 10}}
    sc.update(over)
    return {"stage": "slumbot", "strategy": "/files/strategy-512000000.bps",
            "tables": "/files/k200", "leaf": LEAF, "slumbot": sc}


def ready_for_slumbot(folder, reproduced=True, agent=None, slots=None):
    put_parts(str(folder))
    jobmod.write_json(str(folder), "decision.json", {
        "stage": "checks", "fingerprint": "abc", "reproduced": reproduced,
        "slumbot_agent": (agent or AGENT) if reproduced else None,
        "slumbot_slots": slots or {}})


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


def test_the_slumbot_run_plays_the_pilot_then_the_match(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    ready_for_slumbot(ck)
    server = FakeSlumbot(seed=3)
    clock = Clock()
    rc, lines, j = run_job(slumbot_config(), ck, engine_bin, transport=server, clock=clock,
                           sleep=clock.sleep)
    assert rc == 0
    names = sorted(os.listdir(ck))
    assert [n for n in names if n.startswith("slumbot-pilot")] == [
        "slumbot-pilot-001.jsonl", "slumbot-pilot-002.jsonl"]
    assert [n for n in names if n.startswith("slumbot-main")] == [
        "slumbot-main-001.jsonl", "slumbot-main-002.jsonl", "slumbot-main-003.jsonl"]
    pilot, result = read(ck, "pilot.json"), read(ck, "slumbot.json")
    assert pilot["hands"] == 30 and result["hands"] == 50
    assert pilot["chosen"] in luck.MEASURES
    assert result["decides"]["measure"] == pilot["chosen"]
    assert result["raw"]["BB"]["hands"] + result["raw"]["SB"]["hands"] == 50
    agent = read(ck, "slumbot-agent.json")
    assert agent["agent_args"] == AGENT
    assert "--leaf-choice" in agent["args"] and "--threads" in agent["args"]
    hands = [json.loads(x) for n in names if n.startswith("slumbot-main")
             for x in open(ck / n) if '"type":"hand"' in x]
    assert len(hands) == 50 and all(h["stage"] == "main" for h in hands)
    acted = [h for h in hands if h["decisions"]]
    assert acted and all(len(h["engine"]) == len(h["decisions"]) for h in acted)
    # The draws are the bot's: decision k of main hand n used draw(seed + 1, n, k).
    h = acted[0]
    assert h["engine"][0]["u"] == draw(9101, h["hand"], 0)
    # Slumbot's off-menu raises were answered, and no action was fixed.
    assert any(h["action"].startswith("b250") for h in hands)
    assert result["fixed_actions"] == {}
    # The fake's scores agree with treys (session.check_result) on every hand.
    assert result["checks"]["mismatch"] == 0 and result["checks"]["ok"] == 50
    # The token is in slumbot.token (owner only), never in an artifact or a progress line.
    tok = ck / jobmod.TOKEN_FILE
    assert stat.S_IMODE(os.stat(tok).st_mode) == 0o600
    assert FakeSlumbot.TOKEN in tok.read_text()
    for n in names:
        if n.endswith((".json", ".jsonl")):
            assert FakeSlumbot.TOKEN not in (ck / n).read_text(), n
            # Nor a "token" field: LAUNCH.md's last check greps the hand logs for one.
            assert '"token"' not in (ck / n).read_text(), n
    assert FakeSlumbot.TOKEN not in json.dumps(lines)
    progress = [x for x in lines if "iterations" in x]
    assert progress[-1]["iterations"] == 80 and progress[-1]["target_iterations"] == 80
    # The client kept to one request a second.
    assert clock.t >= server.requests - 1


def test_the_slumbot_run_needs_a_reproduction(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    ready_for_slumbot(ck, reproduced=False)
    rc, _, _ = run_job(slumbot_config(), ck, engine_bin, transport=FakeSlumbot())
    assert rc == 0
    assert "did not reproduce" in read(ck, "end.json")["why"]
    ck2 = tmp_path / "ck2"
    put_parts(str(ck2))
    run_job(slumbot_config(), ck2, engine_bin, transport=FakeSlumbot())
    assert "no decision.json" in read(ck2, "end.json")["why"]


PF_SLOT = {"args": ["--preflop", "on"], "pass_z": -2.5, "leaf_tables": PF_TABLES}


def test_the_slumbot_run_puts_the_preflop_tables_together_and_never_builds_them(
        tmp_path, engine_bin, monkeypatch):
    ck = tmp_path / "ck"
    ready_for_slumbot(ck, agent=AGENT + ["--preflop", "on"], slots={"preflop": PF_SLOT})
    for k in range(2):      # the checks run's parts (REUSE_ARTIFACTS)
        (ck / f"preflop-part-{k:05d}.leafpart").write_bytes(b"flop part")
    clock = Clock()
    rc, _, _ = run_job(slumbot_config(), ck, engine_bin, transport=FakeSlumbot(), clock=clock,
                       sleep=clock.sleep)
    assert rc == 0 and read(ck, "end.json")["end"] == "match played"
    assert os.path.exists(ck / "leaf" / (STRATEGY + ".pfleaf"))
    assert read(ck, "slumbot-agent.json")["agent_args"][-2:] == ["--preflop", "on"]
    # A part missing: refused at once, nothing built on the small machine.
    monkeypatch.setenv("FAKE_PF_SLOW", "60")
    ck2 = tmp_path / "ck2"
    ready_for_slumbot(ck2, agent=AGENT + ["--preflop", "on"], slots={"preflop": PF_SLOT})
    (ck2 / "preflop-part-00000.leafpart").write_bytes(b"flop part")
    t0 = time.time()
    assert run_job(slumbot_config(), ck2, engine_bin, transport=FakeSlumbot())[0] == 0
    assert time.time() - t0 < 30
    assert "only 1 of 2 parts of the preflop slot's leaf tables" in read(ck2, "end.json")["why"]
    assert not os.path.exists(ck2 / "slumbot-agent.json")


def test_an_outage_waits_then_pauses_and_a_restart_goes_on(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    ready_for_slumbot(ck)
    clock = Clock()
    # Requests 40 on fail for good (the client retries each 4 times first).
    server = FakeSlumbot(seed=4, fail=range(40, 10_000))
    rc, lines, _ = run_job(slumbot_config(), ck, engine_bin, transport=server, clock=clock,
                           sleep=clock.sleep)
    assert rc == 0
    paused = read(ck, "paused.json")
    assert paused["stage"] == "pilot" and paused["minutes"] >= 10
    assert lines[-1]["event"] == "paused"
    assert not os.path.exists(ck / "end.json")
    notes = [json.loads(x) for n in sorted(os.listdir(ck)) if n.startswith("slumbot-pilot")
             for x in open(ck / n) if '"outage"' in x]
    # Each try costs the client's own retries (2 + 4 + 8 + 16 s), then the job waits 1, 2, 2 min.
    gaps = [b["minutes"] - a["minutes"] for a, b in zip(notes, notes[1:])]
    assert notes[0]["minutes"] == 0
    assert gaps[:3] == [pytest.approx(1.5), pytest.approx(2.5), pytest.approx(2.5)]
    done = paused["hands"]
    # Slumbot is back: the restart (launch --force, with --resume) goes on from the hands done.
    server2 = FakeSlumbot(seed=5)
    rc, lines, _ = run_job(slumbot_config(), ck, engine_bin, resume=True, transport=server2,
                           clock=clock, sleep=clock.sleep)
    assert rc == 0 and not os.path.exists(ck / "paused.json")
    assert read(ck, "pilot.json")["hands"] == 30 and read(ck, "slumbot.json")["hands"] == 50
    assert server2.hands <= 80 - done + 5


def test_sigterm_in_a_hand_gives_it_up_and_the_restart_notes_it(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    ready_for_slumbot(ck)
    clock = Clock()
    holder = {}

    def on_request(n):
        if n == 25:
            holder["job"].on_signal(signal.SIGTERM, None)

    server = FakeSlumbot(seed=6, on_request=on_request)
    out = io.StringIO()
    j = jobmod.Job(slumbot_config(), str(ck), resume=False, engine=engine_bin, out=out,
                   transport=server, clock=clock, sleep=clock.sleep)
    holder["job"] = j
    assert j.run() == 75
    assert json.loads(out.getvalue().splitlines()[-1])["event"] == "saved on SIGTERM"
    assert json.loads((ck / jobmod.TOKEN_FILE).read_text())["in_hand"] is True
    rc, _, _ = run_job(slumbot_config(), ck, engine_bin, resume=True,
                       transport=FakeSlumbot(seed=7), clock=clock, sleep=clock.sleep)
    assert rc == 0
    cut = [json.loads(x) for x in open(ck / "slumbot-pilot-001.jsonl") if "hand_cut_off" in x]
    assert len(cut) == 1
    assert read(ck, "slumbot.json")["hands"] == 50


def test_three_hands_in_a_row_that_fail_end_the_match(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    ready_for_slumbot(ck)
    clock = Clock()
    server = FakeSlumbot(seed=8, reject=range(1, 10_000))
    rc, _, _ = run_job(slumbot_config(), ck, engine_bin, transport=server, clock=clock,
                       sleep=clock.sleep)
    assert rc == 0
    end = read(ck, "end.json")
    assert end["end"] == "refused" and "3 pilot hands in a row" in end["why"]
    aborted = [json.loads(x) for x in open(ck / "slumbot-pilot-001.jsonl") if "aborted" in x]
    assert len(aborted) == 3


def test_fake_slumbot_scores_hands_as_poker_does():
    def r(cards):
        return rank7(cards.split())
    assert r("As Ks Qs Js Ts 2c 3d") < r("9h 9d 9c 9s 2c 3d 4h")      # royal flush, quads
    assert r("2c 2d 3h 3s 3c 9h Kd") < r("Ah Kh Qh Jh 9h 2c 3d")       # a full house, a flush
    assert r("Ah 2d 3c 4s 5h 9d Kc") < r("Kh Kd 7c 7s 2h 3d 4c")       # a wheel beats two pair
    assert r("Ah Ad 7c 7s 2h 3d 4c") < r("Kh Kd 7c 7s 2h 3d 4c")       # higher two pair
    assert r("Ah Kd 9c 7s 5h 3d 2c") == r("Ac Kh 9d 7c 5s 3h 2d")      # a split


# --- the reader ---------------------------------------------------------------------------------

READER = os.path.join(REPO, "docs", "research", "runs", "phase7_slumbot", "slumbot_gate.py")


def test_the_reader_agrees_with_the_job_and_flags_what_doesnt(tmp_path, engine_bin, monkeypatch):
    import importlib.util
    import shutil
    spec = importlib.util.spec_from_file_location("slumbot_gate", READER)
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    monkeypatch.setenv("FAKE_NEUTRAL", "--preflop")
    configs = tmp_path / "configs"
    configs.mkdir()
    ref = reference(tmp_path, engine_bin)
    cfg, scfg = checks_config(ref), slumbot_config()
    (configs / "checks.json").write_text(json.dumps(cfg, sort_keys=True))
    (configs / "slumbot.json").write_text(json.dumps(scfg, sort_keys=True))
    ck, sl = tmp_path / "ck", tmp_path / "sl"
    put_parts(str(ck))
    assert run_job(cfg, ck, engine_bin)[0] == 0
    put_parts(str(sl))
    # REUSE_ARTIFACTS: the checks run's decision and its preflop tables' parts.
    for n in ["decision.json"] + [n for n in os.listdir(ck) if n.startswith("preflop-part-")]:
        shutil.copy(ck / n, sl / n)
    clock = Clock()
    assert run_job(scfg, sl, engine_bin, transport=FakeSlumbot(seed=3), clock=clock,
                   sleep=clock.sleep)[0] == 0
    args = ["--checks", str(ck), "--slumbot", str(sl), "--configs", str(configs),
            "--phase7", str(tmp_path)]      # the gate run's match-01, bench and pilot
    assert gate.main(args) == 0
    s = json.loads((sl / "summary.json").read_text())
    assert s["differences"] == []
    c = s["checks"]
    assert c["slumbot_agent"] == read(ck, "decision.json")["slumbot_agent"]
    assert c["layout"]["passes"] and not c["layout"]["bit_identical"]
    assert c["preflop"]["passes"] and c["f16"]["passes"] and c["f16"]["deals"] == 6000
    assert c["slumbot_slots"] == ["preflop"]
    assert c["no_harm_rule"] == "same_play"
    md = (sl / "summary.md").read_text()
    assert "Part A" in md and "Part B" in md and "| flop decision_ms_p95 |" in md
    assert s["slumbot"]["chosen"] == read(sl, "pilot.json")["chosen"]
    assert s["slumbot"]["finished"] and s["slumbot"]["hands"] == 50
    assert "# Phase 7: the Slumbot match" in (sl / "summary.md").read_text()
    # A logged action its draw doesn't give is flagged.
    seg = sl / "slumbot-main-001.jsonl"
    lines = seg.read_text().splitlines()
    for i, line in enumerate(lines):
        rec = json.loads(line)
        if rec.get("type") == "hand" and rec["engine"]:
            d = rec["engine"][0]
            d["chosen"] = next(c for c, _ in d["probs"] if c != d["chosen"])
            lines[i] = json.dumps(rec)
            break
    seg.write_text("\n".join(lines) + "\n")
    assert gate.main(args) == 1
    assert "draw" in json.loads((sl / "summary.json").read_text())["differences"][0]
    # So is a decision the rules don't give, and a config that isn't the one launched.
    dec = read(ck, "decision.json")
    dec["slumbot_agent"] = AGENT
    jobmod.write_json(str(ck), "decision.json", dec)
    checks_only = ["--checks", str(ck), "--configs", str(configs), "--phase7", str(tmp_path)]
    assert gate.main(checks_only) == 1
    diffs = json.loads((ck / "summary.json").read_text())["differences"]
    assert any("slumbot_agent" in d for d in diffs)
    dec = read(ck, "decision.json")
    dec["slumbot_agent"], dec["slumbot_slots"] = s["checks"]["slumbot_agent"], {}
    jobmod.write_json(str(ck), "decision.json", dec)
    assert gate.main(checks_only) == 1
    diffs = json.loads((ck / "summary.json").read_text())["differences"]
    assert diffs and all("slumbot_slots" in d for d in diffs)
    # The f16 reading worked out again: a pass the rules don't give is flagged.
    dec = read(ck, "decision.json")
    dec["slumbot_slots"] = {"preflop": cfg["preflop"]}
    dec["f16"]["passes"] = False
    jobmod.write_json(str(ck), "decision.json", dec)
    assert gate.main(checks_only) == 1
    assert json.loads((ck / "summary.json").read_text())["differences"] == [
        "f16: the rules say True, the job False"]
    (configs / "checks.json").write_text(json.dumps(dict(cfg, threads=8), sort_keys=True))
    assert gate.main(checks_only) == 1
    assert "fingerprint" in json.loads((ck / "summary.json").read_text())["differences"][0]
