"""Phase 8's two cheap checks on Mark 3, the six-max 1,024M blueprint, on a tools/cloud machine
(``docs/research/runs/phase8/CHECKS.md``, the pre-registration, and LAUNCH_CHECKS.md), under the
tools/cloud trainer contract::

    python3 -m tools.phase8_checks.job --config F --checkpoint-dir D [--resume] [--engine BIN]

One module, two configs (``"kind"``):

- ``iterations`` (``checks-iterations.json``): do the calibration's 4,096M and 2,048M files beat
  the 1,024M one?
- ``a5`` (``checks-a5.json``, IDEAS.md A5): does Mark 3 thresholded (5, 10 or 15%) or purified
  beat Mark 3 as trained? The four variants are written on the machine by ``blueprint
  post-process``; one is chosen on data that is never judged (a selection match), and only it
  is judged.

A candidate passes, as rule 1 asks of a strength claim, if all three conditions hold, each in
a run and in a repeat on fresh seeds:

1. the arena: the candidate at one seat among five of the base (``blueprint table-match``),
   z >= 2.5 on the plain figure (the duplicate result; Phase 8 reads it, not AIVAT);
2. the held-out tables (``tools/compare.py``, the candidate in the app's seat against the base
   in the same seat on the same seeds): the four held-out tables pooled on the "replayed 6
   times" figure, z >= 2.5;
3. BR6: BR6 wins less against the candidate than against the base (the mean of six seats, the
   point estimate, as rule 1 words it), trained for the same iterations a seat against both.

The steps run in that order. A candidate that fails the arena or the tables is measured no
further (its later steps are skipped, so a fail costs less than a pass); if no candidate is
left after the tables, BR6 isn't run at all. A candidate that passes the arena and the tables
but not BR6 is measured to the end and reported as a sacrifice: stronger but easier to
exploit, a question for Kevin, never a pass.

The config holds what was pre-registered. Before anything is measured the job derives from the
inputs (TRAINER_FILES puts the repo's copies on the machine), by the pre-registered rules, what
the config states, and refuses (exit 2) on any difference:

- the base is part 1's certified file (``gate-plan.json``: its last gate file), at the size its
  stage line gives (``stages.jsonl``) and with part 1's sha256;
- each ``iterations`` candidate is a later stage of the same run, at its stage line's size;
  each ``a5`` candidate is ``purify`` or ``threshold:T`` with T in (0, 1);
- BR6's iterations a seat: part 1's BR6 against the 1,024M file on its first training seed
  (600 s a seat on 64 threads, the files ``gate-g3-1024M-t1-seat<K>.json``) divided by the
  config's ``divide``, rounded to ``round_to``. Iterations, not seconds, so the budget is the
  same on any machine.

The base and the ``iterations`` candidates must be in D (REUSE_ARTIFACTS puts them there from
the six-lean-1 run); their sha256 go in ``checks-plan.json`` at the first start and are checked
at every start after. The machine's memory must hold the biggest step (``memory.need_gb``).
Then the steps, each with its result in D (``checks-<step>.json``):

1. ``checks-bindings.json``: the Python bindings for tools/compare.py, built on the machine as
   G4 builds them (``tools/phase8_gate/g4.py``), kept as ``checks-pokerscribe_engine.abi3.so``.
2. ``a5`` only: ``checks-post-<id>.json`` (each variant written as ``a5-<id>.bps`` in D, not
   uploaded: a new machine writes it again and its sha256 must be the same), then
   ``checks-select-<id>.json`` (each variant among five of the base, the selection's deals and
   seed) and ``checks-choice.json``: the variant with the highest plain figure, if it is above
   0; else no variant is judged and the check ends there (A5 fails).
3. ``checks-arena-<id>.json`` for each candidate, then ``checks-arena-repeat-<id>.json``.
4. ``checks-tables-<seed>-<id>-<table>.json``: each held-out table, the run's seed, then the
   repeat's (one command a table, as G4).
5. ``checks-br6-<id>-t<seed>-seat<K>.json``: ``respond --seat K --iterations I_K --seed T``,
   then ``respond-value --seat K --hands H --seed V + K``; the base first, then each candidate
   left, on the run's seeds, then all again on the repeat's. A response is scratch, deleted
   once measured.
6. ``checks-summary.json`` and ``checks-summary.md``: every figure, each condition's state,
   each candidate's verdict and what it would change (``CHECKS.md``, question 3). Rewritten
   after every step (``complete`` false until the end, when the job exits 0).

A result is written whole and never measured again, here or on a new machine (ARTIFACT_PATTERNS
has ``checks-*``). ``checks-job.json`` holds the fingerprint of the config and the inputs;
another is refused. On SIGTERM the command running is killed (with its process group), its
result isn't written, the scratch folder ``D/checks/`` is removed and the job exits 75; the
restart runs only what is left. The engine commands' peak memory goes in ``checks-peaks.json``,
the machine's memory during the Python ones in ``checks-memory.json``. After every step a
progress line (``iterations``: the steps done, of ``target_iterations``, the steps still
planned) goes to stdout, for ``watch``.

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
from typing import Callable, Dict, List, Optional, Sequence

from tools.calibration.job import (EXIT_STOPPED, Failed, Stopped, engine_binary, match_reading,
                                   read_json, stage_name, write_json, write_text)
from tools.phase8_gate import g4
from tools.phase8_gate.job import (PLAYERS, Refused, br6_win, condition, parse_lines, sha256_of,
                                   short, words)

FORMAT = "phase8-checks/1"
KINDS = ("iterations", "a5")
SCRATCH = "checks"
PREFIX = "checks-"
JOB = PREFIX + "job.json"
PLAN = PREFIX + "plan.json"
PEAKS = PREFIX + "peaks.json"
MEMORY = PREFIX + "memory.json"
BINDINGS = PREFIX + "bindings.json"
CHOICE = PREFIX + "choice.json"
SUMMARY = PREFIX + "summary.json"
SUMMARY_MD = PREFIX + "summary.md"
GB = 1e9
INPUTS = ("stages", "gate_plan")
DECIDES = ("A pass is a strength claim under rule 1 (2.5 SE in paired simulation on the held-out "
           "tables and in the arena, BR6 winning less, each repeated on fresh seeds). It "
           "changes nothing by itself: what a pass would change is Kevin's call (CHECKS.md, "
           "question 3). A sacrifice (stronger, but BR6 wins more) goes to Manager Fred for "
           "Kevin before anything is applied.")


# --- names ---------------------------------------------------------------------------------------

def how_id(how: str) -> str:
    """A post-processing in file and step names: ``threshold:0.1`` is threshold-0.1."""
    return how.replace(":", "-")


def post_file(cid: str) -> str:
    return f"a5-{cid}.bps"


def post_name(cid: str) -> str:
    return f"{PREFIX}post-{cid}.json"


def select_name(cid: str) -> str:
    return f"{PREFIX}select-{cid}.json"


def arena_name(cid: str, repeat: bool) -> str:
    return f"{PREFIX}arena-{'repeat-' if repeat else ''}{cid}.json"


def table_name(seed: int, cid: str, table: str) -> str:
    return f"{PREFIX}tables-{seed}-{cid}-{table}.json"


def br6_name(cid: str, train_seed: int, seat: int) -> str:
    return f"{PREFIX}br6-{cid}-t{train_seed}-seat{seat}.json"


# --- the plan (pure) ------------------------------------------------------------------------------

def stage_bytes(stages: Sequence[dict]) -> Dict[int, int]:
    """Each stage's strategy file size, from ``stages.jsonl``."""
    out: Dict[int, int] = {}
    for line in stages:
        if line.get("event") == "stage" and line.get("strategy_bytes"):
            out.setdefault(int(line["iterations"]), int(line["strategy_bytes"]))
    return out


def check_how(how: str) -> str:
    """``purify``, or ``threshold:T`` with T strictly between 0 and 1 (``blueprint
    post-process``'s own rule); Refused otherwise."""
    if how == "purify":
        return how
    kind, _, at = how.partition(":")
    try:
        t = float(at)
    except ValueError:
        t = float("nan")
    if kind != "threshold" or not 0.0 < t < 1.0:
        raise Refused(f"the A5 candidate {how!r} is not purify or threshold:T with T in (0, 1)")
    return how


def br6_budget(seats: Sequence[dict], base: int, b: dict) -> dict:
    """BR6's iterations a seat: part 1's BR6 against the base on its first training seed
    (``seats``, seat 0 to 5), divided by ``b["divide"]``, rounded to ``b["round_to"]``."""
    if len(seats) != PLAYERS:
        raise Refused(f"part 1's BR6 has {len(seats)} seat results, not {PLAYERS}")
    measured, out = [], []
    for k, r in enumerate(seats):
        respond = r.get("respond") or {}
        if (r.get("file"), r.get("seat"), r.get("train_seed")) != (base, k, b["part1_train_seed"]):
            raise Refused(f"part 1's BR6 seat file {k} is for file {r.get('file')}, seat "
                          f"{r.get('seat')}, training seed {r.get('train_seed')}, not "
                          f"{words(base)}, {k}, {b['part1_train_seed']}")
        if r.get("seconds") != b["part1_seconds"] or not respond.get("iterations"):
            raise Refused(f"part 1's BR6 at seat {k} trained {r.get('seconds')} s, not "
                          f"{b['part1_seconds']}, or gives no iterations")
        its = int(respond["iterations"])
        measured.append(its)
        step = int(b["round_to"])
        out.append(max(step, int(math.floor(its / float(b["divide"]) / step + 0.5)) * step))
    return {"iterations": out, "part1_iterations": measured, "divide": b["divide"],
            "round_to": b["round_to"]}


def derive_plan(cfg: dict, stages: Sequence[dict], gate_plan: dict,
                seats: Sequence[dict]) -> dict:
    """What the pre-registered rules give from the inputs; Refused if it isn't what ``cfg``
    states."""
    if cfg.get("format") != FORMAT:
        raise Refused(f"config format {cfg.get('format')!r}, not {FORMAT!r}")
    kind = cfg.get("kind")
    if kind not in KINDS:
        raise Refused(f"config kind {kind!r}, not one of {KINDS}")
    base = int(cfg["base"])
    if gate_plan.get("last") != base:
        raise Refused(f"the base is part 1's certified file, {words(gate_plan.get('last') or 0)}"
                      f", not {words(base)}")
    sizes = stage_bytes(stages)
    if base not in sizes:
        raise Refused(f"stages.jsonl gives no size for the {words(base)} file")
    part1_sha = (gate_plan.get("sha256") or {}).get(str(base))
    if not part1_sha:
        raise Refused(f"part 1's gate-plan.json has no sha256 for {words(base)}")
    plan = {"format": FORMAT, "kind": kind,
            "base": {"id": short(base), "iterations": base, "file": stage_name(base),
                     "bytes": sizes[base], "part1_sha256": part1_sha}}
    cands = []
    if kind == "iterations":
        for its in cfg["candidates"]:
            its = int(its)
            if its <= base:
                raise Refused(f"the candidate {words(its)} is not past the base {words(base)}")
            if its not in sizes:
                raise Refused(f"stages.jsonl has no stage {words(its)}")
            cands.append({"id": short(its), "iterations": its, "file": stage_name(its),
                          "bytes": sizes[its]})
    else:
        for how in cfg["candidates"]:
            cid = how_id(check_how(how))
            cands.append({"id": cid, "how": how, "file": post_file(cid)})
    ids = [c["id"] for c in cands]
    if not ids or len(set(ids)) != len(ids):
        raise Refused(f"the candidates {ids} are empty or repeat one")
    plan["candidates"] = cands
    b = cfg["br6"]
    if list(b["seats"]) != list(range(PLAYERS)):
        raise Refused(f"BR6's seats are 0 to {PLAYERS - 1}, not {b['seats']}")
    budget = br6_budget(seats, base, b)
    if budget["iterations"] != list(b["iterations"]):
        raise Refused(f"part 1's BR6 divided by {b['divide']} gives the iterations "
                      f"{budget['iterations']}, the config {list(b['iterations'])}")
    plan["br6"] = budget
    seeds = [cfg["arena"]["seed"], cfg["arena"]["repeat_seed"], cfg["tables"]["seed"],
             cfg["tables"]["repeat_seed"], b["train_seed"], b["repeat_train_seed"]]
    seeds += [b["value_seed"] + k for k in b["seats"]]
    seeds += [b["repeat_value_seed"] + k for k in b["seats"]]
    if kind == "a5":
        seeds.append(cfg["selection"]["seed"])
    if len(set(seeds)) != len(seeds):
        raise Refused(f"the seeds {seeds} repeat one")
    return plan


# --- readings and verdicts (pure) -----------------------------------------------------------------

def arena_figure(result: Optional[dict]) -> Optional[dict]:
    """A match's plain figure (the candidate at one seat), AIVAT's beside it."""
    if result is None:
        return None
    r = result["reading"]
    out = {"bb_per_100": r["main"]["bb_per_100"], "se": r["main"]["se"], "z": r["main"]["z"],
           "deals": r["deals"], "seed": result["seed"], "illegal_actions": r["illegal_actions"]}
    if "aivat" in r:
        out["aivat"] = {k: r["aivat"][k] for k in ("bb_per_100", "se", "z")}
    return out


def at_least(fig: Optional[dict], z: float) -> Optional[bool]:
    if fig is None:
        return None
    return fig.get("z") is not None and fig["z"] >= z


def choose(selection: Dict[str, Optional[dict]], order: Sequence[str]) -> dict:
    """The variant with the highest plain figure in the selection matches (the first in the
    config's order on a tie), if it is above 0; else none."""
    figs = {cid: arena_figure(selection.get(cid)) for cid in order}
    best = None
    for cid in order:
        f = figs[cid]
        if f is not None and (best is None or f["bb_per_100"] > figs[best]["bb_per_100"]):
            best = cid
    chosen = best if best is not None and figs[best]["bb_per_100"] > 0 else None
    return {"chosen": chosen, "rule": "the highest plain figure, if above 0",
            "figures": {cid: f and {k: f[k] for k in ("bb_per_100", "se", "z")}
                        for cid, f in figs.items()}}


def br6_compare(base: Optional[dict], cand: Optional[dict]) -> dict:
    """BR6's win against the base minus its win against the candidate (unpaired SE): above 0,
    BR6 wins less against the candidate."""
    if base is None or cand is None:
        return {"passes": None}
    diff = base["bb_per_100"] - cand["bb_per_100"]
    se = math.sqrt(base["se"] ** 2 + cand["se"] ** 2)
    return {"base_minus_candidate": diff, "se": se, "z": diff / se if se else None,
            "passes": diff > 0}


def verdict(arena: str, tables: str, br6: str) -> str:
    """passed; failed (not shown stronger); sacrifice (stronger, BR6 wins more); pending."""
    if "failed" in (arena, tables):
        return "failed"
    if arena == tables == "passed":
        if br6 == "passed":
            return "passed"
        if br6 == "failed":
            return "sacrifice"
    return "pending"


# --- the job -------------------------------------------------------------------------------------

class Job(g4.Job):
    bindings_record = BINDINGS
    artifact_prefix = PREFIX
    memory_record = MEMORY

    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 inputs_text: Dict[str, str], seats_text: Sequence[str],
                 python: Optional[str] = None, root: str = g4.ROOT, clock=time.monotonic,
                 tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(config, folder, config_text=config_text,
                         stages_text=inputs_text["stages"], python=python, root=root,
                         clock=clock, tick_seconds=tick_seconds, out=out, err=err)
        # Runner's names, as this job's: its scratch folder, its log label, the engine
        # commands' peaks (g4.Job runs no engine command).
        self.scratch = os.path.join(self.dir, SCRATCH)
        self.label = "checks"
        self.peaks = PEAKS
        self.engine = engine
        self.inputs_text = dict(inputs_text)
        self.seats_text = list(seats_text)
        h = hashlib.sha256(config_text.encode())
        for key in INPUTS:
            h.update(f"\n{key}\n".encode() + self.inputs_text[key].encode())
        for k, text in enumerate(self.seats_text):
            h.update(f"\nbr6 seat {k}\n".encode() + text.encode())
        self.fingerprint = h.hexdigest()[:16]
        self.cache: Dict[str, dict] = {}

    # --- plumbing ---
    def result(self, name: str) -> Optional[dict]:
        """A step's result in D, read once: a result is never changed after it is written."""
        if name not in self.cache:
            r = read_json(self.dir, name)
            if r is None:
                return None
            self.cache[name] = r
        return self.cache[name]

    def on_signal(self, signum, frame) -> None:
        """SIGTERM: the running command is killed at once, an engine command (started by
        Runner.run_child, in this job's process group) or a Python one (started by
        g4.Job.run_command, in a group of its own, killed whole); with none running, Stopped
        is raised."""
        self.stop.set()
        if self.starting:
            return
        child = self.child
        if child is not None and child.returncode is None:
            g4.kill_group(child.pid)
            try:
                child.kill()
            except OSError:
                pass
            return
        raise Stopped()

    def path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def agent_of(self, file: str) -> str:
        return self.cfg["agent"].replace("{file}", self.path(file))

    def base(self) -> dict:
        return self.plan["base"]

    def cand(self, cid: str) -> dict:
        return next(c for c in self.plan["candidates"] if c["id"] == cid)

    # --- the plan ---
    def derive(self) -> dict:
        return derive_plan(self.cfg, parse_lines(self.inputs_text["stages"]),
                           json.loads(self.inputs_text["gate_plan"]),
                           [json.loads(t) for t in self.seats_text])

    def check_files(self, plan: dict) -> dict:
        """The base (with part 1's sha256) and the ``iterations`` candidates in D at their
        stage's size, with the sha256 of the first start; the machine's memory enough."""
        m = self.meminfo()
        if m is None:
            raise Refused(f"can't read the machine's memory ({self.cfg['memory']['meminfo']})")
        total = m["total"] / GB
        need = float(self.cfg["memory"]["need_gb"])
        if need > total:
            raise Refused(f"the biggest step needs {need:.1f} GB, the machine has {total:.1f} GB")
        files = [plan["base"]] + [c for c in plan["candidates"] if "iterations" in c]
        sums = {}
        for f in files:
            path = self.path(f["file"])
            if not os.path.exists(path):
                raise Refused(f"{f['file']} is not in {self.dir} (REUSE_ARTIFACTS puts it "
                              f"there from the six-lean-1 run)")
            if os.path.getsize(path) != f["bytes"]:
                raise Refused(f"{f['file']} has {os.path.getsize(path):,} bytes, its stage line "
                              f"{f['bytes']:,}")
            sums[f["id"]] = sha256_of(path)
        if sums[plan["base"]["id"]] != plan["base"]["part1_sha256"]:
            raise Refused(f"{plan['base']['file']} is not the file part 1 measured (sha256)")
        saved = read_json(self.dir, PLAN)
        if saved is not None:
            changed = [i for i, s in sums.items() if saved.get("sha256", {}).get(i) != s]
            if changed:
                raise Refused(f"the files {', '.join(changed)} are not the ones measured at the "
                              f"first start (sha256)")
            return dict(saved, memory_now={"total_gb": total})
        plan = dict(plan, sha256=sums, memory={"total_gb": total, "need_gb": need})
        write_json(self.dir, PLAN, plan)
        return plan

    # --- the steps ---
    def judged(self) -> Optional[List[str]]:
        """The candidates judged: every one (``iterations``), or the chosen one (``a5``, none
        if no variant was above 0); None while the choice isn't made."""
        ids = [c["id"] for c in self.plan["candidates"]]
        if self.plan["kind"] == "iterations":
            return ids
        choice = self.result(CHOICE)
        if choice is None:
            return None
        return [choice["chosen"]] if choice["chosen"] else []

    def states(self) -> dict:
        """Each judged candidate's figures and conditions from the results in D."""
        get = self.result
        a, t, b = self.cfg["arena"], self.cfg["tables"], self.cfg["br6"]
        za, zt = float(a["z"]), float(t["z"])
        out = {}
        base = self.base()["id"]
        wins = {}
        for ts in (b["train_seed"], b["repeat_train_seed"]):
            wins[(base, ts)] = br6_win([get(br6_name(base, ts, k)) for k in b["seats"]])
        for cid in self.judged() or []:
            run, rep = (arena_figure(get(arena_name(cid, r))) for r in (False, True))
            arena = {"run": run, "repeat": rep,
                     "state": condition([at_least(run, za), at_least(rep, za)])}
            tables = {}
            for key, seed in (("run", t["seed"]), ("repeat", t["repeat_seed"])):
                rs = [get(table_name(seed, cid, x)) for x in t["judged"]]
                tables[key] = {"seed": seed, "pooled": g4.pooled(rs),
                               "tables": {x: (r["reading"] if r else None)
                                          for x, r in zip(t["judged"], rs)}}
            tables["state"] = condition([at_least(tables["run"]["pooled"], zt),
                                         at_least(tables["repeat"]["pooled"], zt)])
            br6 = {}
            for key, ts in (("run", b["train_seed"]), ("repeat", b["repeat_train_seed"])):
                mine = br6_win([get(br6_name(cid, ts, k)) for k in b["seats"]])
                br6[key] = {"train_seed": ts, "base": wins[(base, ts)], "candidate": mine,
                            "test": br6_compare(wins[(base, ts)], mine)}
            br6["state"] = condition([br6["run"]["test"]["passes"],
                                      br6["repeat"]["test"]["passes"]])
            v = verdict(arena["state"], tables["state"], br6["state"])
            if v == "failed":
                # What a failed candidate never reached is not run, not pending.
                for cond in (arena, tables, br6):
                    if cond["state"] == "pending":
                        cond["state"] = "not run"
            out[cid] = {"arena": arena, "tables": tables, "br6": br6, "verdict": v}
        return out

    def steps(self) -> List[tuple]:
        """The steps still planned, in order, from what D holds: (result name, action). A
        candidate that failed the arena or the tables has no step after; BR6 runs only for the
        candidates left after the tables, the base with them."""
        out: List[tuple] = [(BINDINGS, self.bindings)]
        plan, a, t, b = self.plan, self.cfg["arena"], self.cfg["tables"], self.cfg["br6"]
        if plan["kind"] == "a5":
            for c in plan["candidates"]:
                out.append((post_name(c["id"]), lambda c=c: self.post(c)))
            for c in plan["candidates"]:
                out.append((select_name(c["id"]), lambda c=c: self.select(c)))
            out.append((CHOICE, self.choose))
        ids = self.judged()
        if ids is None:
            return out
        st = self.states()
        za, zt = float(a["z"]), float(t["z"])
        for repeat in (False, True):
            for cid in ids:
                run = st[cid]["arena"]["run"]
                if repeat and run is not None and not at_least(run, za):
                    continue
                out.append((arena_name(cid, repeat), lambda c=cid, r=repeat: self.arena(c, r)))
        after_arena = [cid for cid in ids if st[cid]["arena"]["state"] != "failed"]
        for key, seed in (("run", t["seed"]), ("repeat", t["repeat_seed"])):
            for cid in after_arena:
                pooled = st[cid]["tables"]["run"]["pooled"]
                if key == "repeat" and pooled is not None and not at_least(pooled, zt):
                    continue
                for x in t["judged"]:
                    out.append((table_name(seed, cid, x),
                                lambda c=cid, s=seed, x=x: self.table(c, s, x)))
        left = [cid for cid in after_arena if st[cid]["tables"]["state"] != "failed"]
        if left:
            base = self.base()["id"]
            for ts, vs in ((b["train_seed"], b["value_seed"]),
                           (b["repeat_train_seed"], b["repeat_value_seed"])):
                for cid in [base] + left:
                    for k in b["seats"]:
                        out.append((br6_name(cid, ts, k),
                                    lambda c=cid, ts=ts, vs=vs, k=k: self.br6_seat(c, ts, vs, k)))
        return out

    def progress(self, step: str) -> None:
        steps = self.steps()
        done = sum(os.path.exists(self.path(name)) for name, _do in steps)
        self.say(iterations=done, target_iterations=len(steps), last_step=step)

    def after(self, step: str) -> None:
        self.summarize(complete=False)
        self.progress(step)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config or other inputs (fingerprint "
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
        os.makedirs(self.scratch)
        self.say(event="resumed" if saved else "started", fingerprint=self.fingerprint)
        try:
            self.plan = self.check_files(plan)
            self.progress("plan")
            # Bindings are kept from an earlier start but still copied and checked: always run.
            self.bindings()
            while True:
                todo = [(n, do) for n, do in self.steps()
                        if n != BINDINGS and not os.path.exists(self.path(n))]
                if not todo:
                    break
                todo[0][1]()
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

    # --- A5: the variants and the choice ---
    def ensure_post(self, c: dict) -> str:
        """The variant's file in D, written again (and checked against the first) if it isn't
        there or isn't the one recorded."""
        path = self.path(c["file"])
        rec = read_json(self.dir, post_name(c["id"]))
        if rec is not None and os.path.exists(path) and sha256_of(path) == rec["sha256"]:
            return path
        self.post(c, again=rec)
        return path

    def post(self, c: dict, again: Optional[dict] = None) -> dict:
        step = f"post-{c['id']}"
        folder = self.fresh_scratch(step)
        tmp = os.path.join(folder, c["file"])
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, lines = self.run_child(["post-process", "--strategy",
                                          self.path(self.base()["file"]), "--out", tmp,
                                          "--how", c["how"]], step)
        line = next((x for x in reversed(lines) if x.get("command") == "post-process"), None)
        if rc != 0 or line is None or not os.path.exists(tmp):
            raise Failed(f"{step}: post-process exited with status {rc}")
        digest = sha256_of(tmp)
        if again is not None and digest != again["sha256"]:
            raise Refused(f"{c['file']} written again is not the file written at the first "
                          f"start (sha256): post-process should give the same bytes")
        os.replace(tmp, self.path(c["file"]))
        shutil.rmtree(folder, ignore_errors=True)
        if again is not None:
            self.say(event="step", step=step, state="written again")
            return again
        rec = {"step": step, "how": c["how"], "file": c["file"], "sha256": digest,
               "bytes": os.path.getsize(self.path(c["file"])), "line": line,
               "peak_resident_bytes": peak, "wall_seconds": self.clock() - t0}
        write_json(self.dir, post_name(c["id"]), rec)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return rec

    def select(self, c: dict) -> dict:
        s = self.cfg["selection"]
        self.ensure_post(c)
        return self.match(select_name(c["id"]), f"select-{c['id']}", c["file"], s["deals"],
                          s["seed"])

    def choose(self) -> dict:
        ids = [c["id"] for c in self.plan["candidates"]]
        out = choose({cid: read_json(self.dir, select_name(cid)) for cid in ids}, ids)
        write_json(self.dir, CHOICE, out)
        self.say(event="step", step="choice", state="done", chosen=out["chosen"])
        self.after("choice")
        return out

    # --- the arena ---
    def match(self, name: str, step: str, file: str, deals: int, seed: int) -> dict:
        """``table-match`` with ``file`` at one seat among five of the base, once."""
        result = read_json(self.dir, name)
        if result is not None:
            return result
        a = self.cfg["arena"]
        args = ["table-match", "--strategies",
                f"{self.path(self.base()['file'])},{self.path(file)}", "--deals", deals,
                "--seed", seed]
        if a.get("threads"):
            args += ["--threads", a["threads"]]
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
        result = {"step": step, "file": file, "deals": deals, "seed": seed,
                  "wall_seconds": self.clock() - t0, "reading": reading, "line": line}
        write_json(self.dir, name, result)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    def candidate_file(self, cid: str) -> str:
        c = self.cand(cid)
        if "how" in c:
            self.ensure_post(c)
        return c["file"]

    def arena(self, cid: str, repeat: bool) -> dict:
        a = self.cfg["arena"]
        return self.match(arena_name(cid, repeat), f"arena-{'repeat-' if repeat else ''}{cid}",
                          self.candidate_file(cid), a["deals"],
                          a["repeat_seed"] if repeat else a["seed"])

    # --- the held-out tables ---
    def table(self, cid: str, seed: int, table: str) -> dict:
        """``tools/compare.py`` with the candidate in the app's seat and the base as the
        baseline, on one table, once."""
        name = table_name(seed, cid, table)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        t = self.cfg["tables"]
        other = self.agent_of(self.candidate_file(cid))
        base = self.agent_of(self.base()["file"])
        step = f"tables-{seed}-{cid}-{table}"
        folder = self.fresh_scratch(step)
        save = os.path.join(folder, "save.json")
        cmd = [self.python, self.script("compare"), other, t["hands"], "--base", base,
               "--tables", table, "--seed", seed, "--jobs", t["jobs"], "--shared-cards",
               "--save", save]
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, text = self.run_command(cmd, step, env=self.child_env(), cwd=folder)
        data = read_json(folder, "save.json")
        if rc != 0 or data is None:
            raise Failed(f"{step}: tools/compare.py exited with status {rc}: "
                         f"{text.strip()[-1000:]}")
        args, per = data.get("args") or {}, (data.get("tables") or {}).get(table)
        hands = int(t["hands"]) + (-int(t["hands"])) % 6
        want = {"other": other, "base": base, "tables": table, "seed": seed,
                "method": "duplicate", "players": 6, "stacks": "even", "profiles": False,
                "resample": 6, "hands": hands}
        got = {k: args.get(k) for k in want}
        if got != want or per is None or len(per.get("decks") or []) != hands:
            raise Failed(f"{step}: tools/compare.py ran {got}, not {want}")
        result = {"step": step, "candidate": cid, "table": table, "seed": seed, "hands": hands,
                  "jobs": t["jobs"], "reading": g4.table_reading(per),
                  "counts": g4.compare_counts(text), "save": per, "output": text,
                  "wall_seconds": self.clock() - t0}
        write_json(self.dir, name, result)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- BR6 ---
    def br6_seat(self, cid: str, train_seed: int, value_seed: int, seat: int) -> dict:
        name = br6_name(cid, train_seed, seat)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        b = self.cfg["br6"]
        budget = int(self.plan["br6"]["iterations"][seat])
        hands = int(b["hands"])
        file = (self.base()["file"] if cid == self.base()["id"] else self.candidate_file(cid))
        strategy = self.path(file)
        step = f"br6-{cid}-t{train_seed}-seat{seat}"
        folder = self.fresh_scratch("br6")
        response = os.path.join(folder, "response.bps")
        self.say(event="step", step=step, state="running")
        args = ["respond", "--strategy", strategy, "--out", response, "--iterations", budget,
                "--seat", seat, "--seed", train_seed]
        if b.get("threads"):
            args += ["--threads", b["threads"]]
        t0 = self.clock()
        rc, peak, lines = self.run_child(args, step + "-respond")
        trained = next((x for x in reversed(lines) if x.get("command") == "respond"), None)
        if (rc != 0 or trained is None or trained.get("seat") != seat
                or int(trained.get("iterations") or 0) < budget):
            raise Failed(f"{step}: respond exited with status {rc}, or trained fewer than "
                         f"{budget:,} iterations")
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
        secs = trained.get("train_seconds") or 0.0
        result = {"candidate": cid, "file": file, "seat": seat, "train_seed": train_seed,
                  "value_seed": value_seed + seat, "iterations": budget, "hands": hands,
                  "respond": trained, "respond_wall_seconds": wall,
                  "respond_peak_resident_bytes": peak,
                  "iterations_per_second": (trained.get("iterations") or 0) / secs if secs
                  else None,
                  "value": value, "value_wall_seconds": self.clock() - t0,
                  "value_peak_resident_bytes": vpeak,
                  "value_bb_per_100": v.get("bb_per_100"), "value_se": v.get("std_err")}
        write_json(self.dir, name, result)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- the summary ---
    def summarize(self, complete: bool) -> None:
        s = self.build_summary(complete)
        write_text(self.dir, SUMMARY_MD, summary_markdown(s))
        write_json(self.dir, SUMMARY, s)

    def build_summary(self, complete: bool) -> dict:
        plan, cfg = self.plan, self.cfg
        cands = self.states()
        judged = self.judged()
        out = {"format": "phase8-checks-summary/1", "kind": plan["kind"], "complete": complete,
               "decides": DECIDES,
               "plan": {k: plan.get(k) for k in ("base", "candidates", "br6", "sha256",
                                                  "memory")},
               "judged": judged, "candidates": cands}
        if plan["kind"] == "a5":
            out["selection"] = read_json(self.dir, CHOICE) or {
                "chosen": None, "pending": True,
                "figures": {c["id"]: arena_figure(read_json(self.dir, select_name(c["id"])))
                            for c in plan["candidates"]}}
            out["post"] = {c["id"]: (lambda r: r and {
                "sha256": r["sha256"], "bytes": r["bytes"],
                **{k: r["line"].get(k) for k in ("visited", "changed", "mean_moved",
                                                  "by_street")}})(
                read_json(self.dir, post_name(c["id"]))) for c in plan["candidates"]}
        out["recommendation"] = recommend(plan, judged, cands, complete)
        b = read_json(self.dir, BINDINGS)
        out["bindings"] = b and {k: b.get(k) for k in ("sha256", "bytes", "cargo_version",
                                                       "python_version", "wall_seconds")}
        timing: Dict[str, float] = {}
        for name, _do in self.steps():
            r = self.result(name)
            if r is None:
                continue
            secs = r.get("wall_seconds") or 0.0
            secs += r.get("respond_wall_seconds", 0.0) + r.get("value_wall_seconds", 0.0)
            kind = name[len(PREFIX):-len(".json")].split("-")[0]
            timing[kind] = timing.get(kind, 0.0) + secs
        out["timing_seconds"] = timing
        peaks = read_json(self.dir, PEAKS) or {}
        out["peaks_gb"] = {step: max(v) / GB for step, v in sorted(peaks.items()) if v}
        mem = read_json(self.dir, MEMORY) or {}
        out["memory"] = {step: {"peak_in_use_gb": max(x["peak_in_use_gb"] for x in v),
                                "least_available_gb": min(x["least_available_gb"] for x in v)}
                         for step, v in sorted(mem.items()) if v}
        out["config"] = {k: cfg.get(k) for k in ("arena", "tables", "br6", "selection")}
        return out


def recommend(plan: dict, judged: Optional[List[str]], cands: Dict[str, dict],
              complete: bool) -> dict:
    """What the verdicts would change (CHECKS.md, question 3): Kevin's call either way."""
    base = plan["base"]["id"]
    passed = [cid for cid in (judged or []) if cands[cid]["verdict"] == "passed"]
    sacrifices = [cid for cid in (judged or []) if cands[cid]["verdict"] == "sacrifice"]
    pending = [cid for cid in (judged or []) if cands[cid]["verdict"] == "pending"]
    out = {"passed": passed, "sacrifices": sacrifices, "pending": pending}
    if plan["kind"] == "iterations":
        its = {c["id"]: c["iterations"] for c in plan["candidates"]}
        best = max(passed, key=lambda cid: its[cid]) if passed else None
        out["file"] = best or base
        if best:
            out["text"] = (f"{best} passed: Mark 3's file would become {best} (on Kevin's "
                           f"approval), and Mark 4 (Phase 8b's C1 leaf tables first) would "
                           f"build on it.")
        elif pending or not complete:
            out["text"] = "Not decided yet."
        else:
            out["text"] = (f"No candidate passed: Mark 3 stays on {base}, and Mark 4 builds on "
                           f"it.")
    else:
        if judged == []:
            out["text"] = ("No variant beat the base in the selection: A5 fails, Mark 3 plays "
                           "as trained.")
        elif passed:
            out["text"] = (f"{passed[0]} passed: Mark 3 would play post-processed this way "
                           f"where the blueprint plays (the app's six-max decisions until "
                           f"Mark 4, and Mark 4's preflop), on Kevin's approval. Mark 4's "
                           f"search (leaf tables, ranges) keeps the file as trained.")
        elif pending or not complete:
            out["text"] = "Not decided yet."
        else:
            out["text"] = "The variant judged did not pass: Mark 3 plays as trained."
    if sacrifices:
        out["text"] += (f" Sacrifice for Kevin (stronger, but BR6 wins more): "
                        f"{', '.join(sacrifices)}. Reported to Manager Fred before anything is "
                        f"applied.")
    return out


# --- the summary's text ---------------------------------------------------------------------------

def _f(f: Optional[dict]) -> str:
    if f is None:
        return "not measured"
    return f"{f['bb_per_100']:+.2f} ± {f['se']:.2f} (z {f['z']:+.2f})"


def summary_markdown(s: dict) -> str:
    p = s["plan"]
    ids = [c["id"] for c in p["candidates"]]
    title = (f"{' and '.join(ids)} against {p['base']['id']}" if s["kind"] == "iterations"
             else f"A5, {p['base']['id']} thresholded or purified")
    lines = [f"# Phase 8 checks: {title}", "",
             "Written by `tools/phase8_checks/job.py` on the machine "
             "(`docs/research/runs/phase8/CHECKS.md`). " + (
                 "Complete." if s["complete"] else
                 "Not complete: the run is still going, or was stopped before its end."),
             "", f"**{s['decides']}**", "", f"**{s['recommendation']['text']}**", "",
             "## The files", "",
             f"- Base: {p['base']['id']} (`{p['base']['file']}`, part 1's sha256 "
             f"`{p['base']['part1_sha256']}`)."]
    for c in p["candidates"]:
        sha = (p.get("sha256") or {}).get(c["id"])
        if not sha and (s.get("post") or {}).get(c["id"]):
            sha = s["post"][c["id"]]["sha256"]
        what = c.get("how") or f"{c['iterations']:,} iterations"
        lines.append(f"- Candidate {c['id']} ({what}, `{c['file']}`)"
                     + (f", sha256 `{sha}`." if sha else "."))
    br = p["br6"]
    lines += ["", f"BR6 trains {', '.join(f'{x:,}' for x in br['iterations'])} iterations at "
                  f"seats 0 to 5 (part 1's BR6 against {p['base']['id']} divided by "
                  f"{br['divide']})."]
    if s["kind"] == "a5":
        sel = s["selection"]
        lines += ["", "## The selection (never judged)", "",
                  "| Variant | Plain figure (bb/100) | Info sets changed | Mean moved |",
                  "| --- | ---: | ---: | ---: |"]
        for c in p["candidates"]:
            f = (sel.get("figures") or {}).get(c["id"])
            post = (s.get("post") or {}).get(c["id"])
            changed = (f"{post['changed']:,} of {post['visited']:,}" if post else "")
            moved = f"{post['mean_moved']:.4f}" if post else ""
            lines.append(f"| {c['how']} | {_f(f) if f else 'not measured'} | {changed} | "
                         f"{moved} |")
        lines += ["", ("Chosen: " + (sel["chosen"] or "none (no variant above 0)") + ".")
                  if not sel.get("pending") else "The choice is not made yet."]
    for cid, c in s["candidates"].items():
        a, t, b = c["arena"], c["tables"], c["br6"]
        lines += ["", f"## {cid}: {c['verdict']}", "",
                  f"- The arena, {cid} among five {p['base']['id']} (z >= 2.5): run "
                  f"{_f(a['run'])}, repeat {_f(a['repeat'])}: {a['state']}."]
        for key in ("run", "repeat"):
            pooled = t[key]["pooled"]
            each = ", ".join(f"{x} {r['replayed_6']['bb_per_100']:+.2f} ± "
                             f"{r['replayed_6']['se']:.2f}" for x, r in t[key]["tables"].items()
                             if r)
            lines.append(f"- The held-out tables, {key} (seed {t[key]['seed']}): pooled "
                         + (_f(pooled) if pooled else "not measured")
                         + (f"; {each}" if each else "") + ".")
        lines.append(f"- The held-out tables: {t['state']}.")
        for key in ("run", "repeat"):
            r = b[key]
            base, mine, test = r["base"], r["candidate"], r["test"]
            if test.get("passes") is None:
                lines.append(f"- BR6, {key} (training seed {r['train_seed']}): not measured.")
            else:
                lines.append(f"- BR6, {key} (training seed {r['train_seed']}): against the base "
                             f"{base['bb_per_100']:.2f} ± {base['se']:.2f}, against {cid} "
                             f"{mine['bb_per_100']:.2f} ± {mine['se']:.2f}; base minus "
                             f"candidate {test['base_minus_candidate']:+.2f} ± {test['se']:.2f}: "
                             + ("wins less" if test["passes"] else "wins more") + ".")
        lines.append(f"- BR6: {b['state']}.")
    if s["timing_seconds"]:
        lines += ["", "## Time and memory", ""]
        lines += [f"- {k}: {v:.0f} s" for k, v in s["timing_seconds"].items()]
    if s["peaks_gb"]:
        top = max(s["peaks_gb"].items(), key=lambda kv: kv[1])
        lines.append(f"- Engine peak {top[1]:.1f} GB ({top[0]}).")
    if s["memory"]:
        top = max(s["memory"].items(), key=lambda kv: kv[1]["peak_in_use_gb"])
        lines.append(f"- Machine memory in use at the peak of the Python steps "
                     f"{top[1]['peak_in_use_gb']:.1f} GB ({top[0]}).")
    return "\n".join(lines) + "\n"


def read_inputs(config: dict) -> tuple:
    inputs, seats = {}, []
    for key in INPUTS:
        path = (config.get("inputs") or {}).get(key)
        with open(path, encoding="utf-8") as f:
            inputs[key] = f.read()
    for path in (config.get("inputs") or {}).get("br6") or []:
        with open(path, encoding="utf-8") as f:
            seats.append(f.read())
    return inputs, seats


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.phase8_checks.job",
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
    try:
        inputs, seats = read_inputs(config)
    except (OSError, TypeError, AttributeError) as e:
        print(f"checks: refused: an input ({e})", file=sys.stderr)
        return 2
    job = Job(config, a.checkpoint_dir, engine=engine_binary(a.engine), config_text=text,
              inputs_text=inputs, seats_text=seats, tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
