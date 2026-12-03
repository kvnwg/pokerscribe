"""The miniature training smoke test (ROADMAP section 8: S1b's free check, its first half; S0-min,
the row "a miniature training smoke test before the first paid run").

    python tools/smoke_test.py run --spec SPEC --tables DIR --limp RULE --layout dense|index \
        --pruning none|JSON --out DIR [--until N] [--first N] [--threads T] ...
    python tools/smoke_test.py report --out DIR          # the report again from DIR's raw files

It trains a lab-bucket blueprint of the given tree for minutes through the trainer contract the
paid run uses (`blueprint --config trainer.json --checkpoint-dir D`, stages at each doubling) and
reports four readings:

1. **Convergence**: the stop rule's readings, the change of the average strategy at each
   doubling (`stages.jsonl`'s `change`; the rule stops at 0.08, Phase 8), with the factor from
   one doubling to the next. Lab scale: the full run's own readings come from its calibration.
2. **Peak memory against the memory model** (`blueprint size`): the resident memory at the end
   of each session against the process's base plus the model's arrays, and the peak (exports
   included) against the base plus the arrays, the strategy file and its weights.
3. **Checkpoint recovery**: two runs on one thread to the same end, one stopped by SIGTERM
   between two stages and resumed; their checkpoints, stage files (probabilities and header but
   for the training seconds) and change readings must be equal, bit for bit.
4. **The full run's cost**, projected from the measured speed: this tree's speed against Mark
   3's algorithm on the same tables and machine (`blueprint bench`, in the order reference,
   candidate, candidate, reference), applied to Mark 3's measured calibration (the stop rule
   met at 1,024M iterations after 3,725 s on 64 threads, `runs/phase8/results/calibration`),
   with the iterations to the stop scaled by the tree's information sets at k200 (central) or
   not at all (low). A hypothesis: S1b's calibration measures it.

The tree is an input, not a choice made here: the limp rule (`--limp`), the memory layout
(`--layout`) and the pruning mode (`--pruning`, Pluribus's settings as JSON, or any later mode's
object, passed to the spec's `training.pruning` as given) are required, and a base spec that
already sets any of them is refused. The second half of the free check, the comparison against
the current best, is not run here: the report lists it as a TODO with its inputs
(`docs/research/runs/s0/smoke/PREREG.md`).

Before anything trains, the lab tree's memory model is checked against the memory this machine
has free, so a tree that can't fit is refused with its figures instead of swapping.

Only the standard library. Everything the report says is recomputed by `report` from the raw
files in `--out` (the trainer's lines, the sampled memory, `size` and `bench`), so a report can be
checked again without training.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import os
import platform
import queue
import shutil
import signal
import subprocess
import sys
import threading
import time
from typing import Callable, Dict, List, Optional, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUEPRINT = os.path.join(ROOT, "engine", "target", "release", "blueprint")
MARK3_STAGES = os.path.join(ROOT, "docs", "research", "runs", "phase8", "results", "calibration",
                            "stages.jsonl")
REFERENCE_SPEC = os.path.join(ROOT, "docs", "research", "runs", "s0", "smoke", "reference_spec.json")

STOP_RULE = 0.08            # Phase 8's stop rule: the change between doublings at most this
MARK3 = {                   # Mark 3's calibration (runs/phase8/README.md, section 4, "Checkpoints")
    "stop_iterations": 1_024_000_000,
    "threads": 64,
    "menu": "six-lean", "players": 6, "stack_bb": 100, "buckets": 200, "layout": "index",
}
# Prices a machine-hour (Spot), with where they come from. The 128 GB machine's is Phase 8's
# measured rate (runs/phase8/README.md, section 6); the 512 GB one's ROADMAP section 2.5's.
MACHINES = [
    {"name": "c4a-highcpu-64 (128 GB)", "limit_gb": 120.0, "usd_per_hour": 1.5133},
    {"name": "c4a-highmem-64 (512 GB)", "limit_gb": 480.0, "usd_per_hour": 2.25},
]
MEMORY_SLACK = 1.10         # declared in PREREG.md: a reading passes at most 10% over the model
LIMPS = ("menu", "nobody", "small_blind", "everyone")
GB = 1e9


# ---------------------------------------------------------------------------------------------
# The spec


def compose_spec(base: dict, tables: str, limp: str, layout: str, pruning, threads: int) -> dict:
    """The tree the smoke test trains: `base` (a table spec with `players`) on the bucket tables
    `tables`, with who may limp, the memory layout and the pruning mode given. Each of the three
    is an input: a base that already sets one is refused, so nothing is chosen silently."""
    if "players" not in base:
        raise ValueError("the spec is not a table spec (no players)")
    training = base.get("training")
    if not isinstance(training, dict):
        raise ValueError("the spec has no training settings")
    baked = [k for k in ("limp",) if k in base] + [k for k in ("dense", "pruning") if k in training]
    if baked:
        raise ValueError(f"the base spec sets {', '.join(baked)}: give them as --limp, --layout "
                         "and --pruning instead, so the tree is the command's, not the file's")
    if limp not in LIMPS:
        raise ValueError(f"--limp: one of {', '.join(LIMPS)}")
    if layout not in ("dense", "index"):
        raise ValueError("--layout: dense or index")
    if pruning is not None and not isinstance(pruning, dict):
        raise ValueError("--pruning: none, or a JSON object (the spec's training.pruning)")
    spec = json.loads(json.dumps(base))
    spec["abstraction"] = os.path.abspath(tables)
    if limp != "menu":
        spec["limp"] = limp
    t = spec["training"]
    t["threads"] = threads
    t["pruning"] = pruning
    if layout == "dense":
        t["dense"] = {}
    return spec


def parse_pruning(text: str):
    """`none`, or a JSON object passed to the spec's `training.pruning` as it is."""
    if text.strip().lower() == "none":
        return None
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("--pruning: none, or a JSON object")
    return value


def layout_of(spec: dict) -> str:
    return "dense" if "dense" in spec.get("training", {}) else "index"


def limp_of(spec: dict) -> str:
    return spec.get("limp", "menu")


def buckets_of(tables: str) -> Optional[int]:
    """The bucket count the tables were built with (their build log), if it says."""
    path = os.path.join(tables, "build_log.jsonl")
    try:
        with open(path) as f:
            for line in f:
                d = json.loads(line)
                for where in (d.get("report") or {}, d):
                    if isinstance(where.get("buckets"), int):
                        return where["buckets"]
    except (OSError, ValueError):
        pass
    return None


# ---------------------------------------------------------------------------------------------
# Strategy files and checkpoints


def file_digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def strategy_digest(path: str) -> Tuple[dict, str]:
    """A strategy file's header without its training seconds (the one field that differs between
    two runs of the same training) and the sha256 of its probabilities. The format: 8 bytes of
    magic, the version and the header's length (4 bytes each), the header, the probabilities,
    an 8-byte checksum (`blueprint`'s `file.rs`)."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        start = f.read(16)
        if len(start) < 16 or start[:8] != b"PSBLUEP\n":
            raise ValueError(f"{path}: not a strategy file")
        n = int.from_bytes(start[12:16], "little")
        header = json.loads(f.read(n))
        left = size - 16 - n - 8
        h = hashlib.sha256()
        while left > 0:
            block = f.read(min(left, 1 << 22))
            if not block:
                raise ValueError(f"{path}: cut short")
            h.update(block)
            left -= len(block)
    header.pop("train_seconds", None)
    return header, h.hexdigest()


# ---------------------------------------------------------------------------------------------
# Running the trainer


def proc_memory(pid: int) -> Tuple[Optional[int], Optional[int]]:
    """The process's resident bytes now and at its peak (VmRSS, VmHWM), or None if gone."""
    rss = hwm = None
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    rss = int(line.split()[1]) * 1024
                elif line.startswith("VmHWM:"):
                    hwm = int(line.split()[1]) * 1024
    except OSError:
        pass
    return rss, hwm


def mem_available() -> Optional[int]:
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
    except OSError:
        pass
    return None


def run_trainer(binary: str, config: str, directory: str, out: str, *, resume: bool = False,
                stop_when: Optional[Callable[[dict], bool]] = None, stop_delay: float = 0.0,
                poll: float = 0.25, threads: Optional[int] = None) -> dict:
    """Runs the trainer contract once, every line it prints appended to `out` (with the time),
    its memory sampled every `poll` seconds. `stop_when(line)`, if given, sends one SIGTERM
    `stop_delay` seconds after the first line it accepts. Returns the exit code, the lines, the
    resident memory when the run started (its base, before training writes any array) and the
    largest sampled."""
    args = [binary, "--config", config, "--checkpoint-dir", directory] + (["--resume"] if resume else [])
    if threads is not None:
        args += ["--threads", str(threads)]
    p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    lines: "queue.Queue[Optional[str]]" = queue.Queue()

    def read():
        for line in p.stdout:
            lines.put(line)
        lines.put(None)

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    got: List[dict] = []
    base = None
    max_rss = 0
    signal_at = None
    signalled = False
    done = False
    with open(out, "a") as log:
        while not done:
            wait = poll if signal_at is None or signalled else max(0.0, min(poll, signal_at - time.time()))
            try:
                item = lines.get(timeout=wait)
            except queue.Empty:
                item = ""
            rss, _ = proc_memory(p.pid)
            if rss:
                max_rss = max(max_rss, rss)
            if item is None:
                done = True
            elif item:
                try:
                    d = json.loads(item)
                except ValueError:
                    d = {"unparsed": item.rstrip("\n")}
                d["_at"] = time.time()
                if d.get("event") in ("started", "resumed") and base is None:
                    base = rss
                got.append(d)
                log.write(json.dumps(d) + "\n")
                log.flush()
                if stop_when and signal_at is None and stop_when(d):
                    signal_at = time.time() + stop_delay
            if signal_at is not None and not signalled and time.time() >= signal_at and p.poll() is None:
                p.send_signal(signal.SIGTERM)
                signalled = True
    code = p.wait()
    err = p.stderr.read()
    result = {"exit": code, "lines": got, "base_rss": base, "max_sampled_rss": max_rss,
              "signalled": signalled, "stderr": err[-4000:]}
    with open(out, "a") as log:
        log.write(json.dumps({"_run": {k: v for k, v in result.items() if k != "lines"}}) + "\n")
    return result


def trainer_config(spec: dict, until: int, first: int, every_minutes: float) -> dict:
    return {"spec": spec, "until": until, "every_minutes": every_minutes,
            "strategies": {"first": first, "factor": 2}, "huge_pages": True}


def write_json(path: str, value) -> None:
    with open(path, "w") as f:
        json.dump(value, f, indent=1)
        f.write("\n")


def command_json(args: List[str]) -> dict:
    """A blueprint command that prints one JSON object (the last line it prints)."""
    out = subprocess.run(args, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}: exit {out.returncode}: {out.stderr.strip()[-2000:]}")
    last = [line for line in out.stdout.splitlines() if line.strip()][-1]
    return json.loads(last)


def size_args(binary: str, spec: dict, buckets: int) -> List[str]:
    args = [binary, "size", "--players", str(spec["players"]), "--stack", str(spec["stack_bb"]),
            "--menu", spec["menu"], "--buckets", str(buckets)]
    if "limp" in spec:
        args += ["--limp", spec["limp"]]
    return args


# ---------------------------------------------------------------------------------------------
# Readings (pure: computed from the raw files, so `report` can make them again)


def read_jsonl(path: str) -> List[dict]:
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def convergence(stages: List[dict], rule: float = STOP_RULE) -> dict:
    """The stop rule's readings: each stage's change from the one before, the factor from one
    doubling to the next, the first stage at or under the rule, and flags: a change that grows
    from one doubling to the next (the curve should fall), a stage with no reading after the
    first. A lab extrapolation of the doublings to the rule (from the last factor) is reported
    as that, never as the full run's."""
    rows = []
    previous = None
    for s in sorted(stages, key=lambda s: s["iterations"]):
        c = s.get("change")
        factor = c / previous if (c is not None and previous) else None
        rows.append({"iterations": s["iterations"], "change": c, "factor": factor,
                     "export_seconds": s.get("export_seconds"),
                     "peak_resident_gb": (s.get("peak_resident_bytes") or 0) / GB or None})
        if c is not None:
            previous = c
    flags = []
    for r in rows[1:]:
        if r["change"] is None:
            flags.append(f"no change reading at {r['iterations']:,}")
        elif r["factor"] is not None and r["factor"] > 1.0:
            flags.append(f"the change grew at {r['iterations']:,} (factor {r['factor']:.3f})")
    met = next((r["iterations"] for r in rows if r["change"] is not None and r["change"] <= rule), None)
    last = next((r for r in reversed(rows) if r["change"] is not None), None)
    extrapolated = None
    if met is None and last and last["factor"] and 0 < last["factor"] < 1:
        doublings = math.ceil(math.log(rule / last["change"]) / math.log(last["factor"]))
        extrapolated = {"doublings": doublings, "iterations": last["iterations"] * 2 ** doublings,
                        "basis": "the last factor held, at lab scale"}
    return {"rule": rule, "stages": rows, "met_at": met, "flags": flags,
            "lab_extrapolation": extrapolated}


def memory_model(size_line: dict, layout: str) -> dict:
    """The model's bytes for a run of the tree (`blueprint size`'s `memory_gb`): the arrays in
    training (dense: regrets, sums and records; the index: regrets and sums plus the index at
    its upper bound), and what an export adds (the file and its weights, 8 bytes a set)."""
    m = size_line["memory_gb"]
    arrays = m["dense"] if layout == "dense" else m["regrets_and_sums"] + m["index_fresh"][1]
    export = m["strategy_file"] + 8.0 * size_line["info_sets"] / GB
    return {"arrays_gb": arrays, "export_extra_gb": export,
            "checkpoint_gb": m["dense_checkpoint_file"] if layout == "dense" else m["checkpoint_file"]}


def memory_reading(base_rss: Optional[int], lines: List[dict], model: dict,
                   slack: float = MEMORY_SLACK) -> dict:
    """The training run's memory against the model: the resident memory at each session's end
    (after its save) against base plus arrays, and the process's peak (exports included)
    against base plus arrays plus what an export adds. Both pass at most `slack` times the
    model; the model is an upper bound (pages never written take no memory)."""
    base = (base_rss or 0) / GB
    sessions = [l["resident_bytes"] / GB for l in lines if "resident_bytes" in l and "event" not in l]
    peaks = [l["peak_resident_bytes"] / GB for l in lines if l.get("peak_resident_bytes")]
    training = max(sessions) if sessions else None
    peak = max(peaks) if peaks else None
    train_model = base + model["arrays_gb"]
    peak_model = train_model + model["export_extra_gb"]
    return {
        "base_gb": base,
        "training_gb": training, "training_model_gb": train_model,
        "training_share_of_model": training / train_model if training else None,
        "training_passes": training is not None and training <= slack * train_model,
        "peak_gb": peak, "peak_model_gb": peak_model,
        "peak_share_of_model": peak / peak_model if peak else None,
        "peak_passes": peak is not None and peak <= slack * peak_model,
        "slack": slack,
    }


def recovery_reading(a_dir: str, b_dir: str, a_run: dict, b_first: dict, b_second: dict,
                     stages: List[int]) -> dict:
    """Run A trained straight through; run B was stopped by SIGTERM (exit 75) and resumed. They
    must end in the same state: the same checkpoint bytes, the same stage files (probabilities,
    and the header but for the training seconds) and the same change readings."""
    problems = []
    stopped_at = next((l["iterations"] for l in b_first["lines"]
                       if l.get("event") == "saved on SIGTERM"), None)
    if b_first["exit"] != 75 or stopped_at is None:
        problems.append(f"run B was not stopped and saved (exit {b_first['exit']}): the recovery "
                        "was not exercised")
    elif stopped_at in stages:
        problems.append(f"run B stopped exactly at a stage ({stopped_at:,}), not between two")
    for name, r in (("A", a_run), ("B after the resume", b_second)):
        if r["exit"] != 0:
            problems.append(f"run {name} ended with exit {r['exit']}: {r['stderr'][-300:]}")
    resumed_at = next((l["iterations"] for l in b_second["lines"] if l.get("event") == "resumed"), None)
    if stopped_at is not None and resumed_at != stopped_at:
        problems.append(f"run B resumed at {resumed_at}, not where it was saved ({stopped_at})")
    same = {}
    ca, cb = os.path.join(a_dir, "checkpoint.ckpt"), os.path.join(b_dir, "checkpoint.ckpt")
    if os.path.exists(ca) and os.path.exists(cb):
        same["checkpoint"] = file_digest(ca) == file_digest(cb)
    else:
        same["checkpoint"] = False
        problems.append("a checkpoint is missing")
    for s in stages:
        name = f"strategy-{s}.bps"
        fa, fb = os.path.join(a_dir, name), os.path.join(b_dir, name)
        if not (os.path.exists(fa) and os.path.exists(fb)):
            same[name] = False
            problems.append(f"{name} is missing")
            continue
        same[name] = strategy_digest(fa) == strategy_digest(fb)
    changes = lambda d: {l["iterations"]: l.get("change") for l in read_jsonl(os.path.join(d, "stages.jsonl"))}
    same["changes"] = changes(a_dir) == changes(b_dir)
    for k, v in same.items():
        if not v:
            problems.append(f"{k} differs between the straight run and the resumed one")
    return {"stopped_at": stopped_at, "resumed_at": resumed_at, "same": same,
            "passes": not problems, "problems": problems}


def control_reading(a_dir: str, c_dir: str, c_run: dict) -> dict:
    """The negative control: a copy of run B's directory at the stop, resumed on two threads.
    Two threads don't repeat to the bit (the threads' order), so its checkpoint must differ from
    the straight run's; if it doesn't, the comparison above can't see a change and proves
    nothing."""
    ca, cc = os.path.join(a_dir, "checkpoint.ckpt"), os.path.join(c_dir, "checkpoint.ckpt")
    if c_run["exit"] != 0 or not os.path.exists(cc):
        return {"ran": False, "differs": None, "passes": False,
                "problems": [f"the control run ended with exit {c_run['exit']}"]}
    differs = file_digest(ca) != file_digest(cc)
    return {"ran": True, "differs": differs, "passes": differs,
            "problems": [] if differs else ["the control resumed on two threads equals the straight "
                                            "run: the comparison can't see a change"]}


def bench_speeds(lines: List[dict]) -> dict:
    """The bench in the order reference, candidate, candidate, reference: each side's mean speed
    and the candidate's speed as a share of the reference's."""
    by = {"reference": [], "candidate": []}
    for l in lines:
        by[l["_side"]].append(l["iterations_per_second"])
    ref = sum(by["reference"]) / len(by["reference"])
    cand = sum(by["candidate"]) / len(by["candidate"])
    return {"reference_it_s": ref, "candidate_it_s": cand, "ratio": cand / ref,
            "runs": {k: v for k, v in by.items()}}


def mark3_calibration(path: str = MARK3_STAGES) -> dict:
    """Mark 3's measured time to the stop stage: the training seconds behind the stage where the
    stop rule was first met."""
    for s in read_jsonl(path):
        if s.get("change") is not None and s["change"] <= STOP_RULE:
            return {"stop_iterations": s["iterations"], "train_seconds": s["train_seconds"],
                    "change": s["change"], "threads": MARK3["threads"], "source": os.path.relpath(path, ROOT)}
    raise ValueError(f"{path}: no stage meets the stop rule")


def choose_machine(need_gb: float) -> Optional[dict]:
    return next((m for m in MACHINES if need_gb <= m["limit_gb"]), None)


def projection(mark3: dict, speed_ratio: float, size_ratio: float, need_gb: float) -> dict:
    """The full run's cost, projected (a hypothesis; the calibration measures it). Mark 3's
    speed to its stop stage (iterations over training seconds, on 64 threads, k200) times this
    tree's measured speed as a share of Mark 3's algorithm on the same lab tables; the
    iterations to the stop are Mark 3's (low: as many as Mark 3 needed) or Mark 3's times the
    ratio of information sets at k200 (central: as the ROADMAP's size-scaled estimate). The
    machine is the cheapest whose limit holds the k200 model at an export's peak."""
    speed = mark3["stop_iterations"] / mark3["train_seconds"] * speed_ratio
    machine = choose_machine(need_gb)
    out = {"mark3_speed_it_s": mark3["stop_iterations"] / mark3["train_seconds"],
           "speed_ratio": speed_ratio, "projected_speed_it_s": speed,
           "size_ratio": size_ratio, "k200_need_gb": need_gb,
           "machine": machine["name"] if machine else None,
           "usd_per_hour": machine["usd_per_hour"] if machine else None,
           "threads": mark3["threads"], "cases": {}}
    for case, iterations in (("low", mark3["stop_iterations"]),
                             ("central", mark3["stop_iterations"] * size_ratio)):
        hours = iterations / speed / 3600
        out["cases"][case] = {
            "iterations": iterations, "hours": hours, "core_hours": hours * mark3["threads"],
            "usd": hours * machine["usd_per_hour"] if machine else None}
    out["not_counted"] = ("boot, the build and the tables (about 0.3 h in Phase 8), the export and "
                          "change measure at each doubling, checkpoint saves (12 bytes a slot in "
                          "the dense layout), the doubling curve's matches and the gate")
    return out


# ---------------------------------------------------------------------------------------------
# The report


def make_report(out: str) -> dict:
    """Every reading from the raw files in `out`."""
    meta = json.load(open(os.path.join(out, "meta.json")))
    spec = meta["spec"]
    sizes = {d["_name"]: d for d in read_jsonl(os.path.join(out, "size.jsonl"))}
    train_lines = [l for l in read_jsonl(os.path.join(out, "train", "trainer.jsonl")) if "_run" not in l]
    train_run = [l["_run"] for l in read_jsonl(os.path.join(out, "train", "trainer.jsonl")) if "_run" in l]
    stage_lines = read_jsonl(os.path.join(out, "train", "run", "stages.jsonl"))
    rep = {"meta": meta}
    rep["convergence"] = convergence(stage_lines)
    done = next((l for l in train_lines if l.get("event") == "done"), None)
    sessions = [l for l in train_lines if "iterations_per_second" in l and "event" not in l]
    rep["training"] = {
        "exit": train_run[-1]["exit"] if train_run else None,
        "iterations": done["iterations"] if done else None,
        "train_seconds": done["train_seconds"] if done else None,
        "speed_it_s": (done["iterations"] / done["train_seconds"]) if done and done["train_seconds"] else None,
        "sessions": len(sessions),
        "longest_save_seconds": max((l.get("save_seconds") or 0 for l in sessions), default=None),
        "threads": spec["training"]["threads"],
    }
    lab_model = memory_model(sizes["lab"], layout_of(spec))
    base = train_run[0]["base_rss"] if train_run else None
    rep["memory"] = memory_reading(base, train_lines + stage_lines, lab_model)
    rep["memory"]["lab_model"] = lab_model
    rep["memory"]["max_sampled_gb"] = (train_run[0]["max_sampled_rss"] / GB) if train_run else None
    k200 = memory_model(sizes["k200"], layout_of(spec))
    rep["memory"]["k200_model"] = k200
    rec_path = os.path.join(out, "recovery", "reading.json")
    rep["recovery"] = json.load(open(rec_path)) if os.path.exists(rec_path) else None
    bench = read_jsonl(os.path.join(out, "bench.jsonl"))
    if bench:
        speeds = bench_speeds(bench)
        rep["bench"] = speeds
        size_ratio = sizes["k200"]["info_sets"] / sizes["mark3_k200"]["info_sets"]
        need = k200["arrays_gb"] + k200["export_extra_gb"] + (rep["memory"]["base_gb"] or 0)
        rep["projection"] = projection(meta["mark3"], speeds["ratio"], size_ratio, need)
    flags = list(rep["convergence"]["flags"])
    if not rep["memory"]["training_passes"]:
        flags.append("training memory over the model")
    if not rep["memory"]["peak_passes"]:
        flags.append("peak memory over the model")
    if rep["recovery"] is not None and not rep["recovery"]["passes"]:
        flags.append("checkpoint recovery not exact")
    if rep["recovery"] is not None and rep["recovery"].get("control") and not rep["recovery"]["control"]["passes"]:
        flags.append("the recovery's negative control failed")
    if rep.get("projection") and rep["projection"]["machine"] is None:
        flags.append("no machine holds the k200 model")
    rep["flags"] = flags
    rep["comparison"] = COMPARISON_TODO
    return rep


COMPARISON_TODO = {
    "status": "TODO: not run (it depends on Kevin's limp choice and the pruning mode)",
    "what": "the free check's second half (ROADMAP section 8, S1b's row): the trained lab "
            "blueprint against the current best at lab scale",
    "inputs": [
        "this smoke test's lab blueprint (strategy.bps of the training run)",
        "the current best at lab scale: a lab six-lean with S1a's fixes at the same core-hours, "
        "and B0",
        "the seven tuning tables (TUNING_TABLES; never the held-out ones), paired",
        "LBR6-wide-T (never LBR6-wide-H)",
        "an arena among five B0, and an arena among five of the lab baseline",
        "off-tree shares and limp shares",
        "limps and the wider menu each left out at lab scale (leave-one-out, ROADMAP 2.9)",
        "seeds: the allocation s1b-free-check (docs/research/seeds.json)",
    ],
}


def fmt(x, digits=2):
    return "n/a" if x is None else f"{x:,.{digits}f}"


def report_md(rep: dict) -> str:
    m, c, mem = rep["meta"], rep["convergence"], rep["memory"]
    lines = [f"# Training smoke test: {m['label']}", "",
             f"{m['started']} to {m.get('finished', 'unfinished')}, commit {m['commit']}, on {m['machine']}. "
             f"`blueprint` sha256 {m['binary_sha256'][:12]}.", "",
             "## The tree", "",
             f"- {m['spec']['players']} players, {m['spec']['stack_bb']} big blinds, menu "
             f"`{m['spec']['menu']}`, limps `{limp_of(m['spec'])}`, layout `{layout_of(m['spec'])}`, "
             f"pruning `{json.dumps(m['spec']['training'].get('pruning'))}`.",
             f"- Tables `{m['tables']}` ({m['buckets']} buckets), {m['spec']['training']['threads']} "
             f"threads, training to {m['until']:,} with stages from {m['first']:,} at each doubling.", "",
             "## 1. Convergence (the stop rule's readings, lab scale)", "",
             "| Stage | Change | Factor | Export (s) | Peak so far (GB) |", "| ---: | ---: | ---: | ---: | ---: |"]
    for r in c["stages"]:
        lines.append(f"| {r['iterations']:,} | {fmt(r['change'], 4)} | {fmt(r['factor'], 3)} | "
                     f"{fmt(r['export_seconds'], 1)} | {fmt(r['peak_resident_gb'])} |")
    lines += ["", f"The stop rule ({c['rule']}) is " + (f"met at {c['met_at']:,}." if c["met_at"]
              else "not met in this run.")]
    if c["lab_extrapolation"]:
        e = c["lab_extrapolation"]
        lines.append(f"Lab extrapolation, not the full run's: {e['doublings']} more doublings "
                     f"(about {e['iterations']:,} iterations) if the last factor held.")
    t = rep["training"]
    lines += ["", f"Training: {fmt(t['iterations'], 0)} iterations in {fmt(t['train_seconds'], 0)} s "
              f"({fmt(t['speed_it_s'], 0)} a second on {t['threads']} threads, saves included as the "
              f"trainer counts them), {t['sessions']} sessions, the longest save {fmt(t['longest_save_seconds'], 1)} s.",
              "", "## 2. Memory against the model", "",
              "| | Measured (GB) | Model (GB) | Share | Passes (at most 1.10) |", "| --- | ---: | ---: | ---: | --- |",
              f"| Base (the process when training starts) | {fmt(mem['base_gb'])} | | | |",
              f"| Resident at a session's end | {fmt(mem['training_gb'])} | {fmt(mem['training_model_gb'])} | "
              f"{fmt(mem['training_share_of_model'])} | {'yes' if mem['training_passes'] else 'no'} |",
              f"| Peak, exports included | {fmt(mem['peak_gb'])} | {fmt(mem['peak_model_gb'])} | "
              f"{fmt(mem['peak_share_of_model'])} | {'yes' if mem['peak_passes'] else 'no'} |", "",
              f"The model at k200 for this tree: arrays {fmt(mem['k200_model']['arrays_gb'])} GB, an "
              f"export adds {fmt(mem['k200_model']['export_extra_gb'])} GB, a checkpoint "
              f"{fmt(mem['k200_model']['checkpoint_gb'])} GB.", ""]
    r = rep["recovery"]
    lines += ["## 3. Checkpoint recovery (one thread)", ""]
    if r is None:
        lines.append("Not run.")
    else:
        lines.append(f"Stopped by SIGTERM at {fmt(r['stopped_at'], 0)} iterations, resumed at "
                     f"{fmt(r['resumed_at'], 0)}, to {m['recovery_until']:,}. "
                     + ("**Exact**: " if r["passes"] else "**Not exact**: ")
                     + ", ".join(f"{k} {'equal' if v else 'differs'}" for k, v in r["same"].items()) + ".")
        for p in r["problems"]:
            lines.append(f"- {p}")
        ctl = r.get("control")
        if ctl:
            lines.append("")
            lines.append("Negative control (a copy of the stopped run resumed on two threads, which don't "
                         "repeat to the bit): its checkpoint "
                         + ("differs from the straight run's, as it must." if ctl["differs"]
                            else "does not differ: the comparison can't see a change.")
                         + "".join(f" {p}" for p in ctl["problems"] if ctl["differs"] is None))
    lines += ["", "## 4. The full run's cost, projected (a hypothesis)", ""]
    p = rep.get("projection")
    if not p:
        lines.append("Not run (no bench).")
    else:
        b = rep["bench"]
        lines += [f"- Measured here: this tree {fmt(b['candidate_it_s'], 0)} iterations a second "
                  f"against Mark 3's algorithm on the same tables {fmt(b['reference_it_s'], 0)} "
                  f"(`bench`, reference, candidate, candidate, reference): {fmt(b['ratio'], 3)} times.",
                  f"- Mark 3 to its stop stage: {fmt(p['mark3_speed_it_s'], 0)} a second on "
                  f"{p['threads']} threads at k200 (`{m['mark3']['source']}`), so this tree "
                  f"{fmt(p['projected_speed_it_s'], 0)}.",
                  f"- Information sets at k200 against `six-lean`'s: {fmt(p['size_ratio'], 2)} times. "
                  f"Memory at an export's peak at k200: {fmt(p['k200_need_gb'])} GB, so "
                  f"{p['machine'] or 'no machine'}" + (f" at ${p['usd_per_hour']} an hour." if p['machine'] else "."),
                  "", "| Case | Iterations to the stop | Hours | Core-hours | Cost |", "| --- | ---: | ---: | ---: | ---: |"]
        for case, v in p["cases"].items():
            lines.append(f"| {case} | {v['iterations']:,.0f} | {fmt(v['hours'])} | {fmt(v['core_hours'], 0)} | "
                         f"{'$' + fmt(v['usd']) if v['usd'] is not None else 'n/a'} |")
        lines += ["", f"Not counted: {p['not_counted']}."]
    lines += ["", "## 5. Against the current best: TODO", "", rep["comparison"]["status"] + ".", ""]
    lines += [f"- {i}" for i in rep["comparison"]["inputs"]]
    lines += ["", "## Flags", ""] + ([f"- {f}" for f in rep["flags"]] or ["None."])
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------
# The command


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def run(a) -> int:
    base = json.load(open(a.spec))
    spec = compose_spec(base, a.tables, a.limp, a.layout, parse_pruning(a.pruning), a.threads)
    reference = json.load(open(a.reference_spec))
    reference["abstraction"] = spec["abstraction"]
    reference["training"]["threads"] = a.threads
    buckets = a.buckets or buckets_of(a.tables)
    if not buckets:
        raise SystemExit("--buckets: the tables' build log doesn't say how many buckets they have")
    os.makedirs(a.out, exist_ok=True)
    if os.listdir(a.out):
        raise SystemExit(f"{a.out} is not empty: a smoke test writes into an empty directory")
    binary = os.path.abspath(a.binary)
    say = lambda text: print(text, flush=True)

    # The memory model first: a tree that can't fit is refused before it trains.
    sizes = []
    for name, s, k in (("lab", spec, buckets), ("k200", spec, 200), ("mark3_k200", reference, 200)):
        line = command_json(size_args(binary, s, k))
        line["_name"] = name
        sizes.append(line)
    with open(os.path.join(a.out, "size.jsonl"), "w") as f:
        for line in sizes:
            f.write(json.dumps(line) + "\n")
    lab = memory_model(sizes[0], layout_of(spec))
    need = (lab["arrays_gb"] + lab["export_extra_gb"]) * GB
    free = mem_available()
    if free is not None and need * MEMORY_SLACK > free and not a.force_memory:
        raise SystemExit(f"the lab tree needs up to {need / GB:.2f} GB at an export's peak by the "
                         f"model (with {MEMORY_SLACK:.2f} slack), and this machine has "
                         f"{free / GB:.2f} GB available: fewer buckets, the other layout, or a "
                         "bigger machine (--force-memory to try anyway)")

    meta = {"label": a.label, "spec": spec, "reference_spec": reference, "tables": a.tables,
            "buckets": buckets, "until": a.until, "first": a.first, "recovery_until": a.recovery_until,
            "commit": git_commit(), "binary_sha256": file_digest(binary),
            "machine": f"{os.cpu_count()} cores, {platform.machine()}, "
                       f"{(os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')) / GB:.1f} GB",
            "mark3": mark3_calibration(a.mark3_stages),
            "started": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
    write_json(os.path.join(a.out, "meta.json"), meta)

    # 1 and 2: the training run, its stages and its memory.
    say(f"training {a.until:,} iterations on {a.threads} threads")
    train_dir = os.path.join(a.out, "train")
    os.makedirs(train_dir)
    cfg = os.path.join(train_dir, "trainer.json")
    write_json(cfg, trainer_config(spec, a.until, a.first, a.every_minutes))
    t = run_trainer(binary, cfg, os.path.join(train_dir, "run"), os.path.join(train_dir, "trainer.jsonl"))
    if t["exit"] != 0:
        raise SystemExit(f"the training run failed (exit {t['exit']}): {t['stderr'][-1000:]}")

    # 3: checkpoint recovery on one thread.
    if a.recovery_until:
        say(f"recovery: two runs on one thread to {a.recovery_until:,}, one stopped and resumed")
        rdir = os.path.join(a.out, "recovery")
        os.makedirs(rdir)
        one = json.loads(json.dumps(spec))
        one["training"]["threads"] = 1
        first = max(1, a.recovery_until // 4)
        rcfg = os.path.join(rdir, "trainer.json")
        write_json(rcfg, trainer_config(one, a.recovery_until, first, a.every_minutes))
        stages = []
        s = first
        while s < a.recovery_until:
            stages.append(s)
            s *= 2
        stages.append(a.recovery_until)
        ra = run_trainer(binary, rcfg, os.path.join(rdir, "a"), os.path.join(rdir, "a.jsonl"))
        stop = lambda d: d.get("event") == "stage" and d.get("iterations") == first
        rb1 = run_trainer(binary, rcfg, os.path.join(rdir, "b"), os.path.join(rdir, "b.jsonl"),
                          stop_when=stop, stop_delay=a.stop_delay)
        control_dir = None
        if rb1["exit"] == 75 and a.recovery_control:
            # The control starts from run B's state at the stop (a copy, before B resumes).
            control_dir = os.path.join(rdir, "c")
            shutil.copytree(os.path.join(rdir, "b"), control_dir)
        rb2 = (run_trainer(binary, rcfg, os.path.join(rdir, "b"), os.path.join(rdir, "b.jsonl"), resume=True)
               if rb1["exit"] == 75 else {"exit": None, "lines": [], "stderr": "not resumed: not stopped"})
        reading = recovery_reading(os.path.join(rdir, "a"), os.path.join(rdir, "b"), ra, rb1, rb2, stages)
        if control_dir is not None:
            rc = run_trainer(binary, rcfg, control_dir, os.path.join(rdir, "c.jsonl"), resume=True, threads=2)
            reading["control"] = control_reading(os.path.join(rdir, "a"), control_dir, rc)
        write_json(os.path.join(rdir, "reading.json"), reading)

    # 4: the speed against Mark 3's algorithm, for the projection.
    if a.bench_seconds:
        say("bench: reference, candidate, candidate, reference")
        bdir = os.path.join(a.out, "bench")
        os.makedirs(bdir)
        paths = {}
        for side, s in (("reference", reference), ("candidate", spec)):
            paths[side] = os.path.join(bdir, f"{side}.json")
            write_json(paths[side], s)
        with open(os.path.join(a.out, "bench.jsonl"), "w") as f:
            for side in ("reference", "candidate", "candidate", "reference"):
                line = command_json([binary, "bench", "--spec", paths[side], "--seconds", str(a.bench_seconds),
                                     "--warmup", str(a.bench_warmup), "--threads", str(a.threads)])
                line["_side"] = side
                f.write(json.dumps(line) + "\n")

    meta["finished"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    write_json(os.path.join(a.out, "meta.json"), meta)
    rep = make_report(a.out)
    write_json(os.path.join(a.out, "report.json"), rep)
    with open(os.path.join(a.out, "report.md"), "w") as f:
        f.write(report_md(rep))
    say(report_md(rep))
    return 0 if not rep["flags"] else 1


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="train, stop and resume, bench, and report")
    r.add_argument("--spec", required=True, help="a table spec without limp, dense or pruning")
    r.add_argument("--tables", required=True, help="the lab bucket tables (abstraction-build)")
    r.add_argument("--limp", required=True, choices=LIMPS, help="who may limp ('menu': the menu's own rule)")
    r.add_argument("--layout", required=True, choices=("dense", "index"))
    r.add_argument("--pruning", required=True, help="none, or the spec's training.pruning as JSON")
    r.add_argument("--out", required=True, help="an empty directory for the raw files and the report")
    r.add_argument("--label", default="smoke test")
    r.add_argument("--buckets", type=int, default=None, help="the tables' bucket count (else their build log's)")
    r.add_argument("--threads", type=int, default=4)
    r.add_argument("--until", type=int, default=16_000_000)
    r.add_argument("--first", type=int, default=1_000_000, help="the first stage; then each doubling")
    r.add_argument("--every-minutes", type=float, default=10.0)
    r.add_argument("--recovery-until", type=int, default=2_000_000, help="0 to leave the recovery out")
    r.add_argument("--no-recovery-control", dest="recovery_control", action="store_false",
                   help="leave out the negative control (a copy of the stopped run resumed on two threads)")
    r.add_argument("--stop-delay", type=float, default=5.0,
                   help="seconds after run B's first stage before its SIGTERM")
    r.add_argument("--bench-seconds", type=float, default=60.0, help="0 to leave the bench out")
    r.add_argument("--bench-warmup", type=float, default=20.0)
    r.add_argument("--reference-spec", default=REFERENCE_SPEC,
                   help="Mark 3's algorithm at lab scale, for the speed ratio")
    r.add_argument("--mark3-stages", default=MARK3_STAGES)
    r.add_argument("--binary", default=BLUEPRINT)
    r.add_argument("--force-memory", action="store_true")
    p = sub.add_parser("report", help="the report again from a run's raw files")
    p.add_argument("--out", required=True)
    return ap


def main(argv=None) -> int:
    a = parser().parse_args(argv)
    if a.command == "run":
        try:
            return run(a)
        except ValueError as e:
            raise SystemExit(str(e))
    rep = make_report(a.out)
    write_json(os.path.join(a.out, "report.json"), rep)
    with open(os.path.join(a.out, "report.md"), "w") as f:
        f.write(report_md(rep))
    print(report_md(rep))
    return 0 if not rep["flags"] else 1


if __name__ == "__main__":
    sys.exit(main())
