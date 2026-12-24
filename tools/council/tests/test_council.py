"""The council at full size (tools/council): the launch config is the plan; the job end to end on
stand-in programs (fake_bins.py), its refusals, a failing table, a stop and a restart; the reading at
and around its bars; the settings and the launch page."""
import importlib.util
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import time

import pytest

from tools.council import job as J
from tools.council import make_config as MC
from tools.council import read as R
from tools.council.tests.fake_bins import x24_lines
from tools.s1b_b.job import Refused, sha256_of

FEW = ("doubles-small", "doubles-big", "nits", "mixed", "copies", "stranger-300", "stranger-3000", "route-l-300",
       "likeliest-300", "change-stations")
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = MC.RUN


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def module(path):
    spec = importlib.util.spec_from_file_location("m", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# --- the launch config ---

def test_the_launch_config_is_the_plan():
    cfg, want = load(MC.OUT), json.loads(json.dumps(MC.make()))
    J.check_config(cfg)
    # The sources are the launch commit's; LAUNCH.md's first step checks them against main.
    for k in ("engine", "python"):
        cfg.pop(k), want.pop(k)
    assert cfg == want
    weak = [k for k, t in cfg["tables"].items() if t["group"] == "weak"]
    assert sorted(weak) == sorted(
        "real-average real-five recs recmix stations mixed nits doubles-small doubles-big types-small "
        "types-big sensible-tag copies".split())
    m4r = load(os.path.join(J.ROOT, "docs/research/runs/s1b/blueprint2/m4r/m4r.json"))
    assert cfg["files"]["base"] == m4r["files"]["M4096"]
    assert cfg["cards"]["files"] == {k: v["sha256"] for k, v in m4r["tables"]["files"].items()}


def test_a_tables_own_kind_is_left_out():
    own = {"doubles-small": "D", "doubles-big": "D", "types-small": "T", "types-big": "T",
           "stations": "G", "mixed": "G", "nits": "G", "real-average": "R", "real-five": "R",
           "recs": "R", "recmix": "R"}
    for name, t in MC.tables().items():
        kind = own.get(name.removeprefix("change-"), "")
        assert sorted(t["council"]) == sorted(set("GTDR") - set(kind)), name
        assert t["plain"] == (None if t["session"] == 3000 else t["council"] + "uo")


def test_no_held_out_table_and_the_seeds_are_registered():
    sys.path.insert(0, os.path.join(J.ROOT, "tools"))
    try:
        import simulate
    finally:
        sys.path.remove(os.path.join(J.ROOT, "tools"))
    cfg = load(MC.OUT)
    names = set(cfg["tables"]) | {t["table"] for t in cfg["tables"].values()}
    assert not names & set(simulate.HELD_OUT_TABLES)
    reg = load(os.path.join(J.ROOT, "docs/research/seeds.json"))
    first, last = next(a["seeds"] for a in reg["allocations"] if a["name"] == "council-full-size")
    for half, name in J.order(cfg):
        assert all(first <= s <= last for s in J.seeds_of(cfg, name, half))
    # A table of players who change never replays the same players' own hands.
    for name, t in cfg["tables"].items():
        if t["group"] == "change":
            assert t["seeds"] != cfg["tables"][name.removeprefix("change-")]["seeds"]


@pytest.mark.parametrize("break_it", [
    lambda c: c["seeds"].update(q=c["seeds"]["p"]),
    lambda c: c["tables"]["recs"].update(plain="GTuo"),
    lambda c: c["tables"]["stranger-300"].update(opp=None),
    lambda c: c["files"]["route_l"].update(record=None),
    lambda c: c.update(format="x"),
])
def test_a_wrong_config_is_refused(break_it):
    cfg = load(MC.OUT)
    break_it(cfg)
    with pytest.raises(Refused):
        J.check_config(cfg)


# --- the job on stand-ins ---

@pytest.fixture
def run(tmp_path):
    """A small run: some of the launch config's tables, two blocks, files of a few bytes."""
    d, bins, files = tmp_path / "D", tmp_path / "bins", tmp_path / "files"
    for x in (d, bins, files / "k200", files / "vec", files / "pops"):
        x.mkdir(parents=True)
    for b in J.BINS:
        p = bins / b
        p.write_text(f"#!{sys.executable}\n" + open(os.path.join(HERE, "fake_bins.py")).read())
        p.chmod(p.stat().st_mode | stat.S_IXUSR)
    (bins / "fake.json").write_text("{}")
    cfg = MC.make()
    cfg["blocks"], cfg["threads"] = 2, 1
    cfg["tables"] = {k: cfg["tables"][k] for k in FEW}
    cfg["programs"] = {"dir": str(files), "files": {}}
    (files / "vec" / "spec-k10.json").write_text('{"abstraction": "K10_DIR"}')
    cfg["cards"] = {"dir": str(files / "k200"), "files": {}}
    for x in ("flop.abs", "turn.abs", "river.abs"):
        (files / "k200" / x).write_text(x)
        cfg["cards"]["files"][x] = sha256_of(str(files / "k200" / x))
    (d / "base.bps").write_text("base")
    (d / "l.bps").write_text("route l")
    cfg["files"] = {"base": {"file": "base.bps", "bytes": 4, "sha256": sha256_of(str(d / "base.bps"))},
                    "route_l": {"file": "l.bps", "bytes": 7, "sha256": None, "record": "stage.json"}}
    (d / "stage.json").write_text(json.dumps({"file": "l.bps", "bytes": 7,
                                              "sha256": sha256_of(str(d / "l.bps"))}))

    class Run:
        config, dir, bins_dir = cfg, d, bins

        def argv(self):
            (tmp_path / "c.json").write_text(json.dumps(cfg))
            return ["--config", str(tmp_path / "c.json"), "--checkpoint-dir", str(d), "--bins", str(bins),
                    "--tick", "0.01"]

        def __call__(self):
            return J.main(self.argv())

        def plan(self, **kv):
            (bins / "fake.json").write_text(json.dumps(kv))

        def calls(self):
            p = bins / "calls.log"
            return p.read_text().splitlines() if p.exists() else []

        def reading(self):
            return load(str(d / "council-reading.json"))
    old = signal.getsignal(signal.SIGTERM)
    yield Run()
    signal.signal(signal.SIGTERM, old)


def test_end_to_end_and_a_restart_plays_nothing_again(run):
    assert run() == 0
    r = run.reading()
    assert set(r["tables"]) == set(FEW) and not r["missing"] and not r["too few hands"]
    calls = run.calls()
    assert sum(c.startswith("x24") for c in calls) == len(FEW) * 2 * 2
    # Half 1 is whole before half 2 starts, and every process has its seed.
    half = [int(c.split()[3]) in (1316951, 1316952, 1316967, 1316968) for c in calls if c.startswith("x24")]
    assert half == sorted(half, reverse=True) and sum(half) == len(FEW) * 2
    assert "x24 stranger 3000 1316951 GTDR" in calls and "x24 stranger 300 1316951 GTDR,GTDRuo" in calls
    assert "not priced" in (run.dir / "council-reading.txt").read_text()
    assert run() == 0
    assert run.calls() == calls


def test_a_lost_machine_keeps_the_finished_tables_and_the_stranger(run):
    assert run() == 0
    before = (run.dir / "council-stranger.bps").read_bytes()
    import shutil
    shutil.rmtree(run.dir / "work")                     # a new machine has only council-* back
    os.remove(run.dir / "council-t-2-copies.json")
    n = len(run.calls())
    assert run() == 0
    new = run.calls()[n:]
    assert [c.split()[:2] for c in new] == [["abstraction-build"], ["blueprint"], ["x24", "file"], ["x24", "file"]]
    assert (run.dir / "council-stranger.bps").read_bytes() == before


def test_the_stranger_is_never_swapped(run, capsys):
    assert run() == 0
    os.remove(run.dir / "council-stranger.bps")
    assert run() == 2
    assert "already played against it" in capsys.readouterr().err


@pytest.mark.parametrize("name", ["base.bps", "l.bps"])
def test_a_wrong_file_stops_before_any_hand(run, name):
    p = run.dir / name
    p.write_text(p.read_text().upper())
    assert run() == 2
    assert run.calls() == []


def test_another_config_is_refused(run):
    assert run() == 0
    run.config["tables"]["nits"]["seconds"] = 61
    assert run() == 2


def test_a_table_that_fails_twice_is_recorded_and_the_rest_is_played(run):
    run.plan(nits={"fail": True})
    assert run() == 2
    assert sum(c.startswith("x24 nits") for c in run.calls()) >= 4
    assert (run.dir / "council-failed-1-nits.json").exists()
    r = run.reading()
    assert r["verdict"] == "NOT READ" and r["missing"] == ["nits (half 1)", "nits (half 2)"]
    assert len(r["tables"]) == len(FEW) - 1
    n = len(run.calls())                                # tools/cloud starts the job again
    assert run() == 2 and len(run.calls()) == n


def test_a_spot_stop_loses_only_the_table_in_progress(run):
    run.plan(mixed={"hang": True})
    p = subprocess.Popen([sys.executable, "-m", "tools.council.job", *run.argv()], cwd=J.ROOT,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    while not any(c.startswith("x24 mixed") for c in run.calls()) and time.time() - t0 < 60:
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    assert p.wait(timeout=20) == 75
    done = sorted(x.name for x in run.dir.glob("council-t-*"))
    assert done == ["council-t-1-doubles-big.json", "council-t-1-doubles-small.json", "council-t-1-nits.json"]
    assert run.reading()["verdict"] == "NOT READ"
    run.plan()
    n = len(run.calls())
    assert run() == 0
    assert not [c for c in run.calls()[n:] if c.startswith("x24 nits") and c.split()[3] in ("1316951", "1316952")]


# --- the reading ---

def results(**plan):
    """The launch config's reading on stand-in lines, by table."""
    cfg, res = MC.make(), {}
    for half, name in J.order(cfg):
        t = cfg["tables"][name]
        arms = [a for a in (t["council"], t["plain"]) if a]
        res[(half, name)] = {"blocks": [{"seed": s, "lines": x24_lines(
            plan.get(name, {}), t["table"], arms, s, t["session"], t.get("bait", 0), t["priced"])}
            for s in J.seeds_of(cfg, name, half)]}
    r = R.reading(cfg, res)
    assert R.text(r)
    return r


def test_a_good_run_goes_on_with_the_simpler_version():
    r = results()
    assert (r["verdict"], r["build"]) == ("GO", "plain")
    assert "GO ON. Build: without memory and gate." in R.text(r)


def test_one_table_lost_on_both_halves_stops_the_version_not_the_other():
    r = results(stations={"council": [-9.0, 1.0]})
    assert r["versions"]["council"]["lost twice"] == ["stations"]
    assert (r["verdict"], r["build"]) == ("GO", "plain")


def test_both_versions_lost_twice_is_a_stop():
    r = results(stations={"council": [-9.0, 1.0], "plain": [-9.0, 1.0]})
    assert r["verdict"] == "STOP"


def test_lost_on_one_half_only_is_neither():
    seeds = list(range(1316951, 1316959))
    r = results(stations={"bad seeds": seeds})
    v = r["versions"]["plain"]
    assert v["lost twice"] == [] and "stations is clearly lost" in v["fails"]
    assert "stations (played)" in v["halves differ"] and r["verdict"] == "NOT YET"


def test_strong_opponents_need_the_lower_bound():
    # 16 blocks: the joint error is a quarter of a block's. 0 with 1.4 has its lower 95% bound at
    # about -2.7; with 1.6, at -3.1.
    for se, ok in ((5.6, True), (6.4, False)):
        r = results(**{"route-l-300": {"council": [0.0, se], "plain": [0.0, se]}})
        assert r["versions"]["council"]["passes"] is ok, se


def test_the_loss_after_a_change():
    r = results(**{"change-stations": {"before": 9.0, "after": -10.0}})
    assert r["verdict"] == "NOT YET" and "change-stations" in r["versions"]["council"]["fails"][0]


def test_single_real_people_must_be_above_four_priced():
    low = {"council": [3.5, 2.0], "plain": [3.5, 2.0]}
    r = results(**{k: low for k in R.SINGLES})
    assert r["verdict"] == "NOT YET" and "single real people" in r["versions"]["plain"]["fails"][0]


def test_the_council_is_built_only_when_it_is_clearly_ahead():
    r = results(**{k: {"council": [12.0, 2.0], "plain": [6.0, 2.0]} for k in R.SINGLES})
    assert (r["verdict"], r["build"]) == ("GO", "council")


def test_too_few_hands_is_not_read():
    r = results(recs={"hands": 1200})
    assert r["verdict"] == "NOT READ" and r["too few hands"] == ["recs"]


def test_figures_by_hand():
    a = [{"hands": 100, "played": [1.0, 3.0]}, {"hands": 300, "played": [5.0, 1.0]}]
    m, se = R.pooled(a, "played")
    assert m == pytest.approx(4.0) and se == pytest.approx((300 ** 2 * 2) ** 0.5 / 400)
    m, se = R.spread([100, 100, 100, 100], [1.0, 2.0, 3.0, 4.0])
    assert m == 2.5 and se == pytest.approx((5 / 3 / 4) ** 0.5)
    assert R.z((0.0, 0.0)) == 0.0


def test_a_missing_or_empty_figure_is_an_error():
    lines = [{"council": "GTR", "gain": [1, 1], "hands": 3, "file": [0, 1], "priced": [1, 1],
              "moves changed": 0.1}, {"council": "GTR", "by session": [1, float("nan")], "sessions": 1, "bait": 0}]
    with pytest.raises(ValueError):
        R.block(lines, "GTR")
    with pytest.raises(ValueError):
        R.block(lines, "GTRuo")


def test_the_audits_own_lines_are_read():
    """Two lines the audit's program printed (its X25, before the change of players)."""
    lines = [json.loads(x) for x in (
        '{"table": "doubles", "council": "GTR", "seed": 9821, "hands": 20339, "file": [15.01, 6.01], '
        '"gain": [3.49, 3.18], "priced": [10.90, 0.93], "of it where the file folds": [4.40, 0.52], '
        '"moves changed": 0.0585, "priced by street": [[3.85, 0.34], [1.24, 0.38], [2.18, 0.35], [3.62, 0.5]]}',
        '{"table": "doubles", "council": "GTR", "by session": [3.49, 2.90], "sessions": 69, "session": 300, "bait": 0}')]
    assert R.block(lines, "GTR")["played"] == [3.49, 2.90]


# --- the launch ---

def test_the_settings_hold_no_private_name_and_pass_the_checks(tmp_path):
    from tools.cloud import settings as S
    ex = os.path.join(RUN, "cloud-council.env.example")
    raw = S.parse_env_file(open(ex, encoding="utf-8").read())
    assert not raw["PROJECT"] and not raw["BUCKET"] and not raw["SERVICE_ACCOUNT"]
    assert set(raw) <= set(S.SPEC) and float(raw["BUDGET_USD"]) == 5.0
    assert raw["DELETE_WHEN_FINISHED"] == "true" and raw["TERMINATION_ACTION"] == "DELETE"
    cfg = load(MC.OUT)
    reuse = {x.split(":")[1] for x in raw["REUSE_ARTIFACTS"].split(",")}
    assert reuse == {cfg["files"]["base"]["file"], cfg["files"]["route_l"]["file"], cfg["files"]["route_l"]["record"]}
    for p in raw["TRAINER_FILES"].split(",")[1:]:
        assert os.path.isdir(os.path.join(J.ROOT, p))
    for p in J.PYTHON_FILES:                    # the machine gets every module the job imports
        assert any(p.startswith(x + "/") for x in raw["TRAINER_PYTHON_PACKAGES"].split(","))
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p-1\nBUCKET=b-1\nSERVICE_ACCOUNT=s@x\nRUN_NAME=old\n")
    prep = module(os.path.join(RUN, "prepare.py"))
    assert prep.settings(str(tmp_path)) == "ready"
    got = S.parse_env_file((tmp_path / "cloud-council.env").read_text())
    assert got["PROJECT"] == "p-1" and got["RUN_NAME"] == raw["RUN_NAME"]
    assert "already exists" in prep.settings(str(tmp_path))


def test_the_bundle_holds_every_file_its_python_imports(tmp_path):
    """The machine gets nothing but the bundle: the job must import from it, without the repo."""
    from tools.cloud import control, settings as S
    raw = S.parse_env_file(open(os.path.join(RUN, "cloud-council.env.example"), encoding="utf-8").read())

    def starts(packages, folder):
        for name, src in control.python_file_list(S.Settings({"TRAINER_PYTHON_PACKAGES": packages})):
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, folder / name)
        code = f"import sys; sys.path.insert(0, {str(folder / 'python')!r}); import {raw['TRAINER_PYTHON_MODULE']}"
        return subprocess.run([sys.executable, "-I", "-c", code], cwd=folder, capture_output=True, text=True)

    got = starts(raw["TRAINER_PYTHON_PACKAGES"].split(","), tmp_path / "bundle")
    assert got.returncode == 0, got.stderr
    # The list of 23 December 2026, which left out tools/multiway_guard.py.
    short = starts(["tools/council", "tools/s1b_b"], tmp_path / "short")
    assert short.returncode != 0 and "multiway_guard" in short.stderr


def test_every_launch_command_stands_alone():
    text = open(os.path.join(RUN, "LAUNCH.md"), encoding="utf-8").read()
    blocks = re.findall(r"```bash\n(.*?)```", text, re.S)
    assert len(blocks) >= 6
    for b in blocks:
        assert len(b.strip().splitlines()) == 1 and b.startswith("cd ~/pokerscribe && ")
