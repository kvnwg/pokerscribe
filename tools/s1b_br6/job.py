"""BR6 on R0's purification: Mark 3 as trained against Mark 3 purified, the same best response
trained and valued against each (``docs/research/runs/s1b/br6_mark3/README.md``, the plan), on a
tools/cloud machine under the trainer contract::

    python3 -m tools.s1b_br6.job --config F --checkpoint-dir D [--resume] [--engine BIN]

Kevin's condition 3 on P (3 Dec 2026): "Test against all available exploiters." BR6 (``blueprint
respond``) is a best response inside the file's own abstract game. To BR6, R0 (Mark 3 + N + P,
``docs/research/runs/roadmap/r0.json``) is Mark 3 purified, and R0 without P is Mark 3 (N is a
read rule BR6 never meets), so the two files give P's effect on BR6 at R0's scale. Reported,
never a gate: the amendment (``docs/research/runs/s1b/AMENDMENT.md``, section 6) reads BR6 on P
as a second-stage report.

The config holds what was planned; the job refuses (exit 2) a config whose sha256s, seats,
budgets or seeds aren't well formed, a base file that isn't the config's (size and sha256), a
purified file that isn't R0's (its sha256), or a machine with less memory than BR6 needs. Each
step's result is a file in D, written whole and never measured again (ARTIFACT_PATTERNS has
``s1b-br6-*``):

1. ``s1b-br6-plan.json``: the base's sha256 (checked at every start), the machine's memory;
2. ``s1b-br6-post.json``: the purified file, ``blueprint post-process --how purify`` of the base,
   written in D (``purified-<base>``, never uploaded: a new machine writes it again), whose
   sha256 must be R0's;
3. ``s1b-br6-<run>-<file>-seat<K>.json``, run ``run`` then ``repeat`` (fresh seeds), at each
   seat K the base then the purified file: ``respond --seat K --iterations I_K --seed T``, then
   ``respond-value --seat K --hands H --seed V + K``. Both files get the same budget and seeds,
   and the seats alternate between them, so a run the cap stops leaves paired seats;
4. ``s1b-br6-summary.json`` and ``s1b-br6-summary.md``: BR6 against each file (the six seats'
   mean), the purified file minus the base in each run and pooled, with standard errors from the
   valuations (pooled: or half the two runs' gap, if larger); rewritten after every step (``complete`` false until the end, when the job exits
   0).

On SIGTERM the command running is killed, its result isn't written, the scratch folder is removed
and the job exits 75; the restart runs only what is left. A failed command exits 1. The engine
commands' peak memory goes in ``s1b-br6-peaks.json``. After every step a progress line
(``iterations``: the steps done, of ``target_iterations``) goes to stdout, for ``watch``.

Only the standard library is used: this runs on the cloud machine as it is.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import signal
import sys
import time
from typing import Dict, List, Optional, Sequence, Tuple

from tools.calibration.job import (EXIT_STOPPED, Failed, Runner, Stopped, engine_binary, read_json,
                                   write_json, write_text)
from tools.phase8_gate.g4 import read_meminfo
from tools.phase8_gate.job import Refused, sha256_of

FORMAT = "s1b-br6/1"
PLAYERS = 6
SCRATCH = "s1b-br6"
PREFIX = "s1b-br6-"
JOB = PREFIX + "job.json"
PLAN = PREFIX + "plan.json"
POST = PREFIX + "post.json"
PEAKS = PREFIX + "peaks.json"
SUMMARY = PREFIX + "summary.json"
SUMMARY_MD = PREFIX + "summary.md"
GB = 1e9
FILES = ("base", "purified")
SHA = re.compile(r"^[0-9a-f]{64}$")
REPORTED = ("Reported, never a gate (docs/research/runs/s1b/br6_mark3/README.md): BR6 on P at R0's "
            "scale, for Kevin's condition 3 and the amendment's second stage (K5).")


def br6_name(run: str, fid: str, seat: int) -> str:
    return f"{PREFIX}{run}-{fid}-seat{seat}.json"


# --- the config (pure) ----------------------------------------------------------------------------

def check_config(cfg: dict) -> None:
    """Refused unless the config is well formed: its format, two different sha256s, a positive
    budget at each of the six seats, positive hands, and two runs whose seeds (a training seed
    T and value seeds V to V + 5 each) are all different and inside ``seed_range``."""
    if cfg.get("format") != FORMAT:
        raise Refused(f"the config's format is {cfg.get('format')!r}, not {FORMAT!r}")
    base, pur = cfg["base"], cfg["purified"]
    for name, f in (("base", base), ("purified", pur)):
        if not SHA.match(str(f.get("sha256", ""))):
            raise Refused(f"the {name} file's sha256 is not 64 hex digits")
        if not f.get("file") or os.path.basename(f["file"]) != f["file"]:
            raise Refused(f"the {name} file's name {f.get('file')!r} is not a plain file name")
    if base["sha256"] == pur["sha256"] or base["file"] == pur["file"]:
        raise Refused("the base and the purified file are the same")
    if pur.get("how") != "purify":
        raise Refused(f"the post-process is {pur.get('how')!r}, not purify")
    if int(base.get("bytes") or 0) <= 0:
        raise Refused("the base file's size is not given")
    b = cfg["br6"]
    its = b["iterations"]
    if len(its) != PLAYERS or any(not isinstance(i, int) or i <= 0 for i in its):
        raise Refused(f"BR6's iterations are {its}, not a positive whole number at each of "
                      f"{PLAYERS} seats")
    if not isinstance(b["hands"], int) or b["hands"] <= 0:
        raise Refused(f"BR6's value hands are {b['hands']}")
    runs = b["runs"]
    if [r["name"] for r in runs] != ["run", "repeat"]:
        raise Refused(f"the runs are {[r['name'] for r in runs]}, not run and repeat")
    lo, hi = cfg["seed_range"]
    used: List[int] = []
    for r in runs:
        used += [int(r["train_seed"])] + [int(r["value_seed"]) + k for k in range(PLAYERS)]
    if len(set(used)) != len(used):
        raise Refused("a seed is used twice")
    if any(not lo <= s <= hi for s in used):
        raise Refused(f"a seed is outside the registered range {lo} to {hi}")
    if float(cfg["memory"]["need_gb"]) <= 0:
        raise Refused("the memory BR6 needs is not given")


def steps_of(cfg: dict) -> List[Tuple[str, str, int]]:
    """Every BR6 step in order: (run, file, seat), the seats alternating between the files."""
    return [(r["name"], fid, k) for r in cfg["br6"]["runs"] for k in range(PLAYERS)
            for fid in FILES]


# --- the figures (pure) ----------------------------------------------------------------------------

def mean_se(values: Sequence[Tuple[float, float]]) -> Tuple[float, float]:
    """The mean of independent figures (x, se) and its standard error."""
    n = len(values)
    return (sum(x for x, _ in values) / n, math.sqrt(sum(se * se for _, se in values)) / n)


def figures(results: Dict[Tuple[str, str, int], dict], runs: Sequence[str]) -> dict:
    """From the seat results: BR6 against each file in each run (the six seats' mean, None
    until all six are in), the purified file minus the base in each run (over the seats where
    both are in; ``complete`` when all six are), pooled over the complete runs, and the two runs'
    agreement. Standard errors are the valuations' only (the response's own training noise shows
    as the runs' disagreement)."""
    out: dict = {"runs": {}}
    diffs = []
    for run in runs:
        r: dict = {}
        for fid in FILES:
            seats = [results[(run, fid, k)] for k in range(PLAYERS) if (run, fid, k) in results]
            vals = [(s["value_bb_per_100"], s["value_se"]) for s in seats]
            r[fid] = dict(zip(("bb_per_100", "se"), mean_se(vals))) if len(vals) == PLAYERS \
                else None
            r[fid + "_seats"] = {str(s["seat"]): [s["value_bb_per_100"], s["value_se"]]
                                 for s in seats}
        paired = [k for k in range(PLAYERS)
                  if (run, "base", k) in results and (run, "purified", k) in results]
        if paired:
            d = [(results[(run, "purified", k)]["value_bb_per_100"]
                  - results[(run, "base", k)]["value_bb_per_100"],
                  math.hypot(results[(run, "purified", k)]["value_se"],
                             results[(run, "base", k)]["value_se"])) for k in paired]
            x, se = mean_se(d)
            r["difference"] = {"bb_per_100": x, "se": se, "z": x / se if se else None,
                               "seats": paired, "complete": len(paired) == PLAYERS}
            if len(paired) == PLAYERS:
                diffs.append((x, se))
        else:
            r["difference"] = None
        out["runs"][run] = r
    if diffs:
        x, se = mean_se(diffs)
        # The reading's SE (the plan, "Reading"): the valuations' SE, or half the two runs' gap
        # when that is larger (the responses' training noise, which the valuations' SE omits).
        read = max(se, abs(diffs[0][0] - diffs[1][0]) / 2) if len(diffs) == 2 else se
        out["pooled"] = {"bb_per_100": x, "se": read, "se_valuations": se,
                         "z": x / read if read else None, "runs": len(diffs),
                         "rises_with_p": x >= 2.5 * read,
                         "credibly_more_exploitable": x - 1.96 * read > 0}
    else:
        out["pooled"] = None
    if len(diffs) == 2:
        (a, sa), (b, sb) = diffs
        out["agreement_z"] = (a - b) / math.hypot(sa, sb)
    return out


def summary_markdown(s: dict) -> str:
    def f(x: Optional[dict]) -> str:
        return "pending" if not x else f"{x['bb_per_100']:+.2f} ± {x['se']:.2f}"

    lines = ["# BR6 on R0's purification: Mark 3 and Mark 3 purified", "",
             s["reported"], "",
             f"Base sha256 {s['sha256']['base']}; purified {s['sha256'].get('purified') or 'pending'} "
             f"(R0's: {s['r0_sha256']}).", "",
             "| Run | BR6 against Mark 3 | BR6 against Mark 3 purified | Purified minus Mark 3 | Seats paired |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for run, r in s["figures"]["runs"].items():
        d = r.get("difference")
        lines.append(f"| {run} | {f(r['base'])} | {f(r['purified'])} | {f(d)} | "
                     f"{len(d['seats']) if d else 0} of {PLAYERS} |")
    p = s["figures"].get("pooled")
    lines.append("")
    if p:
        lines.append(f"Pooled over {p['runs']} run(s): purified minus Mark 3 {f(p)} (the "
                     f"valuations' SE {p['se_valuations']:.2f}, or half the runs' gap if larger), z "
                     f"{p['z']:+.2f}. BR6 rises with P (at least 2.5 SE): "
                     f"{'yes' if p['rises_with_p'] else 'no'}; credibly more exploitable "
                     f"(the amendment's K5 reading, x - 1.96 SE > 0): "
                     f"{'yes' if p['credibly_more_exploitable'] else 'no'}.")
    if s["figures"].get("agreement_z") is not None:
        lines.append(f"Run against repeat: z {s['figures']['agreement_z']:+.2f} (the responses' "
                     "training noise beyond the valuations' SE shows here).")
    lines += ["", f"Part 1's BR6 against Mark 3 at twice this training a seat: "
                  f"{s['part1']['bb_per_100']:+.2f} ± {s['part1']['se']:.2f} (reported only).",
              "", f"Complete: {'yes' if s['complete'] else 'no'}.", ""]
    return "\n".join(lines)


# --- the job -------------------------------------------------------------------------------------

class Job(Runner):
    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 clock=time.monotonic, tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(folder, engine=engine, scratch=SCRATCH, label="s1b-br6", peaks=PEAKS,
                         clock=clock, tick_seconds=tick_seconds, out=out, err=err)
        self.cfg = config
        self.fingerprint = hashlib.sha256(config_text.encode()).hexdigest()[:16]
        self.plan: dict = {}

    def path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def file_of(self, fid: str) -> str:
        return self.path(self.cfg[fid]["file"])

    # --- the plan and the purified file ---
    def check_base(self) -> dict:
        try:
            with open(self.cfg["memory"]["meminfo"], encoding="utf-8") as f:
                m = read_meminfo(f.read())
        except (OSError, ValueError):
            m = None
        if not m or "total" not in m:
            raise Refused(f"can't read the machine's memory ({self.cfg['memory']['meminfo']})")
        total = m["total"] / GB
        need = float(self.cfg["memory"]["need_gb"])
        if need > total:
            raise Refused(f"BR6 needs {need:.1f} GB, the machine has {total:.1f} GB")
        base = self.cfg["base"]
        path = self.file_of("base")
        if not os.path.exists(path):
            raise Refused(f"{base['file']} is not in {self.dir} (REUSE_ARTIFACTS puts it there)")
        if os.path.getsize(path) != int(base["bytes"]):
            raise Refused(f"{base['file']} has {os.path.getsize(path):,} bytes, not "
                          f"{int(base['bytes']):,}")
        if sha256_of(path) != base["sha256"]:
            raise Refused(f"{base['file']} is not the config's base file (sha256)")
        saved = read_json(self.dir, PLAN)
        if saved is not None:
            return dict(saved, memory_now={"total_gb": total})
        plan = {"base": base, "purified": self.cfg["purified"],
                "memory": {"total_gb": total, "need_gb": need}, "started_at": time.time()}
        write_json(self.dir, PLAN, plan)
        return plan

    def ensure_purified(self) -> dict:
        """The purified file in D with R0's sha256, checked at every start: written (again, on a
        new machine) if it isn't there or isn't R0's."""
        pur = self.cfg["purified"]
        rec = read_json(self.dir, POST)
        path = self.file_of("purified")
        if (rec is not None and os.path.exists(path) and os.path.getsize(path) == rec["bytes"]
                and sha256_of(path) == pur["sha256"]):
            return rec
        step = "post"
        folder = self.fresh_scratch(step)
        tmp = os.path.join(folder, pur["file"])
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, lines = self.run_child(["post-process", "--strategy", self.file_of("base"),
                                          "--out", tmp, "--how", pur["how"]], step)
        line = next((x for x in reversed(lines) if x.get("command") == "post-process"), None)
        if rc != 0 or line is None or not os.path.exists(tmp):
            raise Failed(f"{step}: post-process exited with status {rc}")
        digest = sha256_of(tmp)
        if digest != pur["sha256"]:
            raise Refused(f"the purified file written here is not R0's (sha256 {digest}, R0's "
                          f"{pur['sha256']})")
        os.replace(tmp, path)
        shutil.rmtree(folder, ignore_errors=True)
        if rec is not None:
            self.say(event="step", step=step, state="written again")
            return rec
        rec = {"step": step, "how": pur["how"], "file": pur["file"], "sha256": digest,
               "bytes": os.path.getsize(path), "line": line, "peak_resident_bytes": peak,
               "wall_seconds": self.clock() - t0}
        write_json(self.dir, POST, rec)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return rec

    # --- BR6 ---
    def br6_seat(self, run: dict, fid: str, seat: int) -> dict:
        name = br6_name(run["name"], fid, seat)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        b = self.cfg["br6"]
        budget, hands = int(b["iterations"][seat]), int(b["hands"])
        train_seed, value_seed = int(run["train_seed"]), int(run["value_seed"]) + seat
        strategy = self.file_of(fid)
        step = f"br6-{run['name']}-{fid}-seat{seat}"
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
             "--hands", hands, "--seed", value_seed], step + "-value")
        value = next((x for x in reversed(lines) if x.get("command") == "respond-value"), None)
        v = (value or {}).get("value") or {}
        if (rc != 0 or value is None or value.get("seat") != seat or v.get("hands") != hands
                or v.get("bb_per_100") is None or v.get("std_err") is None):
            raise Failed(f"{step}: respond-value exited with status {rc}")
        shutil.rmtree(folder, ignore_errors=True)
        secs = trained.get("train_seconds") or 0.0
        result = {"run": run["name"], "file": fid, "strategy": self.cfg[fid]["file"],
                  "seat": seat, "train_seed": train_seed, "value_seed": value_seed,
                  "iterations": budget, "hands": hands, "respond": trained,
                  "respond_wall_seconds": wall, "respond_peak_resident_bytes": peak,
                  "iterations_per_second": (int(trained.get("iterations") or 0) / secs
                                            if secs else None),
                  "value": value, "value_wall_seconds": self.clock() - t0,
                  "value_peak_resident_bytes": vpeak,
                  "value_bb_per_100": v["bb_per_100"], "value_se": v["std_err"]}
        write_json(self.dir, name, result)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- the summary and the progress ---
    def results(self) -> Dict[Tuple[str, str, int], dict]:
        out = {}
        for run, fid, k in steps_of(self.cfg):
            r = read_json(self.dir, br6_name(run, fid, k))
            if r is not None:
                out[(run, fid, k)] = r
        return out

    def summarize(self, complete: bool) -> None:
        post = read_json(self.dir, POST) or {}
        part1 = self.cfg.get("part1") or {}
        s = {"format": FORMAT, "complete": complete, "reported": REPORTED,
             "sha256": {"base": self.cfg["base"]["sha256"], "purified": post.get("sha256")},
             "r0_sha256": self.cfg["purified"]["sha256"],
             "iterations": self.cfg["br6"]["iterations"], "hands": self.cfg["br6"]["hands"],
             "runs": self.cfg["br6"]["runs"],
             "part1": {"bb_per_100": part1.get("bb_per_100"), "se": part1.get("se")},
             "figures": figures(self.results(), [r["name"] for r in self.cfg["br6"]["runs"]])}
        write_json(self.dir, SUMMARY, s)
        write_text(self.dir, SUMMARY_MD, summary_markdown(s))

    def progress(self, step: str) -> None:
        names = [POST] + [br6_name(*x) for x in steps_of(self.cfg)]
        done = sum(os.path.exists(self.path(n)) for n in names)
        self.say(iterations=done, target_iterations=len(names), last_step=step)

    def after(self, step: str) -> None:
        self.summarize(complete=False)
        self.progress(step)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config (fingerprint {saved.get('fingerprint')}, this "
                     f"one {self.fingerprint}): refused")
            return 2
        try:
            check_config(self.cfg)
        except (Refused, KeyError, TypeError, ValueError) as e:
            self.log(f"refused: {e}")
            return 2
        if saved is None:
            write_json(self.dir, JOB, {"fingerprint": self.fingerprint,
                                       "started_at": time.time(), "config": self.cfg})
        done = read_json(self.dir, SUMMARY)
        if done is not None and done.get("complete"):
            self.say(event="done", summary=SUMMARY)
            return 0
        shutil.rmtree(self.scratch, ignore_errors=True)
        os.makedirs(self.scratch)
        self.say(event="resumed" if saved else "started", fingerprint=self.fingerprint)
        try:
            self.plan = self.check_base()
            self.progress("plan")
            self.ensure_purified()
            runs = {r["name"]: r for r in self.cfg["br6"]["runs"]}
            for run, fid, k in steps_of(self.cfg):
                if read_json(self.dir, br6_name(run, fid, k)) is None:
                    self.br6_seat(runs[run], fid, k)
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


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_br6.job",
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
    job = Job(json.loads(text), a.checkpoint_dir, engine=engine_binary(a.engine),
              config_text=text, tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
