"""The Phase 7 Slumbot job on a tools/cloud machine (``docs/research/runs/phase7_slumbot/``): the
bundled checks, or the Slumbot match, under the tools/cloud trainer contract::

    python3 -m tools.slumbot.job --config F --checkpoint-dir D [--resume] [--engine BIN]

The engine is the ``search`` binary (``--engine``, else PSCLOUD_ENGINE_BIN, which tools/cloud
sets when TRAINER_PYTHON_MODULE names this module). The config's ``stage`` picks the run:

**checks** (``checks.json``), in this order, each a file in D:

1. ``leaf``: the leaf table file put together from the parts already on the disk (another
   run's, through REUSE_ARTIFACTS). A part missing or not matching ends the job: it never
   builds parts. The tables go in ``leaf/`` beside a link to the strategy file, under the
   names the engine looks for (``<strategy file name>.leaf``, and ``.pfleaf`` for a slot's
   preflop tables), so every command loads them as ``search`` does by itself (no ``--leaf``).
2. ``reproduce``: the gate agent against the blueprint on Phase 7's first gate chunk
   (``match-reproduce.json``), the same play as Phase 7's ``match-01.json`` (``same_play``).
   If not, the job ends there: nothing else is judged and no Slumbot match may start.
3. ``layout`` (a slot for the faster leaf table layout): the same chunk with its options,
   the same play again. It decides whether the Slumbot match uses them.
4. ``preflop`` (a slot for preflop search of off-menu raises): its preflop leaf tables built
   (``leaf_tables``, a leaf job with flop starts; the parts are kept as artifacts,
   ``preflop-part-K.leafpart``, for a new machine and for the Slumbot run), then the same
   chunk with its options, the same play (no harm: the blueprint never raises off the menu);
   then LBR against the gate agent and against it with the option, on the same seeds, paired
   (``compare-preflop-K.json``), and again on fresh seeds. It decides whether the Slumbot
   match uses the option.
5. ``decision.json``: what the Slumbot run plays (``slumbot_agent``), written before f16.
6. ``f16`` (a slot for f16 leaf values): the gate agent against itself with the option, in
   chunks, judged no worse. Reported; it decides nothing for the Slumbot match.

**slumbot** (``slumbot.json``): ``decision.json`` must be on the disk (the checks run's,
through REUSE_ARTIFACTS) and say the reproduction passed. Then the leaf table, the tables and
``prepare`` of each slot the match plays (``slumbot_slots``; their parts from the checks run,
never built here), ``search serve``
with ``decision.json``'s agent, a pilot (its own hands, never pooled) that picks the luck
measure with the smallest SE (``luck.py``), and the match on that measure. The hands go to
``slumbot-<stage>-NNN.jsonl`` (``segment_hands`` each, so an upload stays small), one request a
second at most (``SlumbotClient``). The API token is ``slumbot.token`` in D: never an artifact
and never in a log.

"The same play" (checks 1, 2 and 3a) is ``same_play``: everything that follows from the actions
played equal, AIVAT to 1e-6 bb/100 (``no_harm_rule`` "same_play", the default), or every figure
equal (``no_harm_rule`` "exact"). Whether a result is bit for bit the same is recorded either way.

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
# (the parallel flop solver's order of sums), so they are compared to this, in bb/100. The rest
# of a report follows from the actions played and must be the same (to rounding).
AIVAT_TOLERANCE = 1e-6
FLOAT_TOLERANCE = 1e-9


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


def leaf_with_preflop(args: Sequence[str]) -> Optional[str]:
    """Which side of an engine command line has ``--leaf FILE`` with ``--preflop on``, if one
    does. ``--leaf`` loads the agent through ``SearchAgent::with_leaf_file``, which doesn't load
    the preflop leaf tables (``<strategy>.pfleaf``) as ``with_leaf_tables`` does since PR 58,
    so the agent would play the blueprint before the flop without a word. Side B
    (``--against search``) has side A's options unless its own ``--b-NAME`` replace them."""
    a, b = {}, {}
    args = [str(x) for x in args]
    for i, x in enumerate(args):
        if x.startswith("--"):
            value = args[i + 1] if i + 1 < len(args) and not args[i + 1].startswith("--") else ""
            (b if x.startswith("--b-") else a)[x[4:] if x.startswith("--b-") else x[2:]] = value
    sides = {"A": a, "B": dict(a, **b)}
    for name, o in sides.items():
        if o.get("preflop") == "on" and "leaf" in o:
            return name
    return None


# --- reading match reports ------------------------------------------------------------------------

def agent_of(report: dict, name: str) -> dict:
    for r in report["results"]:
        if r["agent"] == name:
            return r
    raise KeyError(f"a match report without {name}")


def _close(a, b, tol) -> bool:
    if a is None or b is None:
        return a is b
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def same_play(ref: dict, new: dict, exact: bool = False) -> List[str]:
    """How ``new`` differs from ``ref`` beyond what a re-solve may change: the deals, the seed,
    each agent's counts, plain and all-in-equity figures by seat (to rounding), and AIVAT to
    AIVAT_TOLERANCE bb/100 (with ``exact``, every figure equal). An empty list: the same play."""
    ftol, atol = (0.0, 0.0) if exact else (FLOAT_TOLERANCE, AIVAT_TOLERANCE)
    out = []
    for key in ("deals", "hands"):
        if ref.get(key) != new.get(key):
            out.append(f"{key}: {ref.get(key)} then {new.get(key)}")
    for key in ("seed", "stack", "small_blind", "big_blind", "duplicate", "all_in_equity",
                "max_runouts"):
        if ref["config"].get(key) != new["config"].get(key):
            out.append(f"config.{key}: {ref['config'].get(key)} then {new['config'].get(key)}")
    if ref.get("agents") != new.get("agents"):
        return out + [f"agents: {ref.get('agents')} then {new.get('agents')}"]
    for name in ref["agents"]:
        a, b = agent_of(ref, name), agent_of(new, name)
        for key in ("hands", "illegal_actions"):
            if a.get(key) != b.get(key):
                out.append(f"{name}.{key}: {a.get(key)} then {b.get(key)}")
        for key in ("actual_bb_per_100", "actual_se", "bb_per_100", "se", "plain_se"):
            if not _close(a.get(key), b.get(key), ftol):
                out.append(f"{name}.{key}: {a.get(key)} then {b.get(key)}")
        for sa, sb in zip(a.get("by_seat") or [], b.get("by_seat") or []):
            for key in ("bb_per_100", "se"):
                if sa.get("hands") != sb.get("hands") or \
                        not _close(sa.get(key), sb.get(key), ftol):
                    out.append(f"{name}.by_seat[{sa.get('seat')}].{key}: {sa.get(key)} then "
                               f"{sb.get(key)}")
        va, vb = a.get("aivat") or {}, b.get("aivat") or {}
        for key in ("corrected_decisions", "unknown_decisions", "unexplained_decisions"):
            if va.get(key) != vb.get(key):
                out.append(f"{name}.aivat.{key}: {va.get(key)} then {vb.get(key)}")
        for key in ("bb_per_100", "se", "minus_main", "minus_main_se"):
            x, y = va.get(key), vb.get(key)
            if (x is None) != (y is None) or (x is not None and abs(x - y) > atol):
                out.append(f"{name}.aivat.{key}: {x} then {y}")
    return out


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

class Job:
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
        side = leaf_with_preflop(args)
        if side:
            raise Failed(f"side {side} has --leaf with --preflop on: that loader leaves out the "
                         f"preflop leaf tables (put the tables beside the strategy link instead)")
        cmd = [self.engine_bin] + [str(a) for a in args]
        self.log("running " + " ".join(cmd[1:3]) + " ...")
        self.child = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=self.err, text=True)
        lines = []
        try:
            for line in self.child.stdout:
                lines.append(line)
                if watch and line.lstrip().startswith("{"):
                    try:
                        watch(json.loads(line))
                    except ValueError:
                        pass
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
        os.makedirs(self.dir, exist_ok=True)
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
            if self.cfg["stage"] == "checks":
                self.checks()
            elif self.cfg["stage"] == "slumbot":
                return self.slumbot()
            else:
                self.log(f"unknown stage {self.cfg['stage']!r}")
                return 2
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
    def match(self, name: str, deals: int, seed: int, a: Sequence[str],
              b: Optional[Sequence[str]] = None) -> dict:
        """``match-NAME.json``: the agent with options ``a`` against the blueprint, or with
        ``b`` given, against the agent with options ``a`` then ``b`` (side B, search-b)."""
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
        t0 = time.time()
        self.run_engine(args)
        os.replace(tmp, os.path.join(self.dir, out))
        report = read_json(self.dir, out)
        s = agent_of(report, "search")
        self.say(step=name, file=out, seconds=round(time.time() - t0, 1),
                 bb_per_100=s.get("bb_per_100"), se=s.get("se"),
                 aivat_bb_per_100=(s.get("aivat") or {}).get("bb_per_100"))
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

    def checks(self) -> None:
        cfg = self.cfg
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
            decision["slumbot_agent"] = None
            write_json(self.dir, "decision.json", decision)
            self.end({"end": "the reproduction failed: no other check, and no Slumbot match",
                      "differences": diffs[:20]})
            return
        slumbot_agent = self.agent_args()
        slumbot_slots = {}

        # 2. The faster layout: the same play, faster.
        lay = cfg.get("layout")
        if lay:
            self.checkpoint("layout")
            self.slot_tables("layout", lay, build=True)
            self.prepare("layout", lay)
            r = self.match("layout", rep_cfg["deals"], rep_cfg["seed"],
                           self.agent_args(lay["args"]))
            d = same_play(rep, r, exact)
            decision["layout"] = {"passes": not d, "differences": d[:100],
                                  "bit_identical": not same_play(rep, r, exact=True),
                                  "args": fill(lay["args"], self.places),
                                  "seconds": r["timing"]["seconds"],
                                  "speed_up": rep["timing"]["seconds"] / r["timing"]["seconds"]}
            write_json(self.dir, "check-layout.json", decision["layout"])
            if not d:
                slumbot_agent += fill(lay["args"], self.places)
                slumbot_slots["layout"] = lay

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
        write_json(self.dir, "decision.json", decision)
        self.say(step="decision", slumbot_agent=slumbot_agent)

        # 4. f16 leaf values, no worse than f32. Reported only.
        f16 = cfg.get("f16")
        if f16:
            self.checkpoint("f16")
            self.slot_tables("f16", f16, build=True)
            self.prepare("f16", f16)
            reports = [self.match(f"f16-{k:02d}", f16["deals"], int(f16["seed"]) + k,
                                  self.agent_args(), f16["args"])
                       for k in range(1, int(f16["chunks"]) + 1)]
            p = pool(reports, "search")
            d = p["decides"]
            # Side A is f32 (search), B f16 (search-b): f16's edge is minus A's.
            edge, se = -d["bb_per_100"], d["se"]
            z = edge / se if se > 0 else None
            result = {"measure": p["measure"], "f16_bb_per_100": edge, "se": se, "z": z,
                      "lower_bound": edge - 2.5 * se, "z_floor": f16["z"],
                      "margin_bb_per_100": f16["margin_bb_per_100"], "pooled": p,
                      "args": fill(f16["args"], self.places)}
            result["passes"] = z is not None and z > f16["z"] and \
                edge - 2.5 * se > -float(f16["margin_bb_per_100"])
            decision["f16"] = result
            write_json(self.dir, "check-f16.json", result)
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
        side = leaf_with_preflop(argv)
        if side:
            raise Refused("the agent has --leaf with --preflop on: that loader leaves out the "
                          "preflop leaf tables")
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
                                           float(sc["match"]["pass_z"]))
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
