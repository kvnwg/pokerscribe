"""The mechanism review's readings (PREREG.md, section 4), in the registered order.

    python readings.py --k10 DIR --work DIR --raw DIR [--threads 4] [--wait]
    python readings.py --k10 DIR --dry DIR [--threads 4]
    python readings.py --k10 DIR --work DIR --raw DIR --rep 4 [--wait]
    python readings.py --k10 DIR --work DIR --raw DIR [--rep 4] --only-potbet6 --lbr6 PROGRAM

--rep 4 reads the second replicates (S_4, M_4, L2_4; PREREG.md, section 8) with the same steps and
seeds, reports under results/rep4/.

--only-potbet6 runs I5b alone (PREREG.md, section 9) with the lbr6 program given.

--dry tests the pipeline on DIR's 300,000-iteration files (DIR/{S,L2,M}/strategy-300000.bps): 40
deals a step on 1,316,199 (self-play 200 on 1,316,200), the tables' steps left out (seven
tables need seven seeds), reports and rows under DIR. Never read.

--work is train.py's folder (S_3, M_3 and L2_3 at 64M); with --wait the driver first waits for
its train.done. Every step is skipped when its report exists, so a restart resumes at the first
step without one. Each step's start and end (seconds, exit) go to results/steps.jsonl.

Reports go to results/ (audit, ranges, lbr6 summaries, self-play counts); the per-hand rows
(--line-rows with --row-detail, --deal-rows) and the tables' full output go to --raw, outside the
repository, gzipped.

- I1, I2: examples/translation_audit, the catalogue at 100bb with the ranges (also with read
  rules `none`, a contrast), and at 50 and 200bb; the observed sequences at the end.
- I6: the forced lines (section 5), each with its bases: plain (30,000 deals), U and UH (20,000).
- I3, I4, I5: fcpa6 with S's preflop (100,000), fcpa6 with Y's (100,000), fca6 and menu6 (50,000).
- I10, I9: tables.py count and paired.
- I7, I11, I8: wide-T (3,000), fcpa6 at 50 and 200bb (30,000), self-play (50,000).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
RELEASE = os.path.join(REPO, "engine", "target", "release")
LBR6 = os.path.join(RELEASE, "lbr6")
AUDIT = os.path.join(RELEASE, "examples", "translation_audit")
SELF = os.path.join(RELEASE, "examples", "preflop_lines")
TABLES = os.path.join(HERE, "tables.py")
RESULTS = os.path.join(HERE, "results")
READ = "never-all-in+near-all-in"
UNTIL = 64_000_000
ARMS = ["S", "L2", "M"]
FILES = {arm: f"{arm}_3" for arm in ARMS}

SEED_LBR = 1316168
SEED_WIDET = 1316169
SEED_SELF = 1316170
SEED_PAIRED = 1316171
SEED_STACK = 1316180
SEED_COUNT_ARMS = 1316181
SEED_COUNT_B0 = 1316188

DEALS_I3 = 100_000
DEALS_I5 = 50_000
DEALS_PLAIN = 30_000
DEALS_ENV = 20_000
DEALS_WIDET = 3_000
DEALS_STACK = 30_000
DEALS_SELF = 50_000
HANDS_PAIRED = 12_006
HANDS_COUNT = 2_004

# Section 5. The lines each arm's own play reaches in the plain environment.
LINES = {
    "L01": "limp-utg", "L02": "limp-hj", "L03": "limp-co", "L04": "limp-btn",
    "L05": "overlimp-1", "L06": "overlimp-2", "L07": "complete-1", "L08": "complete-2",
    "L09": "bbcheck", "L10": "iso-4", "L11": "iso-8",
    "L12": "limp-utg+call", "L13": "limp-utg+raise-3", "L14": "limp-co+call", "L15": "limp-co+raise-3",
}
PLAIN = {
    "S": ["L01", "L02", "L03", "L04", "L12", "L13", "L14", "L15"],
    "L2": [k for k in LINES if k != "L06"],
    "M": list(LINES),
}
ENVS = {
    "U": ("force:limp-utg:", ["L05", "L07", "L09", "L10"]),
    "UH": ("force:limp-utg:force:overlimp-1:", ["L06", "L08", "L09", "L10"]),
}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def log(entry: dict) -> None:
    entry["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(RESULTS, "steps.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")


def step(name: str, cmd: list, report: str) -> bool:
    """Runs cmd unless report is there; True when it ran."""
    if os.path.exists(report):
        return False
    log({"step": name, "start": True})
    t0 = time.time()
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    log({"step": name, "exit": p.returncode, "seconds": round(time.time() - t0, 1),
         "stdout_tail": p.stdout[-600:], "stderr_tail": p.stderr[-1500:]})
    if p.returncode != 0:
        raise SystemExit(f"{name}: exit {p.returncode}\n{p.stderr[-1500:]}")
    return True


def gzip_to(src: str, dst: str) -> None:
    with open(src, "rb") as f, gzip.open(dst, "wb", compresslevel=6) as g:
        shutil.copyfileobj(f, g)
    os.remove(src)


class Files:
    def __init__(self, work: str, dry: bool = False):
        self.work = work
        self.paths = {}
        if dry:
            for arm in ARMS:
                self.paths[arm] = os.path.join(work, arm, "strategy-300000.bps")
            return
        pins = {}
        path = os.path.join(HERE, "results", "train.jsonl")
        for line in open(path):
            d = json.loads(line)
            if d.get("exit") == 0 and "strategy_sha256" in d:
                pins[(d["run"], d["until"])] = d["strategy_sha256"]
        for arm, run in FILES.items():
            f = os.path.join(work, run, f"strategy-{UNTIL}.bps")
            want = pins.get((run, UNTIL))
            if want is None or not os.path.exists(f):
                raise SystemExit(f"{run}: not trained to {UNTIL}")
            if sha256(f) != want:
                raise SystemExit(f"{f}: sha256 differs from train.jsonl")
            self.paths[arm] = f

    def spec(self, arm: str, k10: str | None = None) -> str:
        tables = f"tables={k10}&" if k10 else ""
        return f"blueprint:{self.paths[arm]}?{tables}read={READ}"


def lbr6(a, sub: str, name: str, settings: str, against: str, play: str | None, deals: int,
         seed: int, extra: tuple = ()) -> None:
    os.makedirs(os.path.join(RESULTS, sub), exist_ok=True)
    os.makedirs(os.path.join(a.raw, sub), exist_ok=True)
    report = os.path.join(RESULTS, sub, name + ".json")
    rows = os.path.join(a.raw, sub, name + ".deals.csv")
    lines = os.path.join(a.raw, sub, name + ".lines.csv")
    cmd = [LBR6, "--against", against, "--settings", settings]
    if play:
        cmd += ["--play", play]
    cmd += ["--deals", deals, "--seed", seed, "--players", 6, "--threads", a.threads,
            "--tables", a.k10, *extra, "--by-line", "on", "--out", report + ".part",
            "--deal-rows", rows, "--line-rows", lines, "--row-detail", "on"]
    step(f"{sub} {name}", cmd, report)
    if os.path.exists(report + ".part"):
        gzip_to(rows, rows + ".gz")
        gzip_to(lines, lines + ".gz")
        os.replace(report + ".part", report)


def audit(a, f: Files, name: str, stack: int, read: str, ranges: bool,
          sequences: str | None = None) -> None:
    os.makedirs(os.path.join(RESULTS, "audit"), exist_ok=True)
    report = os.path.join(RESULTS, "audit", name + ".json")
    cmd = [AUDIT]
    for arm in ARMS:
        cmd += ["--file", f"{arm}={f.paths[arm]}"]
    cmd += ["--stack-bb", stack, "--read", read, "--out", report + ".part"]
    if ranges:
        cmd += ["--ranges", "on"]
    if sequences:
        cmd += ["--sequences", sequences]
    step(f"audit {name}", cmd, report)
    if os.path.exists(report + ".part"):
        os.replace(report + ".part", report)


def observed_sequences(a) -> str:
    """Every distinct preflop sequence in I3's and I6's rows, one a line."""
    out = os.path.join(a.raw, "audit", "observed.txt")
    if os.path.exists(out):
        return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    seen = set()
    for sub in ("i3", "i6"):
        d = os.path.join(a.raw, sub)
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".lines.csv.gz"):
                continue
            with gzip.open(os.path.join(d, fn), "rt") as g:
                head = g.readline().rstrip("\n").split(",")
                col = head.index("preflop")
                for line in g:
                    seen.add(line.rstrip("\n").split(",")[col])
    seen.discard("")
    with open(out + ".part", "w") as g:
        for s in sorted(seen):
            g.write(s + "\n")
    os.replace(out + ".part", out)
    return out


def tables_count(a, name: str, variant: str, seed: int) -> None:
    os.makedirs(os.path.join(a.raw, "i10"), exist_ok=True)
    full = os.path.join(a.raw, "i10", name + ".json")
    step(f"i10 {name}", [sys.executable, TABLES, "count", variant, name, "--hands", HANDS_COUNT,
                         "--seed", seed, "--out", full + ".part"], full)
    if os.path.exists(full + ".part"):
        os.replace(full + ".part", full)


def tables_paired(a, name: str, other: str, base: str) -> None:
    os.makedirs(os.path.join(a.raw, "i9"), exist_ok=True)
    full = os.path.join(a.raw, "i9", name + ".json")
    step(f"i9 {name}", [sys.executable, TABLES, "paired", other, base, "--hands", HANDS_PAIRED,
                        "--seed", SEED_PAIRED, "--jobs", a.threads, "--out", full + ".part"], full)
    if os.path.exists(full + ".part"):
        os.replace(full + ".part", full)


def dry(a) -> None:
    """--dry: the dry files, small steps, the dry seeds, everything under the dry folder."""
    global RESULTS, SEED_LBR, SEED_WIDET, SEED_SELF, SEED_STACK
    global DEALS_I3, DEALS_I5, DEALS_PLAIN, DEALS_ENV, DEALS_WIDET, DEALS_STACK, DEALS_SELF
    RESULTS = os.path.join(a.dry, "results")
    a.work, a.raw = a.dry, os.path.join(a.dry, "raw")
    SEED_LBR = SEED_WIDET = SEED_STACK = 1316199
    SEED_SELF = 1316200
    DEALS_I3 = DEALS_I5 = DEALS_PLAIN = DEALS_ENV = DEALS_WIDET = DEALS_STACK = 40
    DEALS_SELF = 200


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work")
    ap.add_argument("--raw")
    ap.add_argument("--threads", default="4")
    ap.add_argument("--wait", action="store_true")
    ap.add_argument("--dry")
    ap.add_argument("--rep", type=int, default=3)
    ap.add_argument("--only-potbet6", action="store_true")
    ap.add_argument("--lbr6")
    a = ap.parse_args()
    global RESULTS, LBR6
    if a.lbr6:
        LBR6 = a.lbr6
    if a.rep != 3:
        RESULTS = os.path.join(HERE, "results", f"rep{a.rep}")
        for arm in ARMS:
            FILES[arm] = f"{arm}_{a.rep}"
    if a.dry:
        dry(a)
    os.makedirs(RESULTS, exist_ok=True)
    if a.wait:
        while not os.path.exists(os.path.join(a.work, "train.done")):
            time.sleep(60)
    f = Files(a.work, dry=bool(a.dry))
    log({"step": "files", "sha256": {arm: sha256(p) for arm, p in f.paths.items()},
         "binaries": {os.path.basename(b): sha256(b) for b in (LBR6, AUDIT, SELF)}})

    if a.only_potbet6:
        for arm in ARMS:
            lbr6(a, "i5", f"{arm}-potbet6", "potbet6", f.spec(arm), f.spec("S"), DEALS_I5, SEED_LBR)
        log({"step": "potbet6 done"})
        return 0

    # I1 and I2.
    audit(a, f, "catalogue-100", 100, READ, ranges=True)
    audit(a, f, "catalogue-100-none", 100, "none", ranges=False)
    audit(a, f, "catalogue-50", 50, READ, ranges=False)
    audit(a, f, "catalogue-200", 200, READ, ranges=False)

    # I6, item 3 first: plain, then the environments U and UH.
    for arm in ARMS:
        y = f.spec(arm)
        lbr6(a, "i6", f"{arm}-plain-base-fcpa6", "fcpa6", y, y, DEALS_PLAIN, SEED_LBR)
        lbr6(a, "i6", f"{arm}-plain-base-play6", "play6", y, y, DEALS_PLAIN, SEED_LBR)
        for k in PLAIN[arm]:
            for settings in ("fcpa6", "play6"):
                lbr6(a, "i6", f"{arm}-plain-{k}-{settings}", settings, y, f"force:{LINES[k]}:{y}",
                     DEALS_PLAIN, SEED_LBR)
    for env, (wrap, ks) in ENVS.items():
        for arm in ARMS:
            y = f.spec(arm)
            opp = wrap + y
            for settings in ("fcpa6", "play6"):
                lbr6(a, "i6", f"{arm}-{env}-base-{settings}", settings, opp, y, DEALS_ENV, SEED_LBR)
                for k in ks:
                    lbr6(a, "i6", f"{arm}-{env}-{k}-{settings}", settings, opp,
                         f"force:{LINES[k]}:{y}", DEALS_ENV, SEED_LBR)

    # I3, I4, I5.
    s = f.spec("S")
    for arm in ARMS:
        lbr6(a, "i3", f"{arm}-fcpa6", "fcpa6", f.spec(arm), s, DEALS_I3, SEED_LBR)
    for arm in ARMS:
        if arm != "S":
            lbr6(a, "i4", f"{arm}-fcpa6-own", "fcpa6", f.spec(arm), f.spec(arm), DEALS_I3, SEED_LBR)
    for settings in ("fca6", "menu6"):
        for arm in ARMS:
            lbr6(a, "i5", f"{arm}-{settings}", settings, f.spec(arm), s, DEALS_I5, SEED_LBR)

    # I10, I9.
    for arm in ARMS if not a.dry else []:
        tables_count(a, arm, f.spec(arm, a.k10), SEED_COUNT_ARMS)
    if not a.dry:
        tables_count(a, "B0", "{}", SEED_COUNT_B0)
    for arm in ("L2", "M") if not a.dry else []:
        tables_paired(a, f"{arm}-vs-S", f.spec(arm, a.k10), f.spec("S", a.k10))

    # I7, I11, I8.
    for arm in ARMS:
        lbr6(a, "i7", f"{arm}-widet", "wide-t", f.spec(arm), None, DEALS_WIDET, SEED_WIDET)
    for stack in (50, 200):
        for arm in ARMS:
            lbr6(a, "i11", f"{arm}-fcpa6-{stack}bb", "fcpa6", f.spec(arm), s, DEALS_STACK, SEED_STACK,
                 ("--stack-bb", stack))
    os.makedirs(os.path.join(RESULTS, "i8"), exist_ok=True)
    for arm in ARMS:
        report = os.path.join(RESULTS, "i8", f"{arm}-self.json")
        step(f"i8 {arm}", [SELF, "--strategy", f.spec(arm), "--tables", a.k10, "--deals", DEALS_SELF,
                           "--seed", SEED_SELF, "--threads", a.threads, "--out", report + ".part"], report)
        if os.path.exists(report + ".part"):
            os.replace(report + ".part", report)

    # I1 on the observed sequences.
    audit(a, f, "observed-100", 100, READ, ranges=False, sequences=observed_sequences(a))
    log({"step": "done"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
