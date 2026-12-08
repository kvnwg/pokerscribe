"""S_pf's trade-offs p1, p3 and p5 on the preflop search of lab_n (PREREG.md): the runs, at $0.

    python run_tr.py STEP --repo CHECKOUT --engine SEARCH --pe BINDINGS --out DIR
                     [--main-engine SEARCH --main-pe BINDINGS] [--part P/N] [--slots K]

Every agent names files in PLAY (/root/pft/play: lab_n.bps and the preflop leaf tables), the k10
tables in K10, so the names, and so the shards' arguments, are the same in every container.
PYTHONPATH is BINDINGS then CHECKOUT. Each command runs in its own work folder; its files go to
OUT as ``<name>.<ext>`` with ``<name>.done.json`` last (command, exit, seconds, CPU, peak
resident, sha256s). A step skips what is done, so it can be stopped and started again. A command
that fails is run once more; a second failure stops the step.

Steps, in PREREG.md's order:
  files   check lab_n.bps and the k10 tables, rebuild C's leaf tables (seed 1,301,558, checked
          against S_pf's sha256), build P3's, P1l's and P3r's; write files.json.
  check   the build check: main's binary and bindings (--main-engine, --main-pe) and this
          branch's on C, and C' on this branch's: LBR6 20 deals and compare.py at tags 120 hands.
  pilot   every arm's E at 100 deals and T at 600 hands a table, C' against C at the tables;
          then the stop rule (pilot.json).
  e       E: e-<arm>-<kk>, 48 shards of 1,000 deals an arm (C included).
  t       T: t-<arm>-<table>-<kk>, 20 shards of 6,000 hands a table an arm (C excluded).
--part P/N plays the shards whose place in the step's list is P modulo N (several containers);
--slots K runs K commands at once (default 1; each uses four cores).
PFT_FILE (environment) names the strategy file in PLAY: lab_n.bps (the registration's), or
lab_t.bps (Amendment 1, a sibling training of lab_n's spec), whose leaf tables are then built
on the same seeds but C's on 1,301,595 (lab_n's 1,301,558 is S_pf's own).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

PLAY = "/root/pft/play"
BP = os.environ.get("PFT_FILE", "lab_n.bps")
if BP not in ("lab_n.bps", "lab_t.bps"):
    raise SystemExit(f"PFT_FILE={BP}: lab_n.bps or lab_t.bps")
K10 = "/root/abstraction/k10"
RULES = "never-all-in+near-all-in"
TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
SEED = {"leaf80k": 1301582, "leaf16": 1301583, "leaf20r": 1301584, "pilot_t": 1301585,
        "pilot_e": 1301586, "e": 1301587, "t": 1301588}
N_E, E_SHARD = 48_000, 1_000
N_T, T_SHARD = 120_000, 6_000
PILOT_E, PILOT_T = 100, 600

# The registered files (PREREG.md; ../../PREREG_PF.md, "Recorded before the pilot").
FILES = {
    "lab_n.bps": "f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b",
    "lab_n.bps.pfleaf": "c2a48c2279ffd49c19e0750e26125465098147898850b4969dcdd6bc02911bb6",
    "flop.abs": "222620ba24c6e719331befb06dc16c9780ba1cf60aa1f822f6e3dffbae2c2565",
    "turn.abs": "3e4caf6920def81ad38b736f77d91d614e4b8e0105fd8ee20d762b1b8574e333",
    "river.abs": "db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36",
}
# The leaf tables this file builds: name -> (deals, lanes, seed).
BUILDS = {
    # C's: lab_n's rebuilt by 3(a)'s command (S_pf's own), lab_t's on the held seed
    f"{BP}.pfleaf": (20_000, None, 1301558 if BP == "lab_n.bps" else 1301595),
    f"{BP}.pfleaf80k": (80_000, None, SEED["leaf80k"]),
    f"{BP}.pfleaf16": (20_000, 16, SEED["leaf16"]),
    f"{BP}.pfleaf20r": (20_000, None, SEED["leaf20r"]),
}

# The arms (PREREG.md, "The arms"): the options after the name's own.
ARMS = {
    "C": "",
    "P1t": "&pf-trigger=0.25",
    "P1s": "&pf-target=0.0025&pf-iters=1600",
    "P1l": f"&pf-leaf-choice=both&pf-leaf={BP}.pfleaf16",
    "P1p": "&pf-play=final",
    "P3": f"&pf-leaf={BP}.pfleaf80k",
    "P5": "&pf-floor=0.02",
    "P3r": f"&pf-leaf={BP}.pfleaf20r",
}
# C with every default written out (the pilot's and the build check's identity arm).
C_PRIME = "&pf-trigger=1&pf-target=0.01&pf-iters=400&pf-leaf-choice=opponent&pf-play=average"


def lbr6_name(opts: str) -> str:
    """The agent as `search lbr6 --against` takes it (--tables and --load map are the command's)."""
    return f"pfsearch:{BP}?read={RULES}{opts}"


def table_name(opts: str) -> str:
    """The agent as compare.py takes it."""
    return f"pfsearch:{BP}?tables={K10}&read={RULES}&map=1{opts}"


R_TABLE = f"blueprint:{BP}?tables={K10}&read={RULES}&map=1"


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write_json(path: str, value) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(value, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


class Task:
    """A command, the files it writes in its work folder (role -> file name), and where to."""

    def __init__(self, name, cmd, files, engine_env=None, cwd=PLAY):
        self.name, self.cmd, self.files = name, [str(c) for c in cmd], files
        self.env = engine_env
        self.cwd = cwd
        self.attempt = 1


class Runner:
    def __init__(self, a):
        self.a = a
        self.out = os.path.abspath(a.out)
        self.work = os.path.join(self.out, "work")
        os.makedirs(self.work, exist_ok=True)
        self.stop = False

    def env(self, pe: str) -> dict:
        e = dict(os.environ, PYTHONUNBUFFERED="1")
        e["PYTHONPATH"] = os.pathsep.join([os.path.abspath(pe), os.path.abspath(self.a.repo)])
        return e

    def log(self, msg: str) -> None:
        with open(os.path.join(self.out, "steps.jsonl"), "a") as f:
            f.write(json.dumps({"at": now(), "step": msg}) + "\n")

    def done(self, name: str) -> bool:
        return os.path.exists(os.path.join(self.out, f"{name}.done.json"))

    def start(self, t: Task):
        wd = os.path.join(self.work, t.name)
        shutil.rmtree(wd, ignore_errors=True)
        os.makedirs(wd)
        cmd = [c.replace("{work}", wd) for c in t.cmd]
        out = open(os.path.join(wd, "stdout"), "w")
        err = open(os.path.join(wd, "stderr"), "w")
        p = subprocess.Popen(cmd, cwd=t.cwd, stdout=out, stderr=err,
                             env=t.env or self.env(self.a.pe), start_new_session=True)
        return p, wd, time.time(), cmd

    def finish(self, t: Task, p, wd, t0, cmd, rc, ru) -> Task | None:
        secs = time.time() - t0
        cpu = ru.ru_utime + ru.ru_stime
        if rc != 0:
            tail = open(os.path.join(wd, "stderr")).read()[-2000:]
            if t.attempt < 2:
                self.log(f"{t.name} failed (exit {rc}), again")
                t.attempt += 1
                return t
            write_json(os.path.join(self.out, f"{t.name}.failed.json"),
                       {"name": t.name, "exit": rc, "attempts": t.attempt, "command": cmd,
                        "stderr": tail})
            self.stop = True
            return None
        files = {}
        for role, fname in sorted(t.files.items()):
            src = os.path.join(wd, fname)
            dest = os.path.join(self.out, f"{t.name}.{role}")
            shutil.copyfile(src, dest)
            files[os.path.basename(dest)] = sha256_of(dest)
        for role in ("stdout", "stderr"):
            dest = os.path.join(self.out, f"{t.name}.{'out' if role == 'stdout' else 'err'}")
            shutil.copyfile(os.path.join(wd, role), dest)
            files[os.path.basename(dest)] = sha256_of(dest)
        write_json(os.path.join(self.out, f"{t.name}.done.json"),
                   {"name": t.name, "command": cmd, "cwd": t.cwd, "exit": 0, "attempt": t.attempt,
                    "seconds": secs, "cpu_seconds": cpu, "peak_rss_kb": ru.ru_maxrss,
                    "finished": now(), "files": files})
        shutil.rmtree(wd, ignore_errors=True)
        return None

    def run(self, tasks) -> None:
        """The tasks not done, ``--slots`` at once, in order; a failed one again at once."""
        tasks = [t for t in tasks if not self.done(t.name)]
        if self.a.part:
            p, n = (int(x) for x in self.a.part.split("/"))
            tasks = [t for i, t in enumerate(tasks) if i % n == p]
        if not tasks:
            return
        self.log(f"run {tasks[0].name} ... ({len(tasks)})")
        queue, running = list(tasks), {}
        while (queue or running) and not self.stop:
            while queue and len(running) < self.a.slots and not self.stop:
                t = queue.pop(0)
                p, wd, t0, cmd = self.start(t)
                running[p.pid] = (t, p, wd, t0, cmd)
            pid, status, ru = os.wait4(-1, 0)
            if pid not in running:
                continue
            t, p, wd, t0, cmd = running.pop(pid)
            rc = os.waitstatus_to_exitcode(status)
            again = self.finish(t, p, wd, t0, cmd, rc, ru)
            if again is not None:
                queue.insert(0, again)
        if self.stop:
            for t, p, *_ in running.values():
                p.kill()
            raise SystemExit("STOP: a command failed twice (the .failed.json in OUT)")

    # --- commands ---
    def lbr6(self, name, opts, deals, first, seed, engine=None, pe=None) -> Task:
        cmd = [engine or self.a.engine, "lbr6", "--against", lbr6_name(opts), "--tables", K10,
               "--settings", "wide-t", "--players", 6, "--deals", deals, "--first-deal", first,
               "--seed", seed, "--threads", 4, "--load", "map", "--out", "{work}/result.json",
               "--deal-rows", "{work}/result.csv"]
        return Task(name, cmd, {"json": "result.json", "csv": "result.csv"},
                    self.env(pe) if pe else None)

    def compare(self, name, other, base, table, hands, first, seed, jobs=4, pe=None) -> Task:
        cmd = [sys.executable, os.path.join(os.path.abspath(self.a.repo), "tools", "compare.py"),
               other, hands, "--base", base, "--tables", table, "--seed", seed, "--jobs", jobs,
               "--first-hand", first, "--save", "{work}/result.json"]
        return Task(name, cmd, {"json": "result.json"}, self.env(pe) if pe else None)

    # --- steps ---
    def files(self) -> None:
        os.makedirs(PLAY, exist_ok=True)
        rec = {}
        for n in (BP,):
            got = sha256_of(os.path.join(PLAY, n))
            if n in FILES and got != FILES[n]:
                raise SystemExit(f"STOP: {n} is {got}, not {FILES[n]}")
            rec[n] = {"bytes": os.path.getsize(os.path.join(PLAY, n)), "sha256": got}
        for n in ("flop.abs", "turn.abs", "river.abs"):
            got = sha256_of(os.path.join(K10, n))
            if got != FILES[n]:
                raise SystemExit(f"STOP: {K10}/{n} is {got}, not {FILES[n]}")
            rec[n] = {"bytes": os.path.getsize(os.path.join(K10, n)), "sha256": got}
        for n, (deals, lanes, seed) in BUILDS.items():
            path = os.path.join(PLAY, n)
            if not os.path.exists(path):
                # `search leaf --start flop` writes <strategy>.pfleaf: the other builds are made
                # beside a link to the strategy in their own folder, then moved (the tables check
                # the strategy by its contents' hash, not its name).
                cwd = PLAY
                if n != f"{BP}.pfleaf":
                    cwd = os.path.join(PLAY, f"build-{n}")
                    os.makedirs(cwd, exist_ok=True)
                    link = os.path.join(cwd, BP)
                    if not os.path.exists(link):
                        os.symlink(os.path.join(PLAY, BP), link)
                cmd = [self.a.engine, "leaf", "--strategy", BP, "--tables", K10,
                       "--start", "flop", "--deals", deals, "--threads", 4, "--seed", seed]
                if lanes:
                    cmd += ["--lanes", lanes]
                self.run([Task(f"leaf-{n}", cmd, {}, cwd=cwd)])
                if cwd != PLAY:
                    os.replace(os.path.join(cwd, f"{BP}.pfleaf"), path)
                    shutil.rmtree(cwd)
            rec[n] = {"bytes": os.path.getsize(path), "sha256": sha256_of(path), "deals": deals,
                      "lanes": lanes or 7, "seed": seed}
        if BP == "lab_n.bps" and rec[f"{BP}.pfleaf"]["sha256"] != FILES["lab_n.bps.pfleaf"]:
            raise SystemExit("STOP: C's rebuilt leaf tables differ from S_pf's")
        write_json(os.path.join(self.out, "files.json"), rec)
        print(json.dumps(rec, indent=1))

    def check(self) -> None:
        a = self.a
        if not (a.main_engine and a.main_pe):
            raise SystemExit("check needs --main-engine and --main-pe")
        s = SEED["pilot_e"]
        tasks = [self.lbr6("ck-e-main", "", 20, 0, s, engine=a.main_engine, pe=a.main_pe),
                 self.lbr6("ck-e-branch", "", 20, 0, s),
                 self.lbr6("ck-e-cprime", C_PRIME, 20, 0, s),
                 self.compare("ck-t-main", table_name(""), R_TABLE, "tags", 120, 0,
                              SEED["pilot_t"], jobs=1, pe=a.main_pe),
                 self.compare("ck-t-branch", table_name(""), R_TABLE, "tags", 120, 0,
                              SEED["pilot_t"], jobs=1),
                 self.compare("ck-t-cprime", table_name(C_PRIME), R_TABLE, "tags", 120, 0,
                              SEED["pilot_t"], jobs=1)]
        self.run(tasks)
        if a.part:
            return
        o = self.out
        report = {}
        rows = {k: open(f"{o}/ck-e-{k}.csv", "rb").read() for k in ("main", "branch", "cprime")}
        # Amendment 2: stats.local_seconds and stats.local_ms_by_opponents are clock fields too
        # (main's binary run twice differs in them), and the counts are keyed by the against name.
        clock = ("seconds", "hands_per_second", "hands_per_second_per_thread", "against",
                 "preflop_solve_ms", "local_seconds", "local_ms_by_opponents")

        def scrub(d):
            if isinstance(d, dict):
                return {k: scrub(v) for k, v in d.items() if k not in clock}
            if isinstance(d, list):
                return [scrub(v) for v in d]
            return d

        def unkey(r):
            r["pfsearch"] = sorted(json.dumps(v, sort_keys=True)
                                   for v in (r.get("pfsearch") or {}).values())
            return r
        reps = {k: unkey(scrub(json.load(open(f"{o}/ck-e-{k}.json")))) for k in rows}
        # LBR6's by-size float sums are added in the order threads finish (CLOUD.md): counts only.
        for r in reps.values():
            for g in (r.get("stats") or {}).get("by_size", {}).values():
                g.pop("value", None)
                g.pop("over_fcpa", None)
        hands = {}
        for k in ("main", "branch", "cprime"):
            t = json.load(open(f"{o}/ck-t-{k}.json"))["tables"]["tags"]
            hands[k] = {x: t[x] for x in ("diffs", "adjusted", "resampled", "decks") if x in t}
        for k in ("branch", "cprime"):
            report[k] = {"lbr6_rows_equal": rows[k] == rows["main"],
                         "lbr6_report_equal": reps[k] == reps["main"],
                         "tables_equal": hands[k] == hands["main"]}
        report["passed"] = all(all(v.values()) for v in report.values())
        write_json(os.path.join(o, "check.json"), report)
        print(json.dumps(report, indent=1))
        if not report["passed"]:
            raise SystemExit("STOP: the build check found a difference (check.json)")

    def pilot_tasks(self):
        tasks = []
        for arm, opts in ARMS.items():
            tasks.append(self.lbr6(f"pe-{arm}", opts, PILOT_E, 0, SEED["pilot_e"]))
        base = table_name("")
        for arm, opts in list(ARMS.items())[1:] + [("Cp", C_PRIME)]:
            for t in TABLES:
                tasks.append(self.compare(f"pt-{arm}-{t}", table_name(opts), base, t, PILOT_T, 0,
                                          SEED["pilot_t"]))
        return tasks

    def pilot(self) -> None:
        self.run(self.pilot_tasks())
        if self.a.part:
            return
        o, stops, rep = self.out, [], {"E": {}, "T": {}}
        for arm in ARMS:
            r = json.load(open(f"{o}/pe-{arm}.json"))
            c = {}
            for v in (r.get("pfsearch") or {}).values():
                for k, x in v.items():
                    if isinstance(x, (int, float)) and not isinstance(x, bool):
                        c[k] = c.get(k, 0) + x
            done = json.load(open(f"{o}/pe-{arm}.done.json"))
            rep["E"][arm] = {"bb100": r["all_in_equity"]["bb_per_100"],
                             "se": r["all_in_equity"]["se"], "illegal_lbr6": r["illegal_lbr6"],
                             "illegal_opponents": r["illegal_opponents"], "counts": c,
                             "cpu_s_per_deal": done["cpu_seconds"] / PILOT_E,
                             "peak_rss_kb": done["peak_rss_kb"]}
            if r["illegal_lbr6"] or r["illegal_opponents"]:
                stops.append(f"{arm}: an illegal action in E")
            if c.get("two") and c.get("fallback", 0) > 0.01 * c["two"]:
                stops.append(f"{arm}: preflop fallbacks {c['fallback']} of {c['two']}")
        if rep["E"]["P1t"]["counts"].get("off_menu", 0) <= rep["E"]["C"]["counts"].get("off_menu", 0):
            stops.append("P1t: no more decisions off the menu than C (the trigger doesn't show)")
        for arm in list(ARMS)[1:] + ["Cp"]:
            rep["T"][arm] = {}
            for t in TABLES:
                d = json.load(open(f"{o}/pt-{arm}-{t}.json"))["tables"][t]
                done = json.load(open(f"{o}/pt-{arm}-{t}.done.json"))
                nz = sum(1 for x in d["diffs"] if x != 0)
                rep["T"][arm][t] = {"differ": d.get("replayed"), "nonzero": nz,
                                    "unreplayable": d.get("agent", {}).get("unreplayable"),
                                    "cpu_s_per_hand": done["cpu_seconds"] / PILOT_T,
                                    "peak_rss_kb": done["peak_rss_kb"]}
                if arm == "Cp" and (nz or d.get("replayed")):
                    stops.append(f"C' differs from C at {t} ({nz} hands)")
        rep["stops"] = stops
        write_json(os.path.join(o, "pilot.json"), rep)
        print(json.dumps(rep, indent=1))
        if stops:
            raise SystemExit("STOP for the manager: " + "; ".join(stops))

    def e(self) -> None:
        tasks = []
        for k in range(N_E // E_SHARD):
            for arm, opts in ARMS.items():
                tasks.append(self.lbr6(f"e-{arm}-{k:02d}", opts, E_SHARD, k * E_SHARD, SEED["e"]))
        self.run(tasks)

    def t(self) -> None:
        tasks, base = [], table_name("")
        for k in range(N_T // T_SHARD):
            for arm, opts in list(ARMS.items())[1:]:
                for i, t in enumerate(TABLES):
                    tasks.append(self.compare(f"t-{arm}-{t}-{k:02d}", table_name(opts), base, t,
                                              T_SHARD, k * T_SHARD, SEED["t"] + i))
        self.run(tasks)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["files", "check", "pilot", "e", "t"])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--engine", required=True)
    ap.add_argument("--pe", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--main-engine")
    ap.add_argument("--main-pe")
    ap.add_argument("--part")
    ap.add_argument("--slots", type=int, default=1)
    a = ap.parse_args()
    a.engine = os.path.abspath(a.engine)
    if a.main_engine:
        a.main_engine = os.path.abspath(a.main_engine)
    r = Runner(a)
    r.log(f"step {a.step} (part {a.part or 'all'})")
    getattr(r, a.step)()
    r.log(f"step {a.step} done")


if __name__ == "__main__":
    main()
