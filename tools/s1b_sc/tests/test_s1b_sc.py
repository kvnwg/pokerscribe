"""The searcher check (tools/s1b_sc): the four launch configs are the plan; the play job end to end on
stand-in commands (fake_tools.py), on either base, its refusals, a failing shard and a restart; the
look at the leaf table's values and the check before any hand is played on it; the settings files, which
need that check and a gain; the reader's figures, prefixes, replay check and two runs read as one; the
rule at and around its bars."""
import array
import copy
import importlib.util
import json
import os
import shutil
import struct
import tarfile
from unittest import mock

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
CONFIGS = {k: os.path.join(CHECK, k + ".json") for k in ("leaf-build", *J.PHASES)}
STRENGTH, EXPLOITERS, RPLUS = (CONFIGS[k] for k in J.PHASES)
BUILD = CONFIGS["leaf-build"]


@pytest.fixture(autouse=True)
def the_environment_is_put_back():
    """The job puts its cargo's folder on the PATH. It runs inside this process here, so its stand-in
    cargo would stay there for the tests that come next (tools/cloud's use the real one)."""
    with mock.patch.dict(os.environ):
        yield


# --- the launch configs ---

def by_agent(cfg):
    out = {}
    for k, c in cfg["conditions"].items():
        out.setdefault(c["agent"], []).append(k)
    return out


@pytest.mark.parametrize("phase", list(J.PHASES))
def test_a_launch_config_is_the_plan(phase):
    cfg = R.load(CONFIGS[phase])
    J.check_config(cfg)
    want = M.make(phase, cfg["build"])
    # sources are the launch commit's; LAUNCH.md's first step checks them against main.
    assert {k: v for k, v in cfg.items() if k != "sources"} \
        == {k: v for k, v in want.items() if k != "sources"}
    old = R.load(os.path.join(J.ROOT, M.JUDGED))
    assert cfg["shard_env"] == old["shard_env"] and cfg["size"] == "launch"
    # The decks are the judged run's, and the tables the tuning ones.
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


def test_who_plays_what_in_each_run():
    old = R.load(os.path.join(J.ROOT, M.JUDGED))
    a, x, b = (R.load(p) for p in (STRENGTH, EXPLOITERS, RPLUS))
    # (A) reads strength on R4 and meets no exploiter; only the exploiters' run has the anchor.
    assert by_agent(a) == {"S_off": ["vo", "to", "ao"], "S_fix": ["vf", "af"], "R4": ["ar", "tb"]}
    assert by_agent(x) == {"R4": ["wr", "fr"], "R": ["wrp", "frp"], "S_off": ["wo", "fo"]}
    assert a["anchor"] is None and x["anchor"] == old["mark3"] and a["mark3"] == x["mark3"]
    for cfg in (a, x):
        assert all("4096000000" in cfg["agents"][k] for k in ("R4", "S_off", "S_fix"))
        assert "S" not in cfg["agents"] and cfg["judged"] is None
    # (B) is the same reading on R+, with 14 of the judged S's shards again in place of B0's.
    assert by_agent(b) == {"S": ["e"], "S_off": ["vo", "to", "ao"], "S_fix": ["vf", "af"],
                           "R": ["ar"]}
    assert b["mark3"] == old["mark3"] and b["anchor"] is None
    assert {k: b["agents"][k] for k in ("R", "S")} == {k: old["agents"][k] for k in ("R", "S")}
    assert J.shard_names(b, "e") == [f"e-{tb}-{k:03d}" for k in (0, 1) for tb in b["tables_run"]]

    def sizes(cfg):
        return {k: {f: v for f, v in cfg["conditions"][k].items() if f not in ("base", "field")}
                for k in ("vo", "vf", "to", "ao", "af")}
    assert sizes(a) == sizes(b)
    # R+'s own tables, by the sha256 of the judged build's record; R4's aren't built yet.
    build = R.load(os.path.join(J.ROOT, os.path.dirname(M.JUDGED), "judged_results", "build",
                                J.LEAF))
    assert b["leaf"]["sha256"] == build["kept"]["sha256"] and "sha256" not in a["leaf"]
    assert (b["leaf"]["deals"], b["leaf"]["seed"]) == (build["deals"], build["seed"])
    with pytest.raises(J.Refused, match="only then"):
        J.check_config(dict(a, anchor=x["anchor"]))
    with pytest.raises(J.Refused, match="its phase's"):
        J.check_config(dict(b, phase="strength-r4"))


def test_the_judged_searcher_plays_only_its_own_shards_again():
    """S's multiway setting is faulty (../s1b/launch/PLAN.md, line 70): condition e replays the
    judged run's shards with it, and nothing else may play it."""
    cfg = R.load(RPLUS)
    J.check_config(cfg)
    for cond in ("to", "ao", "vo"):
        new = json.loads(json.dumps(cfg))
        new["conditions"][cond]["agent"] = "S"
        with pytest.raises(J.Refused, match="launch/PLAN.md, line 70"):
            J.check_config(new)
    new = json.loads(json.dumps(cfg))
    new["conditions"]["e"]["seed"] += 1000
    with pytest.raises(J.Refused, match="launch/PLAN.md, line 70"):
        J.check_config(new)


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
    # The play runs on R4 ask for exactly this build, on the same file, from the same sources.
    for play in (R.load(STRENGTH), R.load(EXPLOITERS)):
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
    """A folder with the stand-ins, a run folder as REUSE_ARTIFACTS leaves it, and its strength
    config; ``start.phase(PHASE)`` gives another phase's config and folder."""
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

    def fill(d, base):
        (d / "m4.bps").write_text("strategy")
        (d / "m3.bps").write_text("an older one")
        leaf = d / f"r0s-kept-{base}.leaf"
        leaf.write_text("leaf tables")
        kept = {"name": leaf.name, "sha256": J.sha256_of(str(leaf)), "bytes": 11}
        header = {"strategy": base, "nodes": [1, 2, 3], "buckets": 2, "lanes": 16}
        (d / J.LEAF).write_text(json.dumps({"state": "done", "deals": 20, "seed": 5, "bytes": 11,
                                            "kept": kept, "header": header}))
    fill(d, "m4.bps")

    def named(f):
        return {"file": f, "bytes": os.path.getsize(d / f), "sha256": J.sha256_of(str(d / f))}
    info = {"size": "dry-run", "mark3": named("m4.bps"), "anchor": named("m3.bps"),
            "tables": {"dir": str(tables), "bytes": {p.name: len(p.name)
                                                     for p in tables.iterdir()}},
            "leaf": {"deals": 20, "lanes": 16, "seed": 5, "nodes": 3, "buckets": 2},
            "engine_source": str(engine),
            "bindings": {"cargo": str(bins / "cargo"), "env": {}, "package": "py",
                         "features": "python", "library": "libfake.py",
                         "module": "pokerscribe_engine.py"}}
    size = {"hands": 48, "arena": 16, "wide-t": 8, "fcpa6": 8, "e": (48, 24), "speed": 2,
            "shard": {"hands": 24, "arena": 4, "wide-t": 4, "fcpa6": 4},
            "shard_r": {"hands": 48, "arena": 8, "wide-t": 8, "fcpa6": 8}}
    monkeypatch.setitem(M.SIZES, "dry-run", size)

    def config(phase, **kw):
        cfg = M.make(phase, "0" * 40, dict(info, **kw))
        cfg["compare"] = str(bins / "compare.py")
        cfg["memory"]["reserve_gb"] = 0
        cfg["memory"]["shard_gb"] = {k: 0 for k in J.KINDS}
        return cfg
    cfg = config("strength-r4")

    def start(cfg=cfg, folder=d):
        text = json.dumps(cfg)
        job = J.Job(json.loads(text), str(folder), engine=str(bins / "search"), config_text=text,
                    cores=4, tick_seconds=0.02)
        return job.run()

    def phase(name, **kw):
        folder = tmp_path / name
        folder.mkdir()
        c = config(name, **kw)
        fill(folder, c["mark3"]["file"])
        return c, folder
    start.phase = phase
    return cfg, d, start


def test_end_to_end_and_the_figures(lab):
    cfg, d, start = lab
    assert start() == 0
    s = R.load(str(d / J.SUMMARY))
    assert s["complete"] and s["shards"]["done"] == s["shards"]["planned"] > 0
    got = R.read(cfg, str(d))
    f = got["figures"]
    # The stand-ins' levels: R4 0, R+ -2, B0 -3, S_off +8, S_fix +9, S -20.
    want = {"S_off - R4, tables": 8, "R4 - B0, tables": 3, "S_off - B0, tables": 11,
            "S_off - R4, maniacs": 8, "R4 - B0, maniacs": 3, "S_off - B0, maniacs": 11,
            "S_off - R4, arena": 8, "S_fix - R4, arena": 9, "Da = S_fix - S_off, arena": 1}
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
    assert got["rule"]["exploiters"]["wide-t"]["state"] == "not read"
    assert got["rule"]["gain"] == "gains" and got["rule"]["next"].startswith("the exploiters' run")
    lo, hi = f["S_off - R4, arena"]["ci95"]
    assert (lo + hi) / 2 == pytest.approx(8) and hi - lo == pytest.approx(2 * 1.96 * sd / 4)
    assert [len(v) for v in got["answers"].values()] == [3, 3, 3, 0]
    # A restart keeps everything; another config on the run is refused.
    before = os.stat(d / "s1b-sc-ao-000.done.json").st_mtime_ns
    assert start() == 0
    assert os.stat(d / "s1b-sc-ao-000.done.json").st_mtime_ns == before
    other = copy.deepcopy(cfg)
    other["rules"]["z"] = 1.0
    assert start(other) == 2


def test_the_exploiters_run_is_read_with_the_strength_run_it_followed(lab):
    cfg, d, start = lab
    ex, dx = start.phase("exploiters-r4")
    assert start() == 0 and start(ex, dx) == 0
    alone = R.read(ex, str(dx))
    assert alone["rule"]["outcome"] == "not read"
    # LBR6 wins 300 less 10 a point of its target's level.
    want = {"wide-t against R4": 300, "wide-t against R+": 320, "De wide-t on S_off": -80,
            "De fcpa6 on S_off": -80, "De wide-t on S_off, from R+": -100}
    for k, v in want.items():
        assert alone["figures"][k]["bb100"] == pytest.approx(v), k
    got = R.followed(ex, str(dx), cfg, str(d))
    a = R.read(cfg, str(d))
    assert got["figures"] == {**a["figures"], **alone["figures"]}
    assert [len(v) for v in got["answers"].values()] == [3, 3, 3, 10]
    assert got["rule"]["outcome"].startswith("S_off goes forward") and got["rule"]["next"] is None
    assert set(got["shards"]) == set(cfg["conditions"]) | set(ex["conditions"])
    with pytest.raises(R.ReadError, match="then an exploiters"):
        R.followed(cfg, str(d), ex, str(dx))
    with pytest.raises(R.ReadError, match="differ in leaf"):
        R.followed(dict(ex, leaf=dict(ex["leaf"], seed=6)), str(dx), cfg, str(d))
    # After a gain read on R+ (way (B)) the outcome says where each half comes from.
    b, db = start.phase("strength-rplus")
    assert start(b, db) == 0
    got = R.followed(ex, str(dx), b, str(db))
    assert got["figures"]["S_off - R+, tables"]["bb100"] == pytest.approx(10)
    assert got["rule"]["outcome"].endswith("(strength read on R+, the exploiters on R4)")


def test_the_judged_shards_are_used_only_if_the_replays_repeat(lab, tmp_path):
    _, _, start = lab
    cfg, d = start.phase("strength-rplus", judged={"archive": "", "sha256": "", "config": ""})
    assert start(cfg, d) == 0
    # The judged run's t shards are this run's replays, its b shards R+ at +3 over B0.
    hands, shard = M.SIZES["dry-run"]["e"]
    old = tmp_path / "old" / "res"
    old.mkdir(parents=True)
    for tb in cfg["tables_run"]:
        for k in range(2):
            one = R.load(str(d / f"s1b-sc-e-{tb}-{k:03d}.json"))
            (old / f"s1b-r0s-t-{tb}-{k:02d}.json").write_text(json.dumps(one))
            (old / f"s1b-r0s-t-{tb}-{k:02d}.done.json").write_text("{}")
            one["args"].update(other=cfg["agents"]["R"], base="{}")
            one["tables"][tb]["resampled"] = [0.03] * shard
            (old / f"s1b-r0s-b-{tb}-{k:02d}.json").write_text(json.dumps(one))
            (old / f"s1b-r0s-b-{tb}-{k:02d}.done.json").write_text("{}")
    jc = {"agents": cfg["agents"], "comparisons": [
        {"name": "b", "other": "R", "base": "B0", "shard_hands": shard},
        {"name": "t", "other": "S", "base": "R", "shard_hands": shard}],
        "tables_run": {"names": cfg["tables_run"], "hands": hands, "seeds": {
            tb: J.table_seed(cfg, cfg["conditions"]["to"], tb) for tb in cfg["tables_run"]}}}
    (tmp_path / "judged.json").write_text(json.dumps(jc))

    def pack():
        with tarfile.open(tmp_path / "old.tar.xz", "w:xz") as tar:
            tar.add(old, arcname="x/results")
        cfg["judged"] = {"archive": str(tmp_path / "old.tar.xz"),
                         "sha256": J.sha256_of(str(tmp_path / "old.tar.xz")),
                         "config": str(tmp_path / "judged.json")}
        return R.read(cfg, str(d))
    got = pack()
    f = got["figures"]
    assert got["replays_of_the_judged_S"] == {"same": 14, "differ": [], "passes": True}
    want = {"S_off - R+, tables": 10, "judged S - R+, tables": -18, "S_off - judged S, tables": 28,
            "R+ - B0, tables": 3, "S_off - B0, tables": 13, "S_off - R+, arena": 10,
            "S_off - B0, maniacs": 13}
    for k, v in want.items():
        assert f[k]["bb100"] == pytest.approx(v), k
    assert f["S_off - B0, tables"]["units"] == 7 * hands // 6      # the replayed decks
    assert "S - R+, tables" not in f                        # the replays are no reading of S
    assert got["rule"]["gain"] == "gains"
    # One value of one judged shard changed: nothing that needs the judged run is given.
    name = old / "s1b-r0s-t-nits-01.json"
    one = R.load(str(name))
    one["tables"]["nits"]["diffs"][5] += 1e-9
    name.write_text(json.dumps(one))
    got = pack()
    assert got["replays_of_the_judged_S"]["differ"] == ["nits-001"]
    assert not any("judged S" in k or "B0" in k for k in got["figures"])
    assert got["figures"]["S_off - R+, tables"]["bb100"] == pytest.approx(10)
    cfg["judged"]["sha256"] = "0" * 64
    with pytest.raises(R.ReadError, match="archive"):
        R.read(cfg, str(d))


def test_the_judged_archive_itself(tmp_path):
    """The launch config of (B) on the real archive: 14 of its shards as this run's replays give the
    judged reading back (../r0_search/judged_results/report.md)."""
    cfg = R.load(RPLUS)
    want = {f"s1b-r0s-t-{tb}-{k:02d}.json": f"s1b-sc-e-{tb}-{k:03d}"
            for tb in cfg["tables_run"] for k in range(J.count_of(cfg["conditions"]["e"]))}
    with tarfile.open(os.path.join(J.ROOT, cfg["judged"]["archive"])) as tar:
        for m in tar:
            name = want.pop(os.path.basename(m.name), None)
            if name:
                p = tmp_path / f"{name}.json"
                p.write_bytes(tar.extractfile(m).read())
                (tmp_path / f"{name}.done.json").write_text(json.dumps(
                    {"files": {p.name: J.sha256_of(str(p))}}))
    assert not want
    got = R.read(cfg, str(tmp_path))
    assert got["replays_of_the_judged_S"] == {"same": 14, "differ": [], "passes": True}
    f = got["figures"]
    for k, bb, se in (("judged S - R+, tables", 8.72, 1.23), ("R+ - B0, tables", -14.63, 1.13)):
        assert (round(f[k]["bb100"], 2), round(f[k]["se"], 2)) == (bb, se), k
    assert got["rule"]["outcome"] == "not read"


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
])
def test_the_wrong_files_are_refused_before_any_hand(lab, break_it, why, capsys):
    cfg, d, start = lab
    break_it(d)
    assert start() == 2
    assert why in capsys.readouterr().err
    assert not [n for n in os.listdir(d) if n.startswith("s1b-sc-")]


def test_the_exploiters_run_needs_the_anchor_and_a_build_its_sha256(lab, capsys):
    _, _, start = lab
    for phase, break_it, why in (
            ("exploiters-r4", lambda c, d: (d / "m3.bps").write_text("another one"), "planned m3.bps"),
            ("strength-rplus", lambda c, d: c["leaf"].update(sha256="0" * 64), "other tables")):
        cfg, d = start.phase(phase)
        break_it(cfg, d)
        assert start(cfg, d) == 2 and why in capsys.readouterr().err
        assert not [n for n in os.listdir(d) if n.startswith("s1b-sc-")]


@pytest.mark.parametrize("phase, first", [
    ("strength-r4", ["vo", "vf", "ar"]), ("exploiters-r4", ["wr", "fr", "wrp", "frp"]),
    ("strength-rplus", ["e", "vo", "vf", "ar"])])
def test_the_order_is_first_then_all_at_one_pace(phase, first):
    cfg = R.load(CONFIGS[phase])
    names = J.order(cfg)
    assert first == [c for c, v in cfg["conditions"].items() if v.get("first")]
    head = sum(len(J.shard_names(cfg, c)) for c in first)
    assert {n.split("-")[0] for n in names[:head]} == set(first)
    assert len(names) == len(set(names)) == sum(len(J.shard_names(cfg, c))
                                                for c in cfg["conditions"])
    half = names[head:head + (len(names) - head) // 2]
    for cond in set(cfg["conditions"]) - set(first):
        mine = sum(1 for n in half if n.split("-")[0] == cond)
        assert abs(mine / len(J.shard_names(cfg, cond)) - 0.5) < 0.02, cond


# --- the check of the leaf tables, before any hand is played on them ---

def prepare():
    spec = importlib.util.spec_from_file_location("prepare", os.path.join(CHECK, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def leaf_file(path, share, starts=100, b=6, lanes=16, bad=None):
    """A leaf table file with ``share(own bucket, other bucket)`` in every lane, but the shares turned
    round where ``bad(turn start, lane)``."""
    head = json.dumps({"nodes": list(range(starts)), "buckets": b, "lanes": lanes}).encode()
    good, turned = (array.array("f", [share(*x) for i in range(b) for j in range(b)
                                      for x in [(i, j) if k == 0 else (j, i)]]).tobytes()
                    for k in (0, 1))
    with open(path, "wb") as f:
        f.write(b"PSLEAF1\n" + struct.pack("<Q", len(head)) + head)
        for s in range(starts):
            f.write(b"".join(turned if bad and bad(s, k) else good for k in range(lanes)))
    return str(path)


def slope(i, j):
    return 0.5 + 0.08 * (i - j)


def test_the_look_at_the_tables_values(tmp_path):
    p = tmp_path / "x.leaf"

    def look(share):
        return B.values(leaf_file(p, share), every=7)
    good = look(slope)
    assert good["turn_starts"] == 15 and good["median"] == pytest.approx(1)
    assert good["share_above_0"] == 1 and good["mean_share"] == pytest.approx(0.5)
    assert good["largest_value"] == pytest.approx(0.9)
    assert (good["lanes"], good["at_or_below_0"], good["most_in_a_row"]) == (16, [], 0)
    # Only the direction counts, not the shape; the other seat's shares, or rows and columns
    # changed over, turn it round, and a flat table has none.
    assert look(lambda i, j: (i > j) + 0.1 * i)["median"] > 0.7
    assert look(lambda i, j: 0.5 - 0.08 * (i - j))["median"] == pytest.approx(-1)
    assert look(lambda i, j: 0.5)["median"] == 0 and look(lambda i, j: 0.5)["most_in_a_row"] == 15
    assert look(lambda i, j: float((i * 5 + j * 11) % 7))["median"] < 0.4
    with pytest.raises(ValueError, match="isn't a number"):
        look(lambda i, j: float("nan"))
    with open(p, "ab") as f:
        f.write(b"x")
    with pytest.raises(ValueError, match="its size"):
        B.values(str(p))


def test_the_look_reads_every_lane_and_sees_a_bad_part(tmp_path):
    """REVIEW_2.md, finding 3: the look read lane 0 only, and a whole bad part passed."""
    p = tmp_path / "x.leaf"
    for lane in (1, 6, 15):                       # one bad lane of 16 is one start in 16
        got = B.values(leaf_file(p, slope, bad=lambda s, k: k == lane), every=1)
        assert {x["lane"] for x in got["at_or_below_0"]} == {lane}
        assert got["share_above_0"] == pytest.approx(0.94, abs=0.01) and got["most_in_a_row"] == 1
    got = B.values(leaf_file(p, slope, bad=lambda s, k: k > 0), every=1)
    assert got["share_above_0"] < 0.1 and got["most_in_a_row"] == 15
    got = B.values(leaf_file(p, slope, starts=600, bad=lambda s, k: 100 <= s < 105), every=1)
    assert got["share_above_0"] > 0.99 and got["most_in_a_row"] == 5
    assert [x["turn_start"] for x in got["at_or_below_0"]] == [100, 101, 102, 103, 104]
    # A part of the build is 256 starts: wherever it lies, 5 or 6 in a row are looked at.
    assert {len([k for k in range(0, 45_999, B.EVERY) if a <= k < a + 256])
            for a in range(0, 45_999 - 256, 256)} == {5, 6}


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


def test_the_check_of_the_leaf_tables(tmp_path):
    P = prepare()
    old, cfg = P.judged_leaf(), R.load(STRENGTH)
    assert (len(old["header"]["nodes"]), old["header"]["buckets"]) \
        == (cfg["leaf"]["nodes"], cfg["leaf"]["buckets"])
    m = cfg["mark3"]
    good = copy.deepcopy(old)
    good.update(seed=cfg["leaf"]["seed"], bytes=old["bytes"] - 3)
    good["kept"]["bytes"] = good["bytes"]
    good["header"].update(strategy=m["file"], strategy_hash="0" * 16, cell_deals=[0, 30, 23301])
    src = {"mark3": {k: m[k] for k in ("bytes", "sha256")}, "tables": P.judged_tables()}
    fine = {"turn_starts": 1000, "lanes": 16, "median": 0.8, "lowest_1_percent": 0.4,
            "share_above_0": 1.0, "at_or_below_0": [], "most_in_a_row": 0}

    def verdict(rec=good, src=src, look=fine):
        (tmp_path / "s1b-r0s-values.json").write_text(json.dumps(look))
        (tmp_path / "s1b-r0s-leaf.json").write_text(json.dumps(rec))
        (tmp_path / "s1b-r0s-sources.json").write_text(json.dumps(src))
        return P.table(str(tmp_path)).splitlines()
    assert verdict()[-1] == "table ready"
    # R+'s own build is not this one.
    rplus = R.load(RPLUS)["mark3"]
    bad = verdict(old, dict(src, mark3={k: rplus[k] for k in ("bytes", "sha256")}))
    assert bad[-1] == "STOP: no play run" and sum(x.startswith("BAD") for x in bad) == 2

    for look in (dict(fine, median=-0.9, share_above_0=0.0), dict(fine, median=0.49),
                 dict(fine, share_above_0=0.9899), dict(fine, most_in_a_row=5), dict(fine, lanes=1),
                 {"error": "ValueError: its size"}):
        got = verdict(look=look)
        bad = [x for x in got if x.startswith("BAD")]
        assert len(bad) == 1 and "the values follow" in bad[0] and got[-1].startswith("STOP")
    low = [{"sample": 3, "turn_start": 138, "lane": 3, "correlation": -0.0004}]
    got = verdict(look=dict(fine, share_above_0=0.999, at_or_below_0=low, most_in_a_row=1))
    assert got[-1] == "table ready" and "turn start 138" in got[-2] and "0.999" in got[-3]
    # Bucket tables of the same sizes that aren't the ones R+'s tables were built on.
    other = copy.deepcopy(src)
    other["tables"]["turn.abs"]["sha256"] = "0" * 64
    assert [x[4:21] for x in verdict(src=other) if x.startswith("BAD")] == ["the bucket tables"]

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


def settings_of(path):
    with open(path) as f:
        return dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and x[0] != "#")


def test_the_settings_files(tmp_path, monkeypatch):
    P = prepare()
    (tmp_path / "cloud-s1b-r0s-judged.env").write_text(
        "PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=a\nBUDGET_USD=1\n")
    conf = str(tmp_path)
    # A play run on R4 needs the leaf tables' records, checked; the exploiters a gain as well.
    monkeypatch.setattr(P, "table", lambda d: "table ready" if d == "good" else "STOP: no play run")
    monkeypatch.setattr(P, "phase_of", lambda d: "strength-r4")
    monkeypatch.setattr(P, "figures", lambda phase, d: {"rule": {
        "gain": d, "outcome": f"S_off: {d}; no searcher goes forward"}})
    for args in (("strength-r4",), ("strength-r4", "bad"), ("exploiters-r4", "good"),
                 ("exploiters-r4", "bad", "gains"), ("exploiters-r4", "good", "no gain shown"),
                 ("exploiters-r4", "good", "loses"), ("strength-rplus", "good"), ("launch",)):
        got = P.settings(*args, conf=conf)
        assert not got.startswith("ready:"), (args, got)
        assert got.endswith("stop") or got.endswith("no exploiters' run"), (args, got)
    assert len(os.listdir(tmp_path)) == 1
    got = {}
    for args in (("leaf-build",), ("strength-r4", "good"), ("exploiters-r4", "good", "gains"),
                 ("strength-rplus",)):
        assert P.settings(*args, conf=conf).startswith("ready: cloud-s1b-sc-")
        got[args[0]] = s = settings_of(tmp_path / f"cloud-s1b-sc-{P.PHASES[args[0]]}.env")
        assert (s["PROJECT"], s["BUCKET"], s["SERVICE_ACCOUNT"]) == ("p", "b", "a")
        assert float(s["BUDGET_USD"]) > 1               # this run's proposed cap, not the old one
        assert s["TRAINER_CONFIG"].endswith(f"/{args[0]}.json") and s["TRAINER_FILES"] == P.K200
        assert P.settings(*args, conf=conf).endswith("stop")
    leaf = got["leaf-build"]
    assert len({s["RUN_NAME"] for s in got.values()}) == 4
    # A play run takes its base's tables and their record, by the build run's name, and the
    # strategy files its config names; the build's upload pattern covers table and record.
    for phase, build in (("strength-r4", leaf["RUN_NAME"]), ("exploiters-r4", leaf["RUN_NAME"]),
                         ("strength-rplus", "s1b-r0s-judged-build")):
        cfg, s = R.load(CONFIGS[phase]), got[phase]
        files = [cfg["mark3"]["file"]] + ([cfg["anchor"]["file"]] if cfg["anchor"] else [])
        assert s["REUSE_ARTIFACTS"].split(",") == ["six-lean-1:" + x for x in files] \
            + [f"{build}:r0s-kept-{files[0]}.leaf", f"{build}:{J.LEAF}"]
        assert s["DELETE_WHEN_FINISHED"] == "true"      # its results go up as it plays
    assert leaf["REUSE_ARTIFACTS"] == "six-lean-1:" + M.BASE["file"]
    assert leaf["ARTIFACT_PATTERNS"] == "s1b-r0s-*,r0s-kept-*"
    # REVIEW_2.md, finding 1: with true, a failed upload or the cap deletes the only copy.
    assert leaf["DELETE_WHEN_FINISHED"] == "false" and leaf["TERMINATION_ACTION"] == "STOP"


def test_the_macs_bucket_tables_are_compared(tmp_path, monkeypatch):
    P = prepare()
    monkeypatch.setattr(P, "CONFIGS", {})
    for name in P.judged_tables():
        (tmp_path / name).write_text(name)
    assert P.sources(str(tmp_path)).startswith("OTHER k200 TABLES (flop.abs")
    want = {n: {"sha256": J.sha256_of(str(tmp_path / n))} for n in P.judged_tables()}
    monkeypatch.setattr(P, "judged_tables", lambda: want)
    assert P.sources(str(tmp_path)) == "sources match"
    os.remove(tmp_path / "turn.abs")
    assert P.sources(str(tmp_path)) == "OTHER k200 TABLES (turn.abs): stop"
    assert P.sources(str(tmp_path / "none")).endswith("stop")


def test_the_result_prints_the_multiway_count_beside_da(lab, monkeypatch):
    """REVIEW_2.md, finding 6: the count was worked out and never printed."""
    cfg, d, start = lab
    ex, dx = start.phase("exploiters-r4")
    assert start() == 0 and start(ex, dx) == 0
    P = prepare()
    for name, c in (("strength-r4", cfg), ("exploiters-r4", ex)):
        (d / f"{name}.json").write_text(json.dumps(c))
        monkeypatch.setitem(P.CONFIGS, name, str(d / f"{name}.json"))
    got = P.result("strength-r4", str(d)).splitlines()
    i = next(i for i, x in enumerate(got) if x.strip().startswith("Da "))
    assert "S_fix searched 125.0 decisions in pots of three or more per 1,000 hands" in got[i + 1]
    assert got[-1].startswith("next: the exploiters' run")
    got = P.result("exploiters-r4", str(dx), str(d)).splitlines()
    assert got[-1].startswith("outcome: S_off goes forward")
    assert P.result("exploiters-r4", str(dx)).endswith("stop")


# --- the rule ---

def verdict(da=0.0, off=(3.0, 3.0), fix=3.0, wide=(-50.0, 5.0), fcpa=(-5.0, 5.0), dt=None):
    f = {"Da = S_fix - S_off, arena": {"z": da}, "S_fix - R4, arena": {"z": fix},
         "S_off - R4, arena": {"z": off[0]}, "S_off - R4, tables": {"z": off[1]},
         "De wide-t on S_off": {"bb100": wide[0], "se": wide[1]},
         "De fcpa6 on S_off": {"bb100": fcpa[0], "se": fcpa[1]}}
    if dt is not None:
        f["Dt = S_fix - S_off, tables"] = {"z": dt}
    got = R.rule(f, M.RULES)
    # Only a gain without the exploiters' readings asks for their run.
    assert (got["next"] or "").startswith("the exploiters' run") == ("only once" in got["outcome"])
    assert (got["next"] == "no exploiters' run") == (got["gain"] != "gains")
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
    ({"wide": (-60.0, 20.1)}, "S_off", "gains", "only once LBR6 (wide-t) on S_off is read"),
    ({"fcpa": (30.0, 10.1)}, "S_off", "gains", "only once LBR6 (fcpa6) on S_off is read"),
    ({"fcpa": (None, None)}, "S_off", "gains", "only once LBR6 (fcpa6) on S_off is read"),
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
