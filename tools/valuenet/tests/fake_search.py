"""A stand-in for the engine's ``search`` in the Stage 1 job's tests (``test_job.py``): the four
commands Stage 1 runs, on small synthetic data, as ``python fake_search.py CMD ARGS``.

- ``valuedata`` writes the data job's files in units, as the real one does (its checkpoint
  first, then harvest chunks, the states, shards of examples, the tables' values for O1, the
  manifest), keeping a unit whose files are there. A SIGTERM between units exits 75 (saved).
- ``netdata``, ``netvalues`` and ``o1`` write what ``test_gate.Stub`` writes. A SIGTERM ends
  them at once, as it does the real ones.

``FAKE_SEARCH_CALLS``: a file getting one JSON line a call and one a unit (``{"unit": name,
"kept": bool}``). ``FAKE_SEARCH_HOLD=CMD`` or ``valuedata:UNIT``: that command (or the data job
before that unit) touches ``FAKE_SEARCH_READY`` and waits for a SIGTERM.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import signal
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
STOP = []


def note(**line):
    path = os.environ.get("FAKE_SEARCH_CALLS")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")


def hold(name: str):
    if os.environ.get("FAKE_SEARCH_HOLD") != name:
        return
    Path(os.environ["FAKE_SEARCH_READY"]).touch()
    for _ in range(6000):
        if STOP:
            return
        time.sleep(0.01)
    raise SystemExit(f"held at {name} for a minute without a SIGTERM")


def whole(path: Path, data: bytes):
    tmp = path.with_name("." + path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def valuedata(a: dict) -> int:
    signal.signal(signal.SIGTERM, lambda *_: STOP.append(1))
    config = json.loads(Path(a["--config"]).read_text())
    work = Path(a["--work"])
    ckpt = work / "valuedata.ckpt"
    resumed = ckpt.exists()
    note(event="resumed" if resumed else "started",
         parts=sorted(p.name for p in work.glob("part-*.leafpart")))
    if not resumed:
        whole(ckpt, json.dumps({"fingerprint": hashlib.sha256(json.dumps(config).encode()).hexdigest()[:16]}).encode())
    seed = next(h["seed"] for h in config["harvest"] if h["set"] == "train")
    random_seed = next(r["seed"] for r in config["random"] if r.get("solve") is False)
    units = [
        ("harvest", [f"harvest-train-{seed}-000.pbs", f"harvest-train-{seed}-000.json"]),
        ("pbs", ["pool-train.pbs", "pbs-train.pbs", "pbs.json", f"random-train-{random_seed}-000.pbs"]),
        ("shard-00000", ["shard-00000.vex", "shard-00000.json"]),
        ("shard-00001", ["shard-00001.vex", "shard-00001.json"]),
        ("tables", ["tables-test.tab"]),
        ("noise", ["noise-00000.vex", "noise-00000.json"]),
    ]
    for unit, files in units:
        if all((work / f).exists() for f in files):
            note(unit=unit, kept=True)
            continue
        hold(f"valuedata:{unit}")
        if STOP:
            print(json.dumps({"event": "saved on SIGTERM", "step": unit}), file=sys.stderr, flush=True)
            return 75
        for f in files:
            whole(work / f, json.dumps({"unit": unit, "file": f}).encode() if f.endswith(".json")
                  else f"{unit} {f}".encode())
        note(unit=unit, kept=False)
        print(json.dumps({"step": unit, "files": files}), file=sys.stderr, flush=True)
    manifest = {"files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sorted(work.iterdir()) if p.is_file() and not p.name.startswith(".")
                          and p.suffix in (".pbs", ".vex", ".tab", ".json") and p.name != "data.json"}}
    whole(work / "manifest.json", json.dumps(manifest).encode())
    print(json.dumps({"event": "done"}), file=sys.stderr, flush=True)
    print(json.dumps({"examples": 2}))
    return 0


def gate_module():
    """docs/research/runs/phase9/gate.py, for the network headers and O1's reading."""
    spec = importlib.util.spec_from_file_location("phase9_gate", REPO / "docs" / "research" / "runs"
                                                  / "phase9" / "gate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(rows, folder: Path, name: str):
    import numpy as np
    folder.mkdir(parents=True, exist_ok=True)
    for s, a in zip(("x", "y", "m", "meta"), (rows.x, rows.y, rows.m, rows.meta)):
        np.save(folder / f"{name}-{s}.npy", a)


def arrays_command(cmd: str, a: dict, work: Path):
    """``netdata``, ``netvalues`` or ``o1`` (``a``: the arguments by flag) on synthetic arrays:
    T's from a fixed small teacher, F's from another; O1's errors made up, F ahead of lane 0."""
    import numpy as np
    from tools.valuenet.tests.test_valuenet import synthetic
    gate = gate_module()
    out = Path(a["--out"])
    if cmd == "netdata":
        save(synthetic(600, 1), out, "t-train")
        save(synthetic(80, 2), out, "t-test")
        save(synthetic(10, 2), out, "t-noise")
        sha = gate.sha256_file(work / "manifest.json")
        (out / "t.json").write_text(json.dumps({"kind": "turn", "data_sha256": sha, "prune": 0.001,
                                                "rows": {"train": 600, "test": 80, "noise": 10}}))
    elif cmd == "netvalues":
        save(synthetic(700, 3, teacher_seed=12), out, "f-train")
        (out / "f-train.json").write_text(json.dumps({"net": gate.net_header(a["--net"]),
                                                      "prune": float(a["--prune"]), "rows": 700,
                                                      "best_response": a["--best-response"] == "on",
                                                      "states": a["--states"].split(",")}))
    elif cmd == "o1":
        out.mkdir(parents=True, exist_ok=True)
        rng = np.random.default_rng(4)
        lines = [{"index": i, "f": float(0.010 + 0.002 * rng.random()),
                  "lanes": [float(0.013 + 0.002 * rng.random()) for _ in range(16)]} for i in range(40)]
        for x in lines:
            x["best_lane"] = min(x["lanes"])
        (out / "o1.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))
        summary = gate.o1_reading(lines, -2.5)
        summary.update({"net": gate.net_header(a["--net"]),
                        "data_sha256": json.loads((work / "arrays" / "t.json").read_text())["data_sha256"]})
        (out / "o1.json").write_text(json.dumps(summary))
    else:
        raise ValueError(f"fake search: no command {cmd}")


def main(argv: list[str]) -> int:
    cmd, args = argv[0], argv[1:]
    a = dict(zip(args[::2], args[1::2]))
    note(cmd=cmd, args=args)
    if cmd == "valuedata":
        return valuedata(a)
    hold(cmd)
    arrays_command(cmd, a, Path(a["--work"]) if "--work" in a else Path(a["--out"]).parent)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
