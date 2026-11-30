"""docs/research/runs/phase9/gate.py (the rules, read again from the results) and Stage 1's
pipeline (tools/valuenet/stage1.py) together: the pipeline runs from the arrays to O1 with the
engine's four commands replaced by small stand-ins (each is tested in Rust:
`search/tests/valuedata.rs`; the dry run uses the real ones), gate.py agrees with every
decision, and each kind of tampering with the results is caught."""
from __future__ import annotations

import copy
import importlib.util
import json
import math
import os
import shutil
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("torch")

from tools.valuenet import stage1  # noqa: E402
from tools.valuenet.tests.test_valuenet import synthetic  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
FOLDER = REPO / "docs" / "research" / "runs" / "phase9"
_spec = importlib.util.spec_from_file_location("phase9_gate", FOLDER / "gate.py")
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)


# --- the rules --------------------------------------------------------------------------------

def test_n_is_sections_5_rule_and_its_figures():
    plan = json.loads((FOLDER / "phase9.json").read_text())
    rule = plan["stage2"]["size"]
    assert gate.deals_for(400, rule) == 28_000          # section 6: "N = 28,000, an sd of 400"
    assert gate.deals_for(100, rule) == 8_000           # at least 8,000
    assert gate.deals_for(479, rule) == 40_000 and gate.deals_for(2000, rule) == 40_000
    # "Above an sd of 479 the cap binds": the unrounded N crosses 40,000 between 479 and 480.
    raw = lambda sd: (rule["z"] * sd / rule["edge_bb_per_100"]) ** 2  # noqa: E731
    assert raw(479) < 40_000 < raw(480)
    # Stage 3: at 40,000 deals and an sd of 200 the SE is 1.0 (section 7, item 3).
    s3 = plan["stage3"]["size"]
    assert gate.deals_for(200, s3) == 40_000 and math.isclose(200 / math.sqrt(40_000), 1.0)


def test_the_size_rule():
    order = ["S", "M", "L"]
    assert gate.size_rule({"S": 1.0, "M": 0.9, "L": 0.89}, order, 0.02) == "M"
    assert gate.size_rule({"S": 0.915, "M": 0.9}, order, 0.02) == "S"
    assert gate.size_rule({"M": 0.95, "L": 0.9}, order, 0.02) == "L"


def test_the_schedule_check():
    t = {"lr": 1.0, "patience": 3, "lr_patience": 2, "epochs": 50}
    losses = [5, 4, 4.5, 4.6, 4.7]            # best at 1; halved after 2 more; stopped after 3
    lrs = [1, 1, 1, 1, 0.5]
    log = [{"epoch": i, "validation_loss": v, "lr": lr} for i, (v, lr) in enumerate(zip(losses, lrs))]
    assert gate.schedule(log, t) == []
    bad = copy.deepcopy(log)
    bad[4]["lr"] = 1
    assert gate.schedule(bad, t)
    longer = log + [{"epoch": 5, "validation_loss": 3.0, "lr": 0.5}]
    assert any("went on" in w for w in gate.schedule(longer, t))
    assert any("neither" in w for w in gate.schedule(log[:2], t))


def test_o1_is_the_paired_difference_as_the_engine_reads_it():
    # The engine's own test (search::netdata): differences -1, 0, -2.
    lines = [{"f": f, "lanes": [l, 9.0]} for f, l in ((1.0, 2.0), (2.0, 2.0), (3.0, 5.0))]
    r = gate.o1_reading(lines, -2.5)
    assert r["difference"] == -1.0 and math.isclose(r["sd"], 1.0)
    assert math.isclose(r["z"], -math.sqrt(3)) and not r["passes"]
    assert r["lane_errors"] == [3.0, 9.0] and r["best_lane_error"] == 3.0
    many = [{"f": 1.0 - 0.1 * (i % 3), "lanes": [1.2, 2.0]} for i in range(30)]
    assert gate.o1_reading(many, -2.5)["passes"]


# --- Stage 1, end to end ----------------------------------------------------------------------

def small_plan(tmp: Path) -> Path:
    plan = json.loads((FOLDER / "phase9.json").read_text())
    plan["networks"].update({"sizes": {"S": [8], "M": [16], "L": [32]}, "t_sizes": ["S", "M"],
                             "f_sizes": ["S", "M"], "learning_curve_first": 300,
                             "f_states": {"harvested": "pool-train", "random_seed": 5261},
                             "training": {"batch": 64, "lr": 0.003, "huber_delta": 1.0, "lr_patience": 1,
                                          "patience": 2, "epochs": 6, "best_response_weight": 1.0}})
    path = tmp / "plan.json"
    path.write_text(json.dumps(plan))
    return path


def save(rows, folder: Path, name: str):
    folder.mkdir(parents=True, exist_ok=True)
    for s, a in zip(("x", "y", "m", "meta"), (rows.x, rows.y, rows.m, rows.meta)):
        np.save(folder / f"{name}-{s}.npy", a)


class Stub(stage1.Run):
    """Stage 1 with the engine's commands replaced: the data job writes a manifest; netdata
    and netvalues write synthetic arrays and their descriptions; o1 reads made-up errors."""

    def search(self, cmd, *args):
        a = dict(zip(args[::2], args[1::2]))
        if cmd == "valuedata":
            (self.work / "manifest.json").write_text('{"files": {}}')
            (self.work / "pool-train.pbs").write_bytes(b"states")
            (self.work / "random-train-5261-000.pbs").write_bytes(b"states")
        elif cmd == "netdata":
            out = Path(a["--out"])
            save(synthetic(600, 1), out, "t-train")
            save(synthetic(80, 2), out, "t-test")
            save(synthetic(10, 2), out, "t-noise")
            sha = gate.sha256_file(self.work / "manifest.json")
            (out / "t.json").write_text(json.dumps({"kind": "turn", "data_sha256": sha, "prune": 0.001,
                                                    "rows": {"train": 600, "test": 80, "noise": 10}}))
        elif cmd == "netvalues":
            out = Path(a["--out"])
            save(synthetic(700, 3, teacher_seed=12), out, "f-train")
            (out / "f-train.json").write_text(json.dumps({"net": gate.net_header(a["--net"]),
                                                          "prune": float(a["--prune"]), "rows": 700,
                                                          "best_response": a["--best-response"] == "on",
                                                          "states": a["--states"].split(",")}))
        elif cmd == "o1":
            out = Path(a["--out"])
            out.mkdir(parents=True, exist_ok=True)
            rng = np.random.default_rng(4)
            lines = [{"index": i, "f": float(0.010 + 0.002 * rng.random()),
                      "lanes": [float(0.013 + 0.002 * rng.random()) for _ in range(16)]} for i in range(40)]
            for x in lines:
                x["best_lane"] = min(x["lanes"])
            (out / "o1.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))
            summary = gate.o1_reading(lines, -2.5)
            summary.update({"net": gate.net_header(a["--net"]),
                            "data_sha256": json.loads((self.arrays / "t.json").read_text())["data_sha256"]})
            (out / "o1.json").write_text(json.dumps(summary))
        else:
            raise AssertionError(cmd)
        return ""


@pytest.fixture(scope="module")
def stage1_out(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("stage1")
    plan = small_plan(tmp)
    r = Stub(plan, tmp / "work", tmp / "out", Path("/nonexistent"), threads=1, log=lambda line: None).run()
    return tmp, plan, r


def read_gate(out: Path, plan: Path) -> dict:
    p = json.loads(plan.read_text())
    p["_sha256"] = gate.sha256_file(plan)
    return gate.stage1(str(out), p)


def test_stage1_runs_every_step_and_gate_agrees(stage1_out):
    tmp, plan, r = stage1_out
    out = tmp / "out"
    for name in ("t-S", "t-M", "f-S", "f-M", f"t-{r['t']['chosen']}-first300"):
        assert (out / f"{name}.psvnet").exists() and (out / f"{name}.psvnet.json").exists(), name
    assert (out / "stage1.json").exists() and (out / "stage1.md").exists()
    assert r["o1"]["passes"] and r["next"]["o1"] == "passes"
    assert r["curve"]["first"] == 300 and r["curve"]["rows_first"] < r["curve"]["rows_all"]
    assert r["t_test"]["rows"] == 80 and r["noise"]["examples"] == 10
    g = read_gate(out, plan)
    assert g["differences"] == [], g["differences"]
    assert g["t"]["chosen"] == r["t"]["chosen"] and g["f"]["chosen"] == r["f"]["chosen"]
    assert g["next"] == "Stage 2"
    assert "passes" in (out / "stage1.md").read_text()


def test_a_second_run_does_nothing_again(stage1_out):
    tmp, plan, _ = stage1_out
    before = {p.name: p.stat().st_mtime_ns for p in (tmp / "out").glob("*.psvnet")}

    class Refuse(Stub):
        def search(self, cmd, *args):
            raise AssertionError(f"{cmd} ran again")

    Refuse(plan, tmp / "work", tmp / "out", Path("/nonexistent"), threads=1, log=lambda line: None).run()
    after = {p.name: p.stat().st_mtime_ns for p in (tmp / "out").glob("*.psvnet")}
    assert before == after


ENGINE = """#!/bin/sh
# A stand-in for the engine's search: progress on standard error, the answer on standard
# output. It waits for the log to have its first line before it ends, so the test fails if
# the lines reach the log only after the command is over.
echo '{"event": "started", "step": "leaf"}' >&2
echo 'not json' >&2
n=0
while [ ! -f "$SEEN" ]; do
  n=$((n + 1)); [ $n -gt 200 ] && { echo 'the log never had the line' >&2; exit 9; }
  sleep 0.05
done
[ "$1" = broken ] && { echo 'it broke' >&2; exit 3; }
echo '{"rows": 3}'
"""


def test_the_engines_progress_reaches_the_log_while_it_runs(tmp_path, monkeypatch):
    # The dry run found the data job silent for its two hours: its progress lines were held
    # until the command ended.
    engine = tmp_path / "engine"
    engine.mkdir()
    (engine / "search").write_text(ENGINE)
    (engine / "search").chmod(0o755)
    seen = tmp_path / "seen"
    monkeypatch.setenv("SEEN", str(seen))
    lines = []

    def log(line):
        lines.append(json.loads(line))
        if "engine" in lines[-1]:
            seen.touch()

    run = stage1.Run(small_plan(tmp_path), tmp_path / "work", tmp_path / "out", engine, threads=2, log=log)
    assert run.search("netdata", "--out", "x") == '{"rows": 3}\n'
    assert lines[0]["run"].endswith("search netdata --out x --threads 2")
    assert [x["engine"] for x in lines[1:]] == [{"event": "started", "step": "leaf"}, "not json"]
    assert all("time" in x for x in lines)

    seen.unlink()
    lines.clear()
    with pytest.raises(RuntimeError) as e:
        run.search("broken")
    assert "exited 3" in str(e.value) and "not json\nit broke" in str(e.value)
    assert lines[-1]["engine"] == "it broke"


def tampered(stage1_out, tmp_path, change) -> list:
    tmp, plan, _ = stage1_out
    out = tmp_path / "out"
    shutil.copytree(tmp / "out", out)
    change(out)
    return read_gate(out, plan)["differences"]


def edit(path: Path, f):
    d = json.loads(path.read_text())
    f(d)
    path.write_text(json.dumps(d))


def test_gate_catches_each_kind_of_tampering(stage1_out, tmp_path):
    tmp, plan, r = stage1_out
    other = "M" if r["t"]["chosen"] == "S" else "S"
    cases = {
        "another T kept": lambda out: edit(out / "stage1.json", lambda d: d["t"].update(chosen=other)),
        "another seed": lambda out: edit(out / "t-S.psvnet.json", lambda d: d["settings"].update(seed=1)),
        "another learning rate": lambda out: edit(out / "f-M.psvnet.json",
                                                  lambda d: d["epochs"][0].update(lr=0.5)),
        "not the best epoch": lambda out: edit(out / "f-S.psvnet.json",
                                               lambda d: d.update(best_epoch=d["best_epoch"] + 1)),
        "labels from another T": lambda out: edit(out / "f-train.json",
                                                  lambda d: d["net"].update(weights_sha256="0" * 64)),
        "F's labels without best responses": lambda out: edit(out / "f-train.json",
                                                              lambda d: d.update(best_response=False)),
        "another best-response weight": lambda out: edit(out / "t-M.psvnet.json",
                                                         lambda d: d["settings"].update(best_response_weight=0.5)),
        "O1 with another F": lambda out: edit(out / "o1" / "o1.json",
                                              lambda d: d["net"].update(weights_sha256="0" * 64)),
        "O1 read differently": lambda out: edit(out / "o1" / "o1.json", lambda d: d.update(passes=False)),
        "a changed error line": lambda out: (out / "o1" / "o1.jsonl").write_text(
            "".join(json.dumps({**json.loads(l), "f": 1.0}) + "\n"
                    for l in (out / "o1" / "o1.jsonl").read_text().splitlines())),
        "other arrays": lambda out: edit(out / "t.json", lambda d: d.update(prune=0.5)),
    }
    for name, change in cases.items():
        assert tampered(stage1_out, tmp_path / name.replace(" ", "_"), change), name


# --- Stages 2 and 3 on made-up results -------------------------------------------------------

def report(seed: int, v: float, se: float, deals: int = 2000, aivat=True, unexplained=0):
    def res(agent, sign):
        r = {"agent": agent, "bb_per_100": sign * v * 1.3, "se": se * 1.4, "illegal_actions": 0}
        if aivat:
            r["aivat"] = {"bb_per_100": sign * v, "se": se, "unexplained_decisions": unexplained}
        return r
    return {"deals": deals, "config": {"seed": seed}, "timing": {"seconds": 3600.0},
            "results": [res("search", -1), res("search-b", 1)]}


def write(folder: Path, name: str, obj):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(json.dumps(obj))


def test_stage2_reads_n_g1_g2_and_g3(tmp_path):
    plan = json.loads((FOLDER / "phase9.json").read_text())
    out = tmp_path
    # A pilot sd of 100 a deal (se 100 / sqrt(2000)) gives the minimum, 8,000 deals: 4 chunks.
    write(out, "pilot.json", report(9601, 5.0, 100 / math.sqrt(2000)))
    for k in range(1, 5):
        write(out, f"match-{k:02d}.json", report(9610 + k, 4.0, 1.0))
        write(out, f"repeat-{k:02d}.json", report(9650 + k, 3.0, 1.0))
    for name in ("fcpa14", "b56_14"):
        for i in range(1, 11):
            write(out, f"compare-{name}-{i}.json", {"a_minus_b": -10.0, "se": 30.0})
            write(out, f"compare-fresh-{name}-{i}.json", {"a_minus_b": -5.0, "se": 30.0})
    for k in range(1, 5):
        write(out, f"blueprint-{k:02d}.json", report(9740 + k, 2.0, 1.0))
    write(out, "bench.json", {"flop": {"decisions": 9, "decision_ms_max": 900.0},
                              "turn": {"decisions": 5, "decision_ms_max": 70_000.0}, "river": {}})
    r = gate.stage2(str(out), plan, None)
    assert r["size"]["deals"] == 8000 and r["size"]["chunks"] == 4 and r["size"]["measure"] == "aivat"
    assert r["gate"]["decides"]["measure"] == "aivat" and r["gate"]["passes"]          # z = 4 / 0.5
    assert r["g2"]["passes"] and r["g3_lbr"]["passes"] and r["repeat"]["passes"]
    assert r["promotion"] and r["differences"] == []
    assert r["bounds"]["over"] == ["turn"]
    # The job read it otherwise: a difference.
    write(out, "gate.json", {"passes": False})
    assert gate.stage2(str(out), plan, None)["differences"]
    os.remove(out / "gate.json")
    # Unexplained AIVAT decisions: the plain figure decides.
    write(out, "match-02.json", report(9612, 4.0, 1.0, unexplained=3))
    assert gate.stage2(str(out), plan, None)["gate"]["decides"]["measure"] == "plain"
    # G1 fails at or below 0: the line stops; LBR winning more stops it too.
    for k in range(1, 5):
        write(out, f"match-{k:02d}.json", report(9610 + k, -1.0, 1.0))
    assert "stop" in gate.stage2(str(out), plan, None)["next"]
    for i in range(1, 11):
        write(out, f"compare-b56_14-{i}.json", {"a_minus_b": 30.0, "se": 30.0})
    r = gate.stage2(str(out), plan, None)
    assert not r["g2"]["passes"] and r["g2"]["lbr_wins_more"] and "LBR" in r["next"]
    # Chunks on the wrong seeds are reported.
    write(out, "match-03.json", report(9999, -1.0, 1.0))
    assert gate.stage2(str(out), plan, None)["differences"]


def test_stage3_is_the_no_worse_bar(tmp_path):
    plan = json.loads((FOLDER / "phase9.json").read_text())
    out = tmp_path
    write(out, "pilot.json", report(9801, 0.0, 40 / math.sqrt(2000)))      # N = 8,000
    (out / "o3.jsonl").write_text("".join(json.dumps({"r": 1.0 + 0.01 * (i % 3), "base": 1.0}) + "\n"
                                          for i in range(30)))
    write(out, "bench.json", {"turn": {"decisions": 3, "decision_ms_p95": 3000.0}})
    write(out, "bench-base.json", {"turn": {"decisions": 3, "decision_ms_p95": 13000.0}})
    for k in range(1, 5):
        write(out, f"match-{k:02d}.json", report(9810 + k, -0.5, 0.4))     # -0.5 - 2.5 x 0.2 = -1.0
        write(out, f"repeat-{k:02d}.json", report(9850 + k, -0.5, 0.4))
    for name in ("fcpa14", "b56_14"):
        for i in range(1, 11):
            write(out, f"compare-{name}-{i}.json", {"a_minus_b": 1.0, "se": 30.0})
            write(out, f"compare-fresh-{name}-{i}.json", {"a_minus_b": 1.0, "se": 30.0})
    r = gate.stage3(str(out), plan)
    # O3: R is worse at z far above 2.5 here, so it fails and the stage does not pass.
    assert not r["o3"]["passes"] and r["o4"]["passes"] and r["gate"]["passes"] and not r["passes"]
    (out / "o3.jsonl").write_text("".join(json.dumps({"r": 1.0 + 0.01 * ((i % 3) - 1), "base": 1.0}) + "\n"
                                          for i in range(30)))
    assert gate.stage3(str(out), plan)["passes"]
    for k in range(1, 5):
        write(out, f"match-{k:02d}.json", report(9810 + k, -1.6, 0.4))     # -1.6 - 0.5 = -2.1
    assert not gate.stage3(str(out), plan)["gate"]["passes"]
