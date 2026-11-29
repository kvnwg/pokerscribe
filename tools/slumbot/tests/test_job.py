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

from fake_slumbot import FakeSlumbot, rank7  # this folder (pytest puts it on the path)

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE_ENGINE = os.path.join(HERE, "fake_engine.py")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


@pytest.fixture
def engine_bin(tmp_path, monkeypatch):
    path = tmp_path / "search"
    path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE_ENGINE}" "$@"\n')
    path.chmod(0o755)
    for k in ("FAKE_PARTS", "FAKE_GOOD_PARTS", "FAKE_NEUTRAL", "FAKE_SLOW", "FAKE_PF_PARTS",
              "FAKE_PF_SLOW"):
        monkeypatch.delenv(k, raising=False)
    return str(path)


AGENT = ["--leaf-choice", "both", "--play", "average", "--flop-iterations", "400"]
LEAF = {"deals": 1000, "seed": 7, "lanes": 16, "part_nodes": 256, "parts": 3}
PF_TABLES = {"start": "flop", "deals": 1000, "seed": 7, "lanes": 16}
STRATEGY = "strategy-512000000.bps"


def put_parts(folder, n=3):
    os.makedirs(folder, exist_ok=True)
    for k in range(1, n + 1):
        with open(os.path.join(folder, f"part-{k:05d}.leafpart"), "wb") as f:
            f.write(b"part" * 10)


def reference(tmp_path, engine_bin, seed=7601, change=None):
    """Phase 7's match-01.json, as the fake engine plays it."""
    out = tmp_path / "match-01.json"
    subprocess.run([engine_bin, "match", "--deals", "2000", "--seed", str(seed), "--threads",
                    "0", "--against", "blueprint", "--out", str(out)] + AGENT, check=True,
                   capture_output=True)
    if change:
        rep = json.loads(out.read_text())
        change(rep)
        out.write_text(json.dumps(rep))
    return str(out)


def checks_config(ref, **over):
    cfg = {"stage": "checks", "strategy": "/files/strategy-512000000.bps", "tables": "/files/k200",
           "leaf": LEAF, "agent": AGENT, "threads": 0,
           "reproduce": {"deals": 2000, "seed": 7601, "reference": ref},
           "layout": {"args": ["--leaf-layout", "side"], "prepare": None},
           "preflop": {"args": ["--preflop", "on"], "pass_z": -2.5, "leaf_tables": PF_TABLES,
                       "lbr": {"setting": "b56_14", "hands": 1000, "seeds": [7401, 3],
                               "repeat_seeds": [7421, 3]}},
           "f16": {"args": ["--f16", "on"], "prepare": None, "deals": 2000, "chunks": 2,
                   "seed": 8000, "z": -2.5, "margin_bb_per_100": 5}}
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
    j = luck.judge(rep, "raw", 2.5)
    assert j["passes"] == (rep["raw"]["z"] >= 2.5)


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


# --- the checks run -------------------------------------------------------------------------------

def test_the_checks_run_judges_each_slot_and_writes_the_decision(tmp_path, engine_bin, monkeypatch):
    monkeypatch.setenv("FAKE_NEUTRAL", "--leaf-layout,--preflop,--f16")
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin))
    rc, lines, _ = run_job(cfg, ck, engine_bin)
    assert rc == 0
    d = read(ck, "decision.json")
    assert d["reproduced"] is True
    assert d["layout"]["passes"] and d["layout"]["speed_up"] == pytest.approx(2.0)
    pre = d["preflop"]
    assert pre["no_harm"]["passes"] and pre["passes"]
    assert pre["lbr"]["runs"] == 3 and pre["lbr"]["a_minus_b"] == pytest.approx(-250)
    assert pre["lbr"]["seeds"] == [7401, 7403] and pre["repeat"]["seeds"] == [7421, 7423]
    assert d["slumbot_agent"] == AGENT + ["--leaf-layout", "side", "--preflop", "on"]
    assert d["f16"]["passes"] and d["f16"]["measure"] == "aivat"
    assert d["f16"]["f16_bb_per_100"] == pytest.approx(-0.45)       # AIVAT: side B's 0.5 x 0.9
    assert read(ck, "end.json")["end"] == "checks done"
    names = set(os.listdir(ck))
    for k in (7401, 7402, 7403, 7421, 7422, 7423):
        assert {f"lbr-gate-b56_14-{k}.deals", f"lbr-preflop-b56_14-{k}.json",
                f"compare-preflop-{k}.json"} <= names
    assert {"match-f16-01.json", "match-f16-02.json"} <= names
    assert read(ck, "match-f16-01.json")["agents"] == ["search", "search-b"]
    assert not [n for n in names if n.endswith(".tmp")]
    # The tables beside a link to the strategy file, under the names search looks for; the
    # preflop tables' parts kept at the top as artifacts.
    assert os.readlink(ck / "leaf" / STRATEGY) == "/files/" + STRATEGY
    assert os.path.exists(ck / "leaf" / (STRATEGY + ".leaf"))
    assert os.path.exists(ck / "leaf" / (STRATEGY + ".pfleaf"))
    assert {"preflop-part-00000.leafpart", "preflop-part-00001.leafpart"} <= names
    assert sorted(d["slumbot_slots"]) == ["layout", "preflop"]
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
    assert "search.actual_bb_per_100" in read(ck, "check-reproduce.json")["differences"][0]
    assert "reproduction failed" in read(ck, "end.json")["end"]
    assert not os.path.exists(ck / "match-layout.json")


def test_a_preflop_option_that_changes_play_is_not_used(tmp_path, engine_bin, monkeypatch):
    monkeypatch.setenv("FAKE_NEUTRAL", "--leaf-layout")
    ck = tmp_path / "ck"
    put_parts(str(ck))
    cfg = checks_config(reference(tmp_path, engine_bin), f16=None)
    assert run_job(cfg, ck, engine_bin)[0] == 0
    d = read(ck, "decision.json")
    assert d["preflop"]["no_harm"]["passes"] is False and d["preflop"]["lbr"] is None
    assert d["slumbot_agent"] == AGENT + ["--leaf-layout", "side"] and d["f16"] is None
    assert not [n for n in os.listdir(ck) if n.startswith("lbr-")]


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


def test_leaf_with_preflop_on_is_refused_on_either_side():
    f = jobmod.leaf_with_preflop
    assert f(["match", "--preflop", "on", "--leaf", "x.leaf"]) == "A"
    assert f(["match", "--preflop", "on", "--b-leaf", "y.leaf"]) == "B"     # B has A's options
    assert f(["match", "--preflop", "on", "--b-preflop", "off", "--b-leaf", "y"]) is None
    assert f(["match", "--b-preflop", "on", "--b-leaf", "y"]) == "B"
    assert f(["match", "--preflop", "on", "--prune", "0.001"]) is None
    assert f(["match", "--leaf", "x.leaf", "--preflop", "off"]) is None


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
          "pilot": {"hands": 30}, "match": {"hands": 50, "pass_z": 2.5},
          "outage": {"waits_minutes": [1, 2], "pause_after_minutes": 10}}
    sc.update(over)
    return {"stage": "slumbot", "strategy": "/files/strategy-512000000.bps",
            "tables": "/files/k200", "leaf": LEAF, "slumbot": sc}


def ready_for_slumbot(folder, reproduced=True, agent=None, slots=None):
    put_parts(str(folder))
    jobmod.write_json(str(folder), "decision.json", {
        "stage": "checks", "fingerprint": "abc", "reproduced": reproduced,
        "slumbot_agent": (agent or AGENT + ["--leaf-layout", "side"]) if reproduced else None,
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
    assert agent["agent_args"] == AGENT + ["--leaf-layout", "side"]
    assert "--leaf-layout" in agent["args"] and "--threads" in agent["args"]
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


def test_the_slumbot_run_refuses_leaf_with_preflop_on(tmp_path, engine_bin):
    ck = tmp_path / "ck"
    ready_for_slumbot(ck, agent=AGENT + ["--leaf", "other.leaf", "--preflop", "on"],
                      slots={"preflop": PF_SLOT})
    for k in range(2):
        (ck / f"preflop-part-{k:05d}.leafpart").write_bytes(b"flop part")
    assert run_job(slumbot_config(), ck, engine_bin, transport=FakeSlumbot())[0] == 0
    assert "--leaf with --preflop on" in read(ck, "end.json")["why"]
    assert not os.path.exists(ck / "slumbot-agent.json")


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
    monkeypatch.setenv("FAKE_NEUTRAL", "--leaf-layout,--preflop,--f16")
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
            "--reference", ref, "--phase7", str(tmp_path / "no-phase7")]
    assert gate.main(args) == 0
    s = json.loads((sl / "summary.json").read_text())
    assert s["differences"] == []
    assert s["checks"]["slumbot_agent"] == read(ck, "decision.json")["slumbot_agent"]
    assert s["checks"]["preflop"]["passes"] and s["checks"]["f16"]["passes"]
    assert s["checks"]["slumbot_slots"] == ["layout", "preflop"]
    assert s["checks"]["no_harm_rule"] == "same_play"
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
    assert gate.main(["--checks", str(ck), "--configs", str(configs), "--reference", ref]) == 1
    diffs = json.loads((ck / "summary.json").read_text())["differences"]
    assert any("slumbot_agent" in d for d in diffs)
    dec = read(ck, "decision.json")
    dec["slumbot_agent"], dec["slumbot_slots"] = s["checks"]["slumbot_agent"], {}
    jobmod.write_json(str(ck), "decision.json", dec)
    assert gate.main(["--checks", str(ck), "--configs", str(configs), "--reference", ref]) == 1
    diffs = json.loads((ck / "summary.json").read_text())["differences"]
    assert diffs and all("slumbot_slots" in d for d in diffs)
    (configs / "checks.json").write_text(json.dumps(dict(cfg, threads=8), sort_keys=True))
    assert gate.main(["--checks", str(ck), "--configs", str(configs), "--reference", ref]) == 1
    assert "fingerprint" in json.loads((ck / "summary.json").read_text())["differences"][0]
