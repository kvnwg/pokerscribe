"""The variance validation's cloud part on a tools/cloud machine
(``docs/research/runs/variance/``: README.md, section 3, "The cloud part", and LAUNCH_CLOUD.md):
80 table matches on the Phase 8 files (six-lean-1: 64M, 256M, 1,024M), judged by the rules
pre-registered in commit 3fe7626, under the tools/cloud trainer contract::

    python3 -m tools.variance_cloud.job --config F --checkpoint-dir D [--resume] [--engine BIN]

The engine is the ``blueprint`` binary built from this checkout (``--engine``, else
PSCLOUD_ENGINE_BIN, which tools/cloud sets when TRAINER_PYTHON_MODULE names this module): its
``table-match`` reports AIVAT minus the real chips, which an older one doesn't (refused). The
config (``cloud.json``) holds the plan: the files with their bytes and sha256 (those of the
Phase 8 gate, ``runs/phase8/results/gate1/gate-plan.json``), and eight checks of 10 matches
each, every match its own seed:

- C1: identical, 1,024M among five 1,024M, shared randomness off, 300,000 deals a match;
- C2: agreement, 256M among five 64M (the lineup whose check failed in the gate), off;
- C3: agreement, 1,024M among five 256M (the certified step), off;
- C4: agreement, 256M among five 64M, shared randomness on;
- C1r to C4r: the repeats, on fresh seeds. C2 to C4 and their repeats: 600,000 deals a match.

Each file must be in D (REUSE_ARTIFACTS puts them there from the six-lean-1 run) at its bytes
and sha256, checked at every start before anything is played (a new machine downloads them
again). Then every match, in the plan's order, ``table-match --strategies FIVE,ONE`` (the
default lineup: ONE at the first place, the one measured, FIVE at the others), its result in
``variance-<check>-s<seed>.json``; a report not played as planned (deals, seed, lineup, shared
randomness, players, stack, duplicate, the files) is refused. The rules, from the reports alone
(pooled deal by deal, exactly: a match's n, mean and SE give its sum and sum of squares):

- a check, its 10 matches pooled: identical, AIVAT and AIVAT minus main each within 3 SE of 0
  (fails at |z| >= 3); agreement, AIVAT minus main and AIVAT minus the real chips each within
  3 SE of 0; in every match no unexplained decision for the measured agent and no unknown
  decision for any agent (all are blueprints);
- the SEs: the 80 matches' z of AIVAT minus main have a mean square between 0.58 and 1.56 (80
  times it is chi-squared with 80 degrees of freedom: 99.8% of runs fall there);
- the bias bound: AIVAT minus main pooled over C2 to C4 and their repeats (36M deals), |d| + 3 SE
  at most 0.3 bb/100;
- the repeat: C1r to C4r pass as C1 to C4 do.

The validation passes when every rule passes. Reported beside it, not judged: each check's
pooled figures, AIVAT's SE against the plain figure's, the sd a deal of each, and shared
randomness's cut on the real files (C4 against C2, C4r against C2r).

``variance-summary.json`` and ``variance-result.md`` are rewritten after every match
(``complete`` false, what isn't measured yet "pending"), so a run the cap stops still says what
it measured; complete at the end, when the job exits 0 (passing or failing: the run is done)
and tools/cloud marks the run done. A result is written whole and never measured again
(ARTIFACT_PATTERNS has ``variance-*``): a match that misses is not played again with other seeds.
``variance-job.json`` holds the fingerprint of the config; another is refused. On SIGTERM (a
preemption, a stop, the cap) the match running is killed (its result isn't written) and the job
exits 75; the restart plays only what is left. Each match's peak memory goes in
``variance-peaks.json``. After every match a progress line (``iterations``: the matches done, of
``target_iterations``) goes to stdout, for ``watch``.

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

from tools.calibration.job import (EXIT_STOPPED, Failed, Runner, Stopped, agent_result,
                                   engine_binary, read_json, write_json, write_text)

FORMAT = "variance-cloud/1"
SCRATCH = "variance"
PREFIX = "variance-"
JOB = PREFIX + "job.json"
PEAKS = PREFIX + "peaks.json"
SUMMARY = PREFIX + "summary.json"
RESULT_MD = PREFIX + "result.md"
GB = 1e9


class Refused(Exception):
    """The config isn't the plan's format, a file isn't the pre-registered one, or the engine
    played something else or reports less than the rules need: the job exits 2."""


def match_name(check_id: str, seed: int) -> str:
    return f"{PREFIX}{check_id}-s{seed}.json"


# --- pooling (pure) ------------------------------------------------------------------------------

def pool(parts: Sequence[Sequence[float]]) -> Optional[dict]:
    """Matches pooled deal by deal, exactly: each part is (deals n, mean, SE) of one match, its
    SE that of n per-deal figures (sd with n - 1, over sqrt(n)), as the arena reports it. Its sum
    is n mean and its sum of squares (n - 1) n SE^2 + n mean^2."""
    parts = [(int(n), float(m), float(s)) for n, m, s in parts]
    if not parts:
        return None
    n = sum(p[0] for p in parts)
    total = sum(k * m for k, m, _s in parts)
    squares = sum((k - 1) * k * s * s + k * m * m for k, m, s in parts)
    mean = total / n
    var = max(0.0, (squares - n * mean * mean) / (n - 1)) if n > 1 else 0.0
    se = math.sqrt(var / n)
    return {"deals": n, "bb_per_100": mean, "se": se, "z": mean / se if se else None,
            "sd_per_deal": math.sqrt(var)}


# --- one match (pure) ----------------------------------------------------------------------------

def reading(line: dict) -> dict:
    """The measured agent's figures in a ``table-match`` line: the agent at the lineup's first
    place."""
    report = line["report"]
    config = report.get("config") or {}
    agent = (config.get("lineup") or [1])[0]
    r = agent_result(report, agent)
    a = r.get("aivat") or {}
    timing = report.get("timing") or {}
    return {"agent": r["agent"], "index": agent, "deals": int(report["deals"]),
            "main": [r["bb_per_100"], r["se"]],
            "actual": [r.get("actual_bb_per_100"), r.get("actual_se")],
            "aivat": [a.get("bb_per_100"), a.get("se")],
            "minus_main": [a.get("minus_main"), a.get("minus_main_se")],
            "minus_actual": [a.get("minus_actual"), a.get("minus_actual_se")],
            "se_ratio": a.get("se_ratio"),
            "corrected_decisions": a.get("corrected_decisions"),
            "unexplained_decisions": a.get("unexplained_decisions"),
            "unknown_decisions": {x["agent"]: (x.get("aivat") or {}).get("unknown_decisions")
                                  for x in report["results"]},
            "illegal_actions": sum(int(x.get("illegal_actions") or 0) for x in report["results"]),
            "load_seconds": line.get("load_seconds"), "match_seconds": timing.get("seconds"),
            "hands_per_second": timing.get("hands_per_second"), "threads": timing.get("threads")}


def played_problems(line: dict, plan: dict, check: dict, seed: int) -> List[str]:
    """What a ``table-match`` line played that the plan doesn't say, and what it lacks that the
    rules need (empty: played as planned)."""
    report = line.get("report") or {}
    config = report.get("config") or {}
    names = [plan["files"][check["five"]]["name"], plan["files"][check["one"]]["name"]]
    stack = config.get("stack")
    bb = config.get("big_blind")
    got = {"deals": report.get("deals"), "seed": config.get("seed"),
           "lineup": config.get("lineup"), "shared randomness": config.get("shared_randomness"),
           "players": report.get("players"),
           "stack (bb)": stack / bb if isinstance(stack, (int, float)) and bb else None,
           "duplicate": config.get("duplicate"),
           "files": [os.path.basename(p) for p in line.get("strategies") or []]}
    want = {"deals": check["deals"], "seed": seed, "lineup": plan["lineup"],
            "shared randomness": check["shared"], "players": plan["players"],
            "stack (bb)": plan["stack_bb"], "duplicate": True, "files": names}
    out = [f"{k} {got[k]!r}, planned {want[k]!r}" for k in want if got[k] != want[k]]
    if out:
        return out
    try:
        r = reading(line)
    except (KeyError, TypeError, ValueError) as e:
        return [f"no result for the measured agent ({e})"]
    for key in ("aivat", "minus_main", "minus_actual"):
        if any(x is None for x in r[key]):
            return [f"no AIVAT {key.replace('_', ' ')} in the report (an engine older than the "
                    f"variance PR, or AIVAT off)"]
    if r["unexplained_decisions"] is None or None in r["unknown_decisions"].values():
        return ["no decision counts in the report"]
    return []


# --- the rules (pure) ----------------------------------------------------------------------------

def condition(states: Sequence[Optional[bool]]) -> str:
    """Parts that must all pass: failed once one fails, passed once all pass, else pending."""
    if any(s is False for s in states):
        return "failed"
    if all(s is True for s in states):
        return "passed"
    return "pending"


def within(p: Optional[dict], z_bar: float) -> Optional[bool]:
    """Within ``z_bar`` SE of 0 (fails at |z| >= z_bar), None if not measured."""
    if p is None:
        return None
    if not p["se"]:
        return p["bb_per_100"] == 0
    return abs(p["bb_per_100"]) < z_bar * p["se"]


def decisions(readings: Sequence[dict]) -> List[str]:
    out = []
    for r in readings:
        if r["unexplained_decisions"]:
            out.append(f"seed {r['seed']}: {r['unexplained_decisions']} unexplained decisions")
        for agent, n in sorted(r["unknown_decisions"].items()):
            if n:
                out.append(f"seed {r['seed']}: {agent} {n} unknown decisions")
    return out


def check_verdict(check: dict, readings: Sequence[dict], z_bar: float) -> dict:
    """A check from its matches' readings (each with its ``seed``): pending until all its
    matches are measured, but failed at once on a decision."""
    complete = len(readings) == len(check["seeds"])
    pooled = {key: pool([(r["deals"],) + tuple(r[key]) for r in readings])
              for key in ("main", "aivat", "minus_main", "minus_actual", "actual")
              if all(None not in r[key] for r in readings)}
    judged = (["aivat", "minus_main"] if check["kind"] == "identical"
              else ["minus_main", "minus_actual"])
    failures = decisions(readings)
    states: List[Optional[bool]] = [not failures]
    for key in judged:
        ok = within(pooled.get(key), z_bar) if complete else None
        states.append(ok)
        if ok is False:
            p = pooled[key]
            failures.append(f"{key.replace('_', ' ')} {p['bb_per_100']:+.3f} ± {p['se']:.3f} "
                            f"(z {p['z']:+.2f})")
    out = {"id": check["id"], "kind": check["kind"], "five": check["five"], "one": check["one"],
           "shared": check["shared"], "matches": len(readings), "of": len(check["seeds"]),
           "judged": judged, "state": condition(states), "failures": failures,
           "pooled": pooled}
    main, aivat = pooled.get("main"), pooled.get("aivat")
    if main and aivat and main["se"]:
        out["aivat_se_ratio"] = aivat["se"] / main["se"]
    return out


def mean_square(readings: Sequence[dict], band: Sequence[float], total: int) -> dict:
    """The matches' z of AIVAT minus main: their mean square, judged once all ``total`` are in."""
    zs = [r["minus_main"][0] / r["minus_main"][1] for r in readings if r["minus_main"][1]]
    ms = sum(z * z for z in zs) / len(zs) if zs else None
    lo, hi = band
    state = "pending"
    if len(readings) == total and ms is not None:
        state = "passed" if lo <= ms <= hi else "failed"
    return {"matches": len(zs), "of": total, "mean_square": ms, "band": list(band),
            "state": state, "largest_z": max(zs, key=abs) if zs else None}


def bias_bound(readings: Sequence[dict], bound: float, total: int) -> dict:
    p = pool([(r["deals"],) + tuple(r["minus_main"]) for r in readings])
    value = abs(p["bb_per_100"]) + 3 * p["se"] if p else None
    state = "pending"
    if len(readings) == total and value is not None:
        state = "passed" if value <= bound else "failed"
    return {"matches": len(readings), "of": total, "pooled": p, "value": value,
            "at_most": bound, "state": state}


def shared_cut(off: Optional[dict], on: Optional[dict]) -> Optional[dict]:
    """Shared randomness's cut: the deals at equal SE with it on, as a share of those with it
    off ((SE on / SE off)^2 times deals on / deals off), on AIVAT and on the plain figure."""
    if not off or not on or off["matches"] < off["of"] or on["matches"] < on["of"]:
        return None
    out = {}
    for key in ("aivat", "main"):
        a, b = off["pooled"].get(key), on["pooled"].get(key)
        if a and b and a["se"]:
            out[key] = (b["se"] / a["se"]) ** 2 * b["deals"] / a["deals"]
    return {"off": off["id"], "on": on["id"], **out}


def build_summary(plan: dict, results: Dict[str, Optional[dict]], peaks: Dict[str, List[int]],
                  complete: bool) -> dict:
    """Every rule from the results there are (None: a match not measured yet)."""
    z_bar = float(plan["z_bar"])
    checks, all_readings = [], []
    by_id = {}
    for c in plan["checks"]:
        rs = []
        for seed in c["seeds"]:
            res = results.get(match_name(c["id"], seed))
            if res is not None:
                rs.append(dict(res["reading"], seed=seed))
        all_readings += rs
        v = check_verdict(c, rs, z_bar)
        v["readings"] = rs
        checks.append(v)
        by_id[c["id"]] = v
    total = sum(len(c["seeds"]) for c in plan["checks"])
    ms = mean_square(all_readings, plan["mean_square_band"], total)
    over = [r for c in checks if c["id"] in plan["bias_over"] for r in c["readings"]]
    bias_total = sum(len(c["seeds"]) for c in plan["checks"] if c["id"] in plan["bias_over"])
    bb = bias_bound(over, float(plan["bias_bound"]), bias_total)
    repeats = [{"run": a, "repeat": b,
                "state": condition([{"passed": True, "failed": False}.get(by_id[x]["state"])
                                    for x in (a, b)])}
               for a, b in plan["repeats"]]
    verdict = condition([{"passed": True, "failed": False}.get(s) for s in
                         [c["state"] for c in checks] + [ms["state"], bb["state"]]])
    cuts = [shared_cut(by_id.get("C2"), by_id.get("C4")),
            shared_cut(by_id.get("C2r"), by_id.get("C4r"))]
    walls = [r["wall_seconds"] for r in results.values() if r]
    loads = [r["reading"]["load_seconds"] for r in results.values()
             if r and r["reading"].get("load_seconds") is not None]
    return {"format": "variance-cloud-summary/1", "complete": complete,
            "validation": verdict, "title": plan["title"],
            "pre_registered": plan["pre_registered"],
            "files": {k: {"name": f["name"], "sha256": f["sha256"]}
                      for k, f in plan["files"].items()},
            "matches": len(all_readings), "of": total, "checks": checks,
            "mean_square": ms, "bias_bound": bb, "repeats": repeats,
            "shared_randomness_cut": [c for c in cuts if c],
            "timing": {"matches_wall_seconds": sum(walls), "load_seconds": sum(loads),
                       "matches": len(walls)},
            "peaks_gb": {step: max(v) / GB for step, v in sorted(peaks.items()) if v}}


def _f(p: Optional[dict], digits: int = 2) -> str:
    if not p:
        return "not measured"
    return f"{p['bb_per_100']:+.{digits}f} ± {p['se']:.{digits}f}"


def _z(p: Optional[dict]) -> str:
    if not p or p.get("z") is None:
        return ""
    return f" ({p['z']:+.2f})"


def _pair(x: Sequence[Optional[float]], digits: int = 2) -> str:
    if x[0] is None or x[1] is None:
        return "none"
    z = f" ({x[0] / x[1]:+.2f})" if x[1] else ""
    return f"{x[0]:+.{digits}f} ± {x[1]:.{digits}f}{z}"


def result_markdown(s: dict) -> str:
    words = {"passed": "passes", "failed": "fails", "pending": "is not decided yet"}
    lines = ["# Variance validation, cloud part: result", "",
             "Written by `tools/variance_cloud/job.py` on the machine "
             "(`docs/research/runs/variance/README.md`, section 3, \"The cloud part\"). "
             + ("Complete." if s["complete"] else
                "Not complete: the run is still going, or was stopped before its end."), "",
             f"**The validation {words[s['validation']]}.** {s['matches']} of {s['of']} "
             f"matches measured. Rules pre-registered in {s['pre_registered']}.", "",
             "## The files", "", "| File | sha256 |", "| --- | --- |"]
    lines += [f"| {k} (`{f['name']}`) | `{f['sha256']}` |" for k, f in s["files"].items()]
    lines += ["", "## The checks (10 matches each, pooled deal by deal; bb/100, z)", "",
              "| Check | Kind | Match | Shared randomness | Matches | Main | AIVAT | "
              "AIVAT minus main | AIVAT minus real chips | AIVAT SE / main SE | State |",
              "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for c in s["checks"]:
        p = c["pooled"]
        ratio = f"{c['aivat_se_ratio']:.3f}" if c.get("aivat_se_ratio") else ""
        state = c["state"] + (": " + "; ".join(c["failures"]) if c["failures"] else "")
        lines.append(
            f"| {c['id']} | {c['kind']} | {c['one']} among five {c['five']} | "
            f"{'on' if c['shared'] else 'off'} | {c['matches']} of {c['of']} | "
            f"{_f(p.get('main'))} | {_f(p.get('aivat'))}{_z(p.get('aivat'))} | "
            f"{_f(p.get('minus_main'), 3)}{_z(p.get('minus_main'))} | "
            f"{_f(p.get('minus_actual'), 3)}{_z(p.get('minus_actual'))} | {ratio} | {state} |")
    lines += ["", "Identical checks judge AIVAT and AIVAT minus main; agreement checks AIVAT minus "
              "main and AIVAT minus the real chips: each within 3 SE of 0 (fails at |z| >= 3). "
              "Any unexplained or unknown decision fails its check.", ""]
    ms = s["mean_square"]
    msv = "not measured" if ms["mean_square"] is None else f"{ms['mean_square']:.3f}"
    lines += ["## The SEs", "",
              f"Mean square of the z of AIVAT minus main over {ms['matches']} of {ms['of']} "
              f"matches: {msv} (band {ms['band'][0]} to {ms['band'][1]}; largest |z| "
              + ("none" if ms["largest_z"] is None else f"{abs(ms['largest_z']):.2f}")
              + f"): {ms['state']}.", ""]
    b = s["bias_bound"]
    bv = ("not measured" if b["value"] is None else
          f"AIVAT minus main {_f(b['pooled'], 3)} over {b['pooled']['deals']:,} deals, "
          f"|d| + 3 SE = {b['value']:.3f}")
    lines += ["## The bias bound", "",
              f"Over C2 to C4 and their repeats ({b['matches']} of {b['of']} matches): {bv} "
              f"(at most {b['at_most']}): {b['state']}.", "",
              "## The repeats", ""]
    lines += [f"- {r['run']} and {r['repeat']}: {r['state']}." for r in s["repeats"]]
    lines += ["", "## Reported, not judged", ""]
    for c in s["checks"]:
        p = c["pooled"]
        if p.get("main") and p.get("aivat"):
            lines.append(f"- {c['id']}: sd a deal {p['main']['sd_per_deal']:.0f} bb/100 on the "
                         f"plain figure, {p['aivat']['sd_per_deal']:.0f} on AIVAT (deals at "
                         f"equal SE: {(c['aivat_se_ratio'] or 0) ** 2:.3f} of the plain "
                         f"figure's).")
    for cut in s["shared_randomness_cut"]:
        lines.append(f"- Shared randomness, {cut['on']} against {cut['off']}: deals at equal SE "
                     f"{cut.get('aivat', float('nan')):.3f} of those without it on AIVAT, "
                     f"{cut.get('main', float('nan')):.3f} on the plain figure.")
    lines += ["", "## Every match", "",
              "| Check | Seed | Deals | Main | AIVAT | AIVAT minus main (z) | "
              "AIVAT minus real chips (z) | Unexplained | Unknown | Illegal | Seconds |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for c in s["checks"]:
        for r in c["readings"]:
            lines.append(
                f"| {c['id']} | {r['seed']} | {r['deals']:,} | {_pair(r['main'])} | "
                f"{_pair(r['aivat'])} | {_pair(r['minus_main'], 3)} | "
                f"{_pair(r['minus_actual'], 3)} | {r['unexplained_decisions']} | "
                f"{sum(v or 0 for v in r['unknown_decisions'].values())} | "
                f"{r['illegal_actions']} | {r['match_seconds'] or 0:.1f} |")
    t = s["timing"]
    lines += ["", "## Time and memory", "",
              f"{t['matches']} matches, {t['matches_wall_seconds']:.0f} s in all (the engine "
              f"reports {t['load_seconds']:.0f} s of it loading the files)."]
    if s["peaks_gb"]:
        top = max(s["peaks_gb"].items(), key=lambda kv: kv[1])
        lines.append(f"Peak memory {top[1]:.1f} GB ({top[0]}).")
    return "\n".join(lines) + "\n"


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


def check_plan(cfg: dict) -> None:
    if cfg.get("format") != FORMAT:
        raise Refused(f"config format {cfg.get('format')!r}, not {FORMAT!r}")
    ids = [c["id"] for c in cfg["checks"]]
    if len(set(ids)) != len(ids):
        raise Refused("two checks share an id")
    seeds = [s for c in cfg["checks"] for s in c["seeds"]]
    if len(set(seeds)) != len(seeds):
        raise Refused("two matches share a seed")
    for c in cfg["checks"]:
        for key in ("five", "one"):
            if c[key] not in cfg["files"]:
                raise Refused(f"{c['id']}: file {c[key]} is not in the plan's files")
        if c["kind"] not in ("identical", "agreement"):
            raise Refused(f"{c['id']}: kind {c['kind']!r}")
    for x in cfg["bias_over"] + [x for pair in cfg["repeats"] for x in pair]:
        if x not in ids:
            raise Refused(f"{x} is not a check")


class Job(Runner):
    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 clock=time.monotonic, tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(folder, engine=engine, scratch=SCRATCH, label="variance", peaks=PEAKS,
                         clock=clock, tick_seconds=tick_seconds, out=out, err=err)
        self.cfg = config
        self.fingerprint = hashlib.sha256(config_text.encode()).hexdigest()[:16]

    def check_files(self) -> None:
        """Every file in D at its bytes and sha256 (the sizes first: a wrong one is refused
        before any file is read)."""
        files = self.cfg["files"]
        for key, f in files.items():
            path = os.path.join(self.dir, f["name"])
            if not os.path.exists(path):
                raise Refused(f"{f['name']} is not in {self.dir} (REUSE_ARTIFACTS puts it there "
                              f"from the six-lean-1 run)")
            if os.path.getsize(path) != int(f["bytes"]):
                raise Refused(f"{f['name']} has {os.path.getsize(path):,} bytes, the plan "
                              f"{int(f['bytes']):,}")
        for key, f in files.items():
            self.say(event="checking", file=f["name"])
            if sha256_of(os.path.join(self.dir, f["name"])) != f["sha256"]:
                raise Refused(f"{f['name']} ({key}) is not the pre-registered file (sha256)")

    def names(self) -> List[str]:
        return [match_name(c["id"], s) for c in self.cfg["checks"] for s in c["seeds"]]

    def progress(self, step: str) -> None:
        names = self.names()
        done = sum(os.path.exists(os.path.join(self.dir, n)) for n in names)
        self.say(iterations=done, target_iterations=len(names), last_step=step)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config (fingerprint {saved.get('fingerprint')}, this "
                     f"one {self.fingerprint}): refused")
            return 2
        try:
            check_plan(self.cfg)
        except (Refused, KeyError, TypeError) as e:
            self.log(f"refused: {e}")
            return 2
        done = read_json(self.dir, SUMMARY)
        if done is not None and done.get("complete"):
            self.say(event="done", summary=SUMMARY)
            return 0
        shutil.rmtree(self.scratch, ignore_errors=True)
        try:
            self.check_files()
            if saved is None:
                write_json(self.dir, JOB, {"fingerprint": self.fingerprint,
                                           "started_at": time.time(), "config": self.cfg})
            self.say(event="resumed" if saved else "started", fingerprint=self.fingerprint)
            self.progress("files")
            for c in self.cfg["checks"]:
                for seed in c["seeds"]:
                    self.match(c, seed)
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

    def match(self, check: dict, seed: int) -> dict:
        name = match_name(check["id"], seed)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        step = f"{check['id']}-s{seed}"
        files = self.cfg["files"]
        paths = [os.path.join(self.dir, files[check[k]]["name"]) for k in ("five", "one")]
        args = ["table-match", "--strategies", ",".join(paths), "--deals", check["deals"],
                "--seed", seed, "--shared-randomness", "on" if check["shared"] else "off"]
        if self.cfg.get("threads"):
            args += ["--threads", self.cfg["threads"]]
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, lines = self.run_child(args, step)
        line = next((x for x in reversed(lines) if x.get("command") == "table-match"), None)
        if rc != 0 or line is None:
            raise Failed(f"{step}: table-match exited with status {rc}")
        problems = played_problems(line, self.cfg, check, seed)
        if problems:
            raise Refused(f"{step}: " + "; ".join(problems))
        r = reading(line)
        r["peak_resident_bytes"] = peak
        result = {"check": check["id"], "kind": check["kind"], "seed": seed,
                  "deals": check["deals"], "shared": check["shared"],
                  "files": [check["five"], check["one"]], "wall_seconds": self.clock() - t0,
                  "reading": r, "line": line}
        write_json(self.dir, name, result)
        self.say(event="step", step=step, state="done")
        self.summarize(complete=False)
        self.progress(step)
        return result

    def summarize(self, complete: bool) -> None:
        results = {n: read_json(self.dir, n) for n in self.names()}
        s = build_summary(self.cfg, results, read_json(self.dir, PEAKS) or {}, complete)
        write_text(self.dir, RESULT_MD, result_markdown(s))
        write_json(self.dir, SUMMARY, s)


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.variance_cloud.job",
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
