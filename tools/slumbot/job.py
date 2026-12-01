"""The Phase 7 Slumbot job on a tools/cloud machine (``docs/research/runs/phase7_slumbot/``): the
bundled checks, or the Slumbot match, under the tools/cloud trainer contract::

    python3 -m tools.slumbot.job --config F --checkpoint-dir D [--resume] [--engine BIN]

The engine is the ``search`` binary (``--engine``, else PSCLOUD_ENGINE_BIN, which tools/cloud
sets when TRAINER_PYTHON_MODULE names this module). The config's ``stage`` picks the run:

**checks** (``checks.json``), in this order, each a file in D:

1. ``inputs``: every file the checks read is there (the references from TRAINER_FILES, the
   gate run's LBR deals from REUSE_ARTIFACTS), or the job ends before anything is played.
2. ``leaf``: the leaf table file put together from the parts already on the disk (another
   run's, through REUSE_ARTIFACTS). A part missing or not matching ends the job: it never
   builds parts. The tables go in ``leaf/`` beside a link to the strategy file, under the
   names the engine looks for (``<strategy file name>.leaf``, and ``.pfleaf`` for a slot's
   preflop tables), so every command loads them as ``search`` does by itself (no ``--leaf``).
3. ``reproduce``: the gate agent against the blueprint on Phase 7's first gate chunk
   (``match-reproduce.json``), the same play as Phase 7's ``match-01.json`` (``same_play``).
   If not, the job ends there: nothing else is judged and no Slumbot match may start.
4. ``layout`` (a slot: PR #60's Part A, the leaf tables' new layout, which is always on in a
   build that has it): the gate agent's bench (``bench.json``) and the gate run's pilot
   (``match-pilot.json``) played again, and with the reproduction, each the same play as the
   gate run's file. If one isn't, the job ends there as for a failed reproduction: this build
   doesn't play as the gate agent did (PR #60's ``layout_check.py`` reads Part A the same way:
   its exit 3). Whether each is the same to the last digit (its exit 0) is recorded beside
   it, with the times next to the gate run's.
5. ``preflop`` (a slot for preflop search of off-menu raises): its preflop leaf tables built
   (``leaf_tables``, a leaf job with flop starts; the parts are kept as artifacts,
   ``preflop-part-K.leafpart``, for a new machine and for the Slumbot run), then the same
   chunk with its options, the same play (no harm: the blueprint never raises off the menu);
   then LBR against the gate agent and against it with the option, on the same seeds, paired
   (``compare-preflop-K.json``), and again on fresh seeds. It decides whether the Slumbot
   match uses the option.
6. ``decision.json``: what the Slumbot run plays (``slumbot_agent``), written before f16.
7. ``f16`` (a slot: PR #60's Part B, f16 leaf values, Kevin's no-worse bar): H, the gate agent
   with f16 values, against L, the gate agent (f32), with shared randomness: H's bench, a
   pilot that sizes the match, the match in chunks (H passes if its edge minus 2.5 SE is above
   minus the margin), its repeat on fresh seeds, LBR against H paired with the gate run's LBR
   against the gate agent, or, for a run whose file is missing or not on the same deals, with
   LBR against L played here (PR #60's fallback; H fails if LBR wins more against it at z of
   ``lbr.z`` or more), and
   a chunk of H against the blueprint (its memory alone). Reported; it decides nothing for the
   Slumbot match.
8. ``no_worse`` (Kevin's no-worse bar for a change that only saves time or memory, CLAUDE.md):
   the f16 check's design for any options, one check a name (``no_worse.NAME``, its files
   named after it: ``bench-NAME.json``, ``match-NAME-01.json``, ``check-NAME.json``, ...). H is
   the gate agent with the check's ``args``; its bench must show what they ask for (``bench.
   expect``: the fields and values, a dict's keys only those given), or the check stops there,
   as f16's does on a build without its option. H's bench times are put beside the gate
   agent's (``bench.json``, the layout slot's, when it was played). Reported; it decides
   nothing for the Slumbot match.

**slumbot** (``slumbot.json``): ``decision.json`` must be on the disk (the checks run's,
through REUSE_ARTIFACTS) and say the reproduction passed. Then the leaf table, the tables and
``prepare`` of each slot the match plays (``slumbot_slots``; their parts from the checks run,
never built here), ``search serve``
with ``decision.json``'s agent, a pilot (its own hands, never pooled) that picks the luck
measure with the smallest SE (``luck.py``), and the match on that measure. The hands go to
``slumbot-<stage>-NNN.jsonl`` (``segment_hands`` each, so an upload stays small), one request a
second at most (``SlumbotClient``). The API token is ``slumbot.token`` in D: never an artifact
and never in a log.

"The same play" (checks 3, 4 and 5's first) is ``same_play``: everything that follows from the
actions played equal, the figures that sum the agents' chances (AIVAT, a solve's
exploitability) to their last bits (``no_harm_rule`` "same_play", the default), or every figure
equal (``no_harm_rule`` "exact"). Whether a result is bit for bit the same is recorded either
way. Each engine command's peak memory is kept in ``peaks.json``.

Every result is written whole (a hidden temporary name, then a rename) and found again on a
restart, so a step done is never played again. ``job.ckpt`` holds the config's fingerprint and
the step: another config is refused on ``--resume``. SIGTERM gives up the run in progress (a
match chunk, an LBR run, the hand being played) and exits 75. An API outage waits 1, 2, 4, 8,
then 15 minutes between tries; after ``pause_after_minutes`` without a finished hand the job
writes ``paused.json`` and exits 0 (start it again with ``launch --force``: it goes on from the
hands done). Three hands in a row that can't be finished end the match (``end.json``).

Only the standard library is used: this runs on the cloud machine as it is.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import os
import signal
import subprocess
import sys
import threading
import time
from typing import Callable, List, Optional, Sequence

from . import luck
from .bots import SearchBot
from .client import SlumbotClient, SlumbotError, SlumbotRejected
from .engine import Engine, EngineError, engine_binary
from .protocol import ActionParseError
from .session import Desync, HandLog, TokenRefused, _now, hands_in, play_hand, read_log

CHECKPOINT = "job.ckpt"
TOKEN_FILE = "slumbot.token"
EXIT_STOPPED = 75
MAX_ABORTS_IN_A_ROW = 3
LEAF_DIR = "leaf"
RULES = ("same_play", "exact")
# AIVAT figures are sums of the agents' chances, which a re-solve can change in the last bits
# (the parallel flop solver's order of sums), so they are compared to this, in bb/100; a
# solve's exploitability (a bench's mean) to CHANCE_TOLERANCE of itself. The rest of a report
# follows from the actions played and must be the same (to rounding).
AIVAT_TOLERANCE = 1e-6
CHANCE_TOLERANCE = 1e-6
CHANCE_FIELDS = {"mean_exploitability"}
FLOAT_TOLERANCE = 1e-9
# The bench's fields the gate run's bench.json doesn't have: PR #60's (how the leaf tables are
# held, the peak memory), and how the turn and river solves run (A3 of IDEAS.md: ``method``,
# ``precision``). Each is compared when the reference has it.
NEW_BENCH_FIELDS = {"leaf_values", "leaf_value_bytes", "peak_resident_bytes", "method",
                    "precision"}
STREETS = ("flop", "turn", "river")
H = "search-b"      # side B of search against search: the f16 check's H, a no-worse check's
# The files of the other steps: a no-worse check's name can't be one of these.
RESERVED_NAMES = {"gate", "search", "preflop", "f16", "reproduce", "pilot", "layout", "blueprint",
                  "decision", "check", "fresh"}


class Stopped(BaseException):
    """SIGTERM: give up what is being played and exit 75."""


class Refused(Exception):
    """The job can't go on (a reproduction that failed, parts missing): end.json says why."""


class Failed(Exception):
    """An engine command failed: the job exits 1 and tools/cloud restarts it."""


def write_json(folder: str, name: str, value) -> None:
    tmp = os.path.join(folder, f".{name}.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(value, f, indent=1, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, os.path.join(folder, name))


def read_json(folder: str, name: str):
    try:
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def fill(args: Sequence[str], places: dict) -> List[str]:
    return [str(a).format(**places) for a in args]


def side_b(args: Sequence[str]) -> List[str]:
    """Options for side B of ``search match --against search``: each ``--NAME`` as ``--b-NAME``."""
    return [f"--b-{a[2:]}" if str(a).startswith("--") else str(a) for a in args]


# --- reading match reports ------------------------------------------------------------------------

def agent_of(report: dict, name: str) -> dict:
    for r in report["results"]:
        if r["agent"] == name:
            return r
    raise KeyError(f"a match report without {name}")


def _close(a, b, tol) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def is_time(key: str) -> bool:
    """A time, which no reading compares: ``seconds``, ``timing``, the ``*_ms_*`` fields."""
    return key in ("seconds", "timing") or "_ms_" in key


def _number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def same_play(ref, new, exact: bool = False, path: str = "", aivat: bool = False) -> List[str]:
    """How report ``new`` (a match's or a bench's) differs from ``ref``. Left out: the times
    (``is_time``) and the bench fields PR #60 added that ``ref`` lacks (NEW_BENCH_FIELDS).
    With ``exact`` every other value must be equal, and of the same type (PR #60's
    ``layout_check.py`` exit 0: to the last digit). Without it whole numbers, names and
    switches must be equal, and the figures that sum the agents' chances may move in their
    last bits, as a re-solve's do: AIVAT's (any number under an ``aivat`` key) to
    AIVAT_TOLERANCE bb/100, a solve's mean exploitability to CHANCE_TOLERANCE of itself, any
    other figure to FLOAT_TOLERANCE of itself (rounding). An empty list: the same play."""
    if isinstance(ref, dict) and isinstance(new, dict):
        out = []
        for k in sorted(set(ref) | set(new)):
            if is_time(k) or (k in NEW_BENCH_FIELDS and k not in ref):
                continue
            p = f"{path}.{k}" if path else k
            if k not in ref or k not in new:
                out.append(f"{p}: only in {'the new report' if k in new else 'the reference'}")
            else:
                out += same_play(ref[k], new[k], exact, p, aivat or k == "aivat")
        return out
    if isinstance(ref, list) and isinstance(new, list):
        out = [] if len(ref) == len(new) else [f"{path}: {len(ref)} entries then {len(new)}"]
        for i, (a, b) in enumerate(zip(ref, new)):
            # A match's results are named by their agent.
            name = a.get("agent") if isinstance(a, dict) and isinstance(b, dict) and \
                a.get("agent") == b.get("agent") and a.get("agent") else i
            out += same_play(a, b, exact, f"{path}[{name}]", aivat)
        return out
    if exact or not (_number(ref) and _number(new)):
        same = ref == new and type(ref) is type(new)
    elif isinstance(ref, int) and isinstance(new, int):
        same = ref == new
    elif aivat:
        same = abs(ref - new) <= AIVAT_TOLERANCE
    else:
        key = path.rsplit(".", 1)[-1]
        same = _close(ref, new, CHANCE_TOLERANCE if key in CHANCE_FIELDS else FLOAT_TOLERANCE)
    return [] if same else [f"{path}: {ref} then {new}"]


def _ratio(a, b):
    return a / b if a and b else None


def layout_reading(rule: str, pairs: dict) -> dict:
    """PR #60's Part A: each of the gate run's files (``bench.json``, ``pilot.json``,
    ``match-01.json``) against the one played again here, ``pairs[name] = (gate's, ours)``.
    ``passes`` when every one is the same play by ``rule``; ``bit_identical`` when every one is
    the same to the last digit (``layout_check.py``'s exit 0; the same play is its exit 3).
    The times beside each
    other, reported and not judged: the bench's decision times per street, the matches' hands
    a second, the bench's peak memory."""
    exact = rule == "exact"
    files = {}
    for name, (ref, new) in pairs.items():
        d = same_play(ref, new, exact)
        files[name] = {"same": not d, "differences": d[:100],
                       "bit_identical": not same_play(ref, new, exact=True)}
    gate, ours = pairs["bench.json"]
    times = bench_times(gate, ours)
    for name in ("pilot.json", "match-01.json"):
        a = (pairs[name][0].get("timing") or {}).get("hands_per_second")
        b = (pairs[name][1].get("timing") or {}).get("hands_per_second")
        times[f"{name} hands_per_second"] = {"gate": a, "check": b, "faster": _ratio(b, a)}
    return {"rule": rule, "files": files, "passes": all(f["same"] for f in files.values()),
            "bit_identical": all(f["bit_identical"] for f in files.values()), "times": times,
            "leaf_values": ours.get("leaf_values"),
            "bench_peak_resident_bytes": ours.get("peak_resident_bytes")}


def bench_times(gate: dict, ours: dict) -> dict:
    """Two benches' times beside each other, reported and not judged: the decision times per
    street (p50, p95, max) and the whole bench's seconds; ``faster`` is gate's over ours."""
    times = {s: {k: {"gate": (gate.get(s) or {}).get(k), "check": (ours.get(s) or {}).get(k),
                     "faster": _ratio((gate.get(s) or {}).get(k), (ours.get(s) or {}).get(k))}
                 for k in ("decision_ms_p50", "decision_ms_p95", "decision_ms_max")}
             for s in STREETS}
    times["bench_seconds"] = {"gate": gate.get("seconds"), "check": ours.get("seconds"),
                              "faster": _ratio(gate.get("seconds"), ours.get("seconds"))}
    return times


def expected_fields(report, expect: dict, path: str = "") -> List[str]:
    """How a bench differs from what a check's options should make it say: each field of
    ``expect`` with its value, a dict's keys only those given (the method's ``family``, say).
    An empty list: the bench says it all."""
    out = []
    for k, want in sorted(expect.items()):
        p = f"{path}.{k}" if path else k
        if not isinstance(report, dict) or k not in report:
            out.append(f"{p}: missing, {want!r} expected")
        elif isinstance(want, dict):
            out += expected_fields(report[k], want, p)
        elif report[k] != want:
            out.append(f"{p}: {report[k]!r}, {want!r} expected")
    return out


def check_name(name) -> Optional[str]:
    """Why ``name`` can't name a no-worse check (its files are named after it), or None."""
    if not isinstance(name, str) or not name or not name[0].isalpha() or \
            not all(c.isascii() and (c.islower() or c.isdigit() or c == "_") for c in name):
        return f"{name!r}: a lower-case letter, then lower-case letters, digits or _"
    if name in RESERVED_NAMES:
        return f"{name!r} names another step's files"
    return None


def f16_size(pilot: dict, size: dict, margin: float) -> dict:
    """PR #60's Part B (and every no-worse check), the match's size from the pilot:
    N = (z x sd / margin)^2 deals, sd being
    H's sd a deal on the pilot's measure (SE times the square root of its deals), rounded up
    to a multiple of ``step`` and kept from ``min`` to ``max``."""
    p = pool([pilot], H)
    sd = p["decides"]["se"] * math.sqrt(p["deals"])
    wanted = (float(size["z"]) * sd / margin) ** 2
    step = int(size["step"])
    deals = max(int(size["min"]), min(int(size["max"]), step * math.ceil(wanted / step - 1e-9)))
    return {"measure": p["measure"], "sd_per_deal": sd, "deals_wanted": wanted, "deals": deals,
            "h_bb_per_100": p["decides"]["bb_per_100"], "se": p["decides"]["se"]}


def f16_reading(reports: List[dict], margin: float) -> dict:
    """H's result over the chunks (side B, ``search-b``, its own figures), on AIVAT unless a
    chunk lacks it or a decision is unexplained (``pool``): it passes if H's bb/100 minus 2.5
    SE is above minus ``margin`` (H loses at most ``margin`` bb/100 at 2.5 SE)."""
    p = pool(reports, H)
    x, se = p["decides"]["bb_per_100"], p["decides"]["se"]
    return {"measure": p["measure"], "h_bb_per_100": x, "se": se, "z": p["decides"]["z"],
            "lower_bound": x - 2.5 * se, "margin_bb_per_100": margin,
            "passes": x - 2.5 * se > -margin, "deals": p["deals"], "chunks": p["chunks"],
            "seeds": p["seeds"], "plain": p["plain"], "aivat": p["aivat"],
            "unexplained_decisions": p["unexplained_decisions"]}


def f16_lbr_reading(compares: dict, z: float) -> dict:
    """LBR against H minus LBR against the gate agent, by setting, paired and pooled with equal
    weights: H is ``worse`` on a setting if z is ``z`` or more there (LBR wins more)."""
    out = {}
    for setting, runs in sorted(compares.items()):
        r = pool_compares(runs)
        r["worse"] = r["z"] is not None and r["z"] >= z
        out[setting] = r
    return out


def f16_passes(result: dict) -> bool:
    """Part B passes: the match and its repeat each pass, and LBR is worse on no setting."""
    return bool(result.get("main") and result["main"]["passes"] and result.get("repeat")
                and result["repeat"]["passes"] and result.get("lbr")
                and not any(r["worse"] for r in result["lbr"].values()))


def pool(reports: List[dict], name: str = "search") -> dict:
    """Agent ``name``'s result over chunks (weighted by deals), plain and AIVAT, and which one
    decides: AIVAT when every chunk has it and no decision of either agent is unexplained (as
    the Phase 7 plan job reads a match)."""
    total = sum(r["deals"] for r in reports)

    def pooled(get):
        mean = sum(get(r)[0] * r["deals"] for r in reports) / total
        se = math.sqrt(sum((get(r)[1] * r["deals"]) ** 2 for r in reports)) / total
        return {"bb_per_100": mean, "se": se, "z": mean / se if se > 0 else None}

    plain = pooled(lambda r: (agent_of(r, name)["bb_per_100"], agent_of(r, name)["se"]))
    out = {"deals": total, "chunks": len(reports), "plain": plain,
           "seeds": [r["config"]["seed"] for r in reports]}
    has = all((agent_of(r, name).get("aivat") or {}).get("se") is not None for r in reports)
    unexplained = sum((a.get("aivat") or {}).get("unexplained_decisions") or 0
                      for r in reports for a in r["results"])
    out["aivat"] = pooled(lambda r: (agent_of(r, name)["aivat"]["bb_per_100"],
                                     agent_of(r, name)["aivat"]["se"])) if has else None
    out["unexplained_decisions"] = unexplained
    out["measure"] = "aivat" if has and unexplained == 0 else "plain"
    out["decides"] = out[out["measure"]]
    return out


def pool_compares(compares: List[dict]) -> dict:
    """LBR runs paired by deal (``search compare``), pooled with equal weights."""
    k = len(compares)
    mean = sum(c["a_minus_b"] for c in compares) / k
    se = math.sqrt(sum(c["se"] ** 2 for c in compares)) / k
    return {"runs": k, "a_minus_b": mean, "se": se, "z": mean / se if se > 0 else None,
            "a_bb_per_100": sum(c["a_bb_per_100"] for c in compares) / k,
            "b_bb_per_100": sum(c["b_bb_per_100"] for c in compares) / k}


# --- the job ----------------------------------------------------------------------------------------

# tools/gtowizard/job.py writes this into a benchmark run's folder. The checks and the Slumbot
# match choose and judge versions, so they never run in a folder that holds benchmark hands.
BENCHMARK_MARK = "benchmark-only.json"


class Job:
    # The stages this job plays: the config's ``stage``, and the method that plays it. A
    # subclass plays its own (tools/gtowizard/job.py: the benchmark, and nothing else).
    STAGES = {"checks": "checks", "slumbot": "slumbot"}
    BENCHMARK = False

    def __init__(self, config: dict, folder: str, *, resume: bool, engine: str,
                 transport=None, clock: Callable[[], float] = time.monotonic,
                 sleep: Optional[Callable[[float], None]] = None, out=None, err=None,
                 config_text: Optional[str] = None):
        self.cfg = config
        self.dir = os.path.abspath(folder)
        self.resume = resume
        self.engine_bin = engine
        self.transport = transport
        self.clock = clock
        self.stop = threading.Event()
        self._sleep = sleep
        self.out = out or sys.stdout
        self.err = err or sys.stderr
        self.child: Optional[subprocess.Popen] = None
        self.peak: Optional[int] = None
        text = config_text if config_text is not None else json.dumps(config, sort_keys=True)
        self.fingerprint = hashlib.sha256(text.encode()).hexdigest()[:16]
        # A link to the strategy file in leaf/, with the tables beside it under the names the
        # engine looks for: <name>.leaf (the gate's), <name>.pfleaf (a slot's preflop tables).
        self.strategy = os.path.join(self.dir, LEAF_DIR, os.path.basename(config["strategy"]))
        self.table = self.strategy + ".leaf"
        self.places = {"engine": engine, "strategy": self.strategy,
                       "strategy_file": config["strategy"],
                       "tables": config.get("tables") or "", "table": self.table,
                       "dir": self.dir}
        self.rule = config.get("no_harm_rule", "same_play")

    # --- plumbing ---
    def say(self, **kv) -> None:
        """A progress line for the supervisor (stdout, one JSON object)."""
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"job: {text}", file=self.err, flush=True)

    def wait(self, seconds: float) -> bool:
        """Wait (an outage); True when a stop came."""
        if self._sleep is not None:
            self._sleep(seconds)
            return self.stop.is_set()
        return self.stop.wait(seconds)

    def on_signal(self, signum, frame) -> None:
        """SIGTERM: an engine command running is stopped (and its loop raises Stopped);
        anything else (a hand, a wait, the engine loading) is given up at once."""
        self.stop.set()
        if self.child is not None:
            if self.child.poll() is None:
                self.child.terminate()
            return
        raise Stopped()

    def checkpoint(self, step: str) -> None:
        tmp = os.path.join(self.dir, f".{CHECKPOINT}.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"fingerprint": self.fingerprint, "step": step,
                       "stage": self.cfg["stage"]}, f)
        os.replace(tmp, os.path.join(self.dir, CHECKPOINT))

    def end(self, value: dict) -> None:
        write_json(self.dir, "end.json", value)
        self.checkpoint("done")
        self.say(event="done", end=value.get("end"))

    def run_engine(self, args: Sequence[str], watch: Optional[Callable[[dict], None]] = None) -> str:
        """Run the engine binary with ``args``; its stdout back (each JSON line also goes to
        ``watch``). SIGTERM stops it, and raises Stopped."""
        if self.stop.is_set():
            raise Stopped()
        cmd = [self.engine_bin] + [str(a) for a in args]
        self.log("running " + " ".join(cmd[1:3]) + " ...")
        self.child = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=self.err, text=True)
        lines = []
        self.peak = None
        try:
            for line in self.child.stdout:
                lines.append(line)
                if watch and line.lstrip().startswith("{"):
                    try:
                        watch(json.loads(line))
                    except ValueError:
                        pass
            try:
                # The command's own peak memory (ru_maxrss: KiB on Linux, bytes on macOS).
                _, status, usage = os.wait4(self.child.pid, 0)
                rc = self.child.returncode = os.waitstatus_to_exitcode(status)
                self.peak = usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)
            except ChildProcessError:       # reaped already (a SIGTERM's poll)
                rc = self.child.wait()
        finally:
            if self.child.poll() is None:
                self.child.kill()
                self.child.wait()
            self.child = None
        if self.stop.is_set():
            raise Stopped()
        if rc != 0:
            raise Failed(f"{' '.join(cmd[1:2])} exited with status {rc}")
        return "".join(lines)

    def agent_args(self, extra: Sequence[str] = ()) -> List[str]:
        return fill(list(self.cfg.get("agent") or []) + list(extra), self.places)

    def common(self) -> List[str]:
        out = ["--strategy", self.strategy]
        if self.cfg.get("tables"):
            out += ["--tables", self.cfg["tables"]]
        return out

    # --- the run ---
    def run(self) -> int:
        if self.cfg.get("stage") not in self.STAGES:
            self.log(f"unknown stage {self.cfg.get('stage')!r}: this job plays "
                     f"{', '.join(sorted(self.STAGES))}")
            return 2
        os.makedirs(self.dir, exist_ok=True)
        if not self.BENCHMARK and os.path.exists(os.path.join(self.dir, BENCHMARK_MARK)):
            self.log(f"{BENCHMARK_MARK} is in {self.dir}: a benchmark run's folder, whose "
                     f"hands never feed a run that chooses or judges versions")
            return 2
        ck = os.path.join(self.dir, CHECKPOINT)
        have = os.path.exists(ck)
        if have and not self.resume:
            self.log(f"{ck} is there: start with --resume to go on from it")
            return 2
        if self.resume and not have:
            self.log(f"--resume, but {ck} is not there")
            return 2
        if have:
            try:
                with open(ck, encoding="utf-8") as f:
                    saved = json.load(f)
            except (OSError, ValueError) as e:
                self.log(f"{CHECKPOINT}: {e}")
                return 2
            if saved.get("fingerprint") != self.fingerprint:
                self.log(f"{CHECKPOINT} is for another config (fingerprint "
                         f"{saved.get('fingerprint')}, this one {self.fingerprint})")
                return 2
            if read_json(self.dir, "end.json") is not None:
                self.say(event="done", end=read_json(self.dir, "end.json").get("end"))
                return 0
        if self.rule not in RULES:
            self.log(f"no_harm_rule {self.rule!r}: one of {', '.join(RULES)}")
            return 2
        self.checkpoint("start")
        self.say(event="resumed" if have else "started", fingerprint=self.fingerprint,
                 stage=self.cfg["stage"])
        try:
            rc = getattr(self, self.STAGES[self.cfg["stage"]])()
            if rc is not None:
                return rc
        except Stopped:
            self.say(event="saved on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            self.end({"end": "refused", "why": str(e)})
        except (Failed, EngineError) as e:
            self.log(str(e))
            return 1
        return 0

    # --- the leaf tables ---
    def link_strategy(self) -> None:
        """``leaf/<strategy file name>``: a link to the strategy file, which the tables sit
        beside (``search`` finds ``<strategy>.leaf`` and ``<strategy>.pfleaf`` there)."""
        os.makedirs(os.path.dirname(self.strategy), exist_ok=True)
        target = os.path.abspath(self.cfg["strategy"])
        if os.path.islink(self.strategy) and os.readlink(self.strategy) == target:
            return
        tmp = self.strategy + ".link.tmp"
        if os.path.lexists(tmp):
            os.unlink(tmp)
        os.symlink(target, tmp)
        os.replace(tmp, self.strategy)

    def leaf_job(self, sub: str, job: dict, build: bool,
                 keep: Optional[Callable[[], None]] = None) -> Optional[dict]:
        """The engine's leaf job (``--config``, ``--checkpoint-dir sub``). With ``build`` false
        it is stopped as soon as it says parts are missing, and its start line is returned;
        None when the table file was written. ``keep`` runs at each progress line and at the
        end (to keep the parts done as artifacts)."""
        with open(os.path.join(sub, "leaf-job.json"), "w", encoding="utf-8") as f:
            json.dump(job, f, indent=1)
        args = ["--config", os.path.join(sub, "leaf-job.json"), "--checkpoint-dir", sub]
        if os.path.exists(os.path.join(sub, "leaf.ckpt")):
            args.append("--resume")
        short = {}

        def watch(line):
            if keep:
                keep()
            if not build and line.get("event") in ("started", "resumed") and \
                    line.get("parts_done", 0) < line.get("parts", 0):
                short.update(line)
                if self.child is not None:
                    self.child.kill()

        try:
            self.run_engine(args, watch=watch)
        except Failed:
            if not short:
                raise
        if keep:
            keep()
        return short or None

    def leaf(self) -> None:
        """The gate's table file from the parts on the disk; never a part built."""
        self.checkpoint("leaf")
        lc = self.cfg["leaf"]
        sub = os.path.join(self.dir, LEAF_DIR)
        os.makedirs(sub, exist_ok=True)
        self.link_strategy()
        done = os.path.join(sub, ".assembled")
        if os.path.exists(done) and os.path.exists(self.table):
            return
        parts = sorted(glob.glob(os.path.join(self.dir, "part-*.leafpart")))
        if len(parts) < int(lc["parts"]):
            raise Refused(f"{len(parts)} leaf table parts on the disk, {lc['parts']} expected: "
                          f"the job doesn't build them (REUSE_ARTIFACTS brings them)")
        for p in parts:
            dest = os.path.join(sub, os.path.basename(p))
            if not os.path.exists(dest):
                os.link(p, dest)
        job = {"strategy": self.cfg["strategy"], "deals": lc["deals"], "seed": lc["seed"],
               "lanes": lc["lanes"], "part_nodes": lc["part_nodes"],
               "out": os.path.basename(self.table)}
        if self.cfg.get("tables"):
            job["tables"] = self.cfg["tables"]
        short = self.leaf_job(sub, job, build=False)
        if short:
            raise Refused(f"only {short.get('parts_done')} of {short.get('parts')} reused leaf "
                          f"parts match this strategy file and leaf config: not rebuilding them")
        open(done, "w").close()
        self.say(step="leaf", event="leaf table ready", bytes=os.path.getsize(self.table))

    def slot_tables(self, name: str, slot: dict, build: bool) -> None:
        """A slot's own leaf tables (``leaf_tables``: a leaf job with flop starts, the preflop
        search's), as ``<strategy>.pfleaf`` beside the strategy link. Built in
        ``tables-NAME/``; each part done is kept at the top as ``NAME-part-K.leafpart``, an
        artifact, so a new machine and the Slumbot run (REUSE_ARTIFACTS) find it. With
        ``build`` false (the Slumbot run) every part must be there: the job puts the file
        together and never builds."""
        spec = slot.get("leaf_tables")
        if not spec:
            return
        start = spec.get("start", "flop")
        if start != "flop":
            raise Failed(f"{name}.leaf_tables: start {start!r}; only flop (the turn tables are "
                         f"the gate's)")
        self.link_strategy()
        target = self.strategy + ".pfleaf"
        sub = os.path.join(self.dir, f"tables-{name}")
        os.makedirs(sub, exist_ok=True)
        done = os.path.join(sub, ".assembled")
        if os.path.exists(done) and os.path.exists(target):
            return
        prefix = f"{name}-"
        for p in glob.glob(os.path.join(self.dir, f"{prefix}part-*.leafpart")):
            dest = os.path.join(sub, os.path.basename(p)[len(prefix):])
            if not os.path.exists(dest):
                os.link(p, dest)

        def keep():
            for p in glob.glob(os.path.join(sub, "part-*.leafpart")):
                dest = os.path.join(self.dir, prefix + os.path.basename(p))
                if not os.path.exists(dest):
                    os.link(p, dest)

        out = os.path.basename(target)
        job = {"strategy": self.cfg["strategy"], "start": "flop", "deals": spec["deals"],
               "seed": spec["seed"], "lanes": spec["lanes"],
               "part_nodes": spec.get("part_nodes", 256), "out": out}
        if self.cfg.get("tables"):
            job["tables"] = self.cfg["tables"]
        self.checkpoint(f"{name}-tables")
        t0 = time.time()
        short = self.leaf_job(sub, job, build, keep)
        if short:
            raise Refused(f"only {short.get('parts_done')} of {short.get('parts')} parts of the "
                          f"{name} slot's leaf tables are on the disk (REUSE_ARTIFACTS, "
                          f"{prefix}part-*.leafpart): not building them on this machine")
        if os.path.lexists(target):
            os.unlink(target)
        os.link(os.path.join(sub, out), target)
        open(done, "w").close()
        self.say(step=name, event="leaf tables ready", file=out, bytes=os.path.getsize(target),
                 seconds=round(time.time() - t0, 1))

    def prepare(self, name: str, slot: dict) -> None:
        """A slot's ``prepare`` command (a table to convert, say), once a machine."""
        if not slot.get("prepare"):
            return
        marker = os.path.join(self.dir, f".prepared-{name}")
        if not os.path.exists(marker):
            self.run_engine(fill(slot["prepare"], self.places))
            open(marker, "w").close()

    # --- the checks ---
    def note_peak(self, name: str) -> None:
        """The last engine command's peak memory, as ``peaks.json[name]``."""
        peaks = read_json(self.dir, "peaks.json") or {}
        peaks[name] = self.peak
        write_json(self.dir, "peaks.json", peaks)

    def match(self, name: str, deals: int, seed: int, a: Sequence[str],
              b: Optional[Sequence[str]] = None, shared: bool = False) -> dict:
        """``match-NAME.json``: the agent with options ``a`` against the blueprint, or with
        ``b`` given, against the agent with options ``a`` then ``b`` (side B, search-b);
        ``shared``: both seats draw the same random numbers (``--shared-randomness 1``)."""
        out = f"match-{name}.json"
        done = read_json(self.dir, out)
        if done is not None:
            return done
        tmp = os.path.join(self.dir, f".{out}.tmp")
        args = ["match"] + self.common() + [
            "--deals", deals, "--seed", seed, "--threads", self.cfg.get("threads", 0),
            "--against", "blueprint" if b is None else "search", "--out", tmp] + list(a)
        if b is not None:
            args += side_b(fill(b, self.places))
        if shared:
            args += ["--shared-randomness", "1"]
        t0 = time.time()
        self.run_engine(args)
        os.replace(tmp, os.path.join(self.dir, out))
        self.note_peak(out)
        report = read_json(self.dir, out)
        s = agent_of(report, "search")
        self.say(step=name, file=out, seconds=round(time.time() - t0, 1),
                 bb_per_100=s.get("bb_per_100"), se=s.get("se"),
                 aivat_bb_per_100=(s.get("aivat") or {}).get("bb_per_100"),
                 peak_resident_bytes=self.peak)
        return report

    def bench(self, name: str, spec: dict, agent: Sequence[str]) -> dict:
        """``NAME.json``: ``search bench`` of the agent with options ``agent`` (``hands`` hands
        against the blueprint on ``seed``, one decision at a time on ``threads`` threads), as
        the Phase 7 plan job's bench step plays it."""
        out = f"{name}.json"
        done = read_json(self.dir, out)
        if done is not None:
            return done
        tmp = os.path.join(self.dir, f".{out}.tmp")
        self.run_engine(["bench"] + self.common() + [
            "--hands", spec["hands"], "--seed", spec["seed"], "--threads", spec["threads"],
            "--out", tmp] + list(agent))
        os.replace(tmp, os.path.join(self.dir, out))
        self.note_peak(out)
        report = read_json(self.dir, out)
        self.say(step=name, file=out, seconds=report.get("seconds"),
                 leaf_values=report.get("leaf_values"), peak_resident_bytes=self.peak)
        return report

    def lbr(self, who: str, setting: str, hands: int, seed: int,
            extra: Sequence[str]) -> str:
        """``lbr-WHO-SETTING-SEED.deals`` and ``.json``: LBR against the agent with ``extra``."""
        stem = f"lbr-{who}-{setting}-{seed}"
        deals, summary = os.path.join(self.dir, f"{stem}.deals"), f"{stem}.json"
        if os.path.exists(deals) and read_json(self.dir, summary) is not None:
            return deals
        tmp = os.path.join(self.dir, f".{stem}.deals.tmp")
        out = self.run_engine(["lbr"] + self.common() + [
            "--agent", "search", "--setting", setting, "--hands", hands, "--seed", seed,
            "--out", tmp] + self.agent_args(extra))
        line = [x for x in out.splitlines() if x.lstrip().startswith("{")][-1]
        os.replace(tmp, deals)
        self.note_peak(f"{stem}.deals")
        write_json(self.dir, summary, json.loads(line))
        return deals

    def compare(self, name: str, a: str, b: str) -> dict:
        done = read_json(self.dir, name)
        if done is not None:
            return done
        out = self.run_engine(["compare", a, b])
        v = json.loads([x for x in out.splitlines() if x.lstrip().startswith("{")][-1])
        write_json(self.dir, name, v)
        return v

    def lbr_paired(self, lbr_cfg: dict, seeds_key: str, extra: Sequence[str], label: str) -> dict:
        first, count = lbr_cfg[seeds_key]
        compares = []
        for k in range(1, int(count) + 1):
            seed = int(first) + k - 1
            gate = self.lbr("gate", lbr_cfg["setting"], lbr_cfg["hands"], seed, [])
            opt = self.lbr("preflop", lbr_cfg["setting"], lbr_cfg["hands"], seed, extra)
            compares.append(self.compare(f"compare-preflop-{seed}.json", opt, gate))
            self.say(step=label, runs=k, target_runs=int(count))
        pooled = pool_compares(compares)
        pooled["seeds"] = [int(first), int(first) + int(count) - 1]
        return pooled

    def gate_lbr_deals(self, setting: str, k: int) -> str:
        """The gate run's LBR against the gate agent, run k of a setting (on its seed + k),
        brought by REUSE_ARTIFACTS: what the f16 check's LBR is paired with."""
        return os.path.join(self.dir, f"lbr-search-{setting}-{k}.deals")

    def inputs(self) -> None:
        """Every file the checks read, before anything is played: a launch that forgot one
        (TRAINER_FILES) ends at once, not hours in. The gate run's LBR deals are not needed:
        without them the f16 check plays LBR against L itself (PR #60's fallback), and this
        says so at the start."""
        cfg = self.cfg
        need = [cfg["reproduce"]["reference"]]
        if cfg.get("layout"):
            need += [cfg["layout"]["bench"]["reference"], cfg["layout"]["pilot"]["reference"]]
        missing = [p for p in need if not os.path.exists(p)]
        if missing:
            raise Refused(f"{len(missing)} files the checks read are missing (TRAINER_FILES): "
                          f"{', '.join(missing[:6])}")
        bad = [why for why in map(check_name, cfg.get("no_worse") or {}) if why]
        if bad:
            raise Refused(f"no_worse: {'; '.join(bad)}")
        for name, spec in self.paired_checks():
            lc = spec["lbr"]
            gone = [self.gate_lbr_deals(s, k) for s in sorted(lc["settings"])
                    for k in range(1, int(lc["chunks"]) + 1)]
            gone = [os.path.basename(p) for p in gone if not os.path.exists(p)]
            if gone:
                self.log(f"{len(gone)} of the gate run's LBR deals files are not here "
                         f"(REUSE_ARTIFACTS): the {name} check plays LBR against L for them "
                         f"({', '.join(gone[:4])}{', ...' if len(gone) > 4 else ''})")

    def paired_checks(self) -> List[tuple]:
        """The checks that play H against the gate agent: f16, then the no-worse ones."""
        out = [("f16", self.cfg["f16"])] if self.cfg.get("f16") else []
        return out + list((self.cfg.get("no_worse") or {}).items())

    def layout_check(self, lay: dict, rep: dict, reference: dict) -> dict:
        """PR #60's Part A: the gate agent's bench and the gate run's pilot played again, read
        with the reproduction against the gate run's files (``layout_reading``). A build
        without the layout (its bench doesn't say how its tables are held) is refused."""
        with open(lay["bench"]["reference"], encoding="utf-8") as f:
            gate_bench = json.load(f)
        with open(lay["pilot"]["reference"], encoding="utf-8") as f:
            gate_pilot = json.load(f)
        bench = self.bench("bench", lay["bench"], self.agent_args())
        if bench.get("leaf_values") != "f32":
            raise Refused(f"the layout slot is filled, but this build's bench says leaf_values "
                          f"{bench.get('leaf_values')!r}, not 'f32': it is not built from PR "
                          f"#60, so its layout isn't in it")
        pilot = self.match("pilot", lay["pilot"]["deals"], lay["pilot"]["seed"],
                           self.agent_args())
        return layout_reading(self.rule, {"bench.json": (gate_bench, bench),
                                          "pilot.json": (gate_pilot, pilot),
                                          "match-01.json": (reference, rep)})

    def h_matches(self, prefix: str, first_seed: int, chunks: int, step: int,
                  a: Sequence[str], h: Sequence[str], margin: float, label: str) -> dict:
        reports = []
        for k in range(1, chunks + 1):
            reports.append(self.match(f"{prefix}-{k:02d}", step, first_seed + k, a, h,
                                      shared=True))
            self.say(step=label, chunks=k, target_chunks=chunks)
        return f16_reading(reports, margin)

    def f16_check(self, f16: dict) -> dict:
        """PR #60's Part B: ``h_check`` with f16 leaf values, which H's bench must show."""
        return self.h_check("f16", f16, {"leaf_values": "f16"},
                            "this build doesn't have PR #60's option")

    def no_worse_check(self, name: str, spec: dict) -> dict:
        """A no-worse check (Kevin's bar, CLAUDE.md, 29 Nov 2026): ``h_check`` with the
        check's options, whose bench must show ``bench.expect``."""
        return self.h_check(name, spec, spec["bench"].get("expect") or {},
                            "this build doesn't have these options, or ignores them")

    def h_check(self, name: str, spec: dict, expect: dict, missing: str) -> dict:
        """H (the gate agent with ``args``, side B) against L (the gate agent, side A) with
        shared randomness: H's bench, the pilot and the size it gives, the match and (if it
        passes) its repeat, LBR against H, and a chunk of H against the blueprint. Its files
        are named after the check (``bench-NAME.json``, ``match-NAME-01.json``, ...). It
        stops after the bench if the bench doesn't show ``expect`` (a build without the
        options), and after the pilot if that wasn't played with shared randomness."""
        a, h = self.agent_args(), fill(spec["args"], self.places)
        margin = float(spec["margin_bb_per_100"])
        result = {"args": h, "margin_bb_per_100": margin, "error": None, "passes": False,
                  "bench": None, "size": None, "main": None, "repeat": None, "lbr": None,
                  "blueprint": None}
        bench = self.bench(f"bench-{name}", spec["bench"], a + h)
        result["bench"] = {"file": f"bench-{name}.json",
                           "peak_resident_bytes": bench.get("peak_resident_bytes"),
                           "seconds": bench.get("seconds"),
                           "decision_ms_p95": {s: (bench.get(s) or {}).get("decision_ms_p95")
                                               for s in STREETS}}
        for k in expect:
            result["bench"][k] = bench.get(k)
        gate = read_json(self.dir, "bench.json")
        if name != "f16":
            result["bench"]["expect"] = expect
            result["bench"]["times"] = bench_times(gate, bench) if gate else None
        wrong = expected_fields(bench, expect)
        if wrong:
            result["error"] = f"H's bench says {'; '.join(wrong)}: {missing}"
            return result
        pc = spec["pilot"]
        pilot = self.match(f"{name}-pilot", pc["deals"], pc["seed"], a, h, shared=True)
        if (pilot.get("config") or {}).get("shared_randomness") is not True:
            result["error"] = "the pilot was not played with shared randomness: this build " \
                              "doesn't have PR #60's --shared-randomness"
            return result
        size = f16_size(pilot, spec["size"], margin)
        result["size"] = size
        step = int(spec["size"]["step"])
        chunks = size["deals"] // step
        self.say(step=f"{name}-size", deals=size["deals"], sd_per_deal=size["sd_per_deal"])
        result["main"] = self.h_matches(name, int(spec["seed"]), chunks, step, a, h, margin,
                                        name)
        if result["main"]["passes"]:
            result["repeat"] = self.h_matches(f"{name}-repeat", int(spec["repeat_seed"]), chunks,
                                              step, a, h, margin, f"{name}-repeat")
        lc = spec["lbr"]
        compares, fresh = {}, {}
        for setting, base in sorted(lc["settings"].items()):
            compares[setting], fresh[setting] = [], {}
            for k in range(1, int(lc["chunks"]) + 1):
                seed = int(base) + k
                mine = self.lbr(name, setting, lc["hands"], seed, h)
                c, why = self.h_lbr_pair(name, setting, k, seed, int(lc["hands"]), mine)
                compares[setting].append(c)
                if why:
                    fresh[setting][str(k)] = why
                self.say(step=f"{name}-lbr", setting=setting, runs=k,
                         target_runs=int(lc["chunks"]))
        result["lbr"] = f16_lbr_reading(compares, float(lc["z"]))
        for setting, r in result["lbr"].items():
            r["seeds"] = [int(lc["settings"][setting]) + 1,
                          int(lc["settings"][setting]) + int(lc["chunks"])]
            r["paired_with"] = ("the gate run's deals" if not fresh[setting] else
                                "LBR against L played here" if len(fresh[setting]) ==
                                int(lc["chunks"]) else "both")
            r["played_here"] = fresh[setting]
        bp = spec["blueprint"]
        r = self.match(f"{name}-blueprint", bp["deals"], bp["seed"], a + h)
        s = agent_of(r, "search")
        peaks = read_json(self.dir, "peaks.json") or {}
        result["blueprint"] = {"file": f"match-{name}-blueprint.json",
                               "bb_per_100": s.get("bb_per_100"), "se": s.get("se"),
                               "aivat": s.get("aivat"),
                               "peak_resident_bytes": peaks.get(f"match-{name}-blueprint.json")}
        result["passes"] = f16_passes(result)
        return result

    def h_lbr_pair(self, name: str, setting: str, k: int, seed: int, hands: int,
                   mine: str) -> tuple:
        """LBR against H, run k of a setting, paired with the gate run's LBR against the gate
        agent on the same seed (``compare-NAME-SETTING-K.json``). PR #60's fallback: if that
        file is missing, or ``search compare`` finds it was not played on the same deals,
        LBR against L is played here on the same seed (``lbr-gate-SETTING-SEED``, the same run
        as the preflop check's on a seed both play, and every check's) and H is paired with
        that (``compare-NAME-fresh-SETTING-K.json``). The comparison and why it fell back."""
        gate, why = self.gate_lbr_deals(setting, k), None
        notes_file = f"{name}-fallback.json"
        if read_json(self.dir, f"compare-{name}-fresh-{setting}-{k}.json") is not None:
            why = (read_json(self.dir, notes_file) or {}).get(f"{setting}-{k}") \
                or "the gate run's deals could not be used"
        elif not os.path.exists(gate):
            why = f"{os.path.basename(gate)} is not here"
        else:
            try:
                return self.compare(f"compare-{name}-{setting}-{k}.json", mine, gate), None
            except Failed as e:
                why = f"{os.path.basename(gate)} was not played on the same deals ({e})"
        notes = read_json(self.dir, notes_file) or {}
        if notes.get(f"{setting}-{k}") != why:
            notes[f"{setting}-{k}"] = why
            write_json(self.dir, notes_file, notes)
        self.log(f"{name} LBR {setting} run {k}: {why}; LBR against L is played here")
        theirs = self.lbr("gate", setting, hands, seed, [])
        return self.compare(f"compare-{name}-fresh-{setting}-{k}.json", mine, theirs), why

    def stop_checks(self, decision: dict, end: dict) -> None:
        """A check that bars the Slumbot match failed: decision.json says so, and the job ends."""
        decision["slumbot_agent"] = None
        write_json(self.dir, "decision.json", decision)
        self.end(end)

    def checks(self) -> None:
        cfg = self.cfg
        self.checkpoint("inputs")
        self.inputs()
        self.leaf()
        rep_cfg = cfg["reproduce"]
        with open(rep_cfg["reference"], encoding="utf-8") as f:
            reference = json.load(f)
        decision = {"stage": "checks", "fingerprint": self.fingerprint,
                    "gate_agent": self.agent_args(), "no_harm_rule": self.rule,
                    "reproduced": None, "layout": None, "preflop": None, "f16": None}
        exact = self.rule == "exact"

        # 1. The gate agent plays Phase 7's first chunk as it did.
        self.checkpoint("reproduce")
        rep = self.match("reproduce", rep_cfg["deals"], rep_cfg["seed"], self.agent_args())
        diffs = same_play(reference, rep, exact)
        decision["reproduced"] = not diffs
        write_json(self.dir, "check-reproduce.json", {
            "passes": not diffs, "differences": diffs[:100], "rule": self.rule,
            "bit_identical": not same_play(reference, rep, exact=True),
            "reference": rep_cfg["reference"],
            "seconds": rep["timing"]["seconds"],
            "reference_seconds": reference["timing"]["seconds"]})
        if diffs:
            self.stop_checks(decision, {
                "end": "the reproduction failed: no other check, and no Slumbot match",
                "differences": diffs[:20]})
            return
        slumbot_agent = self.agent_args()
        slumbot_slots = {}

        # 2. PR #60's Part A: the bench and the pilot too, as the gate run played them.
        lay = cfg.get("layout")
        if lay:
            self.checkpoint("layout")
            result = self.layout_check(lay, rep, reference)
            decision["layout"] = result
            write_json(self.dir, "check-layout.json", result)
            if not result["passes"]:
                self.stop_checks(decision, {
                    "end": "the layout check failed: this build doesn't play as the gate run "
                           "did; no other check, and no Slumbot match",
                    "differences": {k: v["differences"][:20]
                                    for k, v in result["files"].items() if v["differences"]}})
                return

        # 3. Preflop search of off-menu raises: no harm, then LBR wins less, twice.
        pre = cfg.get("preflop")
        if pre:
            self.checkpoint("preflop")
            self.slot_tables("preflop", pre, build=True)
            self.prepare("preflop", pre)
            r = self.match("preflop", rep_cfg["deals"], rep_cfg["seed"],
                           self.agent_args(pre["args"]))
            d = same_play(rep, r, exact)
            result = {"no_harm": {"passes": not d, "differences": d[:100],
                                  "bit_identical": not same_play(rep, r, exact=True)},
                      "args": fill(pre["args"], self.places), "lbr": None, "repeat": None,
                      "pass_z": pre["pass_z"], "passes": False}
            if not d:
                main = self.lbr_paired(pre["lbr"], "seeds", pre["args"], "preflop-lbr")
                result["lbr"] = main
                if main["z"] is not None and main["z"] <= pre["pass_z"]:
                    rpt = self.lbr_paired(pre["lbr"], "repeat_seeds", pre["args"],
                                          "preflop-repeat")
                    result["repeat"] = rpt
                    result["passes"] = rpt["z"] is not None and rpt["z"] <= pre["pass_z"]
            decision["preflop"] = result
            write_json(self.dir, "check-preflop.json", result)
            if result["passes"]:
                slumbot_agent += fill(pre["args"], self.places)
                slumbot_slots["preflop"] = pre

        decision["slumbot_agent"] = slumbot_agent
        decision["slumbot_slots"] = slumbot_slots
        decision["f16"] = "pending" if cfg.get("f16") else None
        nw = cfg.get("no_worse") or {}
        if nw:
            decision["no_worse"] = {name: "pending" for name in nw}
        write_json(self.dir, "decision.json", decision)
        self.say(step="decision", slumbot_agent=slumbot_agent)

        # 4. PR #60's Part B: f16 leaf values, no worse than f32. Reported only.
        f16 = cfg.get("f16")
        if f16:
            self.checkpoint("f16")
            result = self.f16_check(f16)
            decision["f16"] = result
            write_json(self.dir, "check-f16.json", result)
            write_json(self.dir, "decision.json", decision)

        # 5. No-worse checks: Part B's design for other options. Reported only.
        for name, spec in nw.items():
            self.checkpoint(f"no_worse-{name}")
            result = self.no_worse_check(name, spec)
            decision["no_worse"][name] = result
            write_json(self.dir, f"check-{name}.json", result)
            write_json(self.dir, "decision.json", decision)
        self.end({"end": "checks done", "reproduced": True,
                  "slumbot_agent": slumbot_agent})

    # --- the Slumbot match ---
    def load_token(self) -> dict:
        try:
            with open(os.path.join(self.dir, TOKEN_FILE), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def save_token(self, state: dict) -> None:
        path = os.path.join(self.dir, TOKEN_FILE)
        tmp = os.path.join(self.dir, f".{TOKEN_FILE}.tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f)
        os.replace(tmp, path)

    def stage_hands(self, stage: str) -> List[dict]:
        hands = []
        for path in sorted(glob.glob(os.path.join(self.dir, f"slumbot-{stage}-*.jsonl"))):
            HandLog(path).repair()
            hands += hands_in(read_log(path))
        return hands

    def play_stage(self, stage: str, target: int, client: SlumbotClient, bot: SearchBot,
                   done_before: int, total: int) -> Optional[List[dict]]:
        """Play ``stage`` up to ``target`` hands; its hands, or None when it paused (outage)."""
        sc = self.cfg["slumbot"]
        seg = int(sc.get("segment_hands", 200))
        outage = sc.get("outage") or {}
        waits = [60.0 * m for m in outage.get("waits_minutes", [1, 2, 4, 8, 15])]
        pause_after = 60.0 * float(outage.get("pause_after_minutes", 120))
        hands = self.stage_hands(stage)
        n = len(hands)
        raw = sum(h["winnings"] for h in hands)
        aborts, token_resets, outage_since, tries = 0, 0, None, 0
        state = self.load_token()
        if state.get("in_hand") and state.get("stage") == stage:
            self.segment(stage, n, seg).append({"type": "note", "time": _now(),
                                                "event": "hand_cut_off", "hand": n + 1})
        while n < target:
            if self.stop.is_set():
                raise Stopped()
            log = self.segment(stage, n, seg)
            self.save_token({"token": client.token, "in_hand": True, "stage": stage,
                             "hand": n + 1})
            try:
                rec = play_hand(client, bot, n + 1)
            except TokenRefused as e:
                rec = None
                token_resets += 1
                if token_resets > 3:
                    raise Refused(f"the token was refused {token_resets} times: {e}")
                log.append({"type": "note", "time": _now(), "event": "new_token",
                            "detail": "the saved token was refused; a new server session"})
                client.token = None
            except (SlumbotRejected, Desync, ActionParseError, ValueError) as e:
                rec = None
                aborts += 1
                log.append({"type": "aborted", "time": _now(), "hand": n + 1,
                            "reason": str(e)[:500]})
                self.log(f"{stage} hand {n + 1} aborted: {e}")
            except SlumbotError as e:
                rec = None
                now = self.clock()
                outage_since = now if outage_since is None else outage_since
                log.append({"type": "note", "time": _now(), "event": "outage",
                            "detail": str(e)[:300], "minutes": (now - outage_since) / 60})
                if now - outage_since >= pause_after:
                    write_json(self.dir, "paused.json", {
                        "stage": stage, "hands": n, "minutes": (now - outage_since) / 60,
                        "detail": str(e)[:300], "time": _now()})
                    self.say(event="paused", stage=stage, hands=n)
                    return None
                wait = waits[min(tries, len(waits) - 1)]
                tries += 1
                self.log(f"Slumbot unreachable ({e}); trying again in {wait / 60:g} min")
                if self.wait(wait):
                    raise Stopped()
            if rec is not None:
                rec.setdefault("engine", [])
                rec.setdefault("all_in_equity", None)
                rec["stage"] = stage
                log.append(rec)
                hands.append(rec)
                n += 1
                raw += rec["winnings"]
                aborts, outage_since, tries = 0, None, 0
                if n % 20 == 0 or n == target:
                    self.say(step=stage, iterations=done_before + n, target_iterations=total,
                             hands=n, target_hands=target,
                             raw_bb_per_100=round(raw / n, 2))  # chips a hand = bb/100
            if aborts >= MAX_ABORTS_IN_A_ROW:
                raise Refused(f"{aborts} {stage} hands in a row could not be finished")
            self.save_token({"token": client.token, "in_hand": False, "stage": stage,
                             "hand": n})
        return hands

    def segment(self, stage: str, n: int, seg: int) -> HandLog:
        return HandLog(os.path.join(self.dir, f"slumbot-{stage}-{n // seg + 1:03d}.jsonl"))

    def slumbot(self) -> int:
        sc = self.cfg["slumbot"]
        decision = read_json(self.dir, "decision.json")
        if not decision or decision.get("stage") != "checks":
            raise Refused("no decision.json from the checks run on the disk (REUSE_ARTIFACTS "
                          "brings it)")
        if decision.get("reproduced") is not True or not decision.get("slumbot_agent"):
            raise Refused("the checks run did not reproduce Phase 7's chunk: no Slumbot match")
        paused = os.path.join(self.dir, "paused.json")
        if os.path.exists(paused):
            os.unlink(paused)
            self.log("going on after a pause")
        self.leaf()
        # The slots the match plays: their tables (from the checks run's parts) and prepare.
        for name, slot in sorted((decision.get("slumbot_slots") or {}).items()):
            self.slot_tables(name, slot, build=False)
            self.prepare(name, slot)
        agent = [str(a) for a in decision["slumbot_agent"]]
        argv = [self.engine_bin, "serve"] + self.common() + [
            "--threads", str(sc.get("threads", 8))] + agent
        self.checkpoint("serve")
        engine = Engine(argv, stderr=self.err)
        try:
            info = dict(engine.info)
            info["agent_args"] = agent
            info["checks_fingerprint"] = decision.get("fingerprint")
            write_json(self.dir, "slumbot-agent.json", info)
            state = self.load_token()
            client = SlumbotClient(token=state.get("token"), transport=self.transport,
                                   min_interval=float(sc.get("min_interval", 1.0)),
                                   **({"sleep": self._sleep, "clock": self.clock}
                                      if self._sleep is not None else {}))
            pilot_n, main_n = int(sc["pilot"]["hands"]), int(sc["match"]["hands"])
            total = pilot_n + main_n
            bot = SearchBot(engine, seed=int(sc["seed"]))

            self.checkpoint("pilot")
            pilot = self.play_stage("pilot", pilot_n, client, bot, 0, total)
            if pilot is None:
                return 0
            report = luck.report(pilot)
            report["chosen"] = luck.choose(report, sc.get("measures", luck.MEASURES))
            write_json(self.dir, "pilot.json", report)
            self.say(step="pilot", chosen=report["chosen"],
                     se={m: report[m].get("se") for m in luck.MEASURES})

            self.checkpoint("main")
            bot.seed = int(sc["seed"]) + 1
            main = self.play_stage("main", main_n, client, bot, pilot_n, total)
            if main is None:
                return 0
            result = luck.report(main)
            result["decides"] = luck.judge(result, report["chosen"],
                                           float(sc["match"]["pass_if_z_above"]))
            result["bot_fixes"] = dict(bot.fixes)
            write_json(self.dir, "slumbot.json", result)
            self.end({"end": "match played", "decides": result["decides"]})
        finally:
            engine.close()
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.slumbot.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--engine", default=None, help="the search binary (default: "
                                                   "PSCLOUD_ENGINE_BIN)")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = Job(json.loads(text), a.checkpoint_dir, resume=a.resume,
              engine=engine_binary(a.engine), config_text=text)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
