"""The Phase 8 gate, part 1, on a tools/cloud machine (``docs/research/runs/phase8/``: README,
section 4, "The gate", and LAUNCH_GATE1.md): the AIVAT check, G1, G2 and G3 with their
repeats, on the six-lean-1 run's stage files, under the tools/cloud trainer contract::

    python3 -m tools.phase8_gate.job --config F --checkpoint-dir D [--resume] [--engine BIN]

Part 1 alone decides nothing: the gate passes, and the 1,024M file is promoted, only if part 1
and part 2 (G4: the last checkpoint against B0 in the arena and on the held-out tables, a later
job) both pass.

The engine is the ``blueprint`` binary (``--engine``, else PSCLOUD_ENGINE_BIN, which tools/cloud
sets when TRAINER_PYTHON_MODULE names this module). The config (``gate.json``) holds what was
pre-registered: the gate's files, seeds, deals and sizes, and where the calibration's results
are on the machine (TRAINER_FILES puts the repo's copies there). Before anything is measured
the job derives from those results, by the pre-registered rules, what the config states, and
refuses (exit 2) on any difference:

- the stop stage, from the change curve in ``stages.jsonl`` (the first stage with a change of
  at most 0.08), and the gate's files from it: every second stage from the first, 4 times
  apart, then the stop stage (16M, 64M, 256M and 1,024M; the last is the certified file);
- the deals N of G1 and G2, from the calibration's sizing match, which must be the
  pre-registered one (64M among five 16M, 4,000 deals, seed 8001): on AIVAT and on the plain
  figure;
- G3's hands a seat H, from the calibration's one-seat BR6 SE at 1M hands.

Each gate file must be in D (REUSE_ARTIFACTS puts them there from the six-lean-1 run) with the
size its stage line gives; its sha256 goes in ``gate-plan.json`` at the first start and is
checked at every start after (a new machine downloads the files again). Then the steps, in
order, each with its result in D:

1. ``gate-aivat-identical.json`` and ``gate-aivat-agreement.json``, the AIVAT check.
   Identical: the 64M file against five of itself, 20,000 deals, seed 8601; passes if the
   AIVAT figure is within 2 SE of 0. Agreement: the 256M file among five of the 64M, 50,000
   deals, seed 8651; passes if AIVAT minus the plain figure, deal by deal, is within 2 SE of 0.
   Both pass: the gate reads AIVAT (N 46,000); either fails: the plain figure (N 96,000).
   ``gate-aivat.json``.
2. ``gate-g1.json`` and ``gate-g1-repeat.json``: the last file among five of the first, N
   deals, seeds 8101 and 8151; each passes at z >= 2.5.
3. ``gate-g2-<newer>.json`` and ``gate-g2-repeat-<newer>.json``: every pair of consecutive gate
   files, the newer among five of the older, N deals, seeds 8101 and 8151; a pair fails at
   z <= -2.5.
4. ``gate-reversed.json``: the first among five of the last, N deals, seed 8101 (reported).
5. ``gate-g3-<file>-t<seed>-seat<K>.json``: BR6, ``respond --seat K`` for 600 s against the
   file on training seed 1 (2 for the repeat), then ``respond-value --seat K``, H hands, seed
   8401 + K (8451 + K). Six seats a file: the first and the last file, both again for the
   repeat, then the middle one (256M, reported), so the judged runs come first. BR6's win
   against a file is the mean of its six seats, with SE sqrt(SE_0^2 + ... + SE_5^2) / 6; G3
   passes if the win against the first minus the win against the last is at least
   2.5 sqrt(SE_first^2 + SE_last^2), in the run and in the repeat. A response (5.9 GB) is
   scratch, deleted once measured.
6. ``gate-summary.json`` and ``gate-summary.md``: every figure and each condition's state.
   Rewritten after every step (``complete`` false, what isn't measured yet "pending"), so a run
   the cap stops still says what it measured; complete at the end, when the job exits 0 and
   tools/cloud marks the run done.

A result is written whole and never measured again, here or on a new machine (ARTIFACT_PATTERNS
has ``gate-*``): a result that misses is not run again with more deals or other seeds.
``gate-job.json`` holds the fingerprint of the config and the three calibration results; another
is refused. On SIGTERM (a preemption, a stop, the cap) the command running is killed (its
result isn't written, and the scratch folder ``D/gate/`` is removed) and the job exits 75; the
restart runs only what is left. Each command's peak memory goes in ``gate-peaks.json``. After
every step a progress line (``iterations``: the steps done, of ``target_iterations``) goes to
stdout, for ``watch``.

Only the standard library is used: this runs on the cloud machine as it is.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import signal
import sys
import time
from typing import Dict, List, Optional, Sequence

from tools.calibration.job import (EXIT_STOPPED, Failed, Runner, Stopped, change_curve,
                                   engine_binary, match_reading, read_json, stage_name,
                                   write_json, write_text)

FORMAT = "phase8-gate1/1"
SCRATCH = "gate"
PREFIX = "gate-"
JOB = PREFIX + "job.json"
PLAN = PREFIX + "plan.json"
PEAKS = PREFIX + "peaks.json"
IDENTICAL = PREFIX + "aivat-identical.json"
AGREEMENT = PREFIX + "aivat-agreement.json"
AIVAT = PREFIX + "aivat.json"
G1 = PREFIX + "g1.json"
G1_REPEAT = PREFIX + "g1-repeat.json"
REVERSED = PREFIX + "reversed.json"
SUMMARY = PREFIX + "summary.json"
SUMMARY_MD = PREFIX + "summary.md"
M = 1_000_000
GB = 1e9
PLAYERS = 6
INPUTS = ("stages", "sizing", "br6")
DECIDES = ("Part 1 alone decides nothing: the gate passes, and the certified file is promoted, "
           "only if part 1 and part 2 (G4, B0 in the arena and on the held-out tables) both "
           "pass.")


class Refused(Exception):
    """The inputs don't give what the config states, or a gate file isn't the one measured
    before: the job exits 2."""


# --- names ---------------------------------------------------------------------------------------

def short(its: int) -> str:
    """A stage in result names and steps: 16M, 1024M."""
    return f"{its // M}M" if its % M == 0 else str(its)


def words(its: int) -> str:
    """A stage in the summary: 16M, 1,024M."""
    return f"{its // M:,}M" if its % M == 0 else f"{its:,}"


def g2_name(newer: int, repeat: bool) -> str:
    return f"{PREFIX}g2-{'repeat-' if repeat else ''}{short(newer)}.json"


def g3_name(its: int, train_seed: int, seat: int) -> str:
    return f"{PREFIX}g3-{short(its)}-t{train_seed}-seat{seat}.json"


# --- the plan, from the calibration's results (pure) ---------------------------------------------

def parse_lines(text: str) -> List[dict]:
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            if isinstance(obj, dict):
                out.append(obj)
    return out


def gate_files(stages: Sequence[dict], stop_change: float, first: int, every: int) -> dict:
    """The stop stage (the first with a change of at most ``stop_change``) and the gate's files:
    ``first``, then ``every`` times apart while below the stop stage, then the stop stage."""
    curve = change_curve(stages, stop_change)
    stop = curve["stop_rule_stops_at"]
    if stop is None:
        raise Refused(f"the stop rule (a change of at most {stop_change}) doesn't say stop in "
                      f"stages.jsonl")
    files, at = [], int(first)
    while at < stop:
        files.append(at)
        at *= int(every)
    files.append(stop)
    have = {r["iterations"] for r in curve["stages"]}
    missing = [words(f) for f in files if f not in have]
    if missing:
        raise Refused(f"stages.jsonl has no stage {', '.join(missing)}")
    if len(files) < 2:
        raise Refused(f"the stop rule stops at {words(stop)}, the first stage: no gate to run")
    return {"stop_stage": stop, "files": files,
            "change": [{"iterations": r["iterations"], "change": r["change"]}
                       for r in curve["stages"]]}


def sizing_deals(result: dict, s: dict) -> dict:
    """G1's N on AIVAT and on the plain figure, from the calibration's sizing match, which must
    be the one ``s`` pre-registers (its files, deals, seed, the default lineup, duplicate)."""
    line = result["line"]
    config = line["report"]["config"]
    want = {"deals": s["deals"], "seed": s["seed"], "lineup": [1] + [0] * (PLAYERS - 1),
            "duplicate": True}
    for key, value in want.items():
        if config.get(key) != value:
            raise Refused(f"the sizing match has {key} {config.get(key)!r}, the plan {value!r}")
    names = [os.path.basename(p) for p in line["strategies"]]
    if names != [stage_name(s["against"]), stage_name(s["file"])]:
        raise Refused(f"the sizing match is {names}, the plan "
                      f"{[stage_name(s['against']), stage_name(s['file'])]}")
    r = match_reading(line, s)
    if "aivat" not in r:
        raise Refused("the sizing match has no AIVAT figure")
    return {"aivat": r["aivat"]["gate_deals"], "main": r["main"]["gate_deals"],
            "sd_per_deal": {"aivat": r["aivat"]["sd_per_deal"],
                            "main": r["main"]["sd_per_deal"]},
            "deals_needed": {"aivat": r["aivat"]["deals_needed"],
                             "main": r["main"]["deals_needed"]}}


def hands_a_seat(se_at: float, at: int, target_se: float, round_to: int) -> int:
    """G3's H: ``at`` hands, or, if the SE measured at ``at`` hands is over ``target_se``, the
    hands that bring it to ``target_se``, rounded up to ``round_to``."""
    if se_at <= target_se:
        return int(at)
    need = at * (se_at / target_se) ** 2
    return int(math.ceil(need / round_to)) * int(round_to)


def br6_hands(result: dict, g3: dict) -> dict:
    """G3's H from the calibration's one-seat BR6 (which must have trained as G3 does and been
    measured at the rule's hands)."""
    rule = g3["hands_rule"]
    value = (result.get("value") or {}).get("value") or {}
    if value.get("hands") != rule["at"]:
        raise Refused(f"the calibration's BR6 was measured at {value.get('hands')} hands, the "
                      f"rule's {rule['at']}")
    if result.get("seconds") != g3["seconds"]:
        raise Refused(f"the calibration's BR6 trained {result.get('seconds')} s, G3 "
                      f"{g3['seconds']} s")
    se = float(result["value_se"])
    return {"hands": hands_a_seat(se, int(rule["at"]), float(rule["target_se"]),
                                  int(rule["round_to"])),
            "calibration_se": se, "calibration_seat": result.get("seat"),
            "calibration_file": os.path.basename((result.get("respond") or {})
                                                 .get("strategy") or "")}


def derive_plan(cfg: dict, stages: Sequence[dict], sizing: dict, br6: dict) -> dict:
    """What the pre-registered rules give from the calibration's results; Refused if it isn't
    what ``cfg`` states."""
    if cfg.get("format") != FORMAT:
        raise Refused(f"config format {cfg.get('format')!r}, not {FORMAT!r}")
    c = cfg["checkpoints"]
    got = gate_files(stages, float(c["stop_change"]), int(c["first"]), int(c["every"]))
    files = got["files"]
    if files != list(c["files"]):
        raise Refused(f"the rules give the gate files {[words(f) for f in files]}, the config "
                      f"{[words(f) for f in c['files']]}")
    if c["certified"] != files[-1]:
        raise Refused(f"the certified file is the last gate file, {words(files[-1])}, not "
                      f"{words(c['certified'])}")
    if c["middle"] not in files[1:-1]:
        raise Refused(f"G3's middle file {words(c['middle'])} is not between the first and the "
                      f"last gate file")
    a = cfg["aivat_check"]
    for f in (a["identical"]["file"], a["agreement"]["file"], a["agreement"]["against"]):
        if f not in files:
            raise Refused(f"the AIVAT check's file {words(f)} is not a gate file")
    s = cfg["sizing"]
    deals = sizing_deals(sizing, s)
    for measure in ("aivat", "main"):
        if deals[measure] != s["deals_on_" + measure]:
            raise Refused(f"the sizing match gives N {deals[measure]:,} on {measure}, the config "
                          f"{s['deals_on_' + measure]:,}")
    g3 = cfg["g3"]
    if list(g3["seats"]) != list(range(PLAYERS)):
        raise Refused(f"G3's seats are 0 to {PLAYERS - 1}, not {g3['seats']}")
    h = br6_hands(br6, g3)
    if h["hands"] != g3["hands"]:
        raise Refused(f"the rule gives H {h['hands']:,} (calibration SE {h['calibration_se']:.3f})"
                      f", the config {g3['hands']:,}")
    sizes = {}
    for line in stages:
        if line.get("event") == "stage" and line.get("strategy_bytes"):
            sizes.setdefault(int(line["iterations"]), int(line["strategy_bytes"]))
    return {"format": FORMAT, "stop_stage": got["stop_stage"], "files": files,
            "first": files[0], "last": files[-1], "middle": c["middle"],
            "change": got["change"], "deals": {"aivat": deals["aivat"], "main": deals["main"]},
            "sizing": deals, "hands": h["hands"], "br6_calibration": h,
            "file_bytes": {str(f): sizes.get(f) for f in files}}


# --- readings and verdicts (pure) -----------------------------------------------------------------

def aivat_verdict(identical: dict, agreement: dict, within: float) -> dict:
    """The AIVAT check from the two matches' readings: each part, and the gate's measure."""
    out = {"within_se": within}
    i = identical.get("aivat")
    out["identical"] = {"bb_per_100": i and i["bb_per_100"], "se": i and i["se"],
                        "passes": bool(i) and abs(i["bb_per_100"]) <= within * i["se"]}
    d, dse = agreement.get("aivat_minus_main"), agreement.get("aivat_minus_main_se")
    out["agreement"] = {"aivat_minus_main": d, "se": dse,
                        "passes": d is not None and abs(d) <= within * dse}
    out["measure"] = ("aivat" if out["identical"]["passes"] and out["agreement"]["passes"]
                      else "main")
    for name, r in (("identical", identical), ("agreement", agreement)):
        out[name].update({k: r.get(k) for k in ("corrected_decisions", "unknown_decisions",
                                                 "unexplained_decisions", "illegal_actions")})
    return out


def figure(result: Optional[dict], measure: str) -> Optional[dict]:
    """A match's figure on the gate's measure, the other beside it."""
    if result is None:
        return None
    r = result["reading"]
    f = r[measure]
    other = "main" if measure == "aivat" else "aivat"
    out = {"bb_per_100": f["bb_per_100"], "se": f["se"], "z": f["z"], "deals": r["deals"],
           "seed": result["seed"], "agent": r["agent"], "illegal_actions": r["illegal_actions"]}
    if other in r:
        out[other] = {"bb_per_100": r[other]["bb_per_100"], "se": r[other]["se"],
                      "z": r[other]["z"]}
    return out


def condition(states: Sequence[Optional[bool]]) -> str:
    """Parts that must all pass: failed once one fails, passed once all pass, else pending
    (None is a part not measured yet)."""
    if any(s is False for s in states):
        return "failed"
    if all(s is True for s in states):
        return "passed"
    return "pending"


def g1_verdict(run: Optional[dict], repeat: Optional[dict], z: float) -> dict:
    parts = [None if f is None else f["z"] >= z for f in (run, repeat)]
    return {"state": condition(parts), "z_at_least": z, "run": run, "repeat": repeat}


def g2_verdict(pairs: Sequence[dict], z: float) -> dict:
    """``pairs``: {older, newer, run, repeat}. No pair at z <= ``z``, in the run and the
    repeat."""
    parts = []
    for p in pairs:
        for f in (p["run"], p["repeat"]):
            parts.append(None if f is None else f["z"] > z)
    return {"state": condition(parts), "fails_at_z_at_most": z, "pairs": list(pairs)}


def br6_win(seats: Sequence[Optional[dict]]) -> Optional[dict]:
    """BR6's win against a file: the mean of its six seats, SE sqrt(sum of SE^2) / 6."""
    if len(seats) != PLAYERS or any(s is None for s in seats):
        return None
    bb = [float(s["value_bb_per_100"]) for s in seats]
    se = [float(s["value_se"]) for s in seats]
    return {"bb_per_100": sum(bb) / PLAYERS, "se": math.sqrt(sum(x * x for x in se)) / PLAYERS,
            "seats": [{"seat": s["seat"], "bb_per_100": b, "se": e}
                      for s, b, e in zip(seats, bb, se)]}


def g3_test(first: Optional[dict], last: Optional[dict], z: float) -> dict:
    """The win against the first minus the win against the last, unpaired."""
    if first is None or last is None:
        return {"passes": None}
    diff = first["bb_per_100"] - last["bb_per_100"]
    se = math.sqrt(first["se"] ** 2 + last["se"] ** 2)
    return {"difference": diff, "se": se, "z": diff / se if se else None, "needed": z * se,
            "passes": diff >= z * se}


# --- the job -------------------------------------------------------------------------------------

def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(1 << 24)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


class Job(Runner):
    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 inputs_text: Dict[str, str], clock=time.monotonic, tick_seconds: float = 1.0,
                 out=None, err=None):
        super().__init__(folder, engine=engine, scratch=SCRATCH, label="gate", peaks=PEAKS,
                         clock=clock, tick_seconds=tick_seconds, out=out, err=err)
        self.cfg = config
        self.inputs_text = dict(inputs_text)
        h = hashlib.sha256(config_text.encode())
        for key in INPUTS:
            h.update(f"\n{key}\n".encode() + self.inputs_text[key].encode())
        self.fingerprint = h.hexdigest()[:16]
        self.plan: dict = {}

    # --- the plan ---
    def derive(self) -> dict:
        return derive_plan(self.cfg, parse_lines(self.inputs_text["stages"]),
                           json.loads(self.inputs_text["sizing"]),
                           json.loads(self.inputs_text["br6"]))

    def check_files(self, plan: dict) -> dict:
        """Each gate file in D at its stage's size; its sha256, the same as at the first start."""
        saved = read_json(self.dir, PLAN)
        sums = {}
        for f in plan["files"]:
            path = os.path.join(self.dir, stage_name(f))
            if not os.path.exists(path):
                raise Refused(f"{stage_name(f)} is not in {self.dir} (REUSE_ARTIFACTS puts it "
                              f"there from the six-lean-1 run)")
            want = plan["file_bytes"].get(str(f))
            if want is not None and os.path.getsize(path) != want:
                raise Refused(f"{stage_name(f)} has {os.path.getsize(path):,} bytes, its stage "
                              f"line {want:,}")
            sums[str(f)] = sha256_of(path)
        if saved is not None:
            changed = [words(int(f)) for f, s in sums.items()
                       if saved.get("sha256", {}).get(f) != s]
            if changed:
                raise Refused(f"the gate files {', '.join(changed)} are not the ones measured "
                              f"at the first start (sha256)")
            return saved
        plan = dict(plan, sha256=sums)
        write_json(self.dir, PLAN, plan)
        return plan

    # --- the run ---
    def steps(self) -> List[str]:
        """Every step's result file, in the order they run."""
        p, g3 = self.plan, self.cfg["g3"]
        pairs = list(zip(p["files"], p["files"][1:]))
        out = [IDENTICAL, AGREEMENT, G1, G1_REPEAT]
        out += [g2_name(newer, False) for _older, newer in pairs]
        out += [g2_name(newer, True) for _older, newer in pairs]
        out.append(REVERSED)
        for its, ts, _vs in self.br6_runs():
            out += [g3_name(its, ts, k) for k in g3["seats"]]
        return out

    def br6_runs(self) -> List[tuple]:
        """(file, training seed, first value seed) of each BR6 run, the judged ones first."""
        p, g = self.plan, self.cfg["g3"]
        run = (g["train_seed"], g["value_seed"])
        repeat = (g["repeat_train_seed"], g["repeat_value_seed"])
        return [(p["first"],) + run, (p["last"],) + run, (p["first"],) + repeat,
                (p["last"],) + repeat, (p["middle"],) + run]

    def progress(self, step: str) -> None:
        steps = self.steps()
        done = sum(os.path.exists(os.path.join(self.dir, s)) for s in steps)
        self.say(iterations=done, target_iterations=len(steps), last_step=step)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config or other calibration results (fingerprint "
                     f"{saved.get('fingerprint')}, this one {self.fingerprint}): refused")
            return 2
        try:
            plan = self.derive()
        except (Refused, KeyError, TypeError, ValueError) as e:
            self.log(f"refused: {e}")
            return 2
        if saved is None:
            write_json(self.dir, JOB, {"fingerprint": self.fingerprint, "started_at": time.time(),
                                       "config": self.cfg})
        done = read_json(self.dir, SUMMARY)
        if done is not None and done.get("complete"):
            self.say(event="done", summary=SUMMARY)
            return 0
        shutil.rmtree(self.scratch, ignore_errors=True)
        self.say(event="resumed" if saved else "started", fingerprint=self.fingerprint)
        try:
            self.plan = self.check_files(plan)
            self.progress("plan")
            self.aivat_check()
            self.g1()
            self.g2()
            self.reversed()
            self.g3()
            self.summarize(complete=True)
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        finally:
            shutil.rmtree(self.scratch, ignore_errors=True)
        self.say(event="done", summary=SUMMARY)
        return 0

    def after(self, step: str) -> None:
        self.summarize(complete=False)
        self.progress(step)

    # --- the arena ---
    def match(self, name: str, step: str, files: Sequence[int], deals: int, seed: int) -> dict:
        """``table-match`` on the gate files ``files`` (the second at one place, the first at
        five), once: its result in ``name``."""
        result = read_json(self.dir, name)
        if result is not None:
            return result
        paths = [os.path.join(self.dir, stage_name(int(f))) for f in files]
        args = ["table-match", "--strategies", ",".join(paths), "--deals", deals, "--seed", seed]
        if self.cfg["arena"].get("threads"):
            args += ["--threads", self.cfg["arena"]["threads"]]
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, lines = self.run_child(args, step)
        line = next((x for x in reversed(lines) if x.get("command") == "table-match"), None)
        if rc != 0 or line is None:
            raise Failed(f"{step}: table-match exited with status {rc}")
        report = line["report"]
        config = report.get("config") or {}
        if (report.get("deals"), config.get("seed"), config.get("lineup")) != \
                (deals, seed, [1] + [0] * (PLAYERS - 1)):
            raise Failed(f"{step}: table-match played {report.get('deals')} deals on seed "
                         f"{config.get('seed')}, lineup {config.get('lineup')}, not the ones "
                         f"asked for")
        reading = match_reading(line)
        reading["peak_resident_bytes"] = peak
        result = {"step": step, "files": [int(f) for f in files], "deals": deals, "seed": seed,
                  "wall_seconds": self.clock() - t0, "reading": reading, "line": line}
        write_json(self.dir, name, result)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    def aivat_check(self) -> None:
        a = self.cfg["aivat_check"]
        i, g = a["identical"], a["agreement"]
        identical = self.match(IDENTICAL, "aivat-identical", [i["file"], i["file"]],
                               i["deals"], i["seed"])
        agreement = self.match(AGREEMENT, "aivat-agreement", [g["against"], g["file"]],
                               g["deals"], g["seed"])
        if read_json(self.dir, AIVAT) is None:
            v = aivat_verdict(identical["reading"], agreement["reading"], float(a["within_se"]))
            v["deals"] = self.plan["deals"][v["measure"]]
            write_json(self.dir, AIVAT, v)
            self.say(event="step", step="aivat", state="done", measure=v["measure"],
                     deals=v["deals"])
            self.after("aivat")

    def measure(self) -> tuple:
        v = read_json(self.dir, AIVAT)
        return v["measure"], int(v["deals"])

    def g1(self) -> None:
        _m, n = self.measure()
        g, p = self.cfg["g1"], self.plan
        self.match(G1, "g1", [p["first"], p["last"]], n, g["seed"])
        self.match(G1_REPEAT, "g1-repeat", [p["first"], p["last"]], n, g["repeat_seed"])

    def g2(self) -> None:
        _m, n = self.measure()
        g, files = self.cfg["g2"], self.plan["files"]
        for repeat, seed in ((False, g["seed"]), (True, g["repeat_seed"])):
            for older, newer in zip(files, files[1:]):
                self.match(g2_name(newer, repeat),
                           f"g2-{'repeat-' if repeat else ''}{short(newer)}", [older, newer], n,
                           seed)

    def reversed(self) -> None:
        _m, n = self.measure()
        p = self.plan
        self.match(REVERSED, "reversed", [p["last"], p["first"]], n, self.cfg["reversed"]["seed"])

    # --- G3, BR6 ---
    def g3(self) -> None:
        for its, train_seed, value_seed in self.br6_runs():
            for seat in self.cfg["g3"]["seats"]:
                self.br6_seat(its, train_seed, value_seed, seat)

    def br6_seat(self, its: int, train_seed: int, value_seed: int, seat: int) -> dict:
        name = g3_name(its, train_seed, seat)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        g, hands = self.cfg["g3"], int(self.plan["hands"])
        step = f"g3-{short(its)}-t{train_seed}-seat{seat}"
        strategy = os.path.join(self.dir, stage_name(its))
        folder = self.fresh_scratch("br6")
        response = os.path.join(folder, "response.bps")
        self.say(event="step", step=step, state="running")
        args = ["respond", "--strategy", strategy, "--out", response, "--seconds", g["seconds"],
                "--seat", seat, "--seed", train_seed]
        if g.get("threads"):
            args += ["--threads", g["threads"]]
        t0 = self.clock()
        rc, peak, lines = self.run_child(args, step + "-respond")
        trained = next((x for x in reversed(lines) if x.get("command") == "respond"), None)
        if rc != 0 or trained is None or trained.get("seat") != seat:
            raise Failed(f"{step}: respond exited with status {rc}")
        wall = self.clock() - t0
        t0 = self.clock()
        rc, vpeak, lines = self.run_child(
            ["respond-value", "--strategy", strategy, "--response", response, "--seat", seat,
             "--hands", hands, "--seed", value_seed + seat], step + "-value")
        value = next((x for x in reversed(lines) if x.get("command") == "respond-value"), None)
        v = (value or {}).get("value") or {}
        if rc != 0 or value is None or value.get("seat") != seat or v.get("hands") != hands:
            raise Failed(f"{step}: respond-value exited with status {rc}")
        shutil.rmtree(folder, ignore_errors=True)
        its_done = trained.get("iterations") or 0
        secs = trained.get("train_seconds") or 0.0
        result = {"file": its, "seat": seat, "train_seed": train_seed,
                  "value_seed": value_seed + seat, "seconds": g["seconds"], "hands": hands,
                  "respond": trained, "respond_wall_seconds": wall,
                  "respond_peak_resident_bytes": peak,
                  "iterations_per_second": its_done / secs if secs else None,
                  "value": value, "value_wall_seconds": self.clock() - t0,
                  "value_peak_resident_bytes": vpeak,
                  "value_bb_per_100": v.get("bb_per_100"), "value_se": v.get("std_err")}
        write_json(self.dir, name, result)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- the summary ---
    def summarize(self, complete: bool) -> None:
        results = {name: read_json(self.dir, name) for name in self.steps() + [AIVAT]}
        s = build_summary(self.cfg, self.plan, results, read_json(self.dir, PEAKS) or {},
                          complete)
        write_text(self.dir, SUMMARY_MD, summary_markdown(s))
        write_json(self.dir, SUMMARY, s)


def build_summary(cfg: dict, plan: dict, results: Dict[str, Optional[dict]],
                  peaks: Dict[str, List[int]], complete: bool) -> dict:
    """Every condition from the results there are (None: not measured yet)."""
    aivat = results.get(AIVAT)
    out = {"format": "phase8-gate1-summary/1", "complete": complete, "decides": DECIDES,
           "plan": {k: plan.get(k) for k in ("stop_stage", "files", "first", "last", "middle",
                                              "deals", "hands", "sha256")},
           "aivat_check": aivat, "measure": aivat and aivat["measure"],
           "deals": aivat and aivat["deals"]}
    files = plan["files"]
    if aivat is None:
        out["g1"] = {"state": "pending"}
        out["g2"] = {"state": "pending"}
        out["reversed"] = None
    else:
        m = aivat["measure"]
        out["g1"] = g1_verdict(figure(results.get(G1), m), figure(results.get(G1_REPEAT), m),
                               float(cfg["g1"]["z"]))
        out["g2"] = g2_verdict([{"older": o, "newer": n,
                                 "run": figure(results.get(g2_name(n, False)), m),
                                 "repeat": figure(results.get(g2_name(n, True)), m)}
                                for o, n in zip(files, files[1:])], float(cfg["g2"]["z"]))
        out["reversed"] = figure(results.get(REVERSED), m)
    g = cfg["g3"]
    wins = {}
    for its, ts in ((plan["first"], g["train_seed"]), (plan["last"], g["train_seed"]),
                    (plan["middle"], g["train_seed"]), (plan["first"], g["repeat_train_seed"]),
                    (plan["last"], g["repeat_train_seed"])):
        wins[(its, ts)] = br6_win([results.get(g3_name(its, ts, k)) for k in g["seats"]])
    z = float(g["z"])
    run = {"train_seed": g["train_seed"], "first": wins[(plan["first"], g["train_seed"])],
           "last": wins[(plan["last"], g["train_seed"])],
           "middle": wins[(plan["middle"], g["train_seed"])]}
    run["test"] = g3_test(run["first"], run["last"], z)
    repeat = {"train_seed": g["repeat_train_seed"],
              "first": wins[(plan["first"], g["repeat_train_seed"])],
              "last": wins[(plan["last"], g["repeat_train_seed"])]}
    repeat["test"] = g3_test(repeat["first"], repeat["last"], z)
    out["g3"] = {"state": condition([run["test"]["passes"], repeat["test"]["passes"]]),
                 "z": z, "hands": plan["hands"], "run": run, "repeat": repeat}
    out["part1"] = condition([{"passed": True, "failed": False}.get(out[c]["state"])
                              for c in ("g1", "g2", "g3")])
    walls = [r["respond_wall_seconds"] + r["value_wall_seconds"]
             for name, r in results.items() if r and name.startswith(PREFIX + "g3-")]
    out["timing"] = {"br6_seats_done": len(walls),
                     "br6_seat_seconds_mean": sum(walls) / len(walls) if walls else None,
                     "matches_seconds": sum(r["wall_seconds"] for name, r in results.items()
                                            if r and "wall_seconds" in r)}
    out["peaks_gb"] = {step: max(v) / GB for step, v in sorted(peaks.items()) if v}
    return out


def _fig(f: Optional[dict], measure: str) -> str:
    if f is None:
        return "not measured | | |"
    other = "main" if measure == "aivat" else "aivat"
    o = f.get(other)
    beside = f"{o['bb_per_100']:+.2f} ± {o['se']:.2f}" if o else "none"
    return f"{f['bb_per_100']:+.2f} ± {f['se']:.2f} | {f['z']:+.2f} | {beside}"


def summary_markdown(s: dict) -> str:
    p = s["plan"]
    lines = ["# Phase 8 gate, part 1: summary", "",
             "Written by `tools/phase8_gate/job.py` on the machine (`docs/research/runs/phase8/"
             "README.md`, section 4, \"The gate\"). " + ("Complete." if s["complete"] else
                                                       "Not complete: the run is still going, "
                                                       "or was stopped before its end."),
             "", f"**{s['decides']}**", "",
             f"**Part 1: {s['part1']}.** G1 {s['g1']['state']}, G2 {s['g2']['state']}, "
             f"G3 {s['g3']['state']}.", "",
             "## The plan", "",
             f"Gate files {', '.join(words(f) for f in p['files'])} (the stop rule stops at "
             f"{words(p['stop_stage'])}); certified: {words(p['last'])}; G3's middle file "
             f"{words(p['middle'])}. N {p['deals']['aivat']:,} deals on AIVAT, "
             f"{p['deals']['main']:,} on the plain figure; H {p['hands']:,} hands a seat.", ""]
    if p.get("sha256"):
        lines += ["| File | sha256 |", "| ---: | --- |"]
        lines += [f"| {words(int(f))} | `{h}` |"
                  for f, h in sorted(p["sha256"].items(), key=lambda kv: int(kv[0]))]
        lines.append("")
    lines += ["## The AIVAT check", ""]
    a = s["aivat_check"]
    if a is None:
        lines.append("Not measured yet.")
    else:
        i, g = a["identical"], a["agreement"]
        lines += [f"- Identical agents: AIVAT {i['bb_per_100']:+.2f} ± {i['se']:.2f} bb/100: "
                  f"{'passes' if i['passes'] else 'fails'} (within {a['within_se']:g} SE of 0). "
                  f"{i['unknown_decisions']} unknown, {i['unexplained_decisions']} unexplained "
                  f"decisions.",
                  f"- Agreement: AIVAT minus plain {g['aivat_minus_main']:+.2f} ± {g['se']:.2f}: "
                  f"{'passes' if g['passes'] else 'fails'}. {g['unknown_decisions']} unknown, "
                  f"{g['unexplained_decisions']} unexplained decisions.",
                  f"- The gate reads **{'AIVAT' if a['measure'] == 'aivat' else 'the plain figure'}"
                  f"**, N {a['deals']:,} deals."]
    m = s["measure"] or "main"
    head = ("| Match | Seeds | bb/100 | z | " + ("Plain" if m == "aivat" else "AIVAT")
            + " beside |")
    lines += ["", "## G1, the last beats the first (z >= 2.5)", "", head,
              "| --- | ---: | ---: | ---: | ---: |"]
    g1 = s["g1"]
    if a is not None:
        last, first = words(p["last"]), words(p["first"])
        for key in ("run", "repeat"):
            f = g1[key]
            lines.append(f"| {last} among five {first} ({key}) | {f['seed'] if f else ''} | "
                         f"{_fig(f, m)} |")
    lines += ["", f"G1: {g1['state']}.", "",
              "## G2, no checkpoint loses to the one before (fails at z <= -2.5)", "", head,
              "| --- | ---: | ---: | ---: | ---: |"]
    for pair in s["g2"].get("pairs", []):
        for key in ("run", "repeat"):
            f = pair[key]
            lines.append(f"| {words(pair['newer'])} among five {words(pair['older'])} ({key}) | "
                         f"{f['seed'] if f else ''} | {_fig(f, m)} |")
    lines += ["", f"G2: {s['g2']['state']}.", "", "## Reported: the reversed lineup", ""]
    r = s["reversed"]
    lines.append("Not measured yet." if r is None else
                 f"{words(p['first'])} among five {words(p['last'])}, seed {r['seed']}: "
                 f"{r['bb_per_100']:+.2f} ± {r['se']:.2f} bb/100 (z {r['z']:+.2f}).")
    g3 = s["g3"]
    lines += ["", "## G3, BR6 wins less against the last", "",
              f"BR6 at each seat, H {g3['hands']:,} hands a seat; its win against a file is the "
              f"mean of six seats. Passes if the win against the first minus the win against "
              f"the last is at least {g3['z']:g} SE (unpaired), in the run and the repeat.", "",
              "| Run | File | Win (bb/100) | Seats 0 to 5 |", "| --- | ---: | ---: | --- |"]
    for key in ("run", "repeat"):
        run = g3[key]
        for which in ("first", "last", "middle"):
            if which not in run:
                continue
            w = run[which]
            its = p[which]
            seats = ("not all measured" if w is None else
                     ", ".join(f"{x['bb_per_100']:.1f}" for x in w["seats"]))
            win = "not measured" if w is None else f"{w['bb_per_100']:.2f} ± {w['se']:.2f}"
            lines.append(f"| {key} (seed {run['train_seed']}) | {words(its)}"
                         f"{' (reported)' if which == 'middle' else ''} | {win} | {seats} |")
    lines.append("")
    for key in ("run", "repeat"):
        t = g3[key]["test"]
        if t.get("passes") is None:
            lines.append(f"- {key}: not measured yet.")
        else:
            lines.append(f"- {key}: first minus last {t['difference']:+.2f} ± {t['se']:.2f} "
                         f"(z {t['z']:+.2f}, needs {t['needed']:.2f}): "
                         f"{'passes' if t['passes'] else 'fails'}.")
    lines += ["", f"G3: {g3['state']}.", "", "## Time and memory", ""]
    t = s["timing"]
    lines.append(f"Matches {t['matches_seconds']:.0f} s in all; {t['br6_seats_done']} BR6 seats, "
                 + (f"{t['br6_seat_seconds_mean']:.0f} s each on average."
                    if t["br6_seat_seconds_mean"] else "none yet."))
    if s["peaks_gb"]:
        top = max(s["peaks_gb"].items(), key=lambda kv: kv[1])
        lines.append(f"Peak memory {top[1]:.1f} GB ({top[0]}).")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.phase8_gate.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the blueprint binary (default: "
                                                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    config = json.loads(text)
    inputs = {}
    for key in INPUTS:
        path = (config.get("inputs") or {}).get(key)
        try:
            with open(path, encoding="utf-8") as f:
                inputs[key] = f.read()
        except (OSError, TypeError) as e:
            print(f"gate: refused: the calibration's {key} result ({path}): {e}", file=sys.stderr)
            return 2
    job = Job(config, a.checkpoint_dir, engine=engine_binary(a.engine), config_text=text,
              inputs_text=inputs, tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
