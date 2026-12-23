"""The searcher check (tools/s1b_sc): the two launch configs are the plan; the play job end to end on
stand-in commands (fake_tools.py), its refusals, a failing shard and a restart; the look at the
leaf table's values and the check between the two runs; the reader's figures and prefixes; the rule at and around its bars."""
import array
import copy
import importlib.util
import json
import os
import shutil
import struct

import pytest

from tools.s1b_r0s import job as R0
from tools.s1b_sc import job as J
from tools.s1b_sc import leaf_build as B
from tools.s1b_sc import make_config as M
from tools.s1b_sc import read as R

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = os.path.join(HERE, "fake_tools.py")
DOCS = os.path.join(J.ROOT, "docs", "research")
CHECK = os.path.join(DOCS, "runs", "s1b", "searcher_check")
LAUNCH = os.path.join(CHECK, "searcher-check.json")
BUILD = os.path.join(CHECK, "leaf-build.json")


# --- the launch configs ---

def test_the_launch_config_is_the_plan():
    cfg = R.load(LAUNCH)
    J.check_config(cfg)
    want = M.make("launch", cfg["build"])
    # S_fix is read among copies only, and the judged S not at all.
    assert sorted((k, c["kind"]) for k, c in cfg["conditions"].items() if c["agent"] == "S_fix") \
        == [("af", "arena"), ("vf", "speed")]
    assert sorted(cfg["agents"]) == ["R", "R4", "S_fix", "S_off"]
    # The base is every arm's file and the arena's field; R+ only meets the exploiters.
    assert all("4096000000" in cfg["agents"][k] for k in ("R4", "S_off", "S_fix"))
    assert {c["kind"] for c in cfg["conditions"].values() if c["agent"] == "R"} == {"lbr6"}
    # sources are the launch commit's; LAUNCH.md's first step checks them against main.
    assert {k: v for k, v in cfg.items() if k != "sources"} \
        == {k: v for k, v in want.items() if k != "sources"}
    # The anchor is the judged run's R+, and the decks are the judged run's.
    old = R.load(os.path.join(J.ROOT, M.JUDGED))
    assert cfg["anchor"] == old["mark3"] and cfg["agents"]["R"] == old["agents"]["R"]
    assert cfg["shard_env"] == old["shard_env"]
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


def test_the_leaf_build_is_the_judged_build_on_the_new_base():
    cfg, old = R.load(BUILD), R.load(os.path.join(J.ROOT, M.JUDGED_BUILD))
    R0.check_config(cfg)
    want = M.make("leaf-build", cfg["build"])
    assert {k: v for k, v in cfg.items() if k != "sources"} \
        == {k: v for k, v in want.items() if k != "sources"}
    # Only these differ from the config that built R+'s tables on 11 Dec.
    changed = {k for k in set(cfg) | set(old) if cfg.get(k) != old.get(k)}
    assert changed == {"about", "build", "sources", "mark3", "agents", "leaf", "pfleaf"}
    assert "pfleaf" not in cfg and cfg["comparisons"] == [] and "speed" not in cfg
    assert dict(cfg["leaf"], seed=0) == dict(old["leaf"], seed=0)
    assert cfg["leaf"]["seed"] not in (old["leaf"]["seed"], old["pfleaf"]["seed"])
    # The play run asks for exactly this build, on the same file, from the same sources.
    play = R.load(LAUNCH)
    assert play["mark3"] == cfg["mark3"] and play["build"] == cfg["build"]
    assert {k: play["leaf"][k] for k in ("deals", "lanes", "seed")} \
        == {k: cfg["leaf"][k] for k in ("deals", "lanes", "seed")}
    assert play["sources"]["engine"] == cfg["sources"]["engine"]
    assert "tools/s1b_sc/leaf_build.py" in cfg["sources"]["python"]


def test_the_seeds_are_registered():
    with open(os.path.join(DOCS, "seeds.json")) as f:
        reg = {a["name"]: a["seeds"] for a in json.load(f)["allocations"]}
    lo, hi = reg["s1b-searcher-check"]
    fresh = [v for p in M.SEEDS.values() for k, v in p.items() if v != M.JUDGED_DECKS]
    fresh += [M.SEEDS["free-check"]["tables"] + 6, M.SEEDS["dry-run"]["tables"] + 6]
    assert all(lo <= s <= hi for s in fresh)
    lo, hi = reg["s1b0-r0-search"]
    assert lo <= M.JUDGED_DECKS and M.JUDGED_DECKS + 6 <= hi
    lo, hi = reg["s1b-searcher-check"]
    assert lo <= M.LEAF["seed"] <= hi and M.LEAF["seed"] not in fresh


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
    (d / "m4.bps").write_text("strategy")
    (d / "m3.bps").write_text("an older one")
    leaf = d / "r0s-kept-m4.bps.leaf"
    leaf.write_text("leaf tables")
    kept = {"name": leaf.name, "sha256": J.sha256_of(str(leaf)), "bytes": 11}
    header = {"strategy": "m4.bps", "nodes": [1, 2, 3], "buckets": 2, "lanes": 16}
    (d / J.LEAF).write_text(json.dumps({"state": "done", "deals": 20, "seed": 5, "bytes": 11,
                                        "kept": kept, "header": header}))

    def named(f):
        return {"file": f, "bytes": os.path.getsize(d / f), "sha256": J.sha256_of(str(d / f))}
    info = {"mark3": named("m4.bps"), "anchor": named("m3.bps"),
            "tables": {"dir": str(tables), "bytes": {p.name: len(p.name)
                                                     for p in tables.iterdir()}},
            "leaf": {"deals": 20, "lanes": 16, "seed": 5, "nodes": 3, "buckets": 2},
            "engine_source": str(engine),
            "bindings": {"cargo": str(bins / "cargo"), "env": {}, "package": "py",
                         "features": "python", "library": "libfake.py",
                         "module": "pokerscribe_engine.py"}}
    size = {"hands": 48, "arena": 16, "wide-t": 8, "fcpa6": 8, "speed": 2,
            "shard": {"hands": 24, "arena": 4, "wide-t": 4, "fcpa6": 4},
            "shard_r": {"hands": 48, "arena": 8, "wide-t": 8, "fcpa6": 8}}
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
    # The stand-ins' levels: R4 0, R+ -2, B0 -3, S_off +8, S_fix +9; LBR6 wins 300 less 10 a point.
    want = {"S_off - R4, tables": 8, "R4 - B0, tables": 3, "S_off - B0, tables": 11,
            "S_off - R4, maniacs": 8, "R4 - B0, maniacs": 3, "S_off - B0, maniacs": 11,
            "S_off - R4, arena": 8, "S_fix - R4, arena": 9, "Da = S_fix - S_off, arena": 1,
            "wide-t against R4": 300, "wide-t against R+": 320, "De wide-t on S_off": -80,
            "De fcpa6 on S_off": -80, "De wide-t on S_off, from R+": -100}
    for k, v in want.items():
        assert f[k]["bb100"] == pytest.approx(v), k
    assert f["S_off - R4, arena"]["units"] == 16
    assert f["S_off - B0, tables"]["units"] == 7 * 8 and f["S_off - B0, maniacs"]["units"] == 8
    # The SE is the units' spread: noise(S_off) - noise(R4) = +-4 over four deals.
    x = [4, -4] * 8
    sd = (sum(v * v for v in x) / 15) ** 0.5
    assert f["S_off - R4, arena"]["se"] == pytest.approx(sd / 4)
    # Four shards of four deals, 3 multiway decisions a shard: 12 in 96 hands.
    assert got["counts"]["S_off"] == {"searched": 16, "multiway": 12,
                                      "multiway_per_1000_hands": 125.0}
    assert "S_off" in got["speed"]
    assert got["rule"]["exploiters"]["wide-t"]["state"] == "passes"
    lo, hi = f["S_off - R4, arena"]["ci95"]
    assert (lo + hi) / 2 == pytest.approx(8) and hi - lo == pytest.approx(2 * 1.96 * sd / 4)
    a = got["answers"]
    assert [len(v) for v in a.values()] == [3, 3, 3, 10]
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
    monkeypatch.setenv("FAKE_FAIL", fail)       # shard 1 of the two searchers' arenas
    assert start() == 2
    got = R.read(cfg, str(d))
    assert got["shards"]["ao"] == {"read": [0, 2, 3], "failed_left_out": [1], "planned": 4}
    assert got["figures"]["S_off - R4, arena"]["units"] == 12
    os.remove(d / "s1b-sc-to-nits-001.done.json")
    got = R.read(cfg, str(d))
    assert got["shards"]["to"]["read"] == [0]
    assert got["figures"]["S_off - R4, tables"]["units"] == 7 * 4
    assert got["figures"]["S_off - B0, tables"]["units"] == 7 * 4
    assert got["figures"]["R4 - B0, tables"]["units"] == 7 * 8
    # A file that isn't the one its shard kept stops the reading.
    with open(d / "s1b-sc-ar-000.rows", "ab") as fh:
        fh.write(b"x")
    with pytest.raises(R.ReadError, match="isn't the file"):
        R.read(cfg, str(d))


def edit(d, **kw):
    rec = json.loads((d / J.LEAF).read_text())
    for k, v in kw.items():
        (rec if k in rec else rec["header"])[k] = v
    (d / J.LEAF).write_text(json.dumps(rec))


@pytest.mark.parametrize("break_it, why", [
    (lambda d: os.remove(d / J.LEAF), "not there"),
    (lambda d: os.remove(d / "r0s-kept-m4.bps.leaf"), "never builds"),
    (lambda d: (d / "r0s-kept-m4.bps.leaf").write_text("other table"), "never builds"),
    (lambda d: edit(d, deals=21), "another build"),
    (lambda d: edit(d, state="running"), "not done"),
    (lambda d: edit(d, strategy="m3.bps"), "header is not the config's"),
    (lambda d: edit(d, nodes=[1, 2]), "header is not the config's"),
    (lambda d: edit(d, buckets=3), "header is not the config's"),
    (lambda d: (d / "m4.bps").write_text("strategx"), "not the planned"),
    (lambda d: (d / "m3.bps").write_text("another one"), "not the planned m3.bps"),
    (lambda d: os.remove(d / "m3.bps"), "not the planned m3.bps"),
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
    assert first == ["vo", "vf", "ar", "wr", "fr", "wrp", "frp"]
    head = sum(len(J.shard_names(cfg, c)) for c in first)
    assert {n.split("-")[0] for n in names[:head]} == set(first)
    assert len(names) == len(set(names)) == sum(len(J.shard_names(cfg, c))
                                                for c in cfg["conditions"])
    half = names[head:head + (len(names) - head) // 2]
    for cond in set(cfg["conditions"]) - set(first):
        mine = sum(1 for n in half if n.split("-")[0] == cond)
        assert abs(mine / len(J.shard_names(cfg, cond)) - 0.5) < 0.02, cond


# --- the check between the two runs ---

def prepare():
    spec = importlib.util.spec_from_file_location("prepare", os.path.join(CHECK, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def leaf_file(path, share, starts=100, b=6, lanes=2):
    """A leaf table file whose lane 0 holds ``share(own bucket, other bucket)``."""
    head = json.dumps({"nodes": list(range(starts)), "buckets": b, "lanes": lanes}).encode()
    one = array.array("f", [share(i, j) for i in range(b) for j in range(b)])
    other = array.array("f", [0.5] * (b * b * (lanes - 1)))
    with open(path, "wb") as f:
        f.write(b"PSLEAF1\n" + struct.pack("<Q", len(head)) + head)
        f.write((one.tobytes() + other.tobytes()) * starts)
    return str(path)


def test_the_look_at_the_tables_values(tmp_path):
    p = tmp_path / "x.leaf"

    def look(share):
        return B.values(leaf_file(p, share), every=7)
    good = look(lambda i, j: 0.5 + 0.08 * (i - j))
    assert good["turn_starts"] == 15 and good["median"] == pytest.approx(1)
    assert good["share_above_0"] == 1 and good["mean_share"] == pytest.approx(0.5)
    assert good["largest_value"] == pytest.approx(0.9)
    # Only the direction counts, not the shape; the other seat's shares, or rows and columns
    # changed over, turn it round, and a flat table has none.
    assert look(lambda i, j: (i > j) + 0.1 * i)["median"] > 0.7
    assert look(lambda i, j: 0.5 - 0.08 * (i - j))["median"] == pytest.approx(-1)
    assert look(lambda i, j: 0.5)["median"] == 0
    assert look(lambda i, j: float((i * 5 + j * 11) % 7))["median"] < 0.4
    with pytest.raises(ValueError, match="isn't a number"):
        look(lambda i, j: float("nan"))
    with open(p, "ab") as f:
        f.write(b"x")
    with pytest.raises(ValueError, match="its size"):
        B.values(str(p))


@pytest.mark.parametrize("broken", [False, True])
def test_the_look_never_changes_how_the_build_ended(tmp_path, monkeypatch, broken):
    text = json.dumps(R.load(BUILD))
    job = B.Job(json.loads(text), str(tmp_path), engine="search", config_text=text)
    kept = tmp_path / ("r0s-kept-" + M.BASE["file"] + ".leaf")
    leaf_file(kept, lambda i, j: i - j)
    if broken:
        kept.write_text("cut off")
    monkeypatch.setattr(R0.Job, "run", lambda self: 0)
    assert job.run() == 0
    rec = R.load(str(tmp_path / B.VALUES))
    assert ("error" in rec) == broken and ("median" in rec) != broken
    os.remove(tmp_path / B.VALUES)
    monkeypatch.setattr(R0.Job, "run", lambda self: 75)
    assert job.run() == 75 and not (tmp_path / B.VALUES).exists()


def test_the_check_between_the_two_runs(tmp_path):
    P = prepare()
    old, cfg = P.judged_leaf(), R.load(LAUNCH)
    assert (len(old["header"]["nodes"]), old["header"]["buckets"]) \
        == (cfg["leaf"]["nodes"], cfg["leaf"]["buckets"])
    m = cfg["mark3"]
    good = copy.deepcopy(old)
    good.update(seed=cfg["leaf"]["seed"], bytes=old["bytes"] - 3)
    good["kept"]["bytes"] = good["bytes"]
    good["header"].update(strategy=m["file"], strategy_hash="0" * 16, cell_deals=[0, 30, 23301])
    src = {"mark3": {k: m[k] for k in ("bytes", "sha256")}}
    fine = {"turn_starts": 1000, "median": 0.8, "lowest_1_percent": 0.4, "share_above_0": 1.0}

    def verdict(rec=good, src=src, look=fine):
        (tmp_path / "s1b-r0s-values.json").write_text(json.dumps(look))
        (tmp_path / "s1b-r0s-leaf.json").write_text(json.dumps(rec))
        (tmp_path / "s1b-r0s-sources.json").write_text(json.dumps(src))
        return P.table(str(tmp_path)).splitlines()
    assert verdict()[-1] == "table ready"
    # R+'s own build is not this one.
    bad = verdict(old, {"mark3": {k: cfg["anchor"][k] for k in ("bytes", "sha256")}})
    assert bad[-1] == "STOP: no play run" and sum(x.startswith("BAD") for x in bad) == 2

    for look in (dict(fine, median=-0.9, share_above_0=0.0), dict(fine, median=0.49),
                 dict(fine, share_above_0=0.98), {"error": "ValueError: its size"}):
        bad = [x for x in verdict(look=look) if x.startswith("BAD")]
        assert len(bad) == 1 and "the values follow" in bad[0]

    def broken(change):
        rec = copy.deepcopy(good)
        change(rec)
        got = verdict(rec)
        assert got[-1] == "STOP: no play run"
        return [x[4:20] for x in got if x.startswith("BAD")]
    assert broken(lambda x: x["header"]["nodes"].pop()) == ["buckets and turn"]
    assert broken(lambda x: x["header"].update(cell_deals=[0, 15, 11700])) == ["deals a cell wit"]
    assert broken(lambda x: x.update(bytes=x["bytes"] - 200)) == ["the size within ",
                                                                  "kept, with its s"]
    assert broken(lambda x: x["header"].update(bias=1.0)) == ["the bias and the"]
    assert broken(lambda x: x.update(state="running")) == ["the build ended "]
    assert broken(lambda x: x["attempts"][-1].update(exit=1)) == ["the build ended "]


def test_the_settings_of_the_two_runs(tmp_path):
    P = prepare()
    (tmp_path / "cloud-s1b-r0s-judged.env").write_text(
        "PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=a\nBUDGET_USD=1\n")
    assert P.settings(str(tmp_path)) == "ready"
    got = {}
    for name in P.SETTINGS:
        with open(tmp_path / name) as f:
            got[name] = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and x[0] != "#")
        assert (got[name]["PROJECT"], got[name]["BUCKET"]) == ("p", "b")
        assert float(got[name]["BUDGET_USD"]) > 1       # this run's proposed cap, not the old one
    leaf, play = (got[n] for n in P.SETTINGS)
    # The play run takes the build run's table and its record, by the build run's name, and the
    # two strategy files; the build's upload pattern covers both.
    reuse = play["REUSE_ARTIFACTS"].split(",")
    kept = "r0s-kept-" + M.BASE["file"] + ".leaf"
    assert reuse == ["six-lean-1:" + M.BASE["file"], "six-lean-1:strategy-1024000000.bps",
                     f"{leaf['RUN_NAME']}:{kept}", f"{leaf['RUN_NAME']}:{J.LEAF}"]
    assert leaf["REUSE_ARTIFACTS"] == "six-lean-1:" + M.BASE["file"]
    assert leaf["ARTIFACT_PATTERNS"] == "s1b-r0s-*,r0s-kept-*"
    assert leaf["TRAINER_CONFIG"].endswith("/leaf-build.json")
    assert play["TRAINER_CONFIG"].endswith("/searcher-check.json")
    assert leaf["DELETE_WHEN_FINISHED"] == play["DELETE_WHEN_FINISHED"] == "true"
    assert P.settings(str(tmp_path)).endswith("stop")


# --- the rule ---

def verdict(da=0.0, off=(3.0, 3.0), fix=3.0, wide=(-50.0, 5.0), fcpa=(-5.0, 5.0), dt=None):
    f = {"Da = S_fix - S_off, arena": {"z": da}, "S_fix - R4, arena": {"z": fix},
         "S_off - R4, arena": {"z": off[0]}, "S_off - R4, tables": {"z": off[1]},
         "De wide-t on S_off": {"bb100": wide[0], "se": wide[1]},
         "De fcpa6 on S_off": {"bb100": fcpa[0], "se": fcpa[1]}}
    if dt is not None:
        f["Dt = S_fix - S_off, tables"] = {"z": dt}
    got = R.rule(f, M.RULES)
    return got["setting"], got["gain"], got["outcome"]


@pytest.mark.parametrize("kw, setting, gain, says", [
    # The setting: S_fix only by play among copies, against S_off and against R4.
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
    f = {k: {"z": 3.0} for k in ("Da = S_fix - S_off, arena", "S_fix - R4, arena",
                                 "S_off - R4, arena")}
    got = R.rule(f, M.RULES)
    assert got["outcome"] == "not read" and "S_off - R4, tables" in got["why"]
