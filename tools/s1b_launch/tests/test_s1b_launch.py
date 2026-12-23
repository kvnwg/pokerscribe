"""S1b's launch job (tools/s1b_launch/job.py), its configs (make_config.py) and its reading
(read.py), on stand-in commands (fake_tools.py): the configs as planned at full scale; a
malformed config refused; a bench, a leave-one-out and a gate end to end and read; the leaf
tables kept, built again from their parts on a new machine, and refused when they differ from
the bench's; a shard failing once and twice; SIGTERM in the leaf build and in the shards; a
source refused; the memory check."""
import copy
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.s1b_launch import job as J
from tools.s1b_launch import make_config as M
from tools.s1b_launch import read as R
from tools.s1b_launch.tests import fake_tools as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_tools.py")
TABLES = ("flop.abs", "turn.abs", "river.abs")
SHARD_KINDS = ("compare", "b0arena", "table-match", "lbr6", "latency-run")


def registry():
    with open(os.path.join(ROOT, "docs", "research", "seeds.json")) as f:
        return {a["name"]: tuple(a["seeds"]) for a in json.load(f)["allocations"]}


def seeds_of(c):
    return list(c["seeds"].values()) if c["kind"] == "compare" else [c["seed"]]


# --- the configs at full scale ---

@pytest.fixture(scope="module")
def k200(tmp_path_factory):
    d = tmp_path_factory.mktemp("k200")
    for name in TABLES:
        (d / name).write_text(name)
    return str(d)


def full(tmp, k200, *args):
    if "--multiway" not in args:
        args += ("--multiway", "fix")
    out = os.path.join(str(tmp), "cfg.json")
    assert M.main(["--tables-from", k200, "--allow-dirty", "--out", out, *args]) == 0
    with open(out) as f:
        return json.load(f)


def total(c, tables=1):
    return c["shards"] * (c["hands"] if c["kind"] == "compare" else c["deals"]) * tables


def test_the_bench_is_every_kind_on_its_own_seeds(tmp_path, k200):
    cfg = full(tmp_path, k200, "--phase", "bench", "--searcher", "S")
    J.check_config(cfg)
    c = cfg["conditions"]
    assert sorted(c) == sorted(["bench-t", "bench-b", "bench-a", "bench-eq", "bench-fcpa6",
                                "bench-fcpa6-r0", "bench-wt", "bench-wt-r0", "bench-lat",
                                "bench-loo-n-t", "bench-loo-n-e", "bench-loo-m-t",
                                "bench-loo-m-e"])
    # The leave-one-out's pilot on bench-t's decks and bench-wt's deals.
    for x, other in (("n", "CN"), ("m", "CM")):
        assert c[f"bench-loo-{x}-t"]["seeds"] == c["bench-t"]["seeds"]
        assert c[f"bench-loo-{x}-t"]["base"] == other
        e = c[f"bench-loo-{x}-e"]
        assert (e["seed"], e["deals"], e["shards"], e["against"]) == \
            (c["bench-wt"]["seed"], c["bench-wt"]["deals"], c["bench-wt"]["shards"], other)
    assert {c[k]["kind"] for k in c} == set(J.KINDS)
    # Not wide-H, not the held-out tables: held back for the gate.
    assert not any(v.get("settings") == "wide-h" for v in c.values())
    assert c["bench-t"]["tables"] == list(M.tables()[0])
    # The exploiters' two sides on the same deals (the paired sd).
    for side in ("fcpa6", "wt"):
        a, b = c[f"bench-{side}"], c[f"bench-{side}-r0"]
        assert (a["seed"], a["deals"], a["shards"]) == (b["seed"], b["deals"], b["shards"])
        assert (a["against"], b["against"]) == ("C", "R0L")
    lo, hi = registry()["s1b-launch-bench"]
    assert all(lo <= s <= hi for v in c.values() for s in seeds_of(v))
    assert cfg["leaf"] == {**M.LEAF} and cfg["pfleaf"] is None
    assert cfg["run"] == J.shard_names(cfg)
    assert cfg["projection"]["leaf_hours"] > 0


def test_the_tables_are_the_simulators():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import simulate
    finally:
        sys.path.remove(os.path.join(ROOT, "tools"))
    assert M.tables() == (list(simulate.TUNING_TABLES), list(simulate.HELD_OUT_TABLES))


def test_the_agents_are_the_labs_searcher_on_mark3():
    a = M.agents("S", "m.bps", multiway="fix")
    read = "read=never-all-in+near-all-in"
    assert a["C"] == (f"search6:m.bps?{read}&iters=400/300/1000&min=32&multi=average"
                      f"&miters=6976/33984/4096&mmin=4096&mcache=32&mfocus=on&mkeys=bucket"
                      "&leaf=m.bps.leaf&map=1")
    assert a["R0"] == "blueprint:m.bps?read=never-all-in&map=1"
    assert "multi" not in a["CM"] and read in a["CM"]
    assert "read=" not in a["CN"]
    assert "CP" not in a
    p = M.agents("S_pf", "m.bps", multiway="fix")
    assert p["C"] == a["C"] + "&preflop=two" and "preflop" not in p["CP"]
    assert p["CP"] == a["C"]
    # A component the leave-one-out dropped is left out of the gate's C.
    assert M.agents("S", "m.bps", "n", "fix")["C"] == a["CN"]
    assert M.agents("S_pf", "m.bps", "p", "fix")["C"] == a["C"]
    assert M.agents("S_pf", "m.bps", "m,p", "fix")["C"] == a["CM"]
    # S_off has no multiway search, so nothing to leave out: no CM.
    o = M.agents("S", "m.bps", multiway="off")
    assert o["C"] == (f"search6:m.bps?{read}&iters=400/300/1000&min=32&multi=off"
                      f"&leaf=m.bps.leaf&map=1")
    assert "CM" not in o


# --- the multiway setting judged on 13 Dec 2026 must not launch ---

JUDGED = "&multi=average&miters=6976/33984/4096&mmin=4096"


@pytest.mark.parametrize("phase", ["bench", "loo", "gate"])
@pytest.mark.parametrize("searcher", ["S", "S_pf"])
def test_the_faulty_multiway_setting_is_not_written(tmp_path, k200, capsys, phase, searcher):
    out = tmp_path / "c.json"
    with pytest.raises(SystemExit) as e:
        M.main(["--phase", phase, "--searcher", searcher, "--edge", "10", "--tiny",
                "--tables-from", k200, "--allow-dirty", "--out", str(out)])
    assert e.value.code == 2 and not out.exists()
    err = capsys.readouterr().err
    assert "docs/research/runs/s1b/launch/PLAN.md, line 70" in err and "must not launch" in err


@pytest.mark.parametrize("judged", [JUDGED, JUDGED + "&mcache=32"])
def test_a_config_with_the_faulty_multiway_setting_is_not_read(tmp_path, k200, capsys, judged):
    cfg = full(tmp_path, k200, "--phase", "bench", "--searcher", "S")
    J.check_config(cfg)
    fixed = M.MULTIWAY["fix"]
    cfg["agents"] = {k: v.replace(fixed, judged) for k, v in cfg["agents"].items()}
    assert judged in cfg["agents"]["C"] and "mfocus" not in cfg["agents"]["C"]
    with pytest.raises(J.Refused, match="launch/PLAN.md, line 70"):
        J.check_config(cfg)
    path = tmp_path / "faulty.json"
    path.write_text(json.dumps(cfg))
    assert R.main(["--config", str(path), "--results", str(tmp_path)]) == 2
    assert "launch/PLAN.md, line 70" in capsys.readouterr().err


def test_s_off_leaves_no_multiway_search_out(tmp_path, k200):
    for phase in ("bench", "loo"):
        cfg = full(tmp_path, k200, "--phase", phase, "--searcher", "S_pf", "--multiway", "off",
                   "--leaf-sha256", "a" * 64, "--leaf-bytes", "1", "--pfleaf-sha256", "b" * 64,
                   "--pfleaf-bytes", "1")
        J.check_config(cfg)
        assert not any("-m-" in c for c in cfg["conditions"])
        assert any("-n-" in c for c in cfg["conditions"])
        assert any("-p-" in c for c in cfg["conditions"])


@pytest.mark.parametrize("edge", [10, 5])
def test_the_gate_is_sized_as_registered(tmp_path, k200, edge):
    cfg = full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", str(edge),
               "--leaf-sha256", "a" * 64, "--leaf-bytes", "1")
    J.check_config(cfg)
    c = cfg["conditions"]
    size = M.STRENGTH[edge]
    reg = registry()
    tuning, held = M.tables()
    for run, tag in ((0, "g"), (1, "r")):
        assert total(c[f"{tag}-arena"]) >= size["arena"]
        assert total(c[f"{tag}-held"], 4) >= size["heldout"] and c[f"{tag}-held"]["tables"] == held
        assert c[f"{tag}-held"].get("base") is None          # B0, compare.py's default
        assert total(c[f"{tag}-eq"]) >= size["equilibrium"] and c[f"{tag}-eq"]["field"] == "M3T"
        for settings, short in R.SHORT.items():
            cc, r0, r = (c[f"{tag}-{short}-{x}"] for x in ("c", "r0", "r"))
            assert total(cc) >= M.EXPLOITERS[settings]["deals"]
            # The anchor's and R's sides on C's deals: the same seed and total, whole shards of C's.
            for side, key in ((r0, "R0L"), (r, "RL")):
                assert (side["seed"], side["settings"], total(side)) == \
                    (cc["seed"], settings, total(cc))
                assert side["deals"] % cc["deals"] == 0 and side["against"] == key
            assert cc["seed"] == M.SEEDS["lbr6"][run] + M.LBR6_PLACE[settings]
        assert c[f"{tag}-reg"]["tables"] == tuning + held and c[f"{tag}-reg"]["base"] == "R0"
        for name, alloc in (("arena", "roadmap-s1b-strength"), ("held", "roadmap-s1b-strength"),
                            ("eq", "roadmap-s1b-equilibrium"), ("f-c", "roadmap-s1b-robustness"),
                            ("wh-c", "roadmap-s1b-robustness"), ("reg", "s1b-regression")):
            lo, hi = reg[alloc]
            assert all(lo <= s <= hi for s in seeds_of(c[f"{tag}-{name}"])), name
    # The run and the repeat share no seed.
    g = {s for k, v in c.items() if k.startswith("g-") for s in seeds_of(v)}
    r = {s for k, v in c.items() if k.startswith("r-") for s in seeds_of(v)}
    assert not g & r
    lo, hi = reg["roadmap-s1b-reported"]
    assert lo <= c["rake"]["seed"] <= hi and lo <= c["lat"]["seed"] <= hi
    assert c["rake"]["rake"] == "5,3,nfnd" and c["lat"]["fallback"] == "RL"
    assert cfg["leaf"]["tables_sha256"] == "a" * 64 and cfg["edge"] == edge


@pytest.mark.parametrize("extra", [(), ("--exploiters", "paired", "--paired-sd",
                                          "fcpa6=410,wide-t=783,wide-h=783")])
def test_the_gates_two_parts_are_the_whole_gate(tmp_path, k200, extra):
    """Row q: the strength part (C1) and the exploiters (C2) are the whole gate's conditions,
    the same names, sizes, seeds and agents, each once; every other field of the config is the
    whole gate's. Priced apart, they cost the whole gate's CPU and one more launch's overhead."""
    args = ("--phase", "gate", "--searcher", "S_pf", "--edge", "10", "--leaf-sha256", "a" * 64,
            "--leaf-bytes", "5", "--pfleaf-sha256", "b" * 64, "--pfleaf-bytes", "6", *extra)
    whole = full(tmp_path, k200, *args)
    s = full(tmp_path, k200, *args, "--part", "strength")
    e = full(tmp_path, k200, *args, "--part", "exploiters")
    assert (whole["part"], s["part"], e["part"]) == ("all", "strength", "exploiters")
    assert not set(s["conditions"]) & set(e["conditions"])
    assert {**s["conditions"], **e["conditions"]} == whole["conditions"]
    assert {c["kind"] for c in e["conditions"].values()} == {"lbr6"}
    assert set(s["conditions"]) == {f"{t}-{x}" for t in "gr" for x in
                                    ("arena", "held", "eq", "reg")} | {"rake", "lat"}
    assert sorted(s["run"] + e["run"]) == sorted(whole["run"])
    for k in set(whole) - {"part", "conditions", "run", "projection"}:
        assert s[k] == whole[k] == e[k], k
    ps, pe, pw = s["projection"], e["projection"], whole["projection"]
    assert {**ps["by_condition"], **pe["by_condition"]} == pw["by_condition"]
    assert ps["cpu_hours"] + pe["cpu_hours"] == pytest.approx(pw["cpu_hours"], abs=0.11)
    assert ps["machine_hours"] + pe["machine_hours"] == pytest.approx(
        pw["machine_hours"] + pw["overhead_hours"], abs=0.02)
    R.one_gate([s, e])
    R.one_gate([e, s])
    R.one_gate([s])
    R.one_gate([whole])
    for bad in ([e], [s, s], [whole, e], [s, {**e, "edge": 5}], [s, {**e, "build": "0" * 40}],
                [s, {**e, "conditions": {**e["conditions"], "g-arena": s["conditions"]["g-arena"]}}]):
        with pytest.raises(R.NotOneGate):
            R.one_gate(bad)


def test_a_part_is_only_for_the_gate_and_holds_only_its_conditions(tmp_path, k200):
    with pytest.raises(SystemExit):
        full(tmp_path, k200, "--phase", "bench", "--searcher", "S", "--part", "strength")
    e = full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", "10",
             "--leaf-sha256", "a" * 64, "--leaf-bytes", "5", "--part", "exploiters")
    J.check_config(e)
    s = full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", "10",
             "--leaf-sha256", "a" * 64, "--leaf-bytes", "5", "--part", "strength")
    for cfg in ({**e, "conditions": {**e["conditions"], "g-arena": s["conditions"]["g-arena"]}},
                {**s, "conditions": {**s["conditions"], "g-wt-c": e["conditions"]["g-wt-c"]}},
                {**s, "part": "half"}, {**s, "phase": "loo"}):
        cfg["run"] = J.shard_names(cfg)
        with pytest.raises(J.Refused):
            J.check_config(cfg)


def test_memory_by_kind_from_the_lab_then_the_bench(tmp_path, k200):
    cfg = full(tmp_path, k200, "--phase", "bench", "--searcher", "S")
    m, pr = cfg["memory"], cfg["projection"]
    assert m["process_gb"] == {k: round(v * M.MARGIN, 2) for k, v in M.LAB_PEAK_GB.items()}
    assert m["mapped_gb"] == pytest.approx(124.0) and m["spare_gb"] == 52
    room = 512 - 124 - m["spare_gb"]
    assert pr["concurrency"]["compare"] == int(room // m["process_gb"]["compare"]) < 62
    assert pr["concurrency"]["lbr6"] == 62
    # From the bench: each kind's largest private peak, times the margin.
    bench = tmp_path / "bench"
    bench.mkdir()
    by = {c: {"cpu_seconds_per_unit": 1.0, "private_peak_bytes": 2e9} for c in M.BENCH_KINDS}
    by["bench-wt-r0"]["private_peak_bytes"] = 3e9
    (bench / J.SUMMARY).write_text(json.dumps({"by_condition": by, "complete": True}))
    (bench / J.LEAF).write_text(json.dumps({"sha256": "d" * 64, "tables_sha256": "c" * 64,
                                            "bytes": 9, "tables_bytes": 8}))
    cfg = full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", "10", "--bench",
               str(bench))
    assert cfg["memory"]["process_gb"]["lbr6"] == 3.75
    assert cfg["memory"]["process_gb"]["compare"] == 2.5
    assert cfg["projection"]["rates"]["source"] == "bench"
    assert cfg["leaf"]["tables_sha256"] == "c" * 64 and cfg["leaf"]["tables_bytes"] == 8
    assert "sha256" not in cfg["leaf"]


def test_paired_exploiters_take_their_deals_from_the_sd(tmp_path, k200):
    cfg = full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", "10",
               "--exploiters", "paired",
               "--paired-sd", "fcpa6=300,wide-t=500,wide-h=600", "--leaf-sha256", "a" * 64,
               "--leaf-bytes", "1")
    c = cfg["conditions"]
    for short, settings, sd in (("f", "fcpa6", 300), ("wt", "wide-t", 500), ("wh", "wide-h", 600)):
        want = math.ceil((sd * M.TE_SE / M.EXPLOITERS[settings]["te"]) ** 2)
        assert want <= total(c[f"g-{short}-c"]) < want + c[f"g-{short}-c"]["deals"]


def deal_ranges(c):
    """The deals a condition's shards play, as the job passes them (--first-deal k * deals)."""
    return [(k * c["deals"], (k + 1) * c["deals"]) for k in range(c["shards"])]


def covered(c):
    r = deal_ranges(c)
    return r[0][0], r[-1][1], all(a[1] == b[0] for a, b in zip(r, r[1:]))


@pytest.mark.parametrize("sds,hours", [("fcpa6=431,wide-t=787,wide-h=611", "1.5"),
                                        ("fcpa6=431,wide-t=787,wide-h=611", "0.2"),
                                        (None, "1.5")])
def test_the_anchor_and_r_sides_play_cs_deals_shard_for_shard(tmp_path, k200, sds, hours):
    """Reviewer M3: R0's and R's sides take C's deals exactly, also when the deals aren't a
    multiple of the shard size, and each side shard is a whole number of C's shards."""
    extra = ["--exploiters", "paired", "--paired-sd", sds] if sds else []
    cfg = full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", "10",
               "--shard-hours", hours, "--leaf-sha256", "a" * 64, "--leaf-bytes", "1", *extra)
    c = cfg["conditions"]
    for tag in ("g", "r"):
        for short in ("f", "wt", "wh"):
            me = c[f"{tag}-{short}-c"]
            assert covered(me)[2]
            for side in ("r0", "r"):
                it = c[f"{tag}-{short}-{side}"]
                assert (it["seed"], it["settings"]) == (me["seed"], me["settings"])
                assert covered(it) == covered(me)
                assert it["deals"] % me["deals"] == 0
                starts = {a for a, _ in deal_ranges(me)}
                assert {a for a, _ in deal_ranges(it)} <= starts


def test_the_leave_one_out_with_the_preflop_search(tmp_path, k200):
    cfg = full(tmp_path, k200, "--phase", "loo", "--searcher", "S_pf", "--leaf-sha256", "a" * 64,
               "--leaf-bytes", "1", "--pfleaf-sha256", "b" * 64, "--pfleaf-bytes", "1")
    J.check_config(cfg)
    c = cfg["conditions"]
    lo, hi = registry()["s1b-leave-one-out"]
    for run in (1, 2):
        for x, other in (("n", "CN"), ("m", "CM"), ("p", "CP")):
            t, e = c[f"loo{run}-{x}-t"], c[f"loo{run}-{x}-e"]
            assert (t["agent"], t["base"]) == ("C", other) and e["against"] == other
            assert total(t) >= 10_800
            # C-x's LBR6 side on C's deals, shard for shard.
            ce = c[f"loo{run}-c-e"]
            assert {k: v for k, v in e.items() if k != "against"} == \
                {k: v for k, v in ce.items() if k != "against"}
        assert all(lo <= s <= hi for k, v in c.items() if k.startswith(f"loo{run}-")
                   for s in seeds_of(v))
    assert not {s for k, v in c.items() if k.startswith("loo1") for s in seeds_of(v)} & \
        {s for k, v in c.items() if k.startswith("loo2") for s in seeds_of(v)}
    assert cfg["pfleaf"]["tables_sha256"] == "b" * 64 and "preflop=two" in cfg["agents"]["C"]


def test_a_later_launch_needs_the_benchs_leaf_tables(tmp_path, k200):
    with pytest.raises(SystemExit):
        full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", "10")


def test_the_gate_has_no_default_edge(tmp_path, k200):
    with pytest.raises(SystemExit):
        full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--leaf-sha256", "a" * 64,
             "--leaf-bytes", "1")


def test_a_projection_over_the_cap_exits_2(tmp_path, k200):
    out = str(tmp_path / "c.json")
    base = ["--phase", "bench", "--searcher", "S", "--multiway", "off", "--tables-from",
            str(k200), "--allow-dirty", "--out", out]
    assert M.main(base + ["--cap", "1000"]) == 0
    assert M.main(base + ["--cap", "1"]) == 2 and os.path.exists(out)


# --- a malformed config ---

def tiny_config(tmp):
    """A valid config without running anything: the dry run's layout."""
    d = os.path.join(str(tmp), "t")
    os.makedirs(d, exist_ok=True)
    for name in TABLES:
        with open(os.path.join(d, name), "w") as f:
            f.write(name)
    out = os.path.join(d, "c.json")
    M.main(["--phase", "gate", "--searcher", "S_pf", "--multiway", "fix", "--edge", "10", "--tiny",
            "--tables-from", d,
            "--out", out,
            "--leaf-sha256", "a" * 64, "--leaf-bytes", "1", "--pfleaf-sha256", "b" * 64,
            "--pfleaf-bytes", "1"])
    with open(out) as f:
        return json.load(f)


@pytest.mark.parametrize("change", [
    lambda c: c.update(format="s1b-launch/0"),
    lambda c: c.update(phase="screen"),
    lambda c: c.update(searcher="S2"),
    lambda c: c.update(build="TO BE SET: the launch commit"),
    lambda c: c.update(build="unknown"),
    lambda c: c["strategy"].update(sha256="0" * 63),
    lambda c: c["tables"]["files"].pop("turn.abs"),
    lambda c: c["leaf"].update(lanes=8),
    lambda c: c["leaf"].update(tables_sha256=None),
    lambda c: c["leaf"].update(tables_sha256="a" * 63),
    lambda c: c["leaf"].update(tables_bytes=0),
    lambda c: c.update(pfleaf=None),
    lambda c: c["agents"].update(C=c["agents"]["C"].replace("leaf=", "lea=")),
    lambda c: c["agents"].update(R="blueprint:other.bps?map=1"),
    lambda c: c["conditions"]["g-arena"].update(kind="arena"),
    lambda c: c["conditions"]["g-arena"].update(agent="D"),
    lambda c: c["conditions"]["g-held"]["seeds"].pop("heldout"),
    lambda c: c["conditions"]["g-f-c"].update(settings="wide"),
    lambda c: c["conditions"]["lat"].update(shards=2),
    lambda c: c["conditions"]["g-eq"].pop("field"),
    lambda c: c["conditions"]["g-eq"].update(aivat="no"),
    lambda c: c["conditions"]["g-eq"].update(aivat=False),
    lambda c: c["conditions"]["rake"].update(seed="1302501"),
    lambda c: c["run"].append("g-arena-999"),
    lambda c: c["run"].append(c["run"][0]),
    lambda c: c["memory"].pop("mapped_gb"),
    lambda c: c.update(env={"OMP_NUM_THREADS": "1"}),
    lambda c: c.update(env={"MALLOC_ARENA_MAX": "02"}),
    lambda c: c["sources"]["python"].pop("tools/b0_arena.py"),
    lambda c: c["memory"]["process_gb"].pop("lbr6"),
    lambda c: c["memory"].update(process_gb=-1),
    lambda c: c["leaf"].update({"from": "s1b-launch-x.leaf"}),
    lambda c: c["leaf"].update({"from": "../x.leaf"}),
])
def test_a_malformed_config_is_refused(tmp_path, change):
    cfg = tiny_config(tmp_path)
    J.check_config(cfg)
    change(cfg)
    with pytest.raises((J.Refused, KeyError, TypeError)):
        J.check_config(cfg)


def test_shard_names_and_their_conditions(tmp_path):
    cfg = tiny_config(tmp_path)
    names = J.shard_names(cfg)
    assert "g-held-heldout-01" in names and "g-wt-r0-000" in names and "lat-000" in names
    assert J.condition_of(cfg, "g-wt-r0-000") == "g-wt-r0"
    assert J.condition_of(cfg, "g-wt-r-000") == "g-wt-r"
    assert J.condition_of(cfg, "r-reg-fish247-01") == "r-reg"
    assert J.shard_table("r-reg", "r-reg-fish247-01") == "fish247"
    assert J.shard_index("r-reg-fish247-01") == 1
    with pytest.raises(KeyError):
        J.condition_of(cfg, "x-000")


def test_private_memory_is_read_where_linux_says():
    got = J.private_bytes(os.getpid())
    assert got is None or got > 0
    if os.path.exists("/proc/self/smaps_rollup"):
        assert got and got > 1_000_000
    assert J.private_bytes(2 ** 30) is None


# --- runs on the stand-in ---

class Setup:
    """A machine: the stand-in commands, a lab file and its tables, the engine source."""

    def __init__(self, tmp):
        self.tmp = tmp
        self.bin = os.path.join(tmp, "bin")
        os.makedirs(self.bin)
        for name in ("search", "compare.py", "b0_arena.py", "cargo"):
            os.symlink(FAKE, os.path.join(self.bin, name))
        self.log = os.path.join(tmp, "calls.log")
        self.state = os.path.join(tmp, "state")
        os.makedirs(self.state)
        self.strategy = os.path.join(tmp, "files", "lab_n.bps")
        os.makedirs(os.path.dirname(self.strategy))
        with open(self.strategy, "w") as f:
            f.write("lab_n")
        self.tables = os.path.join(tmp, "files", "k10")
        os.makedirs(self.tables)
        for name in TABLES:
            with open(os.path.join(self.tables, name), "w") as f:
                f.write(name)
        self.src = os.path.join(tmp, "src", "engine")
        os.makedirs(self.src)
        with open(os.path.join(self.src, "Cargo.toml"), "w") as f:
            f.write("[workspace]\n")

    def config(self, phase, searcher="S", *extra):
        part = extra[extra.index("--part") + 1] if "--part" in extra else "all"
        out = os.path.join(self.tmp, f"{phase}-{searcher}-{part}.json")
        args = ["--phase", phase, "--searcher", searcher, "--multiway", "fix", "--tiny", "--strategy-name",
                "lab_n.bps", "--strategy-bytes", str(os.path.getsize(self.strategy)),
                "--strategy-sha256", J.sha256_of(self.strategy), "--tables-dir", self.tables,
                "--tables-from", self.tables, "--tables-header",
                os.path.join(self.tmp, "root", "abstraction", "k10"), "--engine-src", self.src,
                "--engine-path", self.src, "--cargo", os.path.join(self.bin, "cargo"),
                "--leaf-deals", "20", "--pfleaf-deals", "20", "--slots", "8", "--out", out,
                *extra]
        if phase == "gate" and "--edge" not in extra:
            args += ["--edge", "10"]
        assert M.main(args) == 0
        with open(out) as f:
            cfg = json.load(f)
        cfg["bindings"].update(env={}, library="libfake.py", module="pokerscribe_engine.py")
        cfg["compare"] = os.path.join(self.bin, "compare.py")
        cfg["b0_arena"] = os.path.join(self.bin, "b0_arena.py")
        cfg["sources"]["python"] = {cfg["compare"]: J.sha256_of(FAKE),
                                    cfg["b0_arena"]: J.sha256_of(FAKE)}
        cfg["memory"] = {"process_gb": 0.0, "spare_gb": 0.0, "mapped_gb": 0.0}
        J.check_config(cfg)
        return cfg

    def env(self, **kw):
        env = dict(os.environ, FAKE_LOG=self.log, FAKE_STATE=self.state)
        for k in ("FAKE_FAIL", "FAKE_WRONG", "FAKE_SLEEP", "FAKE_PARTS",
                  "FAKE_FALLBACKS") + J.ENV_KEYS:
            env.pop(k, None)
        env.update({k: str(v) for k, v in kw.items()})
        env["PYTHONPATH"] = ROOT
        return env

    def write_config(self, cfg):
        path = os.path.join(self.tmp, f"job-{cfg['phase']}-{cfg['searcher']}-"
                                      f"{cfg.get('part') or 'all'}.json")
        with open(path, "w") as f:
            json.dump(cfg, f)
        return path

    def folder(self, name):
        """A checkpoint folder with Mark 3 in it, as REUSE_ARTIFACTS puts it."""
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        if not os.path.exists(os.path.join(d, "lab_n.bps")):
            shutil.copyfile(self.strategy, os.path.join(d, "lab_n.bps"))
        return d

    def command(self, cfg, folder, cores=16):
        return [sys.executable, "-m", "tools.s1b_launch.job", "--config", self.write_config(cfg),
                "--checkpoint-dir", self.folder(folder), "--engine",
                os.path.join(self.bin, "search"), "--cores", str(cores), "--tick", "0.02"]

    def run(self, cfg, folder, **env):
        return subprocess.run(self.command(cfg, folder), cwd=ROOT, env=self.env(**env),
                              capture_output=True, text=True, timeout=300)

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [line.split() for line in f]


@pytest.fixture
def setup(tmp_path):
    return Setup(str(tmp_path))


def done_names(folder):
    return sorted(n[len(J.PREFIX):-len(".done.json")] for n in os.listdir(folder)
                  if n.startswith(J.PREFIX) and n.endswith(".done.json"))


def shard_calls(calls):
    return [c for c in calls if c[0] in SHARD_KINDS]


def later_launch(setup, src, dest):
    """A later launch's folder: Mark 3 and the bench's parts (REUSE_ARTIFACTS), nothing else."""
    d = setup.folder(dest)
    for name in os.listdir(src):
        if name.startswith("part-") and name.endswith(".leafpart"):
            shutil.copyfile(os.path.join(src, name), os.path.join(d, name))
    return d


def test_a_bench_then_a_gate_end_to_end_and_read(setup):
    bench = setup.config("bench")
    r = setup.run(bench, "B")
    assert r.returncode == 0, r.stderr
    b = os.path.join(setup.tmp, "B")
    assert done_names(b) == sorted(bench["run"])
    s = J.read_json(b, J.SUMMARY)
    assert s["complete"] and s["shards"] == {"planned": len(bench["run"]),
                                             "done": len(bench["run"]), "failed": []}
    assert set(s["by_condition"]) == set(bench["conditions"])
    assert all(v["units"] > 0 and v["cpu_seconds_per_unit"] is not None
               for v in s["by_condition"].values())
    # The search binary this run used, by its sha256 (reviewer M8).
    eb = J.read_json(b, J.SOURCES)["engine_binary"]
    assert eb["sha256"] == J.sha256_of(eb["path"]) and eb["bytes"] > 0
    # The leaf tables: built in parts by the leaf job, both sha256s recorded; no pfleaf for S.
    leaf = J.read_json(b, J.LEAF)
    assert (leaf["sha256"], leaf["tables_sha256"], leaf["tables_bytes"]) == \
        J.leaf_digests(os.path.join(b, "lab_n.bps.leaf"))
    assert leaf["sha256"] == J.sha256_of(os.path.join(b, "lab_n.bps.leaf"))
    assert leaf["job"]["seed"] == M.LEAF["seed"] and leaf["job"]["deals"] == 20
    assert sorted(n for n in os.listdir(b) if n.endswith(".leafpart")) == \
        [f"part-{k:05d}.leafpart" for k in range(3)]
    assert J.read_json(b, J.PFLEAF) is None and not os.path.exists(os.path.join(b, "pf"))
    assert '{"part": 2, "parts": 3}' in r.stdout          # the leaf job's lines, relayed
    calls = setup.calls()
    assert [c[0] for c in calls].count("leafpart") == 3
    # Each kind's command as planned: shards on one thread from their first deal or hand.
    seed = M.SEEDS["bench"]
    assert ["compare", str(seed + 1), "6", "1"] in calls               # bench-t-stations-01
    assert ["b0arena", str(seed + 20), "6", "1"] in calls              # bench-a-001
    assert ["table-match", str(seed + 21), "6", "1"] in calls          # bench-eq-001
    assert ["lbr6", str(seed + 23), "6", "1"] in calls                 # bench-wt-001
    assert ["latency-record", str(seed + 24), "0", "1"] in calls
    assert ["latency-run", str(seed + 24), "0", "1"] in calls
    assert len(shard_calls(calls)) == len(bench["run"])
    done = J.read_json(b, "s1b-launch-bench-lat-000.done.json")
    assert sorted(done["files"]) == [f"s1b-launch-bench-lat-000.{x}" for x in
                                     ("err", "json", "ms.json", "out", "set.json")]
    done = J.read_json(b, "s1b-launch-bench-a-001.done.json")
    assert done["env"] == bench["env"] and done["deals"] == 6
    assert "--first-deal" in done["command"]
    t = J.read_json(b, "s1b-launch-bench-t-mixed-01.json")
    assert t["args"]["first_hand"] == 6 and t["tables"]["mixed"]["engine"] == \
        "pokerscribe_engine.py"
    assert os.path.islink(bench["tables"]["header_path"])
    assert not os.path.exists(os.path.join(b, J.SCRATCH))

    # Done: a start after the end runs nothing again, the leaf tables kept as they are.
    n = len(setup.calls())
    r = setup.run(bench, "B")
    assert r.returncode == 0 and setup.calls()[n:] == []
    assert '"state":"kept"' in r.stdout

    # The bench's reading: the rates and the exploiters' sds, paired and not.
    rb = R.read_bench(b, bench)
    assert set(rb["exploiter_sd"]) == {"fcpa6", "wide-t"}
    e = rb["exploiter_sd"]["wide-t"]
    assert e["deals"] == 12 and e["sd_paired"] > 0 and e["deals_unpaired"] > 0
    assert rb["leaf"]["tables_sha256"] == leaf["tables_sha256"]
    assert sorted(rb["loo_sd"]) == ["m", "n"]
    assert rb["loo_sd"]["n"]["wide_t"]["deals"] == 12 and rb["loo_sd"]["n"]["tables"]["hands"] == 84

    # The gate: a new machine with the bench's parts builds no part, and gets the same tables.
    gate = setup.config("gate", "S", "--bench", b)
    assert (gate["leaf"]["tables_sha256"], gate["leaf"]["tables_bytes"]) == \
        (leaf["tables_sha256"], leaf["tables_bytes"])
    g = later_launch(setup, b, "G")
    n = len(setup.calls())
    r = setup.run(gate, "G")
    assert r.returncode == 0, r.stderr
    calls = setup.calls()[n:]
    assert "leafpart" not in [c[0] for c in calls] and ["leaf", str(M.LEAF["seed"]), "0",
                                                         "all"] in calls
    assert done_names(g) == sorted(gate["run"])
    assert len(shard_calls(calls)) == len(gate["run"])
    # Put together on another path at another time: the same tables, another file sha256.
    rg = J.read_json(g, J.LEAF)
    assert rg["tables_sha256"] == leaf["tables_sha256"] and rg["sha256"] != leaf["sha256"]
    assert rg["tables_bytes"] == leaf["tables_bytes"]

    out = os.path.join(setup.tmp, "reading.json")
    assert R.main(["--config", setup.write_config(gate), "--results", g, "--out", out]) == 0
    with open(out) as f:
        rg = json.load(f)
    assert rg["verdict"] in ("PASS", "FAIL") and set(rg["runs"]) == {"run", "repeat"}
    run = rg["runs"]["run"]
    assert set(run) == {"g-arena", "g-held", "g-eq", "g-f", "g-wt", "g-wh", "passes"}
    # delta e, from the stand-in's own deal values: C's per hand minus R0-P's, the same deals.
    c = gate["conditions"]["g-wt-c"]
    deals = total(c)
    want = sum(F.chips(c["seed"], d, gate["agents"]["C"]) -
               F.chips(c["seed"], d, gate["agents"]["R0L"]) for d in range(deals)) / deals
    assert run["g-wt"]["delta_e"] == pytest.approx(want)
    assert run["g-wt"]["se"] == pytest.approx(run["g-wt"]["se_unpaired"])
    assert run["g-wt"]["se_unpaired"] == pytest.approx(math.hypot(
        run["g-wt"]["against_c"]["se"], run["g-wt"]["against_r0"]["se"]))
    assert run["g-wt"]["search6"]["search6:lab_n.bps"]["decisions"] == deals * 3
    assert run["g-wt"]["passes"] == (run["g-wt"]["delta_e"] + 1.96 * run["g-wt"]["se"] < 20)
    assert run["passes"] == all(v["passes"] for k, v in run.items() if k != "passes")
    assert rg["verdict"] == ("PASS" if run["passes"] and rg["runs"]["repeat"]["passes"]
                             else "FAIL")
    reg = rg["reported"]["c_against_r0"]
    assert set(reg) == set(gate["conditions"]["g-reg"]["tables"])
    for row in reg.values():
        assert len(row["runs"]) == 2
        assert row["triggered"] == any(x["bb100"] - 1.96 * x["se"] < -2 for x in row["runs"])
        assert ("status" in row) == row["triggered"]
    assert rg["reported"]["rake"]["bb100"] is not None
    assert rg["reported"]["latency"]["groups"]["all"]["median_ms"] is not None
    # Reported beside the gated figures: each held-out table, A6, illegal actions, players.
    assert set(run["g-held"]["by_table"]) == set(gate["conditions"]["g-held"]["tables"])
    assert run["g-wt"]["a6_delta_e"]["bb100"] is not None
    assert run["g-f"]["illegal"]["c"] == {"illegal_lbr6": 0, "illegal_opponents": 0}
    assert [r["players"] for r in run["g-wt"]["by_players_at_flop"]] == [0, 2]
    assert run["g-wt"]["by_players_at_flop"][0]["contribution"]["bb_per_100"] == \
        pytest.approx(10.0)
    # fcpa6 plays R0-P's preflop against every target (one exploiter in delta e).
    plays = set()
    for cond in ("g-f-c", "g-f-r0", "g-f-r"):
        for p in R.files(g, gate, cond, "json"):
            with open(p) as f:
                plays.add(json.load(f)["plays"])
    assert plays == {gate["agents"][J.PLAY]}
    for p in R.files(g, gate, "g-wt-c", "json"):
        with open(p) as f:
            assert json.load(f)["plays"] is None


def test_table_match_aivat_off_is_opt_in_and_changes_only_the_aivat(setup):
    """--table-match-aivat off: the table-match conditions gain ``aivat: off`` and their
    shards ``--aivat off``; nothing else in the config changes, and by default nothing does at
    all (every command as before). The reading's main figure is unchanged; its AIVAT, not
    computed, reads None rather than the rows' zeros."""
    on = setup.config("bench")
    off = setup.config("bench", "S", "--table-match-aivat", "off")
    eq = sorted(c for c, v in on["conditions"].items() if v["kind"] == "table-match")
    assert eq == ["bench-eq"]
    assert all("aivat" not in v for v in on["conditions"].values())
    for c in eq:
        assert off["conditions"][c].pop("aivat") == "off"
    assert off == on
    off = setup.config("bench", "S", "--table-match-aivat", "off")

    for cfg, folder in ((on, "B-on"), (off, "B-off")):
        r = setup.run(cfg, folder)
        assert r.returncode == 0, r.stderr
    figures = {}
    for cfg, folder in ((on, "B-on"), (off, "B-off")):
        b = os.path.join(setup.tmp, folder)
        for name in cfg["run"]:
            cmd = J.read_json(b, f"{J.PREFIX}{name}.done.json")["command"]
            tm = J.condition_of(cfg, name) in eq
            assert ("--aivat" in cmd) == (tm and cfg is off), (name, cmd)
            if "--aivat" in cmd:
                assert cmd[cmd.index("--aivat") + 1] == "off" and cmd[0].endswith("search")
                assert cmd[1] == "table-match"
        figures[folder] = R.merged(b, cfg, "bench-eq")
    a, b = figures["B-on"], figures["B-off"]
    assert a["aivat"]["se"] is not None and b["aivat"] is None
    assert {k: v for k, v in a.items() if k != "aivat"} == \
        {k: v for k, v in b.items() if k != "aivat"}
    assert R.figure_of(a, "table-match") == R.figure_of(b, "table-match")


def test_the_gate_in_two_launches_reads_as_the_whole_gate(setup, monkeypatch, capsys):
    """Row q end to end: the strength part (C1) and the exploiters (C2), each a launch on its
    own machine, play the shards the whole gate plays, with the same results, and read
    together give the whole gate's reading. C1 alone gives FAIL if a strength reading fails,
    else NEXT; the exploiters alone aren't read."""
    bench = setup.config("bench")
    assert setup.run(bench, "B").returncode == 0
    b = os.path.join(setup.tmp, "B")
    whole = setup.config("gate", "S", "--bench", b)
    c1 = setup.config("gate", "S", "--bench", b, "--part", "strength")
    c2 = setup.config("gate", "S", "--bench", b, "--part", "exploiters")
    folders = {}
    for name, cfg in (("G", whole), ("C1", c1), ("C2", c2)):
        folders[name] = later_launch(setup, b, name)
        r = setup.run(cfg, name)
        assert r.returncode == 0, r.stderr
        assert done_names(folders[name]) == sorted(cfg["run"])
    # The same shards, the same results: every shard's files (but its log and output), the
    # same bytes once the launch's folder is named alike (a comparison's report names it).
    for name, cfg in (("C1", c1), ("C2", c2)):
        for shard in cfg["run"]:
            done = J.read_json(folders[name], f"{J.PREFIX}{shard}.done.json")
            want = J.read_json(folders["G"], f"{J.PREFIX}{shard}.done.json")
            for f in done["files"]:
                if f.endswith((".err", ".out")):
                    continue
                with open(os.path.join(folders[name], f), "rb") as x, \
                        open(os.path.join(folders["G"], f), "rb") as y:
                    here = x.read().replace(folders[name].encode(), folders["G"].encode())
                    assert here == y.read(), f

    def read(*pairs):
        args = [x for cfg, folder in pairs for x in ("--config", setup.write_config(cfg),
                                                      "--results", folders[folder])]
        out = os.path.join(setup.tmp, "reading.json")
        code = R.main(args + ["--out", out])
        if code:
            return code
        with open(out) as f:
            return json.load(f)

    rw = read((whole, "G"))
    rp = read((c1, "C1"), (c2, "C2"))
    assert rp == read((c2, "C2"), (c1, "C1"))
    assert (rw["parts"], rp["parts"]) == (["all"], ["strength", "exploiters"])
    for k in set(rw) | set(rp):
        if k != "parts":
            assert rp[k] == rw[k], k
    # C1 alone: the strength readings and the reported rows, no exploiter; its verdict.
    r1 = read((c1, "C1"))
    for label, t in (("run", "g"), ("repeat", "r")):
        assert set(r1["runs"][label]) == {f"{t}-arena", f"{t}-held", f"{t}-eq", "passes"}
        for cond in (f"{t}-arena", f"{t}-held", f"{t}-eq"):
            assert r1["runs"][label][cond] == rw["runs"][label][cond]
    assert r1["reported"] == rw["reported"]
    strong = all(rw["runs"][label][f"{t}-{x}"]["passes"]
                 for label, t in (("run", "g"), ("repeat", "r")) for x in ("arena", "held", "eq"))
    assert r1["verdict"] == ("NEXT" if strong else "FAIL")
    # Both ways, whatever the stand-ins' figures: every strength reading at z 3, then at z 2.
    for at, want in ((3.0, "NEXT"), (2.0, "FAIL")):
        monkeypatch.setattr(R, "figure_of",
                            lambda m, kind, at=at: {"bb100": at, "se": 1.0, "z": at})
        got = read((c1, "C1"))
        assert got["verdict"] == want
        assert got["next"] == ("launch C2, the exploiters" if want == "NEXT" else None)
        monkeypatch.undo()
    # The exploiters alone, or with the wrong results, aren't read.
    capsys.readouterr()
    assert read((c2, "C2")) == 2
    assert "read with the strength part" in capsys.readouterr().err
    assert read((c1, "C2"), (c2, "C1")) == 2


def test_the_leave_one_out_with_the_preflop_search_end_to_end(setup):
    bench = setup.config("bench", "S_pf")
    r = setup.run(bench, "B")
    assert r.returncode == 0, r.stderr
    b = os.path.join(setup.tmp, "B")
    pf = J.read_json(b, J.PFLEAF)
    assert pf["sha256"] == J.sha256_of(os.path.join(b, "pf", "lab_n.bps.pfleaf"))
    assert pf["job"]["start"] == "flop" and pf["job"]["seed"] == M.PFLEAF["seed"]
    loo = setup.config("loo", "S_pf", "--bench", b)
    assert loo["pfleaf"]["tables_sha256"] == pf["tables_sha256"]
    r = setup.run(loo, "L")
    assert r.returncode == 0, r.stderr
    assert sorted(R.read_bench(b, bench)["loo_sd"]) == ["m", "n", "p"]
    rl = R.read_loo(os.path.join(setup.tmp, "L"), loo)
    assert sorted(rl["components"]) == ["m", "n", "p"]
    for x, v in rl["components"].items():
        assert len(v["runs"]) == 2 and v["verdict"] in ("KEEP", "DROP")
        signs = [f["bb100"] > 0 for run in v["runs"] for f in run.values()]
        assert v["verdict"] == ("KEEP" if all(signs) else "DROP")
        assert v["mixed"] == (any(signs) and not all(signs))
        assert set(v["regressions"]) == set(M.tables()[0])


def test_d0s_tiny_config_keeps_the_full_memory_budget(setup):
    """D0 (PLAN.md, "The pipeline"): tiny sizes on Mark 3, with the full run's memory."""
    def written(*extra):      # the file as make_config wrote it (the fixture zeroes memory)
        setup.config("bench", "S_pf", *extra)
        with open(os.path.join(setup.tmp, "bench-S_pf-all.json")) as f:
            return json.load(f)
    tiny, d0 = written(), written("--full-memory")
    assert tiny["memory"]["mapped_gb"] == 1.0 and tiny["memory"]["spare_gb"] == 1.0
    assert d0["memory"]["mapped_gb"] == pytest.approx(125.4) and d0["memory"]["spare_gb"] == 52
    assert d0["memory"]["process_gb"]["compare"] == pytest.approx(8.35 * 1.25, abs=0.01)
    assert d0["run"] == tiny["run"]


def test_an_incomplete_bench_is_not_read(setup):
    bench = setup.config("bench", "S")
    b = setup.folder("B")
    path = setup.write_config(bench)
    assert R.main(["--config", path, "--results", b]) == 2      # no summary yet
    J.write_json(b, J.SUMMARY, {"complete": False, "by_condition": {}})
    assert R.main(["--config", path, "--results", b]) == 2


def test_the_regression_rule():
    def run(x, se):
        return {"t": {"bb100": x, "se": se}}
    assert R.regressions([run(1.0, 1.0), run(0.0, 1.0)])["t"] == \
        {"runs": [{"bb100": 1.0, "se": 1.0}, {"bb100": 0.0, "se": 1.0}], "triggered": False}
    r = R.regressions([run(-1.0, 1.0), run(1.0, 1.0)])["t"]     # -2.96 in run 1
    assert r["triggered"] and r["status"] == "ruled out" and not r["to_kevin"]
    r = R.regressions([run(-6.0, 1.0), run(-5.0, 1.0)])["t"]
    assert r["status"] == "confirmed" and r["to_kevin"]
    r = R.regressions([run(-3.0, 2.0), run(-2.5, 2.0)])["t"]
    assert r["status"] == "unresolved" and r["to_kevin"]
    r = R.regressions([run(-2.0, 2.0), run(0.0, 2.0)])["t"]
    assert r["status"] == "unresolved" and not r["to_kevin"]


def leaf_file(path, header, body):
    raw = json.dumps(header).encode()
    with open(path, "wb") as f:
        f.write(b"PSLEAF1\n" + len(raw).to_bytes(8, "little") + raw + body)
    return J.leaf_digests(path)


def test_the_tables_sha256_leaves_out_only_the_build_seconds_and_the_path(tmp_path):
    h = {"strategy": "/a/lab_n.bps", "strategy_hash": "bea702cef251500f",
         "cell_deals": [10, 140, 1375], "seconds": 327.09}
    one = leaf_file(tmp_path / "1", h, b"tables")
    assert one[0] == J.sha256_of(str(tmp_path / "1")) and one[2] == len(b"tables")
    # Built again elsewhere: another file (another size too), the same tables.
    two = leaf_file(tmp_path / "2", dict(h, strategy="/bb/lab_n.bps", seconds=311.432), b"tables")
    assert two[1:] == one[1:] and two[0] != one[0]
    assert os.path.getsize(tmp_path / "2") != os.path.getsize(tmp_path / "1")
    # Anything else in the header, or the tables themselves: another tables sha256.
    for other in (leaf_file(tmp_path / "3", dict(h, strategy_hash="0" * 16), b"tables"),
                  leaf_file(tmp_path / "4", dict(h, cell_deals=[10, 140, 1374]), b"tables"),
                  leaf_file(tmp_path / "5", h, b"tablez")):
        assert other[1] != one[1]
    # A file without the header (a stand-in) is digested whole, both ways.
    (tmp_path / "6").write_bytes(b"not a leaf file")
    assert J.leaf_digests(str(tmp_path / "6")) == (J.sha256_of(str(tmp_path / "6")),) * 2 + (15,)


def test_a_leaf_build_unlike_the_benchs_is_refused(setup):
    gate = setup.config("gate", "S", "--leaf-sha256", "0" * 64, "--leaf-bytes", "5")
    r = setup.run(gate, "G")
    assert r.returncode == 2 and "not the bench's" in r.stderr
    g = os.path.join(setup.tmp, "G")
    assert J.read_json(g, J.LEAF)["refused"] and done_names(g) == []
    assert shard_calls(setup.calls()) == []
    n = len(setup.calls())
    r = setup.run(gate, "G")
    assert r.returncode == 2 and "not the bench's" in r.stderr and len(setup.calls()) == n


def test_another_config_on_a_running_run_is_refused(setup):
    bench = setup.config("bench")
    assert setup.run(bench, "B").returncode == 0
    other = copy.deepcopy(bench)
    other["slots"] = 4
    r = setup.run(other, "B")
    assert r.returncode == 2 and "another config" in r.stderr


def test_a_shard_failing_once_is_rerun(setup):
    bench = setup.config("bench")
    seed = M.SEEDS["bench"]
    r = setup.run(bench, "B", FAKE_FAIL=f"compare:{seed + 10}:6=1")
    assert r.returncode == 0, r.stderr
    b = os.path.join(setup.tmp, "B")
    assert J.read_json(b, "s1b-launch-bench-b-mixed-01.done.json")["attempt"] == 2
    assert J.read_json(b, "s1b-launch-bench-t-mixed-01.done.json")["attempt"] == 1
    assert done_names(b) == sorted(bench["run"])


def test_a_shard_failing_twice_is_recorded_and_nothing_starts_after_it(setup):
    bench = setup.config("bench")
    seed = M.SEEDS["bench"]
    r = setup.run(bench, "B", FAKE_FAIL=f"b0arena:{seed + 20}:6=2")
    assert r.returncode == 2, r.stderr
    b = os.path.join(setup.tmp, "B")
    assert J.read_json(b, "s1b-launch-bench-a-001.failed.json")["attempts"] == 2
    # Nothing starts after a second failure: the shards running finish, the rest wait.
    lines = r.stderr.splitlines()
    k = next(i for i, x in enumerate(lines) if "bench-a-001: attempt 2 exited" in x)
    assert not any(": running " in x for x in lines[k:])
    assert "bench-a-001" not in done_names(b) and len(done_names(b)) < len(bench["run"]) - 1
    assert J.read_json(b, J.SUMMARY)["shards"]["failed"] == ["bench-a-001"]
    n = len(setup.calls())
    r = setup.run(bench, "B")
    assert r.returncode == 2 and "failed twice" in r.stderr and len(setup.calls()) == n


def test_the_bench_reading_checks_the_stops(setup, capsys):
    bench = setup.config("bench")
    assert setup.run(bench, "B").returncode == 0
    b = os.path.join(setup.tmp, "B")
    s = J.read_json(b, J.SUMMARY)
    assert all("major_faults" in J.read_json(b, f"{J.PREFIX}{n}.done.json")
               for n in bench["run"])
    rb = R.read_bench(b, bench)
    v = {r["stop"]: r["verdict"] for r in rb["stops"]}
    assert sorted(v) == [1, 2, 3, 4]
    assert v[1] == v[2] == "PASS"
    assert v[4] == ("PASS" if s["mem_total_bytes"] else "STOP")
    assert rb["verdict"] == ("STOP" if "STOP" in v.values() else "GO")
    # Printed for the operator: each stop with its figure and its bar, then the verdict.
    capsys.readouterr()
    out = os.path.join(setup.tmp, "reading.json")
    assert R.main(["--config", setup.write_config(bench), "--results", b, "--out", out]) == 0
    err = capsys.readouterr().err.splitlines()
    for r in rb["stops"]:
        line = next(x for x in err if x.startswith(f"stop {r['stop']}: {r['verdict']}: "))
        assert line.endswith(f": figure {json.dumps(r['figure'], sort_keys=True)}, bar "
                             f"{json.dumps(r['bar'], sort_keys=True)}")
    assert f"verdict: {rb['verdict']}" in err
    # The searcher falling back on more than 1% of its decisions: stop 2.
    assert setup.run(bench, "F", FAKE_FALLBACKS=1).returncode == 0
    rf = R.read_bench(os.path.join(setup.tmp, "F"), bench)
    two = next(r for r in rf["stops"] if r["stop"] == 2)
    assert two["verdict"] == "STOP" and rf["verdict"] == "STOP"
    assert two["figure"]["bench-wt"] == pytest.approx(1 / (3 * bench["conditions"]["bench-wt"]
                                                            ["deals"]))
    # A shard's file unlike the one its record kept (a truncated download) isn't read.
    p = R.files(b, bench, "bench-wt", "csv")[0]
    with open(p, "a") as f:
        f.write("0\n")
    with pytest.raises(R.Missing, match="isn't the file its shard kept"):
        R.read_bench(b, bench)


@pytest.mark.parametrize("change", [None, {"seed": 7}, {"plays": "other"},
                                    {"first_deal": 30}, {"deals": 14}])
def test_a_paired_side_on_other_deals_is_not_read(tmp_path, monkeypatch, change):
    """Reviewer M2: the anchor's side is read against C's only if it played C's deals."""
    def report(name, first, **kw):
        r = {"seed": 5, "settings": "fcpa6", "plays": "R0L", "players": 6, "stack_bb": 100.0,
             "rake": None, "replays_per_deal": 6, "first_deal": first, "deals": 15, **kw}
        path = tmp_path / f"{name}-{first}.json"
        path.write_text(json.dumps(r))
        return str(path)
    sides = {"c": [report("c", 0), report("c", 15)],
             "r0": [report("r0", 0), report("r0", 15, **(change or {}))]}
    monkeypatch.setattr(R, "files", lambda results, cfg, cond, ext: sides[cond])
    if change is None:
        R.same_deals("x", {}, "c", "r0")
    else:
        with pytest.raises(R.Unpaired):
            R.same_deals("x", {}, "c", "r0")


def test_the_leave_one_out_rule_is_roadmap_2_9_as_written():
    up, down = {"bb100": 1.0}, {"bb100": -1.0}
    assert R.loo_verdict([{"tables": up, "wide_t": up}] * 2) == ("KEEP", False)
    assert R.loo_verdict([{"tables": down, "wide_t": down}] * 2) == ("DROP", False)
    assert R.loo_verdict([{"tables": up, "wide_t": down}, {"tables": up, "wide_t": up}]) == \
        ("DROP", True)
    assert R.loo_verdict([{"tables": up, "wide_t": up}]) == ("DROP", False)  # one run only


def test_the_later_launches_are_priced_by_their_own_bench_rows(tmp_path, k200):
    bench = tmp_path / "bench"
    bench.mkdir()
    rate = {c: 1.0 for c in M.BENCH_KINDS}
    rate.update({"bench-b": 5.0, "bench-loo-n-t": 7.0, "bench-loo-m-e": 9.0})
    by = {c: {"cpu_seconds_per_unit": r, "private_peak_bytes": 1e9} for c, r in rate.items()}
    summary = {"by_condition": by, "complete": True}
    (bench / J.SUMMARY).write_text(json.dumps(summary))
    (bench / J.LEAF).write_text(json.dumps({"tables_sha256": "c" * 64, "tables_bytes": 8}))
    gate = full(tmp_path, k200, "--phase", "gate", "--searcher", "S", "--edge", "10",
                "--bench", str(bench))
    cost = gate["projection"]["by_condition"]
    assert cost["g-held"]["cpu_hours"] == pytest.approx(cost["g-held"]["units"] * 5.0 / 3600,
                                                        abs=0.01)
    loo = full(tmp_path, k200, "--phase", "loo", "--searcher", "S", "--bench", str(bench))
    cost = loo["projection"]["by_condition"]
    assert cost["loo1-n-t"]["cpu_hours"] == pytest.approx(cost["loo1-n-t"]["units"] * 7 / 3600,
                                                          abs=0.01)
    assert cost["loo1-m-e"]["cpu_hours"] == pytest.approx(cost["loo1-m-e"]["units"] * 9 / 3600,
                                                          abs=0.01)
    # A bench row missing, or a bench not complete: refused.
    for change in (lambda x: x["by_condition"].pop("bench-loo-n-t"),
                   lambda x: x.update(complete=False)):
        bad = json.loads(json.dumps(summary))
        change(bad)
        (bench / J.SUMMARY).write_text(json.dumps(bad))
        with pytest.raises(SystemExit):
            full(tmp_path, k200, "--phase", "loo", "--searcher", "S", "--bench", str(bench))


def test_a_latency_record_failing_twice_fails_its_shard(setup):
    bench = setup.config("bench")
    seed = M.SEEDS["bench"] + 24
    r = setup.run(bench, "B", FAKE_FAIL=f"latency-record:{seed}:0=2")
    assert r.returncode == 2
    b = os.path.join(setup.tmp, "B")
    assert J.read_json(b, "s1b-launch-bench-lat-000.failed.json")["attempts"] == 2
    assert [c[0] for c in setup.calls()].count("latency-run") == 0


def wait_for(cond, seconds=60):
    deadline = time.time() + seconds
    while time.time() < deadline and not cond():
        time.sleep(0.02)
    assert cond()


def test_sigterm_in_the_leaf_build_keeps_its_parts(setup):
    bench = setup.config("bench")
    b = setup.folder("B")
    p = subprocess.Popen(setup.command(bench, "B"), cwd=ROOT,
                         env=setup.env(FAKE_SLEEP=0.3, FAKE_PARTS=6), stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    wait_for(lambda: os.path.exists(os.path.join(b, "part-00001.leafpart")))
    p.send_signal(signal.SIGTERM)
    _, err = p.communicate(timeout=60)
    assert p.returncode == 75, err
    kept = sorted(n for n in os.listdir(b) if n.endswith(".leafpart"))
    assert 2 <= len(kept) < 6 and not os.path.exists(os.path.join(b, J.SCRATCH))
    assert J.read_json(b, J.LEAF) is None and done_names(b) == []
    n = len(setup.calls())
    r = setup.run(bench, "B", FAKE_PARTS=6)
    assert r.returncode == 0, r.stderr
    built = [int(c[2]) for c in setup.calls()[n:] if c[0] == "leafpart"]
    assert sorted(built) == list(range(len(kept), 6))
    one = os.path.join(setup.tmp, "one")
    assert setup.run(bench, "one", FAKE_PARTS=6).returncode == 0
    # The same tables as a build in one go, by the tables sha256: the file's own differs, since
    # its header holds the build's seconds and the strategy's path (D/B against D/one).
    rb, ro = J.read_json(b, J.LEAF), J.read_json(one, J.LEAF)
    assert (rb["tables_sha256"], rb["tables_bytes"]) == (ro["tables_sha256"], ro["tables_bytes"])
    assert rb["sha256"] != ro["sha256"]


def test_sigterm_in_the_shards_and_the_restart_runs_only_what_is_left(setup):
    bench = setup.config("bench")
    b = setup.folder("B")
    p = subprocess.Popen(setup.command(bench, "B"), cwd=ROOT, env=setup.env(FAKE_SLEEP=0.3),
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    wait_for(lambda: len(done_names(b)) >= 3)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=60)
    assert p.returncode == 75, err
    assert "stopped on SIGTERM" in out
    first = done_names(b)
    assert 0 < len(first) < len(bench["run"])
    assert not os.path.exists(os.path.join(b, J.SCRATCH))
    n = len(setup.calls())
    r = setup.run(bench, "B")
    assert r.returncode == 0, r.stderr
    assert done_names(b) == sorted(bench["run"])
    again = setup.calls()[n:]
    assert len(shard_calls(again)) == len(bench["run"]) - len(first)
    assert "leafpart" not in [c[0] for c in again]


def test_a_source_that_differs_is_refused(setup):
    bench = setup.config("bench")
    bench["sources"]["python"][bench["compare"]] = "0" * 64
    r = setup.run(bench, "B")
    assert r.returncode == 2 and "compare.py is not" in r.stderr
    b = os.path.join(setup.tmp, "B")
    assert J.read_json(b, J.SOURCES)["bad"] and setup.calls() == []


def test_a_strategy_that_differs_is_refused(setup):
    bench = setup.config("bench")
    b = setup.folder("B")
    with open(os.path.join(b, "lab_n.bps"), "a") as f:
        f.write("x")
    r = setup.run(bench, "B")
    assert r.returncode == 2 and "REUSE_ARTIFACTS" in r.stderr and setup.calls() == []


@pytest.mark.skipif(not os.path.exists("/proc/meminfo"), reason="the check reads /proc/meminfo")
def test_too_little_memory_is_refused_before_a_shard(setup):
    bench = setup.config("bench")
    bench["memory"]["process_gb"] = 1e6
    r = setup.run(bench, "B")
    assert r.returncode == 2 and "for one shard are needed" in r.stderr
    assert shard_calls(setup.calls()) == []


def mem_total_gb():
    with open("/proc/meminfo") as f:
        return int(next(x for x in f if x.startswith("MemTotal:")).split()[1]) * 1024 / J.GB


@pytest.mark.skipif(not os.path.exists("/proc/meminfo"), reason="the check reads /proc/meminfo")
def test_shards_start_only_while_they_fit_in_the_memory_left(setup):
    """The memory left beside the mapped files and the spare holds two compare shards at once
    and four of the other kinds: never more run together, whatever the cores."""
    bench = setup.config("bench")
    room = mem_total_gb() - 1.0 - 1.0
    bench["memory"] = {"process_gb": {k: room / 4.5 for k in M.LAB_PEAK_GB},
                       "spare_gb": 1.0, "mapped_gb": 1.0}
    bench["memory"]["process_gb"]["compare"] = room / 2.5
    running = os.path.join(setup.tmp, "running")
    os.makedirs(running)
    r = setup.run(bench, "B", FAKE_SLEEP=0.15, FAKE_RUNNING=running)
    assert r.returncode == 0, r.stderr
    with open(running + ".log") as f:
        seen = [int(x) for x in f]
    assert max(seen) <= 4 and max(seen) >= 2
    assert '"memory_gb":' in r.stdout


def kept_records(folder, what, deals, seed, path, **change):
    os.makedirs(folder, exist_ok=True)
    # tools/s1b_r0s/job.py's record of a kept build (its ``keep``).
    rec = {"state": "done", "deals": deals, "seed": seed, "bytes": os.path.getsize(path),
           "file": os.path.basename(path)[len("r0s-kept-"):],
           "kept": {"name": os.path.basename(path), "sha256": J.sha256_of(path),
                    "bytes": os.path.getsize(path)}, **change}
    with open(os.path.join(folder, f"s1b-r0s-{what}.json"), "w") as f:
        json.dump(rec, f)


def test_the_leaf_is_r0_searchs_judged_leaf(setup, monkeypatch):
    """The leaf and pfleaf are read from r0_search's judged config, not copied: its Amendment 1
    moved their seeds before any launch, and a constant here would then refuse the kept copy
    (regression)."""
    with open(M.JUDGED) as f:
        judged = json.load(f)
    for mine, theirs in ((M.LEAF, judged["leaf"]), (M.PFLEAF, judged["pfleaf"])):
        assert (mine["deals"], mine["seed"]) == (theirs["deals"], theirs["seed"])
    assert M.LEAF["lanes"] == judged["leaf"]["lanes"]
    moved = os.path.join(setup.tmp, "judged.json")
    judged["leaf"]["seed"], judged["pfleaf"]["seed"] = 1_301_831, 1_301_832
    with open(moved, "w") as f:
        json.dump(judged, f)
    leaf, pf = M.judged_leaf(moved)
    assert (leaf["seed"], pf["seed"]) == (1_301_831, 1_301_832)
    assert (leaf["deals"], pf["deals"]) == (judged["leaf"]["deals"], judged["pfleaf"]["deals"])
    # A kept build on the judged config's seed is taken; one on the seed before is refused.
    monkeypatch.setattr(M, "LEAF", leaf)
    monkeypatch.setattr(M, "PFLEAF", pf)
    kept = os.path.join(setup.tmp, "r0s")
    copy_ = os.path.join(setup.tmp, "r0s-files", "r0s-kept-lab_n.bps.leaf")
    os.makedirs(os.path.dirname(copy_))
    with open(copy_, "w") as f:
        f.write("the kept tables")
    kept_records(kept, "leaf", 20, 1_301_831, copy_)
    assert setup.config("bench", "S", "--kept", kept)["leaf"]["seed"] == 1_301_831
    kept_records(kept, "leaf", 20, 1_301_576, copy_)
    with pytest.raises(SystemExit):
        setup.config("bench", "S", "--kept", kept)


def test_the_leaf_tables_from_r0_searchs_kept_copy(setup):
    """r0_search's judged run kept Mark 3's leaf tables at the same deals and seed: the bench
    takes them by their sha256 (REUSE_ARTIFACTS puts them in D) and builds nothing."""
    kept = os.path.join(setup.tmp, "r0s")
    copy_ = os.path.join(setup.tmp, "r0s-files", "r0s-kept-lab_n.bps.leaf")
    os.makedirs(os.path.dirname(copy_))
    with open(copy_, "w") as f:
        f.write("the kept tables")
    kept_records(kept, "leaf", 20, M.LEAF["seed"], copy_)
    bench = setup.config("bench", "S", "--kept", kept)
    assert bench["leaf"]["from"] == "r0s-kept-lab_n.bps.leaf"
    assert bench["leaf"]["sha256"] == J.sha256_of(copy_)
    assert bench["projection"]["leaf_hours"] == 0
    b = setup.folder("B")
    r = setup.run(bench, "B")
    assert r.returncode == 2 and "REUSE_ARTIFACTS" in r.stderr     # not put there yet
    shutil.copyfile(copy_, os.path.join(b, "r0s-kept-lab_n.bps.leaf"))
    r = setup.run(bench, "B")
    assert r.returncode == 0, r.stderr
    assert not {"leaf", "leafpart"} & {c[0] for c in setup.calls()}
    rec = J.read_json(b, J.LEAF)
    assert rec["from"] == "r0s-kept-lab_n.bps.leaf" and rec["sha256"] == J.sha256_of(copy_)
    assert os.path.samefile(os.path.join(b, "lab_n.bps.leaf"), os.path.join(b, rec["from"]))
    # A copy that isn't the recorded one is refused.
    d = setup.folder("C")
    with open(os.path.join(d, "r0s-kept-lab_n.bps.leaf"), "w") as f:
        f.write("other tables")
    r = setup.run(bench, "C")
    assert r.returncode == 2 and "not the config's" in r.stderr


@pytest.mark.parametrize("change", [{"seed": 1}, {"deals": 21}, {"state": "running"},
                                    {"name": "s1b-r0s-lab_n.bps.leaf"}, {"kept": {}}])
def test_a_kept_record_of_another_build_is_refused(setup, change):
    kept = os.path.join(setup.tmp, "r0s")
    copy_ = os.path.join(setup.tmp, "r0s-files", "r0s-kept-lab_n.bps.leaf")
    os.makedirs(os.path.dirname(copy_))
    with open(copy_, "w") as f:
        f.write("the kept tables")
    seed, deals = M.LEAF["seed"] + change.pop("seed", 0), change.pop("deals", 20)
    name = change.pop("name", None)
    kept_records(kept, "leaf", deals, seed, copy_, **change)
    if name:
        rec = J.read_json(kept, "s1b-r0s-leaf.json")
        rec["kept"]["name"] = name
        with open(os.path.join(kept, "s1b-r0s-leaf.json"), "w") as f:
            json.dump(rec, f)
    with pytest.raises(SystemExit):
        setup.config("bench", "S", "--kept", kept)
