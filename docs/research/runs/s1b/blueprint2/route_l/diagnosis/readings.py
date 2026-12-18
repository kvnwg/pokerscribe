"""The diagnosis's readings (PREREG.md, section 4), each played once, in this container.

    python readings.py --k10 DIR --work DIR --raw DIR [--seeds 1,2] [--what fcpa6,widet,self]

- fcpa6: LBR6-fcpa6 with --by-line on against every file of the seeds asked (S, M, E at 32M and
  64M), its preflop the S file of the same seed and stage, 100,000 deals on 1,316,047;
- widet: LBR6-wide-T with --by-line on against S_1, M_1 and E_1 at 64M, 6,000 deals on
  1,316,048 (seed 1 only);
- self: examples/preflop_lines on every file of the seeds asked, 50,000 deals on 1,316,049.

Idempotent: a reading whose report is in results/ is not played again. The reports go to
results/{fcpa6,widet,self}/; the per-hand rows (--line-rows, about 25 MB a file) and the deal rows
go to --raw, outside the repository, gzipped. Each step's start and end (seconds, exit) go to
results/steps.jsonl. The strategy files are checked against results/train.jsonl's sha256 first.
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
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 7))
RELEASE = os.path.join(REPO, "engine", "target", "release")
LBR6 = os.path.join(RELEASE, "lbr6")
SELF = os.path.join(RELEASE, "examples", "preflop_lines")
READ = "never-all-in+near-all-in"
STAGES = [32_000_000, 64_000_000]
FCPA6_DEALS, FCPA6_SEED = 100_000, 1316047
WIDET_DEALS, WIDET_SEED = 6_000, 1316048
SELF_DEALS, SELF_SEED = 50_000, 1316049
RESULTS = os.path.join(HERE, "results")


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


def trained() -> dict:
    """(run, until) -> sha256 of the strategy file, from train.jsonl."""
    out = {}
    path = os.path.join(RESULTS, "train.jsonl")
    if os.path.exists(path):
        for line in open(path):
            d = json.loads(line)
            if d.get("exit") == 0 and "strategy_sha256" in d:
                out[(d["run"], d["until"])] = d["strategy_sha256"]
    return out


def strategy(work: str, run: str, until: int) -> str:
    return os.path.join(work, run, f"strategy-{until}.bps")


def spec(path: str) -> str:
    return f"blueprint:{path}?read={READ}"


def step(name: str, cmd: list, report: str) -> None:
    if os.path.exists(report):
        return
    log({"step": name, "start": True})
    t0 = time.time()
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    log({"step": name, "exit": p.returncode, "seconds": round(time.time() - t0, 1),
         "stdout_tail": p.stdout[-600:], "stderr_tail": p.stderr[-1500:]})
    if p.returncode != 0:
        raise SystemExit(f"{name}: exit {p.returncode}\n{p.stderr[-1500:]}")


def gzip_to(src: str, dst: str) -> None:
    with open(src, "rb") as f, gzip.open(dst, "wb", compresslevel=6) as g:
        shutil.copyfileobj(f, g)
    os.remove(src)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--seeds", default="1,2")
    ap.add_argument("--what", default="fcpa6,widet,self")
    ap.add_argument("--threads", default="4")
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",")]
    what = a.what.split(",")
    for d in ("fcpa6", "widet", "self"):
        os.makedirs(os.path.join(RESULTS, d), exist_ok=True)
        os.makedirs(os.path.join(a.raw, d), exist_ok=True)
    pins = trained()
    for s in seeds:
        for n in STAGES:
            for arm in "SME":
                run = f"{arm}_{s}"
                f = strategy(a.work, run, n)
                want = pins.get((run, n))
                if want is None or not os.path.exists(f):
                    raise SystemExit(f"{run} at {n}: not trained yet")
                if sha256(f) != want:
                    raise SystemExit(f"{f}: sha256 differs from train.jsonl")
    common = ["--players", 6, "--threads", a.threads, "--tables", a.k10, "--by-line", "on"]
    if "fcpa6" in what:
        for s in seeds:
            for n in STAGES:
                play = spec(strategy(a.work, f"S_{s}", n))
                for arm in "SME":
                    name = f"{arm}_{s}-{n // 1_000_000}M"
                    report = os.path.join(RESULTS, "fcpa6", name + ".json")
                    rows = os.path.join(a.raw, "fcpa6", name + ".deals.csv")
                    lines = os.path.join(a.raw, "fcpa6", name + ".lines.csv")
                    step(f"fcpa6 {name}",
                         [LBR6, "--against", spec(strategy(a.work, f"{arm}_{s}", n)), "--settings", "fcpa6",
                          "--play", play, "--deals", FCPA6_DEALS, "--seed", FCPA6_SEED, *common,
                          "--out", report + ".part", "--deal-rows", rows, "--line-rows", lines], report)
                    if os.path.exists(report + ".part"):
                        gzip_to(rows, rows + ".gz")
                        gzip_to(lines, lines + ".gz")
                        os.replace(report + ".part", report)
    if "widet" in what and 1 in seeds:
        n = STAGES[-1]
        for arm in "SME":
            name = f"{arm}_1-{n // 1_000_000}M"
            report = os.path.join(RESULTS, "widet", name + ".json")
            rows = os.path.join(a.raw, "widet", name + ".deals.csv")
            lines = os.path.join(a.raw, "widet", name + ".lines.csv")
            step(f"widet {name}",
                 [LBR6, "--against", spec(strategy(a.work, f"{arm}_1", n)), "--settings", "wide-t",
                  "--deals", WIDET_DEALS, "--seed", WIDET_SEED, *common, "--out", report + ".part",
                  "--deal-rows", rows, "--line-rows", lines], report)
            if os.path.exists(report + ".part"):
                gzip_to(rows, rows + ".gz")
                gzip_to(lines, lines + ".gz")
                os.replace(report + ".part", report)
    if "self" in what:
        for s in seeds:
            for n in STAGES:
                for arm in "SME":
                    name = f"{arm}_{s}-{n // 1_000_000}M"
                    report = os.path.join(RESULTS, "self", name + ".json")
                    step(f"self {name}",
                         [SELF, "--strategy", spec(strategy(a.work, f"{arm}_{s}", n)), "--tables", a.k10,
                          "--deals", SELF_DEALS, "--seed", SELF_SEED, "--threads", a.threads,
                          "--out", report + ".part"], report)
                    if os.path.exists(report + ".part"):
                        os.replace(report + ".part", report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
