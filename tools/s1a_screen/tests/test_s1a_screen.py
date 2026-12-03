"""Tests for the S1a repair screen (``tools/s1a_screen/job.py``): the config against the
pre-registration and the seed registry, every refusal, the statistics (Benjamini-Hochberg, the
paired LBR6 difference, the fixes' contrasts), the job in order on stand-ins
(``fake_screen_tools.py``) with its verdicts, the purified file written again on a new
machine, a failed command, SIGTERM with the restart, and the tools/cloud settings example."""
from __future__ import annotations

import copy
import hashlib
import importlib
import importlib.machinery
import importlib.util
import json
import math
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.phase8_gate.job import Refused
from tools.s1a_screen import job

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_screen_tools.py")
SCREEN = os.path.join(REPO, "docs", "research", "runs", "phase8b", "s1a", "screen")
PHASE8 = os.path.join(REPO, "docs", "research", "runs", "phase8")
BASE = "strategy-1024000000.bps"
ARMS = ["N", "L", "P", "NL", "NP", "LP", "NLP"]


def config(name: str = "screen.json") -> dict:
    with open(os.path.join(SCREEN, name)) as f:
        return json.load(f)


def allocation(name: str) -> dict:
    with open(os.path.join(REPO, "docs", "research", "seeds.json")) as f:
        return next(a for a in json.load(f)["allocations"] if a["name"] == name)


def module_file() -> str:
    """The compiled pokerscribe_engine module installed for the tests (python.yml builds it),
    the file the fake cargo "builds" (as in tools/phase8_gate/tests/test_g4.py)."""
    spec = importlib.util.find_spec("pokerscribe_engine")
    assert spec is not None and spec.origin, "the Rust bindings are not installed"
    importlib.import_module("pokerscribe_engine")
    compiled = tuple(importlib.machinery.EXTENSION_SUFFIXES)
    for name in ("pokerscribe_engine.pokerscribe_engine", "pokerscribe_engine"):
        path = getattr(sys.modules.get(name), "__file__", None) or ""
        if path.endswith(compiled):
            return path
    raise AssertionError(f"no compiled pokerscribe_engine module under {spec.origin}")


# --- the config and the plan ----------------------------------------------------------------------

def test_the_table_lists_are_simulates():
    from tools import simulate
    assert job.TRAINING_TABLES == simulate.TUNING_TABLES
    assert job.HELD_OUT_TABLES == simulate.HELD_OUT_TABLES


def test_the_config_holds_the_pre_registered_screen():
    """The pre-registration (experiments.md): Mark 3 by its size and sha256 (Phase 8's
    records), the three fixes and their seven combinations, the seven training tables at
    40,000 hands each on their own seeds, LBR6-wide-T, the arena among five Mark 3, BH at
    q = 0.10, the no-worse bar, the provisional Te, decision speed, and G4's bindings."""
    c = config()
    assert c["format"] == job.FORMAT
    with open(os.path.join(PHASE8, "results", "gate1", "gate-plan.json")) as f:
        plan = json.load(f)
    assert c["base"] == {"file": BASE, "bytes": 5_881_958_696,
                         "sha256": plan["sha256"][str(plan["last"])]}
    assert plan["last"] == 1_024_000_000
    sizes = [json.loads(x) for x in open(os.path.join(PHASE8, "results", "calibration",
                                                      "stages.jsonl")) if x.strip()]
    assert any(s.get("event") == "stage" and s["iterations"] == 1_024_000_000
               and s["strategy_bytes"] == c["base"]["bytes"] for s in sizes)
    assert c["tables_dir"] is None      # the file's own: TRAINER_FILES installs k200 there
    assert c["fixes"] == {"N": {"read": "never-all-in"}, "L": {"read": "last-node"},
                          "P": {"post": "purify"}}
    assert c["arms"] == ARMS
    t = c["tables"]
    assert tuple(t["names"]) == job.TRAINING_TABLES
    assert (t["hands"], t["first_seed"], t["jobs"]) == (40_000, 1_301_101, 64)
    assert c["lbr6"] == {"settings": "wide-t", "deals": 50_000, "seed": 1_301_111,
                         "threads": None}
    assert c["arena"] == {"deals": 1_000_000, "seed": 1_301_121, "threads": None}
    assert c["latency"] == {"bots": ["tag", "tag-loose", "mixed", "mixed-loose", "random"],
                            "deals": 2_000, "seed": 1_301_131, "deadline_ms": 10_000}
    assert c["rules"] == {"q": 0.10, "no_worse": {"margin": 2.0, "z": 2.5},
                          "no_loss": {"z": 1.96}, "exploiter": {"te": 20.0, "z": 1.96}}
    assert c["scripts"] == {"compare": "tools/compare.py"}
    with open(os.path.join(PHASE8, "gate2.json")) as f:
        assert c["bindings"] == json.load(f)["bindings"]
    p = job.derive_plan(c)
    assert [a["arm"] for a in p["arms"]] == ARMS
    got = {a["arm"]: (a["file"], a["read"]) for a in p["arms"]}
    purified = job.post_file(BASE)
    assert got == {"N": (BASE, "never-all-in"), "L": (BASE, "last-node"), "P": (purified, None),
                   "NL": (BASE, "never-all-in+last-node"), "NP": (purified, "never-all-in"),
                   "LP": (purified, "last-node"), "NLP": (purified, "never-all-in+last-node")}
    assert p["tables"] == {name: 1_301_101 + i for i, name in enumerate(job.TRAINING_TABLES)}


@pytest.mark.parametrize("name, alloc", [
    ("screen.json", "s1a-repair-screen"),
    ("free_check/screen-free.json", "s1a-repair-screen-free-check"),
])
def test_the_seeds_are_registered(name, alloc):
    """Every seed the config uses is in its allocation, which is the config's range, inside
    S1a's part of the block, and no other allocation's."""
    from tools import seeds
    c = config(name)
    a = allocation(alloc)
    assert c["seed_range"] == a["seeds"] and a["milestone"] == "S1a"
    used = job.all_seeds(c)
    assert len(set(used)) == len(used)
    assert all(a["seeds"][0] <= s <= a["seeds"][1] for s in used)
    registry = seeds.load()
    for other in registry["allocations"]:
        if other["name"] == alloc:
            continue
        lo, hi = other["seeds"]
        assert not any(lo <= s <= hi for s in used), other["name"]


def test_the_free_check_config_is_the_screen_at_small_sizes():
    """Safeguard 2: every step of the paid run, the same rules and opponents, smaller."""
    paid, free = config(), config("free_check/screen-free.json")
    for key in ("format", "fixes", "arms", "rules", "scripts"):
        assert free[key] == paid[key], key
    assert free["tables"]["names"] == paid["tables"]["names"]
    assert free["lbr6"]["settings"] == paid["lbr6"]["settings"]
    assert free["latency"]["bots"] == paid["latency"]["bots"]
    job.derive_plan(free)


def good() -> dict:
    return config()


@pytest.mark.parametrize("change, words", [
    (lambda c: c.update(format="s1a-screen/0"), "format"),
    (lambda c: c.update(arms=["N", "L", "P"]), "every combination"),
    (lambda c: c.update(arms=list(reversed(ARMS))), "every combination"),
    (lambda c: c["fixes"].update(Q={"read": "sometimes"}), "read rule"),
    (lambda c: c["fixes"].update(Q={"post": "threshold:0.1"}), "purify"),
    (lambda c: c["fixes"].update(Q={"read": "last-node", "post": "purify"}), "one of them"),
    (lambda c: c["fixes"].update(n={"read": "last-node"}), "capital"),
    (lambda c: c["tables"].update(names=["mixed", "heldout"]), "held-out"),
    (lambda c: c["tables"].update(names=["regulars"] + c["tables"]["names"]), "held-out"),
    (lambda c: c["tables"].update(names=c["tables"]["names"][:6]), "seven training"),
    (lambda c: c["tables"].update(names=list(reversed(c["tables"]["names"]))), "seven training"),
    (lambda c: c["tables"].update(hands=0), "positive"),
    (lambda c: c["lbr6"].update(seed=1_301_101), "repeat"),
    (lambda c: c["arena"].update(seed=1_301_300), "outside the registered range"),
    (lambda c: c["lbr6"].update(settings="wide-h"), "wide-H"),
    (lambda c: c["rules"].update(q=0.0), "q is in"),
    (lambda c: c["rules"]["no_loss"].update(z=0.0), "no_loss's z must be positive"),
    (lambda c: c["base"].pop("sha256"), "sha256"),
])
def test_a_config_off_the_pre_registration_is_refused(change, words):
    c = good()
    change(c)
    if "Q" in c["fixes"] or "n" in c["fixes"]:
        c["arms"] = job.all_arms(list(c["fixes"]))
    with pytest.raises(Refused, match=words):
        job.derive_plan(c)


# --- the statistics ---------------------------------------------------------------------------------

def test_benjamini_hochberg():
    """The step-up rule: the largest rank under its bar takes every smaller p with it, even
    one above its own bar; nothing is read until every p is known."""
    ps = {"a": 0.001, "b": 0.03, "c": 0.024, "d": 0.5, "e": 0.9}
    r = job.benjamini_hochberg(ps, 0.10)
    # Sorted: a 0.001 (bar 0.02), c 0.024 (0.04), b 0.03 (0.06), d 0.5 (0.08), e 0.9 (0.1).
    assert [k for k in sorted(r, key=lambda k: r[k]["rank"])] == ["a", "c", "b", "d", "e"]
    assert {k for k, v in r.items() if v["discovery"]} == {"a", "b", "c"}
    ps = {"a": 0.021, "b": 0.019, "c": 0.9}
    r = job.benjamini_hochberg(ps, 0.10)
    assert {k for k, v in r.items() if v["discovery"]} == {"a", "b"}   # 0.021 <= 2 x 0.1 / 3
    assert {k for k, v in job.benjamini_hochberg({"a": 0.04, "b": 0.5}, 0.05).items()
            if v["discovery"]} == set()
    assert job.benjamini_hochberg({"a": 0.01, "b": None}, 0.10) == {}


def test_one_sided_p_values_and_the_guards():
    assert abs(job.p_better({"bb_per_100": 2.5, "se": 1.0}) - 0.00621) < 1e-5
    assert abs(job.p_lower({"bb_per_100": -2.5, "se": 1.0}) - 0.00621) < 1e-5
    assert job.p_better({"bb_per_100": 0.0, "se": 1.0}) == 0.5
    assert job.p_better(None) is None and job.p_lower({"bb_per_100": 1.0, "se": 0}) is None
    assert job.no_worse({"bb_per_100": 0.0, "se": 0.79}, 2.0, 2.5)
    assert not job.no_worse({"bb_per_100": 0.0, "se": 0.81}, 2.0, 2.5)
    assert job.exploiter_ok({"bb_per_100": 10.0, "se": 5.0}, 20.0, 1.96)
    assert not job.exploiter_ok({"bb_per_100": 10.3, "se": 5.0}, 20.0, 1.96)
    assert job.no_worse(None, 2.0, 2.5) is None
    # The table guard: no loss shown at one-sided 2.5%.
    assert job.no_loss({"bb_per_100": -1.9, "se": 1.0}, 1.96)
    assert not job.no_loss({"bb_per_100": -2.0, "se": 1.0}, 1.96)
    assert job.no_loss(None, 1.96) is None


def rows(values, hands=6):
    return [{"deal": d, "hands": hands, "all_in_equity": v * hands, "a6": v * hands / 2}
            for d, v in enumerate(values)]


def test_lbr6_readings_and_the_paired_difference():
    """Chips over the 100-chip blind and the deal's hands, in bb/100; the difference by deal,
    with its correlation; the rows' mean checked against the report."""
    text = "deal,hands,actual,all_in_equity,a6,averaged\n1,6,0,600,300,6\n0,6,0,1200,600,6\n"
    r = job.parse_deal_rows(text)
    assert [x["deal"] for x in r] == [0, 1]
    assert job.per_deal(r, "all_in_equity") == [200.0, 100.0]
    reading = job.lbr6_reading({"all_in_equity": {"bb_per_100": 150.0, "se": 50.0},
                                "a6": {"bb_per_100": 75.0, "se": 1.0}}, r)
    assert reading["all_in_equity"]["rows_match"] and reading["a6"]["rows_match"]
    assert abs(reading["all_in_equity"]["bb_per_100"] - 150.0) < 1e-9
    bad = job.lbr6_reading({"all_in_equity": {"bb_per_100": 1.5}, "a6": {}}, r)
    assert not bad["all_in_equity"]["rows_match"] and not bad["a6"]["rows_match"]
    base = rows([100.0, 300.0, 200.0, 400.0])
    arm = rows([110.0, 290.0, 230.0, 410.0])
    d = job.paired_difference(base, arm, "all_in_equity")
    diffs = [10.0, -10.0, 30.0, 10.0]
    m = sum(diffs) / 4
    sd = math.sqrt(sum((x - m) ** 2 for x in diffs) / 3)
    assert abs(d["bb_per_100"] - m) < 1e-9 and abs(d["se"] - sd / 2) < 1e-9
    assert d["correlation"] > 0.95
    assert job.paired_difference(base, arm[:3], "all_in_equity") is None


def test_the_fixes_contrasts_are_hand_by_hand():
    units = [("mixed", 0)] * 3 + [("mixed", 1)] * 3
    n = ([0.1, 0.2, 0.0, 0.1, 0.3, 0.1], units)
    nl = ([0.2, 0.2, 0.1, 0.1, 0.4, 0.1], units)
    alone = job.contrast(n, None)
    assert abs(alone["bb_per_100"] - 100 * sum(n[0]) / 6) < 1e-9
    given = job.contrast(nl, n)
    assert abs(given["bb_per_100"] - 100 * 0.3 / 6) < 1e-9
    assert job.contrast(nl, ([0.0] * 6, [("mixed", 9)] * 6)) is None
    assert job.contrast(None, n) is None


def test_all_arms_and_settings():
    assert job.all_arms(["N", "L", "P"]) == ARMS
    c = good()
    assert job.arm_setting(c, "LP") == {"arm": "LP", "file": job.post_file(BASE),
                                        "read": "last-node", "post": "purify"}
    c["fixes"] = {"L": {"read": "last-node"}, "N": {"read": "never-all-in"}}
    assert job.arm_setting(c, "LN")["read"] == "never-all-in+last-node"


# --- the job on stand-ins ---------------------------------------------------------------------------

def wrapper(path: str, kind: str, executable: bool = False) -> str:
    if executable:
        with open(path, "w") as f:
            f.write(f"#!/bin/sh\nexec {sys.executable} {FAKE} {kind} \"$@\"\n")
        os.chmod(path, 0o755)
    else:
        with open(path, "w") as f:
            f.write(f"import runpy, sys\nsys.argv = [{FAKE!r}, {kind!r}] + sys.argv[1:]\n"
                    f"runpy.run_path({FAKE!r}, run_name='__main__')\n")
    return path


def setup(tmp_path, **changes) -> tuple:
    """D with a stand-in Mark 3, a fake meminfo, and the paid config at small sizes pointing at
    the stand-ins: (config, folder, env, engine)."""
    folder = tmp_path / "D"
    folder.mkdir(parents=True)
    data = b"Mark 3, standing in\n"
    (folder / BASE).write_bytes(data)
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal:       64000000 kB\nMemAvailable:   60000000 kB\n")
    tools = tmp_path / "tools"
    tools.mkdir()
    c = config()
    c["base"].update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    c["scripts"] = {"compare": wrapper(str(tools / "compare.py"), "compare")}
    src = tmp_path / "engine"
    src.mkdir()
    c["bindings"].update(source=str(src), env={},
                         cargo=wrapper(str(tools / "cargo"), "cargo", executable=True))
    c["memory"]["meminfo"] = str(meminfo)
    c["tables"]["hands"] = 60
    c["tables"]["jobs"] = 2
    c["lbr6"]["deals"] = 200
    c["arena"]["deals"] = 1000
    c["latency"]["deals"] = 5
    for key, value in changes.items():
        c[key] = value
    engine = wrapper(str(tools / "blueprint"), "blueprint", executable=True)
    env = {"FAKE_SCREEN_LOG": str(tmp_path / "calls.jsonl"), "FAKE_SCREEN_MODULE": module_file(),
           "FAKE_SCREEN_PIDS": str(tmp_path / "pids.json")}
    return c, str(folder), env, engine


def calls(tmp_path) -> list:
    path = tmp_path / "calls.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def agent_of(name: str) -> str:
    """``.../strategy-1024000000.bps?read=R`` (or with ``blueprint:`` and options): the arm."""
    name = name.split("blueprint:", 1)[-1]
    path, _, query = name.partition("?")
    read = [q for q in query.split("&") if q.startswith("read=")]
    return os.path.basename(path) + (f"?{read[0]}" if read else "")


def shape(c: dict) -> tuple:
    a = c["argv"]
    if c["tool"] == "cargo":
        return ("cargo", a[0]) if a[0] == "--version" else ("cargo", a[a.index("-p") + 1])
    if c["tool"] == "compare":
        return ("compare", agent_of(a[0]), a[a.index("--tables") + 1],
                int(a[a.index("--seed") + 1]))
    if c["tool"] == "lbr6":
        return ("lbr6", agent_of(a[a.index("--against") + 1]), int(a[a.index("--deals") + 1]),
                int(a[a.index("--seed") + 1]))
    cmd = a[0]
    if cmd == "table-match":
        files = [agent_of(x) for x in a[a.index("--strategies") + 1].split(",")]
        return ("arena", files[1], int(a[a.index("--deals") + 1]), int(a[a.index("--seed") + 1]))
    if cmd == "post-process":
        return ("post", a[a.index("--how") + 1])
    if cmd == "latency" and a[1] == "record":
        return ("latency-set", int(a[a.index("--seed") + 1]))
    return ("latency", agent_of(a[a.index("--agent") + 1]))


def run_job(config_: dict, folder: str, env: dict, engine: str, hold: bool = False):
    cfg = os.path.join(os.path.dirname(folder), "config.json")
    with open(cfg, "w") as f:
        json.dump(config_, f)
    cmd = [sys.executable, "-m", "tools.s1a_screen.job", "--config", cfg, "--checkpoint-dir",
           folder, "--engine", engine, "--tick", "0.05"]
    if hold:
        return subprocess.Popen(cmd, cwd=REPO, env=dict(os.environ, **env),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    p = subprocess.run(cmd, cwd=REPO, env=dict(os.environ, **env), capture_output=True,
                       text=True, timeout=600)
    return p.returncode, p.stdout, p.stderr


def summary(folder: str) -> dict:
    with open(os.path.join(folder, job.SUMMARY)) as f:
        return json.load(f)


SETTING = {"N": "?read=never-all-in", "L": "?read=last-node", "P": "",
           "NL": "?read=never-all-in+last-node", "NP": "?read=never-all-in",
           "LP": "?read=last-node", "NLP": "?read=never-all-in+last-node"}


def name(arm: str) -> str:
    return (job.post_file(BASE) if "P" in arm else BASE) + SETTING[arm]


def expected_calls() -> list:
    seeds = {t: 1_301_101 + i for i, t in enumerate(job.TRAINING_TABLES)}
    out = [("cargo", "--version"), ("cargo", "py"), ("cargo", "lbr6"), ("post", "purify")]
    out += [("arena", name(a), 1000, 1_301_121) for a in ARMS]
    for a in ARMS:
        out += [("compare", name(a), t, seeds[t]) for t in job.TRAINING_TABLES]
    out += [("lbr6", BASE, 200, 1_301_111)] + [("lbr6", name(a), 200, 1_301_111) for a in ARMS]
    out += [("latency-set", 1_301_131), ("latency", BASE)] + [("latency", name(a)) for a in ARMS]
    return out


FIGURES = {
    # Tables: N and NL gain, the rest nothing; LBR6 wins 60 more against every arm with P and
    # 30 less against L and NL (L only makes Mark 3 harder to exploit).
    "FAKE_SCREEN_TABLES": {name("N"): 5.0, name("NL"): 6.0, name("NP"): 5.0, name("NLP"): 4.0},
    "FAKE_SCREEN_LBR6": {**{name(a): 160.0 for a in ARMS if "P" in a},
                         name("L"): 70.0, name("NL"): 70.0},
}


def test_the_job_measures_every_arm_in_order_and_reads_the_screen(tmp_path):
    """Every arm on every table, LBR6-wide-T against Mark 3 and each arm, the arena, then
    decision speed; BH finds N, NL, NP and NLP on the tables and L and NL on LBR6; the arms
    with P fail the exploiter condition (De +60 against Te 20); N and L pass alone (L on LBR6
    only, with no table effect), so NL, which survives too, is recommended; each fix's
    contrasts are reported."""
    c, folder, env, engine = setup(tmp_path)
    env = dict(env, **{k: json.dumps(v) for k, v in FIGURES.items()})
    rc, out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    assert [shape(x) for x in calls(tmp_path)] == expected_calls()
    s = summary(folder)
    assert s["complete"]
    discovered = {k.split(":")[0] for k, v in s["benjamini_hochberg"].items()
                  if v["discovery"] and k.endswith(":tables")}
    assert discovered == {"N", "NL", "NP", "NLP"}
    assert {k.split(":")[0] for k, v in s["benjamini_hochberg"].items()
            if v["discovery"] and k.endswith(":lbr6")} == {"L", "NL"}
    verdicts = {a: s["arms"][a]["verdict"] for a in ARMS}
    assert verdicts == {"N": "survives", "NL": "survives", "L": "survives",
                        "P": "screened out", "NP": "screened out", "LP": "screened out",
                        "NLP": "screened out"}
    for a in ("P", "NP", "LP", "NLP"):
        assert s["arms"][a]["guards"]["exploiter"] is False
        assert abs(s["arms"][a]["lbr6"]["de"]["bb_per_100"] - 60.0) < 10.0
        assert s["arms"][a]["lbr6"]["de"]["correlation"] > 0.9
    assert abs(s["arms"]["N"]["lbr6"]["de"]["bb_per_100"]) < 10.0
    assert s["arms"]["L"]["guards"]["tables_no_loss"] is True
    assert s["recommendation"]["arm"] == "NL" and s["survivors"] == ["N", "L", "NL"]
    assert s["recommendation"]["passing"] == ["N", "L"]
    assert set(s["fix_effects"]) == {"N", "L", "P"}
    assert set(s["fix_effects"]["N"]) == {"alone", "L", "P", "LP"}
    assert abs(s["fix_effects"]["N"]["alone"]["bb_per_100"] - 5.0) < 2.0
    assert abs(s["fix_effects"]["L"]["N"]["bb_per_100"] - 1.0) < 2.5
    assert set(s["latency"]) == {"base"} | set(ARMS)
    assert s["latency"]["base"]["n"] == 30 and s["latency"]["N"]["p99_ms"] == 0.3
    assert s["arms"]["N"]["arena"]["off_tree"][1]["read"] == "never-all-in"
    for a in ARMS:
        assert s["arms"][a]["lbr6"]["against_arm"]["all_in_equity"]["rows_match"]
    # compare.py: the arm in the app's seat, Mark 3 as the base, both mapped.
    for x in calls(tmp_path):
        if x["tool"] == "compare":
            a = x["argv"]
            assert a[a.index("--base") + 1] == f"blueprint:{os.path.join(folder, BASE)}?map=1"
            assert a[0].startswith("blueprint:") and a[0].endswith("&map=1") or \
                a[0].endswith("?map=1")
            assert a[1] == "60" and a[a.index("--jobs") + 1] == "2"
    md = open(os.path.join(folder, job.SUMMARY_MD)).read()
    assert "NL goes into S1b's combination (every fix that survives alone" in md
    assert "| NLP |" in md
    assert "—" not in md
    # Every result is in D; the purified file too, but it is never an artifact (screen-*).
    for n in ([job.arena_name(a) for a in ARMS] + [job.lbr6_rows("base"), job.LATENCY_SET,
                                                     job.LBR6_BIN, job.POST]):
        assert os.path.exists(os.path.join(folder, n)), n
    assert not job.post_file(BASE).startswith(job.PREFIX)
    # Run again: complete, nothing measured again.
    n = len(calls(tmp_path))
    rc, out, err = run_job(c, folder, env, engine)
    assert rc == 0 and len(calls(tmp_path)) == n and '"event":"done"' in out


def test_no_discovery_means_no_survivor(tmp_path):
    c, folder, env, engine = setup(tmp_path)
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    s = summary(folder)
    assert s["survivors"] == [] and s["recommendation"]["arm"] is None
    assert "No arm survives" in s["recommendation"]["text"]


def test_a_losing_arena_or_table_screens_an_arm_out_and_a_bad_table_is_flagged(tmp_path):
    c, folder, env, engine = setup(tmp_path)
    figures = {"FAKE_SCREEN_TABLES": {name("N"): 5.0, name("L"): 4.0},
               "FAKE_SCREEN_ARENA": {name("N"): [-3.0, 0.5]}}
    rc, _out, err = run_job(c, folder, dict(env, **{k: json.dumps(v) for k, v in
                                                     figures.items()}), engine)
    assert rc == 0, err
    s = summary(folder)
    assert s["arms"]["N"]["guards"]["arena_no_worse"] is False
    assert s["arms"]["N"]["verdict"] == "screened out"
    assert s["arms"]["L"]["verdict"] == "survives" and s["recommendation"]["arm"] == "L"
    c2, folder2, env2, engine2 = setup(tmp_path / "b")
    rc, _out, err = run_job(c2, folder2, dict(env2, FAKE_SCREEN_TABLES=json.dumps(
        {name("N"): -8.0})), engine2)
    assert rc == 0, err
    s = summary(folder2)
    assert s["arms"]["N"]["guards"]["tables_no_loss"] is False
    assert s["arms"]["N"]["tables"]["no_worse"] is False
    assert s["arms"]["N"]["verdict"] == "screened out"
    assert any("95% lower bound" in f for f in s["arms"]["N"]["flags"])
    assert any("not shown no worse" in f for f in s["arms"]["N"]["flags"])


def test_when_the_passing_fixes_together_fail_the_best_survivor_of_them_is_recommended(
        tmp_path):
    """N passes on the tables, L on LBR6; NL loses in the arena, so the survivor of N and L
    with the higher table figure (N) is recommended, and NL's verdict is said."""
    c, folder, env, engine = setup(tmp_path)
    figures = {"FAKE_SCREEN_TABLES": {name("N"): 5.0},
               "FAKE_SCREEN_LBR6": {name("L"): 70.0},
               "FAKE_SCREEN_ARENA": {name("NL"): [-3.0, 0.5]}}
    rc, _out, err = run_job(c, folder, dict(env, **{k: json.dumps(v) for k, v in
                                                     figures.items()}), engine)
    assert rc == 0, err
    s = summary(folder)
    assert s["arms"]["NL"]["verdict"] == "screened out"
    assert s["recommendation"]["passing"] == ["N", "L"]
    assert s["recommendation"]["arm"] == "N"
    assert "NL (every fix that survives alone) is screened out" in s["recommendation"]["text"]


def test_a_combination_surviving_without_its_parts_goes_to_kevin():
    tables = {"bb_per_100": 3.0, "se": 1.0}
    arms = {a: {"tables": {"pooled": tables}, "verdict": "screened out"} for a in ARMS}
    arms["NL"]["verdict"] = "survives"
    rec = job.recommend(arms, ["NL"], ARMS, ["N", "L", "P"], True)
    assert rec["arm"] is None and "survive together only: for Kevin" in rec["text"]
    assert job.recommend(arms, [], ARMS, ["N", "L", "P"], False)["text"] == "Not decided yet."


def test_a_new_machine_writes_the_purified_file_again_and_checks_it(tmp_path):
    c, folder, env, engine = setup(tmp_path)
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    purified = os.path.join(folder, job.post_file(BASE))
    first = open(purified, "rb").read()
    # A new machine: the summary isn't complete yet, the purified file is gone.
    for n in (job.SUMMARY, job.latency_name("NLP")):
        os.unlink(os.path.join(folder, n))
    os.unlink(purified)
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    assert open(purified, "rb").read() == first
    assert [shape(x)[0] for x in calls(tmp_path)].count("post") == 2
    # Written again with other bytes: refused.
    for n in (job.SUMMARY, job.latency_name("NLP")):
        os.unlink(os.path.join(folder, n))
    os.unlink(purified)
    rc, _out, err = run_job(c, folder, dict(env, FAKE_SCREEN_POST_SALT="x"), engine)
    assert rc == 2 and "not the file written at the first start" in err


def test_a_failed_command_exits_1_and_the_restart_goes_on(tmp_path):
    c, folder, env, engine = setup(tmp_path)
    marker = tmp_path / "fail"
    marker.write_text("")
    rc, _out, err = run_job(c, folder, dict(env, FAKE_SCREEN_FAIL=f"lbr6:{marker}"), engine)
    assert rc == 1 and "lbr6-base: lbr6 exited with status 3" in err
    assert not os.path.exists(os.path.join(folder, job.lbr6_name("base")))
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    got = [shape(x) for x in calls(tmp_path)]
    assert got.count(("lbr6", BASE, 200, 1_301_111)) == 2
    assert got.count(("arena", name("N"), 1000, 1_301_121)) == 1


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().split()[2] != "Z"
    except OSError:
        return True


@pytest.mark.parametrize("tool", ["lbr6", "compare"])
def test_sigterm_kills_the_command_and_the_restart_runs_what_is_left(tmp_path, tool):
    c, folder, env, engine = setup(tmp_path)
    marker = tmp_path / "hold"
    marker.write_text("")
    p = run_job(c, folder, dict(env, FAKE_SCREEN_HOLD=f"{tool}:{marker}"), engine, hold=True)
    pids = tmp_path / "pids.json"
    deadline = time.time() + 120
    while not pids.exists() and time.time() < deadline:
        time.sleep(0.05)
    assert pids.exists(), p.communicate(timeout=10)
    time.sleep(0.2)
    (held,) = json.loads(pids.read_text())
    assert alive(held)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=30)
    assert p.returncode == 75, err
    assert "stopped on SIGTERM" in out
    deadline = time.time() + 10
    while alive(held) and time.time() < deadline:
        time.sleep(0.05)
    assert not alive(held)
    assert not os.path.exists(os.path.join(folder, job.SCRATCH))
    first = calls(tmp_path)
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    again = [shape(x) for x in calls(tmp_path)[len(first):] if x["tool"] != "cargo"]
    assert again[0] == shape(first[-1])
    assert summary(folder)["complete"]


def test_refusals(tmp_path):
    c, folder, env, engine = setup(tmp_path / "a")
    os.unlink(os.path.join(folder, BASE))
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and f"{BASE} is not in" in err

    c, folder, env, engine = setup(tmp_path / "b")
    with open(os.path.join(folder, BASE), "wb") as f:
        f.write(b"Mark 3, standing IN\n")
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "is not Mark 3" in err

    c, folder, env, engine = setup(tmp_path / "c")
    c["memory"]["need_gb"] = 80.0
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "need 80.0 GB" in err

    c, folder, env, engine = setup(tmp_path / "d")
    c["tables"]["names"] = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "heldout"]
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "held-out" in err and not calls(tmp_path / "d")

    c, folder, env, engine = setup(tmp_path / "e")
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    changed = copy.deepcopy(c)
    changed["arena"]["deals"] = 2000
    rc, _out, err = run_job(changed, folder, env, engine)
    assert rc == 2 and "another config" in err


# --- the tools/cloud settings -----------------------------------------------------------------------

def test_the_settings_example(tmp_path):
    """cloud-s1a-screen.env.example: a run of its own on the 64-vCPU Spot machine in the
    bucket's region, its own cap (refused without one), G4's prices and disk settings, Mark 3
    reused from six-lean-1 and the k200 tables where its header names them, every result and
    the built tools as artifacts (never a strategy file), the memory the job checks within
    the machine, and a job of the standard library and the repo's earlier jobs."""
    import ast
    import fnmatch
    from tools.cloud import control, settings
    from tools.cloud import supervisor as sup
    with open(os.path.join(SCREEN, "cloud-s1a-screen.env.example"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(PHASE8, "cloud-gate2.env.example"), encoding="utf-8") as f:
        gate2 = settings.parse_env_file(f.read())
    c = config()
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == values["BUCKET"] == values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text and "—" not in text
    assert values["RUN_NAME"] == "six-lean-1-s1a-screen"
    assert values["MACHINE_TYPE"] == "c4a-highcpu-64"
    same = ("REGION", "ZONE", "ZONES", "PROVISIONING", "PREEMPTION_NOTICE_SECONDS",
            "SPOT_PRICE_PER_HOUR", "SPOT_IP_PRICE_PER_HOUR", "DISK_PRICE_PER_GB_MONTH",
            "DISK_IOPS_PRICE_PER_MONTH", "DISK_THROUGHPUT_PRICE_PER_MONTH", "DISK_TYPE",
            "BUDGET_MARGIN_MINUTES", "TRAINER_MODE", "TRAINER_CARGO_BIN",
            "TRAINER_CARGO_PACKAGE", "TRAINER_PYTHON_PACKAGES", "TRAINER_PYTHON_REQUIREMENTS",
            "TRAINER_PYTHON_INDEXES", "CHECKPOINT_PATTERN", "KEEP_CHECKPOINTS", "MACHINE_TYPE")
    assert {k: values[k] for k in same} == {k: gate2[k] for k in same}
    assert 0 < float(values["BUDGET_USD"]) <= 10.0
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200", f"TRAINER_FILES={tables}")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={REPO}/docs/"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled.replace(f"BUDGET_USD={values['BUDGET_USD']}\n", "BUDGET_USD=\n"))
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled)
    s = settings.load(str(capped), environ={})
    assert s.problems(for_launch=False) == []
    assert s.problems(for_launch=True) == []
    assert s.TRAINER_PYTHON_MODULE == "tools.s1a_screen.job"
    shipped = {n for n, _src in control.python_file_list(s)}
    for n in ("python/tools/s1a_screen/job.py", "python/tools/phase8_gate/g4.py",
              "python/tools/phase8_gate/job.py", "python/tools/calibration/job.py",
              "python/tools/compare.py", "python/tools/simulate.py",
              "python/app/poker/advice.py"):
        assert n in shipped, n
    assert not any("/tests/" in n for n in shipped)
    assert {os.path.basename(p.rstrip("/")) for p in s.trainer_files()} == {"k200"}
    assert s.reuse_artifacts == [{"run": "six-lean-1", "pattern": BASE}]
    results = [job.JOB, job.PLAN, job.PEAKS, job.MEMORY, job.BINDINGS, job.LBR6_BUILD,
               job.LBR6_BIN, job.POST, job.SUMMARY, job.SUMMARY_MD, job.LATENCY_SET,
               job.PREFIX + c["bindings"]["module"], job.arena_name("NLP"),
               job.table_name("NLP", "fish247"), job.lbr6_name("base"), job.lbr6_rows("NLP"),
               job.latency_name("base")]
    for n in results:
        assert any(fnmatch.fnmatch(n, p) for p in s.artifact_patterns), n
        assert not fnmatch.fnmatch(n, s.CHECKPOINT_PATTERN), n
    for n in (BASE, job.post_file(BASE), "save.json", "report.json", "rows.csv",
              "pokerscribe_engine.abi3.so"):
        assert not any(fnmatch.fnmatch(n, p) for p in s.artifact_patterns), n
    assert sup.is_temporary(f".{job.SUMMARY}.tmp")
    assert c["memory"]["need_gb"] <= float(s.TRAINER_MEMORY_GB) <= 0.9 * s.machine_memory_gb()
    # Mark 3 and the purified file, the Rust builds and the results.
    assert s.disk_needed_gb() + 2 * 5.9 + 10 <= float(s.DISK_SIZE_GB)
    with open(job.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    ours = {"tools.calibration.job", "tools.phase8_gate", "tools.phase8_gate.job"}
    assert ours <= imported | {"tools.phase8_gate"}
    assert {m.split(".")[0] for m in imported - ours} <= \
        set(sys.stdlib_module_names) | {"__future__"}
