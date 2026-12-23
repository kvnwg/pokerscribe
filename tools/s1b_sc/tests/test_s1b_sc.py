"""The searcher check (tools/s1b_sc): the launch config is the plan; the job end to end on
stand-in commands (fake_tools.py), its refusals, a failing shard and a restart; the reader's
figures, prefixes and replay check; the rule at and around its bars."""
import copy
import json
import os
import shutil
import tarfile

import pytest

from tools.s1b_sc import job as J
from tools.s1b_sc import make_config as M
from tools.s1b_sc import read as R

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = os.path.join(HERE, "fake_tools.py")
DOCS = os.path.join(J.ROOT, "docs", "research")
LAUNCH = os.path.join(DOCS, "runs", "s1b", "searcher_check", "searcher-check.json")


# --- the launch config ---

def test_the_launch_config_is_the_plan():
    cfg = R.load(LAUNCH)
    J.check_config(cfg)
    want = M.make("launch", cfg["build"])
    # No fresh reading of S as judged: only the 14 shards that show it still plays the same.
    assert [k for k, c in cfg["conditions"].items() if c["agent"] == "S"] == ["e"]
    assert len(J.shard_names(cfg, "e")) == 14
    # S_fix is read among copies only, and nothing of the tables' paid hands is its own.
    assert sorted((k, c["kind"]) for k, c in cfg["conditions"].items() if c["agent"] == "S_fix") \
        == [("af", "arena"), ("vf", "speed")]
    # sources are the launch commit's; LAUNCH.md's first step checks them against main.
    assert {k: v for k, v in cfg.items() if k != "sources"} \
        == {k: v for k, v in want.items() if k != "sources"}
    # S and R+ are the judged run's, letter for letter, on the judged decks.
    old = R.load(os.path.join(J.ROOT, M.JUDGED))
    assert {k: cfg["agents"][k] for k in ("R", "S")} == {k: old["agents"][k] for k in ("R", "S")}
    assert cfg["mark3"] == old["mark3"] and cfg["shard_env"] == old["shard_env"]
    tr = old["tables_run"]
    assert cfg["tables_run"] == tr["names"]
    for c in cfg["conditions"].values():
        if c["kind"] == "compare":
            assert {tb: J.table_seed(cfg, c, tb) for tb in tr["names"]} == tr["seeds"]
            assert c["hands"] <= tr["hands"]
    import sys
    sys.path.insert(0, os.path.join(J.ROOT, "tools"))
    try:
        import simulate
    finally:
        sys.path.remove(os.path.join(J.ROOT, "tools"))
    assert cfg["tables_run"] == list(simulate.TUNING_TABLES)
    assert not set(cfg["tables_run"]) & set(simulate.HELD_OUT_TABLES)


def test_the_seeds_are_registered():
    with open(os.path.join(DOCS, "seeds.json")) as f:
        reg = {a["name"]: a["seeds"] for a in json.load(f)["allocations"]}
    lo, hi = reg["s1b-searcher-check"]
    fresh = [v for p in M.SEEDS.values() for k, v in p.items() if v != M.JUDGED_DECKS]
    fresh += [M.SEEDS["free-check"]["tables"] + 6, M.SEEDS["dry-run"]["tables"] + 6]
    assert all(lo <= s <= hi for s in fresh)
    lo, hi = reg["s1b0-r0-search"]
    assert lo <= M.JUDGED_DECKS and M.JUDGED_DECKS + 6 <= hi


# --- the job and the reader on stand-ins ---

@pytest.fixture
def lab(tmp_path, monkeypatch):
    """A folder with the stand-ins, a run folder as REUSE_ARTIFACTS leaves it, and a config."""
    bins = tmp_path / "bin"
    bins.mkdir()
    for name in ("search", "compare.py", "cargo"):
        shutil.copy(FAKE, bins / name)
        os.chmod(bins / name, 0o755)
    engine = tmp_path / "engine"
    engine.mkdir()
    (engine / "Cargo.toml").write_text("fake\n")
    tables = tmp_path / "k"
    tables.mkdir()
    for name in ("flop.abs", "turn.abs", "river.abs"):
        (tables / name).write_text(name)
    d = tmp_path / "run"
    d.mkdir()
    (d / "m3.bps").write_text("strategy")
    leaf = d / "r0s-kept-m3.bps.leaf"
    leaf.write_text("leaf tables")
    kept = {"name": leaf.name, "sha256": J.sha256_of(str(leaf)), "bytes": 11}
    (d / J.LEAF).write_text(json.dumps({"state": "done", "deals": 20, "seed": 5, "bytes": 11,
                                        "kept": kept}))
    info = {"mark3": {"file": "m3.bps", "bytes": 8, "sha256": J.sha256_of(str(d / "m3.bps"))},
            "tables": {"dir": str(tables), "bytes": {p.name: len(p.name)
                                                     for p in tables.iterdir()}},
            "leaf": {"deals": 20, "lanes": 16, "seed": 5, "keep": True, "sha256": kept["sha256"]},
            "engine_source": str(engine),
            "bindings": {"cargo": str(bins / "cargo"), "env": {}, "package": "py",
                         "features": "python", "library": "libfake.py",
                         "module": "pokerscribe_engine.py"}}
    size = {"hands": 48, "arena": 16, "arena_s": 8, "wide-t": 8, "fcpa6": 8, "speed": 2,
            "shard": {"hands": 24, "arena": 4, "wide-t": 4, "fcpa6": 4},
            "shard_r": {"arena": 8, "wide-t": 8, "fcpa6": 8}}
    monkeypatch.setitem(M.SIZES, "dry-run", size)
    cfg = M.make("dry-run", "0" * 40, info)
    cfg["compare"] = str(bins / "compare.py")
    cfg["memory"]["reserve_gb"] = 0
    cfg["memory"]["shard_gb"] = {k: 0 for k in J.KINDS}

    def start(cfg=cfg, folder=d):
        text = json.dumps(cfg)
        job = J.Job(json.loads(text), str(folder), engine=str(bins / "search"), config_text=text,
                    cores=4, tick_seconds=0.02)
        return job.run()
    return cfg, d, start


def test_end_to_end_and_the_figures(lab):
    cfg, d, start = lab
    assert start() == 0
    s = R.load(str(d / J.SUMMARY))
    assert s["complete"] and s["shards"]["done"] == s["shards"]["planned"] > 0
    got = R.read(cfg, str(d))
    f = got["figures"]
    # The stand-ins' levels: R+ 0, S -20, S_off +8, S_fix +9; LBR6 wins 300 less 10 a point.
    want = {"S_off - R+, tables": 8, "S_fix - R+, tables": 9, "S - R+, tables": -20,
            "Dt = S_fix - S_off, tables": 1, "S_off - S, tables": 28,
            "S_off - R+, arena": 8, "S_fix - R+, arena": 9, "Da = S_fix - S_off, arena": 1,
            "S - R+, arena": -20, "S_off - S, arena": 28, "wide-t against R": 300,
            "De wide-t on S_off": -80, "De fcpa6 on S_off": -80}
    for k, v in want.items():
        assert f[k]["bb100"] == pytest.approx(v), k
    assert f["S - R+, arena"]["units"] == 8 and f["S_off - R+, arena"]["units"] == 16
    assert f["Dt = S_fix - S_off, tables"]["units"] == 7 * 8
    # The SE is the units' spread: noise(S_off) - noise(R) = +-4 over four deals.
    x = [4, -4] * 8
    sd = (sum(v * v for v in x) / 15) ** 0.5
    assert f["S_off - R+, arena"]["se"] == pytest.approx(sd / 4)
    # Four shards of four deals, 3 multiway decisions a shard: 12 in 96 hands.
    assert got["counts"]["S_off"] == {"searched": 16, "multiway": 12,
                                      "multiway_per_1000_hands": 125.0}
    assert "S_off" in got["speed"]
    assert got["rule"]["exploiters"]["wide-t"]["state"] == "passes"
    lo, hi = f["S_off - R+, arena"]["ci95"]
    assert (lo + hi) / 2 == pytest.approx(8) and hi - lo == pytest.approx(2 * 1.96 * sd / 4)
    a = got["answers"]
    assert [len(v) for v in a.values()] == [3, 3, 6]
    assert a["robustness, what LBR6 wins from S_off"][0] == "wide-t against S_off"
    # A restart keeps everything; another config on the run is refused.
    before = os.stat(d / "s1b-sc-ao-000.done.json").st_mtime_ns
    assert start() == 0
    assert os.stat(d / "s1b-sc-ao-000.done.json").st_mtime_ns == before
    other = copy.deepcopy(cfg)
    other["rules"]["z"] = 1.0
    assert start(other) == 2


def test_a_shard_missing_or_failed_cuts_the_prefix(lab, monkeypatch):
    cfg, d, start = lab
    fail = f"--deals 4 --first-deal 4 --seed {M.SEEDS['dry-run']['arena']}"
    monkeypatch.setenv("FAKE_FAIL", fail)       # shard 1 of the three searchers' arenas
    assert start() == 2
    got = R.read(cfg, str(d))
    assert got["shards"]["ao"] == {"read": [0, 2, 3], "failed_left_out": [1], "planned": 4}
    assert got["figures"]["S_off - R+, arena"]["units"] == 12
    os.remove(d / "s1b-sc-to-nits-001.done.json")
    got = R.read(cfg, str(d))
    assert got["shards"]["to"]["read"] == [0]
    assert got["figures"]["S_off - R+, tables"]["units"] == 7 * 4
    assert got["figures"]["S_fix - R+, tables"]["units"] == 7 * 8
    # A file that isn't the one its shard kept stops the reading.
    with open(d / "s1b-sc-ar-000.rows", "ab") as fh:
        fh.write(b"x")
    with pytest.raises(R.ReadError, match="isn't the file"):
        R.read(cfg, str(d))


@pytest.mark.parametrize("break_it, why", [
    (lambda d: os.remove(d / J.LEAF), "not there"),
    (lambda d: os.remove(d / "r0s-kept-m3.bps.leaf"), "never builds"),
    (lambda d: (d / "r0s-kept-m3.bps.leaf").write_text("other table"), "never builds"),
    (lambda d: (d / J.LEAF).write_text(json.dumps({"state": "done", "deals": 21, "seed": 5})),
     "another build"),
    (lambda d: (d / "m3.bps").write_text("strategx"), "not the planned"),
])
def test_the_wrong_files_are_refused_before_any_hand(lab, break_it, why, capsys):
    cfg, d, start = lab
    break_it(d)
    assert start() == 2
    assert why in capsys.readouterr().err
    assert not [n for n in os.listdir(d) if n.startswith("s1b-sc-")]


def test_the_order_is_first_then_all_at_one_pace():
    cfg = R.load(LAUNCH)
    names = J.order(cfg)
    first = [c for c, v in cfg["conditions"].items() if v.get("first")]
    head = sum(len(J.shard_names(cfg, c)) for c in first)
    assert {n.split("-")[0] for n in names[:head]} == set(first)
    assert len(names) == len(set(names)) == sum(len(J.shard_names(cfg, c))
                                                for c in cfg["conditions"])
    half = names[head:head + (len(names) - head) // 2]
    for cond in set(cfg["conditions"]) - set(first):
        mine = sum(1 for n in half if n.split("-")[0] == cond)
        assert abs(mine / len(J.shard_names(cfg, cond)) - 0.5) < 0.02, cond


def test_the_judged_shards_are_used_only_if_the_replays_repeat(lab, tmp_path, monkeypatch):
    cfg, d, start = lab
    cfg["conditions"]["e"] = dict(cfg["conditions"]["ts"], first=True)
    del cfg["conditions"]["ts"]
    assert start() == 0
    # A judged run of one table size: its t shards are this run's e shards, its b shards R+
    # at +3 over B0.
    old = tmp_path / "old" / "res"
    old.mkdir(parents=True)
    for tb in cfg["tables_run"]:
        for k in range(2):
            one = R.load(str(d / f"s1b-sc-e-{tb}-{k:03d}.json"))
            (old / f"s1b-r0s-t-{tb}-{k:02d}.json").write_text(json.dumps(one))
            (old / f"s1b-r0s-t-{tb}-{k:02d}.done.json").write_text("{}")
            one["args"].update(other=cfg["agents"]["R"], base="{}")
            one["tables"][tb]["resampled"] = [0.03] * 24
            (old / f"s1b-r0s-b-{tb}-{k:02d}.json").write_text(json.dumps(one))
            (old / f"s1b-r0s-b-{tb}-{k:02d}.done.json").write_text("{}")
    jc = {"agents": cfg["agents"], "comparisons": [
        {"name": "b", "other": "R", "base": "B0", "shard_hands": 24},
        {"name": "t", "other": "S", "base": "R", "shard_hands": 24}],
        "tables_run": {"names": cfg["tables_run"], "hands": 48, "seeds": {
            tb: J.table_seed(cfg, cfg["conditions"]["to"], tb) for tb in cfg["tables_run"]}}}
    (tmp_path / "judged.json").write_text(json.dumps(jc))
    # deck_sums names S as cfg["agents"][...] and wants six hands a deck, which the shards have.

    def pack():
        with tarfile.open(tmp_path / "old.tar.xz", "w:xz") as tar:
            tar.add(old, arcname="x/results")
        cfg["judged"] = {"archive": str(tmp_path / "old.tar.xz"),
                         "sha256": J.sha256_of(str(tmp_path / "old.tar.xz")),
                         "config": str(tmp_path / "judged.json")}
        return R.read(cfg, str(d))

    got = pack()
    assert got["replays_of_the_judged_S"] == {"same": 14, "differ": [], "passes": True}
    f = got["figures"]
    assert f["S_off - judged S, tables"]["bb100"] == pytest.approx(28)
    assert f["S_off - B0, tables"]["bb100"] == pytest.approx(8 + 3)
    one = json.loads((old / "s1b-r0s-t-nits-01.json").read_text())
    one["tables"]["nits"]["resampled"][5] += 1e-12
    (old / "s1b-r0s-t-nits-01.json").write_text(json.dumps(one))
    got = pack()
    assert got["replays_of_the_judged_S"]["differ"] == ["nits-001"]
    assert not any("judged S" in k or "B0" in k for k in got["figures"])
    assert "S_off - R+, tables" in got["figures"]
    cfg["judged"]["sha256"] = "0" * 64
    with pytest.raises(R.ReadError, match="archive"):
        R.read(cfg, str(d))


# --- the rule ---

def verdict(da=0.0, off=(3.0, 3.0), fix=3.0, wide=(-50.0, 5.0), fcpa=(-5.0, 5.0), dt=None):
    f = {"Da = S_fix - S_off, arena": {"z": da}, "S_fix - R+, arena": {"z": fix},
         "S_off - R+, arena": {"z": off[0]}, "S_off - R+, tables": {"z": off[1]},
         "De wide-t on S_off": {"bb100": wide[0], "se": wide[1]},
         "De fcpa6 on S_off": {"bb100": fcpa[0], "se": fcpa[1]}}
    if dt is not None:
        f["Dt = S_fix - S_off, tables"] = {"z": dt}
    got = R.rule(f, M.RULES)
    return got["setting"], got["gain"], got["outcome"]


@pytest.mark.parametrize("kw, setting, gain, says", [
    # The setting: S_fix only by play among copies, against S_off and against R+.
    ({}, "S_off", "gains", "S_off goes forward"),
    ({"da": 2.5, "fix": 2.5}, "S_fix", "gains", "own table and exploiter readings are owed"),
    ({"da": 2.49, "fix": 9.0}, "S_off", "gains", "S_off goes forward"),
    ({"da": 9.0, "fix": 2.49}, "S_off", "gains", "S_off goes forward"),
    ({"da": 9.0, "fix": 2.49, "off": (0.0, 0.0)}, "S_off", "no gain shown", "no searcher"),
    ({"da": 2.4, "dt": 50.0}, "S_off", "gains", "S_off goes forward"),       # bots choose nothing
    # The gain: a table gain never outweighs a loss among copies.
    ({"off": (0.0, 2.5)}, "S_off", "gains", "goes forward"),
    ({"off": (-0.01, 50.0)}, "S_off", "no gain shown", "no searcher"),
    ({"off": (2.5, -1.99)}, "S_off", "gains", "goes forward"),
    ({"off": (9.0, -2.0)}, "S_off", "loses", "no searcher"),
    ({"off": (-2.0, 9.0)}, "S_off", "loses", "no searcher"),
    ({"off": (2.49, 2.49)}, "S_off", "no gain shown", "no searcher"),
    # The exploiters' screen: a failure is an estimate at or over Te and clearly above 0.
    ({"wide": (10.1, 5.0)}, "S_off", "gains", "S_off goes forward"),         # 10.1 + 9.8 < Te
    ({"wide": (10.2, 5.0)}, "S_off", "gains", "decides robustness; open here: wide-t"),
    ({"wide": (19.9, 8.0)}, "S_off", "gains", "open here: wide-t"),
    ({"wide": (20.0, 8.0)}, "S_off", "gains", "(wide-t) wins more"),
    ({"wide": (28.0, 14.3)}, "S_off", "gains", "open here: wide-t"),         # 28.0 - 28.03 < 0
    ({"wide": (28.1, 14.3)}, "S_off", "gains", "(wide-t) wins more"),
    ({"fcpa": (0.19, 5.0)}, "S_off", "gains", "S_off goes forward"),
    ({"fcpa": (0.21, 5.0)}, "S_off", "gains", "open here: fcpa6"),
    ({"fcpa": (9.9, 4.0)}, "S_off", "gains", "open here: fcpa6"),
    ({"fcpa": (10.0, 4.0)}, "S_off", "gains", "(fcpa6) wins more"),
    ({"fcpa": (0.0, 6.0), "wide": (0.0, 14.0)}, "S_off", "gains", "open here: wide-t and fcpa6"),
    ({"fcpa": (30.0, 5.0), "wide": (30.0, 8.0)}, "S_off", "gains", "(wide-t and fcpa6) wins more"),
    # An exploiter that is missing or too coarse is never a pass.
    ({"wide": (-60.0, 20.1)}, "S_off", "gains", "only once wide-t on S_off is read"),
    ({"fcpa": (30.0, 10.1)}, "S_off", "gains", "only once fcpa6 on S_off is read"),
    ({"fcpa": (None, None)}, "S_off", "gains", "only once fcpa6 on S_off is read"),
    ({"fcpa": (30.0, 5.0), "wide": (None, None)}, "S_off", "gains", "(fcpa6) wins more"),
    ({"da": 3.0, "fix": 3.0, "fcpa": (30.0, 5.0)}, "S_fix", "gains", "none goes forward"),
])
def test_the_rule(kw, setting, gain, says):
    got = verdict(**kw)
    assert got[:2] == (setting, gain) and says in got[2]


def test_a_missing_figure_is_not_read_as_a_pass():
    f = {"Da = S_fix - S_off, arena": {"z": 1.0}}
    assert R.rule(f, M.RULES)["outcome"] == "not read"
    f = {k: {"z": 3.0} for k in ("Da = S_fix - S_off, arena", "S_fix - R+, arena",
                                 "S_off - R+, arena")}
    got = R.rule(f, M.RULES)
    assert got["outcome"] == "not read" and "S_off - R+, tables" in got["why"]
