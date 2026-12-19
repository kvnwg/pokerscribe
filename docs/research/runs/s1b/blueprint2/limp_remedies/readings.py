"""The remedies' readings (PREREG.md, sections 2 and 4), each played once, in this container.

    python readings.py --k10 DIR --lab DIR --work DIR --raw DIR --lab-raw DIR \
        [--what det,tables,fcpa6,widet,self] [--arms M,E,M_nl,F,L2,L1] [--seeds 1,2]

- det: section 2's determinism check. LBR6-fcpa6 against S_1 at 64M again (100,000 deals on
  1,316,047), and on its first 200 deals, against the diagnosis's rows. A failure stops here.
- tables: limp_tables.py, unchanged. Each arm against S of the same seed at the seven tuning
  tables, 12,006 hands a table on 1,316,067 + i. M_nl is M with --no-own-limp.
- fcpa6: LBR6-fcpa6 by line against each arm at 64M, its preflop S of the same seed, 100,000
  deals on 1,316,047. M_nl is `no-own-limp:` M.
- widet: LBR6-wide-T against M_nl_1, 6,000 deals on 1,316,048.
- widet-l2: the same against L2_1 (added after L2's fcpa6 figures, not pre-registered).
- self: examples/preflop_lines on F, L2 and L1, 50,000 deals on 1,316,049.

S, M and E are the diagnosis's files (--lab, checked against its train.jsonl); F, L2 and L1
are this folder's (--work, checked against results/train.jsonl).

Idempotent: a reading whose report is in results/ is not played again. Each step's start and
end go to results/steps.jsonl. The per-hand rows and limp_tables.py's full output, which holds
every hand, go to --raw, outside the repository. A summary without the hands goes to
results/tables/.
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
DIAG = os.path.join(REPO, "docs", "research", "runs", "s1b", "blueprint2", "route_l", "diagnosis")
RELEASE = os.path.join(REPO, "engine", "target", "release")
LBR6 = os.path.join(RELEASE, "lbr6")
SELF = os.path.join(RELEASE, "examples", "preflop_lines")
TABLES = os.path.join(REPO, "docs", "research", "runs", "phase8b", "s1a", "limp_alternatives", "limp_tables.py")
READ = "never-all-in+near-all-in"
STAGE = 64_000_000
FCPA6_DEALS, FCPA6_SEED = 100_000, 1316047
WIDET_DEALS, WIDET_SEED = 6_000, 1316048
SELF_DEALS, SELF_SEED = 50_000, 1316049
TABLE_HANDS, TABLE_SEED = 12_006, 1316067
PREFIX_DEALS = 200
RESULTS = os.path.join(HERE, "results")
LAB_ARMS, TRAINED = ("S", "M", "E"), ("F", "L2", "L1")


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


def pins(folder: str) -> dict:
    """(run, until) -> sha256 of the strategy file, from a train.jsonl."""
    out = {}
    path = os.path.join(folder, "results", "train.jsonl")
    if os.path.exists(path):
        for line in open(path):
            d = json.loads(line)
            if d.get("exit") == 0 and "strategy_sha256" in d:
                out[(d["run"], d["until"])] = d["strategy_sha256"]
    return out


class Files:
    def __init__(self, lab: str, work: str):
        self.lab, self.work = lab, work
        self.pins = {**pins(DIAG), **pins(HERE)}
        self.checked = set()

    def path(self, arm: str, seed: int) -> str:
        """The 64M file of an arm (M_nl is M's), its sha256 checked once."""
        base = "M" if arm == "M_nl" else arm
        run = f"{base}_{seed}"
        f = os.path.join(self.lab if base in LAB_ARMS else self.work, run, f"strategy-{STAGE}.bps")
        if f not in self.checked:
            want = self.pins.get((run, STAGE))
            if want is None or not os.path.exists(f):
                raise SystemExit(f"{run} at 64M: not trained yet")
            if sha256(f) != want:
                raise SystemExit(f"{f}: sha256 differs from train.jsonl")
            self.checked.add(f)
        return f


def blueprint(path: str, k10: str | None = None) -> str:
    tables = f"tables={k10}&" if k10 else ""
    return f"blueprint:{path}?{tables}read={READ}"


def against(arm: str, path: str) -> str:
    return ("no-own-limp:" if arm == "M_nl" else "") + blueprint(path)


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


def lbr6(name: str, settings: str, opponent: str, play: str | None, deals: int, seed: int,
         k10: str, raw: str, report: str, threads: str) -> None:
    rows, lines = os.path.join(raw, name + ".deals.csv"), os.path.join(raw, name + ".lines.csv")
    cmd = [LBR6, "--against", opponent, "--settings", settings]
    if play:
        cmd += ["--play", play]
    cmd += ["--deals", deals, "--seed", seed, "--players", 6, "--threads", threads, "--tables", k10,
            "--by-line", "on", "--out", report + ".part", "--deal-rows", rows, "--line-rows", lines]
    step(f"{settings} {name}", cmd, report)
    if os.path.exists(report + ".part"):
        gzip_to(rows, rows + ".gz")
        gzip_to(lines, lines + ".gz")
        os.replace(report + ".part", report)


def read_gz(path: str) -> list[str]:
    with gzip.open(path, "rt") as f:
        return f.read().splitlines()


def prefix(lines: list[str], deals: int) -> list[str]:
    """The header and the rows of the first `deals` deals (the rows' `deal` column)."""
    head = lines[0].split(",")
    col = head.index("deal")
    first = min(int(r.split(",")[col]) for r in lines[1:])
    return [lines[0]] + [r for r in lines[1:] if int(r.split(",")[col]) < first + deals]


def determinism(a, files: Files) -> None:
    report = os.path.join(RESULTS, "determinism.json")
    if os.path.exists(report):
        if not json.load(open(report))["pass"]:
            raise SystemExit("the determinism check failed: see results/determinism.json")
        return
    raw = os.path.join(a.raw, "det")
    os.makedirs(raw, exist_ok=True)
    s1 = files.path("S", 1)
    play = blueprint(s1)
    out = {"binary_sha256": sha256(LBR6), "checks": {}}
    for name, deals in (("S_1-64M", FCPA6_DEALS), (f"S_1-64M-first{PREFIX_DEALS}", PREFIX_DEALS)):
        lbr6(name, "fcpa6", blueprint(s1), play, deals, FCPA6_SEED, a.k10, raw,
             os.path.join(raw, name + ".json"), a.threads)
        for kind in ("deals", "lines"):
            new = read_gz(os.path.join(raw, f"{name}.{kind}.csv.gz"))
            old = read_gz(os.path.join(a.lab_raw, "fcpa6", f"S_1-64M.{kind}.csv.gz"))
            if deals < FCPA6_DEALS:
                old = prefix(old, deals)
            out["checks"][f"{name} {kind}"] = {"rows": len(new) - 1, "equal": new == old}
    out["pass"] = all(c["equal"] for c in out["checks"].values())
    json.dump(out, open(report, "w"), indent=1)
    log({"step": "determinism", "pass": out["pass"]})
    if not out["pass"]:
        raise SystemExit("the determinism check failed: see results/determinism.json")


def tables(a, files: Files, arm: str, seed: int) -> None:
    name = f"{arm}_{seed}"
    summary = os.path.join(RESULTS, "tables", name + ".json")
    full = os.path.join(a.raw, "tables", name + ".json")
    if os.path.exists(summary):
        return
    other = blueprint(files.path(arm, seed), a.k10)
    base = blueprint(files.path("S", seed), a.k10)
    cmd = [sys.executable, TABLES, other, base, "--hands", TABLE_HANDS, "--seed", TABLE_SEED,
           "--jobs", a.threads, "--out", full + ".part"]
    if arm == "M_nl":
        cmd.append("--no-own-limp")
    step(f"tables {name}", cmd, full)
    if os.path.exists(full + ".part"):
        os.replace(full + ".part", full)
    d = json.load(open(full))
    for row in d["tables"].values():
        row.pop("per_hand", None)
    d["arm"], d["seed"] = arm, seed
    json.dump(d, open(summary, "w"), indent=1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--lab", required=True, help="the diagnosis's runs (S, M, E)")
    ap.add_argument("--work", required=True, help="this folder's runs (F, L2, L1)")
    ap.add_argument("--raw", required=True)
    ap.add_argument("--lab-raw", required=True, help="the diagnosis's rows")
    ap.add_argument("--what", default="det,tables,fcpa6,widet,self")
    ap.add_argument("--arms", default="M,E,M_nl,F,L2,L1")
    ap.add_argument("--seeds", default="1,2")
    ap.add_argument("--threads", default="4")
    a = ap.parse_args()
    what, arms = a.what.split(","), a.arms.split(",")
    seeds = [int(s) for s in a.seeds.split(",")]
    for d in ("tables", "fcpa6", "widet", "self"):
        os.makedirs(os.path.join(RESULTS, d), exist_ok=True)
        os.makedirs(os.path.join(a.raw, d), exist_ok=True)
    files = Files(a.lab, a.work)
    if "det" in what:
        determinism(a, files)
    if "tables" in what:
        for seed in seeds:
            for arm in arms:
                tables(a, files, arm, seed)
    if "fcpa6" in what:
        for seed in seeds:
            for arm in arms:
                if arm in ("M", "E"):
                    continue  # the diagnosis's
                name = f"{arm}_{seed}-64M"
                lbr6(name, "fcpa6", against(arm, files.path(arm, seed)), blueprint(files.path("S", seed)),
                     FCPA6_DEALS, FCPA6_SEED, a.k10, os.path.join(a.raw, "fcpa6"),
                     os.path.join(RESULTS, "fcpa6", name + ".json"), a.threads)
    if "widet" in what and "M_nl" in arms and 1 in seeds:
        name = "M_nl_1-64M"
        lbr6(name, "wide-t", against("M_nl", files.path("M_nl", 1)), None, WIDET_DEALS, WIDET_SEED,
             a.k10, os.path.join(a.raw, "widet"), os.path.join(RESULTS, "widet", name + ".json"), a.threads)
    if "widet-l2" in what:
        # Added after L2's fcpa6 figures, not pre-registered: fcpa6's exploiter plays S's preflop,
        # so it never limps from UTG or HJ, nor makes the third limp L2's tree leaves off.
        # wide-T limps from every seat. Same deals as the diagnosis's wide-T rows (4.3).
        name = "L2_1-64M"
        lbr6(name, "wide-t", against("L2", files.path("L2", 1)), None, WIDET_DEALS, WIDET_SEED,
             a.k10, os.path.join(a.raw, "widet"), os.path.join(RESULTS, "widet", name + ".json"), a.threads)
    if "self" in what:
        for seed in seeds:
            for arm in arms:
                if arm not in TRAINED:
                    continue
                name = f"{arm}_{seed}-64M"
                report = os.path.join(RESULTS, "self", name + ".json")
                step(f"self {name}",
                     [SELF, "--strategy", blueprint(files.path(arm, seed)), "--tables", a.k10,
                      "--deals", SELF_DEALS, "--seed", SELF_SEED, "--threads", a.threads,
                      "--out", report + ".part"], report)
                if os.path.exists(report + ".part"):
                    os.replace(report + ".part", report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
