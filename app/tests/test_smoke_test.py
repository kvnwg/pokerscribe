"""tools/smoke_test.py, the miniature training smoke test (ROADMAP section 8, S0-min): the tree
taken as inputs, the readings (the stop rule's, memory against the model, checkpoint recovery
with its negative control, the cost projection) on synthetic data, and the whole command end to
end on a stand-in trainer (fake_smoke_blueprint.py) that can be made to drift on a resume, to
converge the wrong way or to need more memory than the machine has. The real trainer's own
exactness is checked in Rust (engine/crates/blueprint/tests/dense.rs, tables.rs); the dress
rehearsal on the real binary is docs/research/runs/s0/smoke/REHEARSAL.md.
"""
import json
import os
import stat
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")
FAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_smoke_blueprint.py")
PLAIN = {"warmup": 8750000, "threshold": -3000000.0, "probability": 0.95}


@pytest.fixture(scope="module")
def st():
    sys.path.insert(0, TOOLS)
    try:
        import smoke_test
    finally:
        sys.path.remove(TOOLS)
    return smoke_test


def base_spec():
    with open(os.path.join(ROOT, "docs", "research", "runs", "s0", "smoke", "rehearsal_spec.json")) as f:
        return json.load(f)


# The tree is the command's inputs


def test_the_tree_is_taken_from_the_inputs_never_from_the_base_spec(st, tmp_path):
    spec = st.compose_spec(base_spec(), str(tmp_path), "everyone", "dense", PLAIN, 3)
    assert spec["limp"] == "everyone" and spec["training"]["dense"] == {}
    assert spec["training"]["pruning"] == PLAIN and spec["training"]["threads"] == 3
    assert spec["abstraction"] == str(tmp_path)
    # The menu's own rule leaves `limp` out, the index layout leaves `dense` out, and no pruning
    # is null: the spec then reads as every spec written before the setting existed.
    own = st.compose_spec(base_spec(), str(tmp_path), "menu", "index", None, 4)
    assert "limp" not in own and "dense" not in own["training"] and own["training"]["pruning"] is None
    # A later pruning mode's object goes to the spec as given, whatever its fields.
    later = {"warmup": 1, "threshold": -2.0, "probability": 0.9, "importance_weighted": {"floor": 0.05}}
    assert st.compose_spec(base_spec(), str(tmp_path), "menu", "dense", later, 4)["training"]["pruning"] == later
    assert st.parse_pruning("none") is None and st.parse_pruning(json.dumps(later)) == later
    with pytest.raises(ValueError):
        st.parse_pruning("[1, 2]")
    # A base spec that already chooses one of the three is refused: nothing is chosen silently.
    for key, where, value in (("limp", None, "everyone"), ("dense", "training", {}), ("pruning", "training", PLAIN)):
        b = base_spec()
        (b if where is None else b[where])[key] = value
        with pytest.raises(ValueError, match=key):
            st.compose_spec(b, str(tmp_path), "menu", "dense", None, 4)
    with pytest.raises(ValueError):
        st.compose_spec(base_spec(), str(tmp_path), "sometimes", "dense", None, 4)
    with pytest.raises(ValueError):
        st.compose_spec(base_spec(), str(tmp_path), "menu", "sparse", None, 4)
    heads_up = base_spec()
    del heads_up["players"]
    with pytest.raises(ValueError, match="table spec"):
        st.compose_spec(heads_up, str(tmp_path), "menu", "dense", None, 4)


def test_the_command_line_needs_the_limp_rule_the_layout_and_the_pruning_mode(st, capsys):
    full = ["run", "--spec", "s", "--tables", "t", "--out", "o", "--limp", "menu", "--layout", "dense",
            "--pruning", "none"]
    assert st.parser().parse_args(full).limp == "menu"
    for flag in ("--limp", "--layout", "--pruning"):
        i = full.index(flag)
        with pytest.raises(SystemExit):
            st.parser().parse_args(full[:i] + full[i + 2:])
        assert flag in capsys.readouterr().err


# Strategy files


def strategy_file(path, header, body):
    h = json.dumps(header).encode()
    with open(path, "wb") as f:
        f.write(b"PSBLUEP\n" + (1).to_bytes(4, "little") + len(h).to_bytes(4, "little") + h + body + b"\x01" * 8)


def test_two_strategy_files_compare_equal_only_when_all_but_their_training_seconds_is(st, tmp_path):
    a, b, c, d = (str(tmp_path / n) for n in "abcd")
    strategy_file(a, {"iterations": 8, "train_seconds": 1.5, "visited": 3}, b"\x00\x01" * 50)
    strategy_file(b, {"iterations": 8, "train_seconds": 9.25, "visited": 3}, b"\x00\x01" * 50)
    strategy_file(c, {"iterations": 8, "train_seconds": 1.5, "visited": 3}, b"\x00\x01" * 49 + b"\x00\x02")
    strategy_file(d, {"iterations": 8, "train_seconds": 1.5, "visited": 4}, b"\x00\x01" * 50)
    assert st.strategy_digest(a) == st.strategy_digest(b)
    assert st.strategy_digest(a) != st.strategy_digest(c)  # one probability
    assert st.strategy_digest(a) != st.strategy_digest(d)  # another header field
    with open(a, "r+b") as f:
        f.write(b"NOTAFILE")
    with pytest.raises(ValueError, match="not a strategy file"):
        st.strategy_digest(a)


# The readings


MARK3 = [(16e6, None), (32e6, 0.1399), (64e6, 0.1232), (128e6, 0.1104), (256e6, 0.0990),
         (512e6, 0.0827), (1024e6, 0.0641), (2048e6, 0.0533)]


def stages(points):
    return [{"iterations": int(i), "change": c, "export_seconds": 1.0, "peak_resident_bytes": 2e9}
            for i, c in points]


def test_the_stop_rules_readings(st):
    c = st.convergence(stages(MARK3))
    assert c["met_at"] == 1_024_000_000 and c["flags"] == [] and c["lab_extrapolation"] is None
    assert c["stages"][2]["factor"] == pytest.approx(0.1232 / 0.1399)
    # Not met yet: the lab extrapolation from the last factor, labelled as such.
    early = st.convergence(stages(MARK3[:4]))
    assert early["met_at"] is None
    e = early["lab_extrapolation"]
    f = 0.1104 / 0.1232
    assert e["doublings"] == 3 and 0.1104 * f ** 3 <= 0.08 < 0.1104 * f ** 2
    assert e["iterations"] == 128_000_000 * 8 and "lab scale" in e["basis"]
    # A change that grows, and a stage without a reading, are flagged.
    bad = st.convergence(stages([(1e6, None), (2e6, 0.2), (4e6, 0.21), (8e6, None)]))
    assert any("grew at 4,000,000" in x for x in bad["flags"])
    assert any("no change reading at 8,000,000" in x for x in bad["flags"])


def test_memory_against_the_model(st):
    model = {"arrays_gb": 2.0, "export_extra_gb": 1.0}
    lines = [{"iterations": 1, "resident_bytes": 2.4e9}, {"iterations": 2, "resident_bytes": 2.6e9},
             {"event": "stage", "resident_bytes": 9e9, "peak_resident_bytes": 3.2e9},
             {"event": "done", "peak_resident_bytes": 3.3e9}]
    m = st.memory_reading(0.5e9, lines, model)
    # The stage line's resident memory is an export's, not a session end's: not in training's.
    assert m["training_gb"] == pytest.approx(2.6) and m["training_model_gb"] == pytest.approx(2.5)
    assert m["training_passes"] and m["peak_gb"] == pytest.approx(3.3) and m["peak_passes"]
    over = st.memory_reading(0.5e9, lines[:1] + [{"iterations": 3, "resident_bytes": 2.8e9}], model)
    assert not over["training_passes"]  # 2.8 > 1.10 x 2.5
    assert not st.memory_reading(0.5e9, [{"event": "done", "peak_resident_bytes": 3.9e9}], model)["peak_passes"]
    size = {"info_sets": 1e9, "memory_gb": {"dense": 35.0, "regrets_and_sums": 30.0, "index_fresh": [20.0, 40.0],
                                            "strategy_file": 6.0, "dense_checkpoint_file": 34.0,
                                            "checkpoint_file": 50.0}}
    assert st.memory_model(size, "dense") == {"arrays_gb": 35.0, "export_extra_gb": 14.0, "checkpoint_gb": 34.0}
    assert st.memory_model(size, "index")["arrays_gb"] == 70.0  # the index at its upper bound


def test_mark3s_calibration_is_read_from_the_repository(st):
    m = st.mark3_calibration()
    assert m["stop_iterations"] == 1_024_000_000 and m["change"] == pytest.approx(0.0641, abs=1e-4)
    assert 3700 < m["train_seconds"] < 3750 and m["threads"] == 64


def test_the_cost_projection(st):
    mark3 = {"stop_iterations": 1_024_000_000, "train_seconds": 3600.0, "threads": 64}
    p = st.projection(mark3, speed_ratio=2.0, size_ratio=7.27, need_gb=60.0)
    assert p["projected_speed_it_s"] == pytest.approx(1_024_000_000 / 3600 * 2)
    assert p["cases"]["low"]["hours"] == pytest.approx(0.5)  # Mark 3's hour at twice the speed
    assert p["cases"]["central"]["hours"] == pytest.approx(0.5 * 7.27)
    assert p["cases"]["central"]["core_hours"] == pytest.approx(0.5 * 7.27 * 64)
    assert p["machine"].startswith("c4a-highcpu-64") and p["cases"]["low"]["usd"] == pytest.approx(0.5 * 1.5133)
    # The machine is the cheapest whose limit holds the k200 model at an export's peak.
    assert st.projection(mark3, 1.0, 1.0, 300.0)["machine"].startswith("c4a-highmem-64")
    none = st.projection(mark3, 1.0, 1.0, 600.0)
    assert none["machine"] is None and none["cases"]["central"]["usd"] is None


# End to end on the stand-in


@pytest.fixture
def fake(tmp_path, monkeypatch):
    """The stand-in as a program, lab tables with a build log, and fast blocks."""
    exe = tmp_path / "blueprint"
    exe.write_text(f"#!/bin/sh\nexec {sys.executable} {FAKE} \"$@\"\n")
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    tables = tmp_path / "k10"
    tables.mkdir()
    (tables / "build_log.jsonl").write_text(json.dumps({"report": {"buckets": 10, "street": "river"}}) + "\n")
    for k in ("FAKE_DRIFT", "FAKE_RISING", "FAKE_HUGE"):
        monkeypatch.delenv(k, raising=False)
    # 1,000 iterations in 5 ms: half a second between the recovery's first two stages, so the
    # stop 0.05 s after the first lands between them.
    monkeypatch.setenv("FAKE_SLEEP", "0.005")
    return str(exe), str(tables)


def smoke(st, fake, out, *extra):
    exe, tables = fake
    spec = os.path.join(ROOT, "docs", "research", "runs", "s0", "smoke", "rehearsal_spec.json")
    return st.main(["run", "--spec", spec, "--tables", tables, "--limp", "everyone", "--layout", "dense",
                    "--pruning", json.dumps(PLAIN), "--out", str(out), "--binary", exe,
                    "--until", "64000", "--first", "8000", "--recovery-until", "400000",
                    "--stop-delay", "0.05", "--bench-seconds", "1", "--bench-warmup", "0", *extra])


def test_end_to_end_on_the_stand_in(st, fake, tmp_path, capsys):
    out = tmp_path / "out"
    assert smoke(st, fake, out) == 0
    rep = json.load(open(out / "report.json"))
    assert rep["flags"] == []
    # The tree the run trained is the inputs'.
    spec = rep["meta"]["spec"]
    assert spec["limp"] == "everyone" and spec["training"]["dense"] == {} and spec["training"]["pruning"] == PLAIN
    assert json.load(open(out / "train" / "trainer.json"))["spec"] == spec
    assert rep["meta"]["buckets"] == 10
    # 1. The stages at each doubling, the change from the second on.
    assert [r["iterations"] for r in rep["convergence"]["stages"]] == [8000, 16000, 32000, 64000]
    assert rep["convergence"]["stages"][0]["change"] is None
    assert all(r["factor"] == pytest.approx(0.8) for r in rep["convergence"]["stages"][2:])
    # 2. Memory, read against the model.
    assert rep["memory"]["training_passes"] and rep["memory"]["peak_passes"] and rep["memory"]["base_gb"] > 0
    # 3. Stopped between two stages, resumed where it was saved, every file equal; the control
    # resumed on two threads differs.
    r = rep["recovery"]
    assert r["passes"] and r["problems"] == [] and 100_000 < r["stopped_at"] < 200_000
    assert r["resumed_at"] == r["stopped_at"] and all(r["same"].values())
    assert set(r["same"]) == {"checkpoint", "changes", "strategy-100000.bps", "strategy-200000.bps",
                              "strategy-400000.bps"}
    assert r["control"] == {"ran": True, "differs": True, "passes": True, "problems": []}
    # 4. The bench's ratio (the stand-in: dense 1.5 times the index) drives the projection; the
    # tree with everyone's limps is 7.3 times six-lean's information sets.
    assert rep["bench"]["ratio"] == pytest.approx(1.5)
    p = rep["projection"]
    assert p["size_ratio"] == pytest.approx(7.3) and p["speed_ratio"] == pytest.approx(1.5)
    assert p["cases"]["central"]["iterations"] == pytest.approx(1_024_000_000 * 7.3)
    # 5. The comparison is a TODO with its inputs, never run.
    assert rep["comparison"]["status"].startswith("TODO")
    assert any("s1b-free-check" in i for i in rep["comparison"]["inputs"])
    md = (out / "report.md").read_text()
    assert "## 5. Against the current best: TODO" in md and "**Exact**" in md and "\u2014" not in md
    # `report` makes the same report again from the raw files alone.
    capsys.readouterr()
    assert st.main(["report", "--out", str(out)]) == 0
    assert json.load(open(out / "report.json")) == rep
    # A smoke test writes into an empty directory only.
    with pytest.raises(SystemExit, match="not empty"):
        smoke(st, fake, out)


def test_a_resume_that_is_not_exact_is_caught(st, fake, tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_DRIFT", "1")
    out = tmp_path / "out"
    assert smoke(st, fake, out) == 1
    rep = json.load(open(out / "report.json"))
    r = rep["recovery"]
    assert not r["passes"] and not r["same"]["checkpoint"] and not r["same"]["strategy-400000.bps"]
    assert r["same"]["strategy-100000.bps"]  # written before the stop, so still equal
    assert "checkpoint recovery not exact" in rep["flags"]
    assert "**Not exact**" in (out / "report.md").read_text()


def test_a_change_that_grows_is_flagged(st, fake, tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_RISING", "1")
    out = tmp_path / "out"
    assert smoke(st, fake, out, "--recovery-until", "0", "--bench-seconds", "0") == 1
    rep = json.load(open(out / "report.json"))
    assert any("grew" in f for f in rep["flags"])
    assert rep["recovery"] is None and "projection" not in rep


def test_a_tree_too_big_for_the_machine_is_refused_before_it_trains(st, fake, tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_HUGE", "1")
    out = tmp_path / "out"
    with pytest.raises(SystemExit, match="available"):
        smoke(st, fake, out)
    assert not (out / "train").exists() and not (out / "meta.json").exists()


def test_the_comparisons_seeds_are_registered(st):
    sys.path.insert(0, TOOLS)
    try:
        import seeds
    finally:
        sys.path.remove(TOOLS)
    reg = seeds.load()
    first, last = seeds.allocation("s1b-free-check", reg)
    assert last - first + 1 == 100 and seeds.owner(first, reg) == "s1b-free-check"
    assert seeds.problems(reg) == []
