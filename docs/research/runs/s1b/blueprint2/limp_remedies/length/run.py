"""The training-length addendum's driver (../PREREG_LENGTH.md). Every step is idempotent: a stage
whose strategy file is logged, or a reading whose report is there, is skipped, and a stopped
training resumes from its checkpoint (saved every 15 minutes and kept).

    python run.py check  --k10 DIR [--record]
    python run.py r      --k10 DIR --work DIR --tag TAG
    python run.py dry    --k10 DIR --work DIR --raw DIR --tag TAG
    python run.py ladder --k10 DIR --work DIR --raw DIR --tag TAG --plan 1:256,2:256,1:512,2:512
    python run.py equiv  --k10 DIR --work DIR --raw DIR --tag TAG --old-repo DIR --old-pe DIR
    python run.py optional --k10 DIR --work DIR --raw DIR --tag TAG --what widet[,k5] [--k5 DIR]

- check: the binaries and the bindings against plan.json (--record writes them there first, on
  the container that pre-registers), and the k10 tables against the crossover's plan.json.
- r: the crossover's reference R (its spec, one thread, seed 1,302,890) to 16M, 32M and 64M,
  each stage's checkpoint sha256 against the crossover's record. A difference stops R.
- dry: the whole pipeline at toy size on the dry-run seed (never read), then deleted.
- ladder: for each SEED:TOP (TOP in millions) in order, rung by rung up to TOP: S, M and L2 of
  the seed trained to the rung, then the rung's readings (PREREG_LENGTH.md, section 6). The
  readings against R wait for R's 64M check and are caught up after each rung.
- equiv: one table read with the crossover's code (cbec4065, --old-repo and --old-pe) and with
  this commit's, on the same files and decks (section 7).
- optional: section 12's extras.

Logs: results/train-TAG.jsonl (one line a stage: wall and CPU seconds, the trainer's own JSON
line, the strategy file's sha256), results/R-TAG.jsonl, results/steps-TAG.jsonl. Per-hand rows
and compare.py's saves go to --raw, outside the repository.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import resource
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 7))
BP2 = os.path.join(REPO, "docs", "research", "runs", "s1b", "blueprint2")
XO = os.path.join(BP2, "crossover")
RELEASE = os.path.join(REPO, "engine", "target", "release")
BLUEPRINT = os.path.join(RELEASE, "blueprint")
LBR6 = os.path.join(RELEASE, "lbr6")
SELF = os.path.join(RELEASE, "examples", "preflop_lines")
LIMP_TABLES = os.path.join(REPO, "docs", "research", "runs", "phase8b", "s1a", "limp_alternatives",
                           "limp_tables.py")
COMPARE = os.path.join(REPO, "tools", "compare.py")
REDUCE = os.path.join(REPO, "docs", "research", "runs", "s1b", "p_lab", "reduce_tables.py")
RESULTS = os.path.join(HERE, "results")
PLAN = os.path.join(HERE, "plan.json")

READ = "never-all-in+near-all-in"
M = 1_000_000
RUNGS = [64 * M, 128 * M, 256 * M, 512 * M]
R_RUNGS = (64 * M, 256 * M, 512 * M)      # the crossover's rungs in this range
R_STAGES = [16 * M, 32 * M, 64 * M]
ARMS = ("S", "M", "L2")
XO_TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")

TABLE_HANDS, TABLE_SEED = 12_006, 1316110    # limp_tables.py: table i on 1,316,110 + i
R_HANDS, R_SEED = 60_000, 1302891            # the crossover's decks, reused on purpose
FCPA6_DEALS, FCPA6_SEED = 100_000, 1316117
SELF_DEALS, SELF_SEED = 50_000, 1316118
EQUIV_HANDS, EQUIV_SEED, EQUIV_TABLE = 6_000, 1316119, "mixed"
WIDET_DEALS, WIDET_SEED = 6_000, 1316120
DRY_SEED = {"main": 1316124, "seed3": 1316140, "seed4": 1316153}
EVERY_MINUTES = "15"


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def append(path: str, entry: dict) -> None:
    entry.setdefault("at", now())
    with open(path, "a") as f:
        f.write(json.dumps(entry) + "\n")


def mill(n: int) -> str:
    return f"{n // M}M"


class Ctx:
    def __init__(self, a):
        self.a = a
        self.k10 = os.path.abspath(a.k10)
        self.work = os.path.abspath(getattr(a, "work", None) or ".")
        self.r_work = self.work   # R stays here when the dry run moves self.work
        self.raw = os.path.abspath(getattr(a, "raw", None) or ".")
        self.tag = getattr(a, "tag", "main")
        self.suffix = ""          # "-dry" in the dry run: its own training and step logs
        self.threads = str(getattr(a, "threads", 4))
        os.makedirs(RESULTS, exist_ok=True)

    def log(self, entry: dict) -> None:
        append(os.path.join(RESULTS, f"steps-{self.tag}{self.suffix}.jsonl"), entry)

    # ---- training ---------------------------------------------------------------------------

    def spec_path(self, run: str, seed: int | None = None, k5: str | None = None) -> str:
        src = "R" if run == "R" else run.rsplit("-", 1)[0]
        spec = json.load(open(os.path.join(HERE, "specs", src + ".json")))
        spec["abstraction"] = os.path.abspath(k5) if spec["abstraction"] == "$K5" else self.k10
        if seed is not None:
            spec["training"]["seed"] = seed
        path = os.path.join(self.work, run + ".spec.json")
        text = json.dumps(spec, indent=1)
        if os.path.exists(path) and open(path).read() != text:
            raise SystemExit(f"{path}: differs from the spec this run started with")
        with open(path, "w") as f:
            f.write(text)
        return path

    def strategy(self, run: str, until: int) -> str:
        return os.path.join(self.r_work if run == "R" else self.work, run, f"strategy-{until}.bps")

    def pinned(self, run: str, until: int) -> str | None:
        for name in (f"train-{self.tag}{self.suffix}.jsonl", f"R-{self.tag}.jsonl"):
            path = os.path.join(RESULTS, name)
            if not os.path.exists(path):
                continue
            for line in open(path):
                d = json.loads(line)
                if d.get("run") == run and d.get("until") == until and d.get("exit") == 0:
                    return d.get("strategy_sha256")
        return None

    def train(self, run: str, until: int, log_name: str | None = None, seed: int | None = None,
              k5: str | None = None, checkpoint_sha: bool = False) -> dict | None:
        """Trains `run` to `until` iterations in all; the log line, or None if already logged."""
        log = os.path.join(RESULTS, log_name or f"train-{self.tag}{self.suffix}.jsonl")
        out = self.strategy(run, until)
        if os.path.exists(out) and self.pinned(run, until):
            return None
        d = os.path.join(self.work, run)
        os.makedirs(d, exist_ok=True)
        spec = self.spec_path(run, seed, k5)
        self.log({"step": f"train {run} {mill(until)}", "start": True})
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        t0 = time.time()
        p = subprocess.run([BLUEPRINT, "train", "--spec", spec, "--dir", d, "--until", str(until),
                            "--every-minutes", EVERY_MINUTES], capture_output=True, text=True)
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        line = {"run": run, "until": until, "wall": round(time.time() - t0, 1),
                "cpu_seconds": round((after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), 1),
                "exit": p.returncode, "at": now()}
        for text in p.stdout.splitlines():
            try:
                line["train"] = json.loads(text)
            except ValueError:
                pass
        if p.returncode != 0 or not os.path.exists(out):
            line["stderr_tail"] = p.stderr[-2000:]
            line["exit"] = p.returncode or 1
            append(log, line)
            raise SystemExit(f"training {run} to {mill(until)} failed (exit {p.returncode})")
        line["strategy_sha256"] = sha256(out)
        line["strategy_bytes"] = os.path.getsize(out)
        if checkpoint_sha:
            line["checkpoint_sha256"] = sha256(os.path.join(d, "checkpoint.ckpt"))
        append(log, line)
        self.log({"step": f"train {run} {mill(until)}", "exit": 0, "seconds": line["wall"]})
        return line

    def checked(self, run: str, until: int) -> str:
        """The strategy file of a logged stage, its sha256 checked against the log."""
        f = self.strategy(run, until)
        want = self.pinned(run, until)
        if want is None or not os.path.exists(f):
            raise SystemExit(f"{run} at {mill(until)}: not trained yet")
        if sha256(f) != want:
            raise SystemExit(f"{f}: sha256 differs from the training log")
        return f

    # ---- R ----------------------------------------------------------------------------------

    def r_ready(self) -> bool:
        path = os.path.join(RESULTS, f"R-{self.tag}.jsonl")
        if not os.path.exists(path):
            return False
        for line in open(path):
            d = json.loads(line)
            if d.get("until") == 64 * M and d.get("checkpoint_match") is True:
                return os.path.exists(self.strategy("R", 64 * M))
        return False

    # ---- readings ---------------------------------------------------------------------------

    def agent(self, path: str, map_: bool = True) -> str:
        return f"blueprint:{path}?tables={self.k10}&read={READ}" + ("&map=1" if map_ else "")

    def lbr_agent(self, path: str) -> str:
        return f"blueprint:{path}?read={READ}"

    def step(self, name: str, cmd: list, report: str, env: dict | None = None) -> bool:
        if os.path.exists(report):
            return False
        self.log({"step": name, "start": True})
        t0 = time.time()
        p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=REPO,
                           env={**os.environ, **(env or {})})
        self.log({"step": name, "exit": p.returncode, "seconds": round(time.time() - t0, 1),
                  "stdout_tail": p.stdout[-600:], "stderr_tail": p.stderr[-1500:]})
        if p.returncode != 0:
            raise SystemExit(f"{name}: exit {p.returncode}\n{p.stderr[-1500:]}")
        return True

    def tables(self, arm: str, seed: int, rung: int, hands: int = TABLE_HANDS, out_dir: str | None = None,
               runs: tuple | None = None) -> None:
        """limp_tables.py: arm against S of the same seed and rung at the seven tuning tables."""
        name = f"{arm}_{seed}-{mill(rung)}"
        summary = os.path.join(out_dir or os.path.join(RESULTS, "tables"), name + ".json")
        full = os.path.join(self.raw, "tables", name + ".json")
        if os.path.exists(summary):
            return
        os.makedirs(os.path.dirname(full), exist_ok=True)
        other_run, base_run = runs or (f"{arm}_{seed}", f"S_{seed}")
        other, base = self.checked(other_run, rung), self.checked(base_run, rung)
        self.step(f"tables {name}", [sys.executable, LIMP_TABLES, self.agent(other), self.agent(base),
                                     "--hands", hands, "--seed", TABLE_SEED, "--jobs", self.threads,
                                     "--out", full + ".part"], full)
        if os.path.exists(full + ".part"):
            os.replace(full + ".part", full)
        d = json.load(open(full))
        for row in d["tables"].values():
            row.pop("per_hand", None)
        d["arm"], d["seed"], d["rung"] = arm, seed, rung
        d["files_sha256"] = {"other": self.pinned(other_run, rung), "base": self.pinned(base_run, rung)}
        os.makedirs(os.path.dirname(summary), exist_ok=True)
        json.dump(d, open(summary, "w"), indent=1)

    def vs_r(self, arm: str, seed: int, rung: int, hands: int = R_HANDS, out_root: str | None = None,
             run: str | None = None) -> None:
        """compare.py against R, the crossover's reading T: 60,000 hands a table on its decks."""
        run = run or f"{arm}_{seed}"
        out = os.path.join(out_root or os.path.join(RESULTS, "R"), run)
        saves = os.path.join(self.raw, "R", run)
        os.makedirs(out, exist_ok=True)
        os.makedirs(saves, exist_ok=True)
        x = self.checked(run, rung)
        r = self.checked("R", 64 * M)
        for k, t in enumerate(XO_TABLES):
            report = os.path.join(out, f"T-{rung}-{t}.json")
            if os.path.exists(report):
                continue
            save = os.path.join(saves, f"T-{rung}-{t}.json")
            self.step(f"R {run} {mill(rung)} {t}",
                      [sys.executable, COMPARE, self.agent(x), hands, "--base", self.agent(r), "--tables", t,
                       "--seed", R_SEED + k, "--jobs", self.threads, "--save", save + ".part"], save + ".done")
            if os.path.exists(save + ".part"):
                os.replace(save + ".part", save)
            subprocess.run([sys.executable, REDUCE, save, report + ".part"], check=True)
            os.replace(report + ".part", report)
            with open(save, "rb") as f, gzip.open(save + ".gz", "wb", compresslevel=6) as g:
                shutil.copyfileobj(f, g)
            os.remove(save)

    def lbr6(self, name: str, settings: str, opponent: str, play: str | None, deals: int, seed: int,
             report: str, sub: str) -> None:
        raw = os.path.join(self.raw, sub)
        os.makedirs(raw, exist_ok=True)
        os.makedirs(os.path.dirname(report), exist_ok=True)
        rows, lines = os.path.join(raw, name + ".deals.csv"), os.path.join(raw, name + ".lines.csv")
        cmd = [LBR6, "--against", opponent, "--settings", settings]
        if play:
            cmd += ["--play", play]
        cmd += ["--deals", deals, "--seed", seed, "--players", 6, "--threads", self.threads,
                "--tables", self.k10, "--by-line", "on", "--out", report + ".part", "--deal-rows", rows,
                "--line-rows", lines]
        self.step(f"{settings} {name}", cmd, report)
        if os.path.exists(report + ".part"):
            d = json.load(open(report + ".part"))
            if d.get("illegal_lbr6", 0) != 0 or d.get("illegal_opponents", 0) != 0:
                raise SystemExit(f"{settings} {name}: illegal actions in LBR6's report")
            for src in (rows, lines):
                with open(src, "rb") as f, gzip.open(src + ".gz", "wb", compresslevel=6) as g:
                    shutil.copyfileobj(f, g)
                os.remove(src)
            os.replace(report + ".part", report)

    def fcpa6(self, arm: str, seed: int, rung: int, deals: int = FCPA6_DEALS, sub: str = "fcpa6",
              out_dir: str | None = None, runs: tuple | None = None) -> None:
        name = f"{arm}_{seed}-{mill(rung)}"
        y_run, s_run = runs or (f"{arm}_{seed}", f"S_{seed}")
        y, s = self.checked(y_run, rung), self.checked(s_run, rung)
        self.lbr6(name, "fcpa6", self.lbr_agent(y), self.lbr_agent(s), deals, FCPA6_SEED,
                  os.path.join(out_dir or os.path.join(RESULTS, "fcpa6"), name + ".json"), sub)

    def selfplay(self, arm: str, seed: int, rung: int, deals: int = SELF_DEALS, out_dir: str | None = None,
                 run: str | None = None) -> None:
        name = f"{arm}_{seed}-{mill(rung)}"
        report = os.path.join(out_dir or os.path.join(RESULTS, "self"), name + ".json")
        os.makedirs(os.path.dirname(report), exist_ok=True)
        y = self.checked(run or f"{arm}_{seed}", rung)
        self.step(f"self {name}", [SELF, "--strategy", self.lbr_agent(y), "--tables", self.k10, "--deals", deals,
                                   "--seed", SELF_SEED, "--threads", self.threads, "--out", report + ".part"],
                  report)
        if os.path.exists(report + ".part"):
            os.replace(report + ".part", report)

    def read_rung(self, seed: int, rung: int) -> None:
        for arm in ARMS:
            self.selfplay(arm, seed, rung)
        for arm in ("M", "L2"):
            self.tables(arm, seed, rung)
        for arm in ARMS:
            self.fcpa6(arm, seed, rung)
        self.catch_up_r()
        self.log({"step": f"read seed {seed} {mill(rung)}", "done": True})

    def catch_up_r(self) -> None:
        """Every reading against R whose run and rung are trained, once R has passed its check."""
        if not self.r_ready():
            return
        for seed in (1, 2, 3, 4):
            for rung in R_RUNGS:
                for arm in ARMS:
                    if self.pinned(f"{arm}_{seed}", rung) and os.path.exists(self.strategy(f"{arm}_{seed}", rung)):
                        self.vs_r(arm, seed, rung)


# ---- commands -------------------------------------------------------------------------------

def binaries() -> dict:
    import pokerscribe_engine  # noqa: F401 (the bindings this Python loads)
    pe = os.path.join(os.path.dirname(pokerscribe_engine.__file__), "pokerscribe_engine.abi3.so")
    if not os.path.exists(pe):
        pe = pokerscribe_engine.__file__
    return {"blueprint": sha256(BLUEPRINT), "lbr6": sha256(LBR6), "preflop_lines": sha256(SELF),
            "bindings": sha256(pe)}


def cmd_check(a) -> int:
    xo = json.load(open(os.path.join(XO, "plan.json")))
    k10 = {s: sha256(os.path.join(a.k10, f"{s}.abs")) for s in ("river", "turn", "flop")}
    if k10 != xo["k10_sha256"]:
        raise SystemExit(f"the k10 tables differ from the crossover's: {k10}")
    got = binaries()
    plan = json.load(open(PLAN))
    if a.record:
        plan["binaries_sha256"] = got
        json.dump(plan, open(PLAN, "w"), indent=1)
        open(PLAN, "a").write("\n")
    want = plan.get("binaries_sha256")
    same = want == got
    print(json.dumps({"k10": "same as the crossover's", "binaries": got, "same_as_plan": same}, indent=1))
    if not same:
        print("binaries differ from plan.json: record it (PREREG_LENGTH.md, section 7) and carry on;"
              " R's checkpoint check is the trainer's test")
    return 0


def cmd_r(a) -> int:
    c = Ctx(a)
    want = json.load(open(PLAN))["R_checkpoint_sha256"]
    path = os.path.join(RESULTS, f"R-{c.tag}.jsonl")
    for until in R_STAGES:
        c.train("R", until, log_name=os.path.basename(path), checkpoint_sha=True)
        lines = [json.loads(x) for x in open(path)]
        if not any(d.get("until") == until and "checkpoint_match" in d for d in lines):
            got = [d["checkpoint_sha256"] for d in lines if d.get("until") == until and d.get("exit") == 0][-1]
            append(path, {"run": "R", "until": until, "checkpoint_match": got == want[str(until)],
                          "want": want[str(until)]})
        lines = [json.loads(x) for x in open(path)]
        if not [d for d in lines if d.get("until") == until and d.get("checkpoint_match")]:
            raise SystemExit(f"R at {mill(until)}: checkpoint sha256 differs from the crossover's; R stops")
    print("R ready" if c.r_ready() else "R not ready")
    return 0


def cmd_dry(a) -> int:
    """Section 7: the pipeline at toy size on the dry-run seed. Nothing here is read."""
    c = Ctx(a)
    seed = DRY_SEED.get(c.tag, DRY_SEED["main"])
    c.work = os.path.join(c.work, "dry")
    c.raw = os.path.join(c.raw, "dry")
    c.suffix = "-dry"
    out = os.path.join(c.raw, "reports")
    os.makedirs(out, exist_ok=True)
    if a.r_only:
        # The R reading's path alone, once R has passed its check: R against itself, 60 hands a
        # table, no training (so no second dense run beside the ladder's). Never read.
        if not c.r_ready():
            raise SystemExit("R is not ready")
        c.vs_r("R", 0, 64 * M, hands=60, out_root=os.path.join(out, "R"), run="R")
        print(f"dry run of the R reading done; reports in {out}/R, never read")
        return 0
    runs = {arm: f"{arm}_1-dry" for arm in ARMS}
    for until in (1 * M, 2 * M):
        for arm in ARMS:
            c.train(runs[arm], until, seed=seed)
    for arm in ARMS:
        c.selfplay(arm, 0, 2 * M, deals=2000, out_dir=os.path.join(out, "self"), run=runs[arm])
        c.fcpa6(arm, 0, 2 * M, deals=200, sub="dry-fcpa6", out_dir=os.path.join(out, "fcpa6"),
                runs=(runs[arm], runs["S"]))
    for arm in ("M", "L2"):
        c.tables(arm, 0, 2 * M, hands=60, out_dir=os.path.join(out, "tables"), runs=(runs[arm], runs["S"]))
    if c.r_ready():
        c.vs_r("S", 0, 2 * M, hands=60, out_root=os.path.join(out, "R"), run=runs["S"])
    shutil.rmtree(c.work, ignore_errors=True)
    print(f"dry run done (seed {seed}, R {'read' if c.r_ready() else 'not ready, skipped'}); "
          f"reports in {out}, never read")
    return 0


def cmd_ladder(a) -> int:
    c = Ctx(a)
    for part in a.plan.split(","):
        seed, top = (int(x) for x in part.split(":"))
        for rung in RUNGS:
            if rung > top * M:
                break
            for arm in ARMS:
                c.train(f"{arm}_{seed}", rung)
            c.read_rung(seed, rung)
    c.catch_up_r()
    print("ladder done" + ("" if c.r_ready() else "; R not ready, its readings wait"))
    return 0


def cmd_equiv(a) -> int:
    """Section 7: compare.py's table play under the crossover's code and this commit's, on the
    same two files and decks (S_1 at 64M against R, the table mixed)."""
    c = Ctx(a)
    report = os.path.join(RESULTS, "equivalence.json")
    if os.path.exists(report):
        print(open(report).read())
        return 0
    x, r = c.checked("S_1", 64 * M), c.checked("R", 64 * M)
    raw = os.path.join(c.raw, "equiv")
    os.makedirs(raw, exist_ok=True)
    out = {"files_sha256": {"S_1-64M": c.pinned("S_1", 64 * M), "R-64M": c.pinned("R", 64 * M)},
           "table": EQUIV_TABLE, "hands": EQUIV_HANDS, "seed": EQUIV_SEED, "runs": {}}
    old_pe = os.path.abspath(a.old_pe)
    for label, compare, env in (("crossover", os.path.join(os.path.abspath(a.old_repo), "tools", "compare.py"),
                                 {"PYTHONPATH": old_pe}),
                                ("this", COMPARE, {})):
        save = os.path.join(raw, f"{label}.json")
        t0 = time.time()
        p = subprocess.run([sys.executable, compare, c.agent(x), str(EQUIV_HANDS), "--base", c.agent(r),
                            "--tables", EQUIV_TABLE, "--seed", str(EQUIV_SEED), "--jobs", c.threads,
                            "--save", save], capture_output=True, text=True,
                           cwd=os.path.dirname(os.path.dirname(compare)), env={**os.environ, **env})
        out["runs"][label] = {"exit": p.returncode, "seconds": round(time.time() - t0, 1),
                              "last_line": (p.stdout.strip().splitlines() or [""])[-1],
                              "stderr_tail": p.stderr[-800:]}
        if p.returncode != 0:
            out["pass"] = False
            out["reason"] = f"{label}'s code failed"
            json.dump(out, open(report, "w"), indent=1)
            print(json.dumps(out, indent=1))
            return 0
    a_, b_ = (json.load(open(os.path.join(raw, f"{lab}.json")))["tables"][EQUIV_TABLE] for lab in ("crossover", "this"))
    keys = ("resampled", "decks")
    out["equal"] = {k: a_.get(k) == b_.get(k) for k in keys}
    out["pass"] = all(out["equal"].values())
    json.dump(out, open(report, "w"), indent=1)
    print(json.dumps(out, indent=1))
    return 0


def cmd_optional(a) -> int:
    c = Ctx(a)
    what = a.what.split(",")
    if "widet" in what:
        for arm in ARMS:
            name = f"{arm}_1-512M"
            c.lbr6(name, "wide-t", c.lbr_agent(c.checked(f"{arm}_1", 512 * M)), None, WIDET_DEALS, WIDET_SEED,
                   os.path.join(RESULTS, "widet", name + ".json"), "widet")
    if "k5" in what:
        if not a.k5:
            raise SystemExit("--k5 DIR: the k5 tables")
        for rung in (32 * M, 64 * M, 128 * M):
            for arm in ARMS:
                c.train(f"{arm}_k5", rung, k5=a.k5)
            for arm in ("M", "L2"):
                name_runs = (f"{arm}_k5", "S_k5")
                k10 = c.k10
                c.k10 = os.path.abspath(a.k5)
                try:
                    c.tables(arm, "k5", rung, out_dir=os.path.join(RESULTS, "k5"), runs=name_runs)
                finally:
                    c.k10 = k10
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("check", "r", "dry", "ladder", "equiv", "optional"))
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work")
    ap.add_argument("--raw")
    ap.add_argument("--tag", default="main")
    ap.add_argument("--threads", default="4")
    ap.add_argument("--plan")
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--old-repo")
    ap.add_argument("--old-pe")
    ap.add_argument("--what", default="widet")
    ap.add_argument("--k5")
    ap.add_argument("--r-only", action="store_true", help="dry: the R reading's path alone")
    a = ap.parse_args()
    return {"check": cmd_check, "r": cmd_r, "dry": cmd_dry, "ladder": cmd_ladder, "equiv": cmd_equiv,
            "optional": cmd_optional}[a.command](a)


if __name__ == "__main__":
    sys.exit(main())
