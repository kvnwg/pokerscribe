"""Writes a config for tools/s1b_launch/job.py: one launch of S1b's full run on Mark 3 with
search (``docs/research/runs/s1b/launch/PLAN.md``). Run from the launch commit's checkout, on
Kevin's Mac or in a container: the config holds that commit's engine and Python digests, which
the job checks on the machine.

    python -m tools.s1b_launch.make_config --phase bench --searcher S --out bench.json
    python -m tools.s1b_launch.make_config --phase loo --searcher S --bench DIR --out loo.json
    python -m tools.s1b_launch.make_config --phase gate --searcher S --edge 10 --bench DIR \\
        --out gate.json
    python -m tools.s1b_launch.make_config --phase gate --part strength ... --out gate-s.json
    python -m tools.s1b_launch.make_config --phase gate --part exploiters ... --out gate-e.json

The switches (PLAN.md, "Switches"):
- ``--searcher S|S_pf``: the candidate C, the lab's S or S_pf letter for letter on Mark 3
  (option B's result picks it);
- ``--edge 5|10``: the gate's edge for the strength conditions, bb/100 (Kevin's question 29);
- ``--exploiters unpaired|paired``: the exploiter condition sized as the pilot registered it
  (unpaired) or from the bench's paired sd (a change for Kevin to approve first);
- ``--part all|strength|exploiters`` (the gate only; PLAN.md, safeguard 1, row q): the whole
  gate in one launch, or its two parts in two launches, C1 the strength conditions with the
  reported rows and C2 the exploiter condition, launched only if all six strength readings
  pass. The parts' conditions are the whole gate's, the same names, sizes and seeds: the two
  configs are made together, from the same commit and switches, and pre-registered together.

``--bench DIR`` is the bench launch's downloaded results (``s1b-launch-*``): its leaf
tables' sha256s, which every later launch must reproduce (the tables sha256 and bytes, which
leave out the header's build seconds and strategy path: ``job.leaf_digests``), and its
measured CPU seconds a deal or hand, which size the shards and project the cost. Without it
the lab's rates times a full-scale factor are used (``--factor``, central 2), and the
projection says so.

``--kept DIR`` is r0_search's judged run's downloaded records (``s1b-r0s-leaf.json``,
``s1b-r0s-pfleaf.json``): Mark 3's leaf tables at the same deals and seed, kept in the bucket.
The config then takes the table file from that run (REUSE_ARTIFACTS) by its sha256 instead of
building it (``from``), at the bench and every later launch.

``--tiny`` writes the dry run's config instead (``dry_run/``): the same layout at a few deals,
on a lab file named with ``--strategy-*`` and ``--tables-dir``. Prints the projection; writes
nothing but ``--out``.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from typing import Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from tools.s1b_b.job import read_json, sha256_of, tree_digest  # noqa: E402
from tools.s1b_launch import job as J  # noqa: E402

# Mark 3 (docs/research/runs/roadmap/r0_minus_p.json) and its k200 tables, where tools/cloud
# installs them (TRAINER_FILES) and where Mark 3's header names them.
MARK3 = {"name": "strategy-1024000000.bps", "bytes": 5881958696,
         "sha256": "0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445"}
K200_DIR = "/opt/pscloud/bundle/files/k200"
READ = "never-all-in+near-all-in"
# The lab's searcher (docs/research/runs/s1b/b_lab/PREREG_N.md), its counts as they are, and
# mcache=32: the multiway rounds its cache keeps (the same play bit for bit; memory only).
SEARCH = "iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32"
TWO_ONLY = "iters=400/300/1000&min=32"
# The leaf tables: r0_search's judged build (docs/research/runs/s1b/r0_search/PLAN.md, seeds
# s1b0-r0-search), so that the gated C is the searcher that run measures, bit for bit.
LEAF = {"deals": 16_000_000, "seed": 1_301_576, "lanes": 16, "part_nodes": 256}
PFLEAF = {"deals": 20_000, "seed": 1_301_577, "lanes": 7, "part_nodes": 256}
# Sizes (docs/research/ROADMAP.md, the gates table's S1b rows; the pilot, pilot/README.md):
# the strength conditions at an edge of 5 or 10 bb/100; the exploiters at Kevin's Te
# (fcpa6 10, wide-H and wide-T 20), unpaired, deals a side.
STRENGTH = {5: {"arena": 42_900, "heldout": 197_000, "equilibrium": 58_000},
            10: {"arena": 10_700, "heldout": 49_300, "equilibrium": 14_500}}
EXPLOITERS = {"fcpa6": {"te": 10.0, "sd": 410.0, "deals": 47_000},
              "wide-h": {"te": 20.0, "sd": 783.0, "deals": 43_000},
              "wide-t": {"te": 20.0, "sd": 783.0, "deals": 43_000}}
TE_SE = 3.753          # Te >= 3.753 SE(delta e): six conditions with their repeats at 20%
# The lab's CPU seconds a unit on the cloud machine (docs/research/runs/s1b/b_lab/cloud/CLOUD.md:
# T 2.46 a hand, E against S 32 a deal, A 6.56 a deal), for the searcher's side; a blueprint
# side is about 0.2 a hand or deal. fcpa6 against a searcher was never measured: taken at
# wide-T's rate.
LAB_RATE = {"compare": 2.46, "b0arena": 6.56, "table-match": 6.56, "lbr6": 32.0,
            "latency": 6.56}
BLUEPRINT_RATE = 0.2
# Memory: each shard's private peak on the lab file (CLOUD.md of (b), "The fourth launch"; under
# RAYON_NUM_THREADS=1 and MALLOC_ARENA_MAX=2), GB: T at stations 8.35 (before mcache bounded
# the multiway cache), E against S 3.32, A 2.83; b0arena and latency never measured, taken at
# A's. Times MARGIN until the bench measures them on Mark 3. The machine: c4a-highmem-64, 512 GB
# (Linux reports a little more, in 1e9 bytes).
LAB_PEAK_GB = {"compare": 8.35, "lbr6": 3.32, "table-match": 2.83, "b0arena": 2.83,
               "latency": 2.83}
MARGIN = 1.25
BENCH_KINDS = {"bench-t": "compare", "bench-b": "compare", "bench-a": "b0arena",
               "bench-eq": "table-match", "bench-fcpa6": "lbr6", "bench-fcpa6-r0": "lbr6",
               "bench-wt": "lbr6", "bench-wt-r0": "lbr6", "bench-lat": "latency",
               **{f"bench-loo-{x}-t": "compare" for x in "nmp"},
               **{f"bench-loo-{x}-e": "lbr6" for x in "nmp"}}
# r0_search's judged run (its PLAN.md, "The judged run"; tools/s1b_r0s/job.py, KEPT): the kept
# copies, ``r0s-kept-<file>``, outside every download of its results.
KEPT = "r0s-kept-{}"
KEPT_NAME = re.compile(r"^r0s-kept-[\w.-]+$")
# Seeds (docs/research/seeds.json; PLAN.md, "Seeds").
SEEDS = {
    "bench": 1_302_841,            # s1b-launch-bench, 1,302,841 to 1,302,880
    "loo": (1_302_401, 1_302_451),  # s1b-leave-one-out: run 1, run 2
    "arena": (1_302_001, 1_302_051),  # roadmap-s1b-strength: run, repeat
    "heldout": (1_302_011, 1_302_061),
    "equilibrium": (1_302_101, 1_302_151),  # roadmap-s1b-equilibrium
    "lbr6": (1_302_201, 1_302_251),  # roadmap-s1b-robustness: + 0 fcpa6, 1 wide-t, 2 wide-h
    "reported": 1_302_501,          # roadmap-s1b-reported: + 0 rake K1, + 1 latency
    "regression": (1_302_701, 1_302_751),  # s1b-regression: + the table's place (11 tables)
}
LBR6_PLACE = {"fcpa6": 0, "wide-t": 1, "wide-h": 2}
LEAF_STARTS = 45_999   # Mark 3's two-player turn starts (phase8b/leaf_starts/RESULTS.md)


# tools/simulate.py's TUNING_TABLES and HELD_OUT_TABLES (a test checks they are the same), here
# so that this script needs only the standard library (Kevin's Mac runs it with python3).
TUNING = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
HELD_OUT = ("heldout", "regulars", "switchers", "wildcards")


def tables():
    return list(TUNING), list(HELD_OUT)


def searcher_spec(mf: str, n: bool, m: bool, p: bool) -> str:
    """The searcher on Mark 3 with N (and near-all-in), the multiway search and the preflop
    search each on or off."""
    read = f"read={READ}&" if n else ""
    return (f"search6:{mf}?{read}{SEARCH if m else TWO_ONLY}&leaf={mf}.leaf&map=1"
            + ("&preflop=two" if p else ""))


def agents(searcher: str, mf: str, without: str = "") -> Dict[str, str]:
    """Every agent a launch can name, by the syntax each command reads: ``*T`` for
    ``table-match`` (a file with read rules), ``*L`` for ``lbr6`` and the latency harness (a
    blueprint without ``map``), the others for the bindings (compare.py, b0_arena.py).
    ``without``: the components a leave-one-out dropped (``n``, ``m``, ``p``), left out of C
    for the gate."""
    n, m, p = "n" not in without, "m" not in without, searcher == "S_pf" and "p" not in without
    a = {
        # C, the candidate; its leave-one-outs: CN without the read rules (N and near-all-in
        # together, Amendment 3), CM without the multiway search, CP without the preflop search.
        "C": searcher_spec(mf, n, m, p),
        "CN": searcher_spec(mf, False, m, p),
        "CM": searcher_spec(mf, n, False, p),
        # R, R0-P read with near-all-in (reported beside each gated delta e, Amendment 3).
        "R": f"blueprint:{mf}?read={READ}&map=1",
        "RL": f"blueprint:{mf}?read={READ}",
        "RT": f"{mf}?read={READ}",
        # R0, the frozen anchor R0-P (runs/roadmap/r0_minus_p.json).
        "R0": f"blueprint:{mf}?read=never-all-in&map=1",
        "R0L": f"blueprint:{mf}?read=never-all-in",
        # Mark 3 as trained: the equilibrium board's field.
        "M3T": mf,
    }
    if searcher == "S_pf":
        a["CP"] = searcher_spec(mf, n, m, False)
    return a


def python_sources() -> Dict[str, str]:
    """Every Python file the comparisons may import (app/ and tools/, tests left out), with
    its sha256: what the bundle carries (TRAINER_PYTHON_PACKAGES=app,tools)."""
    out = {}
    for top in ("app", "tools"):
        for dirpath, dirs, files in os.walk(os.path.join(ROOT, top)):
            dirs[:] = sorted(d for d in dirs if d not in ("tests", "__pycache__", ".pytest_cache"))
            for fn in sorted(files):
                if fn.endswith(".py"):
                    full = os.path.join(dirpath, fn)
                    out[os.path.relpath(full, ROOT).replace(os.sep, "/")] = sha256_of(full)
    return out


def commit() -> str:
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def dirty() -> List[str]:
    try:
        out = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "engine", "app",
                              "tools"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [line for line in out.splitlines() if line.strip()]


class Plan:
    def __init__(self, a: argparse.Namespace):
        self.a = a
        self.rates = self.unit_rates()
        self.conditions: Dict[str, dict] = {}
        self.cost: Dict[str, dict] = {}
        self.mapped = 0.0
        self.builds_leaf = True
        self.gb = self.memory()

    def unit_rates(self) -> Dict[str, Dict[str, float]]:
        """CPU seconds a unit by kind, for the searcher's side (``search``) and a blueprint's
        (``blueprint``): the bench's measures when given, each later condition priced by the
        bench row that plays the same agents (C against B0, C against C-x, LBR6 on C-x), else
        the lab's times the factor. A bench that isn't complete, or lacks a row, is refused."""
        a = self.a
        lab = {k: v * a.factor for k, v in LAB_RATE.items()}
        rates = {"search": {**lab, "compare-b0": lab["compare"], "lbr6-fcpa6": lab["lbr6"],
                            **{f"compare-loo-{x}": 2 * lab["compare"] for x in "nmp"},
                            **{f"lbr6-loo-{x}": lab["lbr6"] for x in "nmp"}},
                 "blueprint": {k: BLUEPRINT_RATE for k in LAB_RATE}, "source": "lab"}
        summary = read_json(a.bench, J.SUMMARY) if a.bench else None
        if a.bench and summary is None:
            raise ValueError(f"--bench: no {J.SUMMARY} in {a.bench}")
        if summary:
            if not summary.get("complete"):
                raise ValueError(f"--bench: the bench isn't complete ({J.SUMMARY})")
            got = {cond: b["cpu_seconds_per_unit"] for cond, b in summary["by_condition"].items()
                   if b.get("cpu_seconds_per_unit")}
            rows = {"bench-t": "compare", "bench-b": "compare-b0", "bench-a": "b0arena",
                    "bench-eq": "table-match", "bench-wt": "lbr6", "bench-fcpa6": "lbr6-fcpa6",
                    "bench-lat": "latency",
                    **{f"bench-loo-{x}-t": f"compare-loo-{x}" for x in self.parts()},
                    **{f"bench-loo-{x}-e": f"lbr6-loo-{x}" for x in self.parts()}}
            missing = sorted(c for c in rows if c not in got)
            if missing:
                raise ValueError(f"--bench: no CPU seconds a unit for {', '.join(missing)}")
            for cond, key in rows.items():
                rates["search"][key] = got[cond]
            for cond in ("bench-wt-r0", "bench-fcpa6-r0"):
                if cond in got:
                    rates["blueprint"]["lbr6"] = max(rates["blueprint"]["lbr6"], got[cond])
            rates["source"] = "bench"
        return rates

    def parts(self) -> List[str]:
        return ["n", "m"] + (["p"] if self.a.searcher == "S_pf" else [])

    def memory(self) -> Dict[str, float]:
        """GB a shard by kind: the bench's private peaks (the largest of the kind's conditions)
        when given, else the lab's, times MARGIN; at least 1 GB. ``--process-gb`` sets one
        figure for every kind instead."""
        a = self.a
        if a.process_gb is not None:
            return {k: a.process_gb for k in LAB_PEAK_GB}
        peaks = dict(LAB_PEAK_GB)
        summary = read_json(a.bench, J.SUMMARY) if a.bench else None
        if summary:
            got: Dict[str, float] = {}
            for cond, b in summary["by_condition"].items():
                if cond in BENCH_KINDS and b.get("private_peak_bytes"):
                    k = BENCH_KINDS[cond]
                    got[k] = max(got.get(k, 0.0), b["private_peak_bytes"] / 1e9)
            peaks.update(got)
        return {k: max(1.0, round(v * MARGIN, 2)) for k, v in peaks.items()}

    def concurrency(self, kind: str) -> int:
        """Shards of one kind at once: the slots, or fewer if the memory left beside the mapped
        files holds fewer."""
        a = self.a
        room = a.machine_gb - self.mapped - a.spare_gb
        return max(1, min(a.slots, int(room // self.gb[kind])))

    def rate(self, kind: str, side: str = "search", settings: Optional[str] = None) -> float:
        if kind == "lbr6" and settings == "fcpa6" and side == "search":
            return self.rates["search"]["lbr6-fcpa6"]
        return self.rates[side][kind]

    def add(self, name: str, kind: str, total: int, rate: float, cost_rate: Optional[float] = None,
            per_table: Optional[List[str]] = None, **fields) -> None:
        """A condition of ``total`` units (a table's, for a comparison), cut into shards of
        about ``--shard-hours`` at ``rate`` CPU seconds a unit: the shard's size rounded to
        whole decks (60 hands) or deals, the total rounded up to whole shards."""
        a = self.a
        cost_rate = rate if cost_rate is None else cost_rate
        step = 60 if kind == "compare" else 1
        per = max(step, int(a.shard_hours * 3600 / rate) // step * step)
        if a.tiny:
            per = a.tiny_units
            total = per * a.tiny_shards
        per = min(per, -(-total // step) * step)
        shards = max(1, -(-total // per))
        c = {"kind": kind, "shards": shards, "hours": max(0.001, round(per * rate / 3600, 3)),
             **fields}
        c["hands" if kind == "compare" else "deals"] = per
        self.conditions[name] = c
        n_tables = len(per_table) if per_table else 1
        units = per * shards * n_tables
        self.cost[name] = {"units": units, "unit": J.UNIT[kind],
                           "cpu_hours": units * cost_rate / 3600}

    def fixed(self, name: str, kind: str, shards: int, per: int, rate: float,
              per_table: Optional[List[str]] = None, **fields) -> None:
        """A condition of exactly ``shards`` shards of ``per`` units (the bench's)."""
        if self.a.tiny:
            shards = 1 if kind == "latency" else self.a.tiny_shards
            per = self.a.tiny_units
        c = {"kind": kind, "shards": shards, "hours": max(0.001, round(per * rate / 3600, 3)),
             **fields}
        c["hands" if kind == "compare" else "deals"] = per
        self.conditions[name] = c
        units = per * shards * (len(per_table) if per_table else 1)
        self.cost[name] = {"units": units, "unit": J.UNIT[kind], "cpu_hours": units * rate / 3600}

    # --- the phases ---
    def bench(self, tuning: List[str]) -> None:
        """Every kind of shard the later launches run, a few each, on the bench's own seeds:
        CPU seconds a unit and private memory, for the sizes and the cap. Never pooled, never
        read as a result. Not wide-H (held back for the gate), not the held-out tables."""
        s = SEEDS["bench"]
        r, b = self.rate("compare"), self.rate("lbr6", "blueprint")
        self.fixed("bench-t", "compare", 1, 120, r, agent="C", base="R", tables=tuning,
                   seeds={t: s + i for i, t in enumerate(tuning)}, per_table=tuning)
        self.fixed("bench-b", "compare", 1, 120, r, agent="C", base=None, tables=tuning,
                   seeds={t: s + 10 + i for i, t in enumerate(tuning)}, per_table=tuning)
        self.fixed("bench-a", "b0arena", 4, 30, self.rate("b0arena"), agent="C", seed=s + 20)
        self.fixed("bench-eq", "table-match", 4, 30, self.rate("table-match"), field="M3T",
                   agent="C", seed=s + 21)
        self.fixed("bench-fcpa6", "lbr6", 8, 15, self.rate("lbr6", settings="fcpa6"),
                   against="C", settings="fcpa6", seed=s + 22)
        self.fixed("bench-fcpa6-r0", "lbr6", 8, 15, b, against="R0L", settings="fcpa6",
                   seed=s + 22)
        self.fixed("bench-wt", "lbr6", 8, 15, self.rate("lbr6"), against="C", settings="wide-t",
                   seed=s + 23)
        self.fixed("bench-wt-r0", "lbr6", 8, 15, b, against="R0L", settings="wide-t",
                   seed=s + 23)
        self.fixed("bench-lat", "latency", 1, 30, self.rate("latency"), agent="C",
                   fallback="RL", seed=s + 24)
        # The leave-one-out's pilot (ROADMAP 2.9: its sizes from the paired difference's sd): C
        # against each C-x at the tables on bench-t's decks, and LBR6-wide-T on C-x on
        # bench-wt's deals (paired by deal with C's).
        for x, other in self.components():
            self.fixed(f"bench-loo-{x}-t", "compare", 1, 120, 2 * r, agent="C", base=other,
                       tables=tuning, seeds={t: s + i for i, t in enumerate(tuning)},
                       per_table=tuning)
            self.fixed(f"bench-loo-{x}-e", "lbr6", 8, 15, self.rate("lbr6"), against=other,
                       settings="wide-t", seed=s + 23)

    def components(self):
        """The parts of C a leave-one-out leaves out: N (with near-all-in), the multiway search,
        and with S_pf the preflop search."""
        return [("n", "CN"), ("m", "CM")] + ([("p", "CP")] if self.a.searcher == "S_pf" else [])

    def loo(self, tuning: List[str]) -> None:
        """The leave-one-out before the gate (AMENDMENT.md section 3, step 2), run and repeat,
        at the training side's conditions: C against C-x at the seven training tables (paired
        by hand) and LBR6-wide-T on C-x (paired by deal with C's on one seed); the arena among
        five C-x only with ``--loo-arena`` (five searchers a table)."""
        a = self.a
        parts = self.components()
        for run, base in enumerate(SEEDS["loo"], start=1):
            self.add(f"loo{run}-c-e", "lbr6", a.loo_deals, self.rate("lbr6"), against="C",
                     settings="wide-t", seed=base + 30)
            ce = self.conditions[f"loo{run}-c-e"]
            for j, (x, other) in enumerate(parts):
                self.add(f"loo{run}-{x}-t", "compare", a.loo_hands,
                         self.rate(f"compare-loo-{x}"), agent="C", base=other,
                         tables=tuning, seeds={t: base + 10 * j + i for i, t in enumerate(tuning)},
                         per_table=tuning)
                # C-x's side on C's deals, shard for shard (paired by deal).
                self.conditions[f"loo{run}-{x}-e"] = {**ce, "against": other}
                units = self.cost[f"loo{run}-c-e"]["units"]
                self.cost[f"loo{run}-{x}-e"] = {
                    "units": units, "unit": "deals",
                    "cpu_hours": units * self.rate(f"lbr6-loo-{x}") / 3600}
                if a.loo_arena:
                    self.add(f"loo{run}-{x}-a", "table-match", a.loo_arena,
                             6 * self.rate("table-match"), field=other, agent="C",
                             seed=base + 31 + j)

    def same_deals(self, name: str, like: str, against: str, rate: float) -> None:
        """An LBR6 side on exactly the deals of condition ``like`` (paired by deal): its shards
        each a whole number of ``like``'s, as few as ``--shard-hours`` allows."""
        c = self.conditions[like]
        k = max(1, int(self.a.shard_hours * 3600 / rate) // c["deals"])
        while c["shards"] % k:
            k -= 1
        per = c["deals"] * k
        self.conditions[name] = {**c, "against": against, "deals": per,
                                 "shards": c["shards"] // k,
                                 "hours": max(0.001, round(per * rate / 3600, 3))}
        units = per * (c["shards"] // k)
        self.cost[name] = {"units": units, "unit": "deals", "cpu_hours": units * rate / 3600}

    def exploiter_deals(self, settings: str) -> int:
        e = EXPLOITERS[settings]
        if self.a.exploiters == "unpaired":
            return e["deals"]
        sd = self.a.paired_sd[settings]
        return int(math.ceil((sd * TE_SE / e["te"]) ** 2))

    def gate(self, tuning: List[str], held: List[str]) -> None:
        """The gate and its repeat (the gates table's S1b rows, with the amendments): C at one
        seat among five B0; C against B0 at the four held-out tables, pooled; C at one seat
        among five Mark 3; the exploiter condition (fcpa6, wide-H, wide-T against C and the
        anchor R0-P, R beside it). Reported, in the same job: C against R0 at every table, the
        arena under rake K1, the decision speed."""
        a = self.a
        size = STRENGTH[a.edge]
        everything = tuning + held
        for run, tag in ((0, "g"), (1, "r")):
            self.add(f"{tag}-arena", "b0arena", size["arena"], self.rate("b0arena"), agent="C",
                     seed=SEEDS["arena"][run])
            per = -(-size["heldout"] // len(held))
            self.add(f"{tag}-held", "compare", per, self.rate("compare-b0"), agent="C", base=None,
                     tables=held, seeds={t: SEEDS["heldout"][run] + i for i, t in enumerate(held)},
                     per_table=held)
            self.add(f"{tag}-eq", "table-match", size["equilibrium"], self.rate("table-match"),
                     field="M3T", agent="C", seed=SEEDS["equilibrium"][run])
            for settings, place in LBR6_PLACE.items():
                deals = self.exploiter_deals(settings)
                seed = SEEDS["lbr6"][run] + place
                short = {"fcpa6": "f", "wide-t": "wt", "wide-h": "wh"}[settings]
                self.add(f"{tag}-{short}-c", "lbr6", deals, self.rate("lbr6", settings=settings),
                         against="C", settings=settings, seed=seed)
                for side, key in (("r0", "R0L"), ("r", "RL")):
                    self.same_deals(f"{tag}-{short}-{side}", f"{tag}-{short}-c", key,
                                    self.rate("lbr6", "blueprint"))
            self.add(f"{tag}-reg", "compare", a.regression_hands, self.rate("compare"), agent="C",
                     base="R0", tables=everything,
                     seeds={t: SEEDS["regression"][run] + i for i, t in enumerate(everything)},
                     per_table=everything)
        self.add("rake", "b0arena", a.rake_deals, self.rate("b0arena"), agent="C",
                 seed=SEEDS["reported"], rake="5,3,nfnd")
        self.fixed("lat", "latency", 1, 300, self.rate("latency"), agent="C", fallback="RL",
                   seed=SEEDS["reported"] + 1)

    def keep_part(self, part: str) -> None:
        """The gate's part ``part`` (row q): ``exploiters`` keeps the LBR6 conditions,
        ``strength`` everything else (the six strength readings and the reported rows), ``all``
        both. Nothing kept is changed."""
        if part == "all":
            return
        for cond in [c for c, v in self.conditions.items()
                     if (v["kind"] == "lbr6") != (part == "exploiters")]:
            del self.conditions[cond]
            del self.cost[cond]

    def projection(self) -> dict:
        a = self.a
        cpu = sum(c["cpu_hours"] for c in self.cost.values())
        # Each condition at its kind's concurrency (the memory may hold fewer than the slots).
        wall = sum(v["cpu_hours"] / (self.concurrency(self.conditions[k]["kind"]) * a.packing)
                   for k, v in self.cost.items())
        # The leaf build, at the bench only: Mark 3's 45,999 turn starts times the deals, at
        # --leaf-us CPU microseconds a walk (r0_search's 0.67 to 2.2), on every core. Later
        # launches put the file together from the bench's parts (in the overhead).
        leaf = 0.0
        if a.phase == "bench" and not a.tiny and self.builds_leaf:
            leaf = LEAF_STARTS * (a.leaf_deals or LEAF["deals"]) * a.leaf_us / 1e6 / 3600
        leaf_wall = leaf / a.cores
        hours = wall + leaf_wall + a.overhead_hours
        return {"rates": self.rates, "factor": a.factor if self.rates["source"] == "lab" else None,
                "cpu_hours": round(cpu, 1), "slots": a.slots, "packing": a.packing,
                "process_gb": self.gb, "machine_gb": a.machine_gb, "mapped_gb": self.mapped,
                "concurrency": {k: self.concurrency(k) for k in sorted(self.gb)},
                "shard_hours": round(wall, 2), "leaf_cpu_hours": round(leaf, 1),
                "leaf_hours": round(leaf_wall, 2), "overhead_hours": a.overhead_hours,
                "machine_hours": round(hours, 2), "price_per_hour": a.price,
                "dollars": round(hours * a.price, 2),
                "by_condition": {k: {**v, "cpu_hours": round(v["cpu_hours"], 2)}
                                 for k, v in self.cost.items()}}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_launch.make_config",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--phase", choices=J.PHASES, required=True)
    p.add_argument("--searcher", choices=J.SEARCHERS, required=True)
    p.add_argument("--edge", type=int, choices=(5, 10), default=None,
                   help="the gate's edge for the strength conditions (Kevin's question 29): "
                        "required for the gate, no default")
    p.add_argument("--exploiters", choices=("unpaired", "paired"), default="unpaired")
    p.add_argument("--part", choices=J.PARTS, default="all",
                   help="the gate: the whole of it, or its strength part (C1) or its exploiters "
                        "(C2), each its own launch (row q)")
    p.add_argument("--cap", type=float, default=None,
                   help="the launch's cap in dollars (Kevin's BUDGET_USD): exit 2 if the "
                        "projection is over it (the config is still written, to read)")
    p.add_argument("--paired-sd", default=None, help="with --exploiters paired: fcpa6=SD,wide-t=SD,"
                   "wide-h=SD, the paired difference's sd a deal (from the bench)")
    p.add_argument("--bench", default=None, help="the bench launch's results folder")
    p.add_argument("--leaf-sha256", default=None,
                   help="the leaf's tables sha256 (job.leaf_digests; else --bench's)")
    p.add_argument("--leaf-bytes", type=int, default=None,
                   help="the leaf's tables bytes (the file's after its header; else --bench's)")
    p.add_argument("--pfleaf-sha256", default=None)
    p.add_argument("--pfleaf-bytes", type=int, default=None)
    p.add_argument("--factor", type=float, default=2.0,
                   help="full-scale CPU over the lab's, without --bench (central 2, slow 5)")
    p.add_argument("--slots", type=int, default=62)
    p.add_argument("--process-gb", type=float, default=None,
                   help="GB a shard, every kind (default: the bench's private peaks, else the "
                        "lab's, times 1.25)")
    # 52: the mapped files and every shard within 90% of the 512 GB (tools/cloud's check of
    # TRAINER_MEMORY_GB), about r0_search's 48 GB beside the mapped files (its review, B1).
    p.add_argument("--spare-gb", type=float, default=52.0)
    p.add_argument("--machine-gb", type=float, default=512.0,
                   help="the machine's memory, for the projection (the job reads the real one)")
    p.add_argument("--kept", default=None, help="r0_search's judged run's downloaded records: "
                   "take the leaf tables from its kept copies")
    p.add_argument("--packing", type=float, default=0.85)
    p.add_argument("--overhead-hours", type=float, default=0.75,
                   help="boot, builds, Mark 3 and the parts from the bucket, the leaf put together")
    p.add_argument("--price", type=float, default=2.342,
                   help="dollars an hour: c4a-highmem-64 Spot with the IP and disk (5 Dec)")
    p.add_argument("--shard-hours", type=float, default=1.5,
                   help="CPU hours a shard at the planning rate (a preempted shard plays again)")
    p.add_argument("--leaf-us", type=float, default=1.4,
                   help="the leaf build's CPU microseconds a walk (r0_search: 0.67 to 2.2)")
    p.add_argument("--cores", type=int, default=64, help="the machine's cores (the leaf build)")
    p.add_argument("--loo-hands", type=int, default=10_800, help="a table, a comparison, a run")
    p.add_argument("--loo-deals", type=int, default=12_000, help="LBR6-wide-T, a side, a run")
    p.add_argument("--loo-arena", type=int, default=0, help="deals among five C-x (0: none)")
    p.add_argument("--regression-hands", type=int, default=6_000, help="C against R0, a table")
    p.add_argument("--rake-deals", type=int, default=10_700)
    p.add_argument("--engine-src", default=os.path.join(ROOT, "engine"))
    p.add_argument("--engine-path", default="/opt/pscloud/src/engine",
                   help="where the machine has the engine source")
    p.add_argument("--cargo", default="/opt/pscloud/rust/cargo/bin/cargo")
    p.add_argument("--rustup-home", default=None,
                   help="the machine's RUSTUP_HOME (default: tools/cloud's, beside --cargo)")
    p.add_argument("--tables-dir", default=K200_DIR)
    p.add_argument("--tables-header", default=K200_DIR, help="the folder the file's header names")
    p.add_argument("--tables-from", default=None,
                   help="a local copy of the tables to take their sha256s from (default "
                        "~/abstraction/k200, else --tables-dir)")
    p.add_argument("--strategy-name", default=MARK3["name"])
    p.add_argument("--strategy-bytes", type=int, default=MARK3["bytes"])
    p.add_argument("--strategy-sha256", default=MARK3["sha256"])
    p.add_argument("--without", default="", help="the gate: components the leave-one-out "
                   "dropped, left out of C (n, m, p; comma-separated)")
    p.add_argument("--tiny", action="store_true", help="the dry run's sizes")
    p.add_argument("--full-memory", action="store_true",
                   help="with --tiny: the full run's memory budget (D0 on the rented machine)")
    p.add_argument("--tiny-units", type=int, default=6)
    p.add_argument("--tiny-shards", type=int, default=2)
    p.add_argument("--leaf-deals", type=int, default=None, help="(dry run) the leaf's deals")
    p.add_argument("--pfleaf-deals", type=int, default=None)
    p.add_argument("--leaf-seed", type=int, default=None)
    p.add_argument("--pfleaf-seed", type=int, default=None)
    p.add_argument("--allow-dirty", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if not set(x for x in a.without.split(",") if x) <= {"n", "m", "p"} or \
            (a.without and a.phase != "gate"):
        p.error("--without: n, m or p, and only for the gate")
    if a.part != "all" and a.phase != "gate":
        p.error("--part: only for the gate")
    if a.exploiters == "paired":
        if not a.paired_sd:
            p.error("--exploiters paired needs --paired-sd")
        a.paired_sd = {k: float(v) for k, v in (x.split("=") for x in a.paired_sd.split(","))}
    if dirty() and not (a.allow_dirty or a.tiny):
        p.error("the checkout has changes under engine/, app/ or tools/: the config must be "
                "the commit's (git status)")

    tuning, held = tables()
    if a.phase == "gate" and a.edge is None:
        p.error("--edge 5 or 10: the gate's size is Kevin's choice (question 29), never a default")
    try:
        plan = Plan(a)
    except ValueError as e:
        p.error(str(e))
    getattr(plan, a.phase)(*((tuning,) if a.phase != "gate" else (tuning, held)))
    plan.keep_part(a.part)

    leaf = dict(LEAF)
    pf = dict(PFLEAF) if a.searcher == "S_pf" else None
    for t, deals, seed in ((leaf, a.leaf_deals, a.leaf_seed), (pf, a.pfleaf_deals, a.pfleaf_seed)):
        if t is not None:
            t["deals"] = deals or t["deals"]
            t["seed"] = seed or t["seed"]
    for what, t in (("leaf", leaf), ("pfleaf", pf)):
        rec = read_json(a.kept, f"s1b-r0s-{what}.json") if (a.kept and t is not None) else None
        if rec is None:
            continue
        kept = rec.get("kept") or {}
        name = kept.get("name") or KEPT.format(f"{a.strategy_name}.{what}")
        same = (rec.get("deals"), rec.get("seed")) == (t["deals"], t["seed"])
        if rec.get("state") != "done" or not same or not kept.get("sha256") \
                or not KEPT_NAME.match(name) or kept.get("bytes", rec.get("bytes")) != rec["bytes"]:
            p.error(f"--kept: s1b-r0s-{what}.json is not a kept build of {t['deals']} deals on "
                    f"seed {t['seed']}")
        t.update(sha256=kept["sha256"], bytes=rec["bytes"], **{"from": name})
    # After the bench, tables built (or put together) again must match the bench's by the tables
    # sha256: a whole file's sha256 changes with the header's build seconds and strategy path.
    # A kept copy is the same file, checked by its whole sha256 from --kept.
    if a.phase != "bench":
        for t, record, sha, size in ((leaf, J.LEAF, a.leaf_sha256, a.leaf_bytes),
                                     (pf, J.PFLEAF, a.pfleaf_sha256, a.pfleaf_bytes)):
            if t is None or t.get("from"):
                continue
            rec = (read_json(a.bench, record) if a.bench else None) or {}
            t["tables_sha256"] = sha or rec.get("tables_sha256")
            t["tables_bytes"] = size or rec.get("tables_bytes")
    src = os.path.expanduser(a.tables_from or "~/abstraction/k200")
    if not os.path.isdir(src):
        src = a.tables_dir
    table_files = {n: sha256_of(os.path.join(src, n))
                   for n in ("flop.abs", "turn.abs", "river.abs")}
    # The mapped files: the leaf tables (117.8 GB), Mark 3 (5.9), the pfleaf (1.4), k200 (0.1).
    mapped = 118.0 + (1.4 if pf else 0.0) + 6.0 if (not a.tiny or a.full_memory) else 1.0
    plan.mapped = mapped
    plan.builds_leaf = not leaf.get("from")
    # The machine's toolchain (tools/cloud's bootstrap): <rust>/cargo/bin/cargo, <rust>/rustup.
    cargo_home = os.path.dirname(os.path.dirname(a.cargo))
    rust = os.path.dirname(cargo_home)
    cfg = {
        "format": J.FORMAT,
        "about": "S1b's full run on Mark 3 with search, one launch (docs/research/runs/s1b/"
                 "launch/PLAN.md); written by tools/s1b_launch/make_config.py, read by "
                 "tools/s1b_launch/job.py, never changed once launched.",
        "phase": a.phase, "searcher": a.searcher,
        "edge": a.edge if a.phase == "gate" else None,
        "exploiters": a.exploiters if a.phase == "gate" else None,
        "part": a.part if a.phase == "gate" else None,
        "build": commit(),
        "sources": {"engine": {"path": a.engine_path, **tree_digest(a.engine_src)},
                    "python": python_sources()},
        "strategy": {"name": a.strategy_name, "bytes": a.strategy_bytes,
                     "sha256": a.strategy_sha256},
        "tables": {"dir": a.tables_dir, "header_path": a.tables_header, "files": table_files},
        "leaf": leaf, "pfleaf": pf,
        "bindings": {"cargo": a.cargo, "env": {"CARGO_HOME": cargo_home,
                                               "RUSTUP_HOME": a.rustup_home
                                               or os.path.join(rust, "rustup")},
                     "package": "py", "features": "python", "library": "libpokerscribe_engine.so",
                     "module": "pokerscribe_engine.abi3.so"},
        "compare": "tools/compare.py", "b0_arena": "tools/b0_arena.py",
        "agents": agents(a.searcher, a.strategy_name, a.without),
        "without": sorted(x for x in a.without.split(",") if x),
        "conditions": plan.conditions,
        "slots": a.slots,
        # --tiny on a lab file: a small budget. --tiny with --full-memory (D0, on Mark 3 on
        # the rented machine): the full run's, so that the budget is checked against the
        # machine's real memory and Mark 3's real mapped files.
        "memory": {"process_gb": plan.gb, "spare_gb": a.spare_gb, "mapped_gb": mapped}
        if not a.tiny or a.full_memory else {"process_gb": {k: 0.5 for k in LAB_PEAK_GB},
                                             "spare_gb": 1.0, "mapped_gb": mapped},
        "env": {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"},
    }
    cfg["run"] = J.shard_names(cfg)
    cfg["projection"] = plan.projection()
    if a.phase != "bench" and not all(t.get("sha256" if t.get("from") else "tables_sha256")
                                      for t in (leaf, pf) if t is not None):
        p.error("after the bench, the leaf tables' sha256s come from --bench DIR (or "
                "--leaf-sha256 and --leaf-bytes, --pfleaf-sha256 and --pfleaf-bytes: the "
                "tables sha256s), or from --kept DIR")
    try:
        J.check_config(cfg)
    except J.Refused as e:
        p.error(str(e))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
        f.write("\n")
    pr = cfg["projection"]
    code = 0
    if a.cap is not None and pr["dollars"] > a.cap:
        print(f"STOP: the projection, about ${pr['dollars']}, is over the cap ${a.cap} "
              f"(PLAN.md, \"Stops\", 5)", file=sys.stderr)
        code = 2
    part = f", part {a.part}" if a.phase == "gate" and a.part != "all" else ""
    print(f"{a.phase}{part}, {a.searcher}{', edge ' + str(a.edge) if a.phase == 'gate' else ''}: "
          f"{len(cfg['run'])} shards, {pr['cpu_hours']} CPU hours ({pr['rates']['source']} rates"
          f"{', factor ' + str(pr['factor']) if pr['factor'] else ''}), about "
          f"{pr['machine_hours']} machine hours (shards {pr['shard_hours']}, leaf build "
          f"{pr['leaf_hours']}, overhead {pr['overhead_hours']}), about ${pr['dollars']} at "
          f"${a.price}/h")
    for k, v in pr["by_condition"].items():
        print(f"  {k:16s} {v['units']:>9,} {v['unit']:5s} {v['cpu_hours']:9.1f} CPU h")
    return code


if __name__ == "__main__":
    sys.exit(main())
