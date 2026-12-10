"""S1b, (b) with the preflop search on (S_pf; docs/research/runs/s1b/b_lab/PREREG_PF.md, option A
with Amendment 1): its runs in the container, at $0, one step at a time.

    python run_pf.py STEP --repo CHECKOUT --engine SEARCH --pe BINDINGS --out DIR [--play DIR]
                     [--py311 PYTHON] [--b B_RESULTS] [--set SET]

Every command is tools/s1b_b/job.py's own (its builders and its pool, imported from CHECKOUT,
the commit the binary and bindings were built from), with S's name, or S_pf's in its place:
S_pf is S's name with ``&preflop=two``. The agents name lab_n.bps, its leaf tables and its
preflop leaf tables in PLAY, as job.py's do. Results go to OUT as ``<name>.<ext>`` with
``<name>.done.json`` written last (command, exit, seconds, CPU, peak memory, the files'
sha256s); a step skips what is done, so it can be stopped and started again. A command that
fails is run once more; a second failure stops the step.

Steps, in the registration's order:
  pfleaf  lab_n.bps.pfleaf by 3(a)'s command on lab_n, seed 1,301,558 (four threads).
  eqoff   the equivalence with the option off: job.json's four pieces (the registered pilot's
          tags table, arena and LBR6-wide-T, and E's er-00) with S's name, each piece's digest
          (job.py's piece_digest) against job.json's. The tags table runs under Python 3.11
          (--py311) as job.json's digest was, and under this Python against the container's
          pilot file (pilot_n/near_all_in). Any difference stops.
  pilot   S_pf: the seven tables (compare.py, 120 hands, 1,301,559, --jobs 1, four at a time),
          the arena (50 deals, 1,301,560, four threads), LBR6-wide-T (20 deals, 1,301,561,
          four threads); then pilot_pf.py's stop rule.
  speed   search table-latency on 1,301,538: the set recorded with six R seats (or --set,
          (b)'s), then S_pf on one thread, guard 60 s, clock guard off.
  e       E: es-000 to es-099 with S_pf, one thread each, four at a time.
  t       T: t-<table>-00 to t-<table>-19 with S_pf, the same way.
  acheck  A's equivalence check (Amendment 1): a-00 to a-02 with S_pf, against (b)'s files in
          --b: the rows byte for byte (the header with S_pf's name written as S's), the JSON's
          piece_digest with the name written as S's and the preflop_* keys out, those keys'
          counts 0. Any difference stops.
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time

TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
PF = "&preflop=two"
K10 = "/root/abstraction/k10"
SEEDS = {"pfleaf": 1301558, "pilot_tables": 1301559, "pilot_arena": 1301560,
         "pilot_lbr6": 1301561, "speed": 1301538}
EXT = {"json": "json", "csv": "csv", "rows": "rows", "out": "out", "ms": "ms.json"}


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


class Runner:
    def __init__(self, a):
        self.a = a
        sys.path.insert(0, a.repo)
        from tools.s1b_b import job as J  # the checkout's own job.py
        self.J = J
        if os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(J.__file__)))) \
                != os.path.abspath(a.repo):
            raise SystemExit(f"job.py imported from {J.__file__}, not {a.repo}")
        path = os.path.join(a.repo, "docs/research/runs/s1b/b_lab/cloud/job.json")
        self.text = open(path).read()
        self.cfg = json.loads(self.text)
        self.cfg["tables"]["dir"] = K10
        self.S = self.cfg["agents"]["S"]
        self.SPF = self.S + PF
        self.out = os.path.abspath(a.out)
        os.makedirs(self.out, exist_ok=True)
        self.play = os.path.abspath(a.play)
        self.stop = False

    def job(self, s_name: str, python: str | None = None, cores: int = 4):
        cfg = copy.deepcopy(self.cfg)
        cfg["agents"]["S"] = s_name
        j = self.J.Job(cfg, self.out, engine=self.a.engine, config_text=self.text,
                       cores=cores, python=python or sys.executable)
        j.scratch = os.path.join(self.out, "scratch")
        os.makedirs(j.scratch, exist_ok=True)
        j.lib = os.path.abspath(self.a.pe)
        j.play = self.play
        signal.signal(signal.SIGTERM, j.on_signal)
        return j

    def log(self, step: str) -> None:
        with open(os.path.join(self.out, "steps.jsonl"), "a") as f:
            f.write(json.dumps({"step": step, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                                  time.gmtime())}) + "\n")

    def done_path(self, name: str) -> str:
        return os.path.join(self.out, f"{name}.done.json")

    def is_done(self, name: str) -> bool:
        return os.path.exists(self.done_path(name))

    def check_import(self, j, python: str) -> str:
        """The bindings compare.py imports are --pe's."""
        r = subprocess.run([python, "-c", self.J.CHECK], env=j.child_env(), cwd=self.play,
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"{python}: can't import the bindings: {r.stderr[-1000:]}")
        got = json.loads(r.stdout.strip().splitlines()[-1])["file"]
        if not os.path.realpath(got).startswith(os.path.realpath(self.a.pe)):
            raise SystemExit(f"{python} imports the bindings from {got}, not {self.a.pe}")
        return got

    def keeper(self, j, retry):
        """The done callback: keep the files, or run once more, or record the failure."""
        def done(t, rc, peak, secs, cpu):
            if rc != 0:
                tail = j.tail(t).strip()[-2000:]
                if t.attempt < 2 and retry is not None:
                    again = retry(t.name)
                    again.attempt = t.attempt + 1
                    again.done = done
                    return again
                write_json(os.path.join(self.out, f"{t.name}.failed.json"),
                           {"name": t.name, "exit": rc, "attempts": t.attempt,
                            "command": t.cmd, "stderr": tail})
                self.stop = True
                return None
            files = {}
            for role, path in sorted(t.files.items()):
                dest = os.path.join(self.out, f"{t.name}.{EXT[role]}")
                shutil.copyfile(path, dest)
                files[os.path.basename(dest)] = sha256_of(dest)
            err = os.path.join(self.out, f"{t.name}.err")
            shutil.copyfile(os.path.join(t.work, "stderr"), err)
            files[os.path.basename(err)] = sha256_of(err)
            write_json(self.done_path(t.name),
                       {"name": t.name, "command": t.cmd, "cwd": t.cwd, "exit": 0,
                        "attempt": t.attempt, "seconds": secs, "cpu_seconds": cpu,
                        "peak_bytes": peak, "files": files})
            shutil.rmtree(t.work, ignore_errors=True)
            return None
        return done

    def task(self, j, name, cmd, cores, files, retry=None):
        t = self.J.Task(name, cmd, cores, cwd=self.play, done=self.keeper(j, retry))
        t.files = dict(files, out="{work}/stdout")
        return t

    def run(self, j, tasks) -> None:
        tasks = [t for t in tasks if not self.is_done(t.name)]
        if tasks:
            self.log(f"run {', '.join(t.name for t in tasks[:6])}{' ...' if len(tasks) > 6 else ''}"
                     f" ({len(tasks)})")
            j.pool(tasks)
        if self.stop:
            raise SystemExit("STOP: a command failed twice (the .failed.json in OUT)")

    # --- the steps ---
    def pfleaf(self) -> None:
        j = self.job(self.S)
        path = os.path.join(self.play, "lab_n.bps.pfleaf")
        if os.path.exists(path):
            raise SystemExit(f"{path} is there already; recorded in pfleaf.done.json?")
        cmd = [self.a.engine, "leaf", "--strategy", "lab_n.bps", "--tables", K10, "--start",
               "flop", "--deals", 20000, "--threads", 4, "--seed", SEEDS["pfleaf"]]
        self.run(j, [self.task(j, "pfleaf", cmd, 4, {})])
        rec = json.load(open(self.done_path("pfleaf")))
        rec["pfleaf"] = {"bytes": os.path.getsize(path), "sha256": sha256_of(path)}
        write_json(self.done_path("pfleaf"), rec)
        print(json.dumps(rec["pfleaf"]))

    def eqoff(self) -> None:
        pieces = self.cfg["equivalence"]["pieces"]
        ref = os.path.join(self.a.repo, "docs/research/runs/s1b/b_lab/pilot_n/near_all_in")
        report = {}
        for p in pieces:
            runs = [("eq-" + p["name"], self.a.py311 if p.get("python") == "3.11" else None,
                     p["digest"])]
            if p["name"] == "tags":
                want = self.J.piece_digest({"json": f"{ref}/table-tags.json",
                                            "out": f"{ref}/table-tags.out"}, "tags")["digest"]
                runs.append(("eq-tags-here", None, want))
            for name, python, want in runs:
                py = python or sys.executable
                j = self.job(self.S, python=py)
                if p["kind"] == "compare":
                    self.check_import(j, py)
                t = j.piece_task(p)
                t.name = name
                t.done = self.keeper(j, None)
                t.files = dict(t.files, out="{work}/stdout")
                self.run(j, [t])
                files = {r: os.path.join(self.out, f"{name}.{EXT[r]}") for r in t.files
                         if r != "out" or p["kind"] == "compare"}
                got = self.J.piece_digest(files, p.get("table"))
                report[name] = {"digest": got["digest"], "want": want,
                                "same": got["digest"] == want, "python": py,
                                "values": got["values"]}
        write_json(os.path.join(self.out, "eqoff.json"), report)
        print(json.dumps(report, indent=1))
        if not all(r["same"] for r in report.values()):
            raise SystemExit("STOP: the equivalence with the option off differs (eqoff.json)")

    def pilot(self) -> None:
        j = self.job(self.SPF)
        self.check_import(j, sys.executable)
        tasks = []
        for tb in TABLES:
            cmd = j.compare(tb, 120, SEEDS["pilot_tables"], None)
            tasks.append(self.task(j, f"pilot-table-{tb}", cmd, 1, {"json": "{work}/result.json"}))
        cmd = j.table_match(50, SEEDS["pilot_arena"], 4, None, False)
        tasks.append(self.task(j, "pilot-arena", cmd, 4, {"json": "{work}/result.json"}))
        cmd = j.lbr6("S", 20, SEEDS["pilot_lbr6"], 4, None, False)
        tasks.append(self.task(j, "pilot-lbr6", cmd, 4, {"json": "{work}/result.json"}))
        self.run(j, tasks)
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "pilot_pf.py"),
                            self.out], capture_output=True, text=True)
        open(os.path.join(self.out, "pilot.json"), "w").write(r.stdout)
        print(r.stdout[-3000:], r.stderr[-2000:])
        if r.returncode != 0:
            raise SystemExit("STOP: the pilot's stop rule (pilot.json); report to the manager")

    def speed(self) -> None:
        j = self.job(self.SPF, cores=1)
        # R as table-latency names it: `blueprint:FILE?read=R` (RL's name). The latency tool
        # takes no `&map=1` on a blueprint seat (its own --map, on by default, maps every
        # file), so R's bindings name would be read as a path; the seat plays as R.
        R = self.cfg["agents"]["RL"]
        sets = self.a.set
        if not sets:
            sets = os.path.join(self.out, "speed-set.json")
            if not self.is_done("speed-record"):
                cmd = [self.a.engine, "table-latency", "record", "--agents", ",".join([R] * 6),
                       "--deals", 300, "--seed", SEEDS["speed"], "--tables", K10,
                       "--out", "{work}/set.json"]
                self.run(j, [self.task(j, "speed-record", cmd, 1, {"json": "{work}/set.json"})])
            shutil.copyfile(os.path.join(self.out, "speed-record.json"), sets)
        cmd = [self.a.engine, "table-latency", "run", "--agent", self.SPF, "--fallback", R,
               "--sets", os.path.abspath(sets), "--tables", K10, "--threads", 1,
               "--deadline-ms", 60000, "--margin-ms", 1000, "--condition", "s_pf",
               "--out", "{work}/speed.json", "--ms-out", "{work}/speed.ms.json"]
        t = self.task(j, "speed", cmd, 1, {"json": "{work}/speed.json",
                                           "ms": "{work}/speed.ms.json"})
        self.run(j, [t])

    def shards(self, cond: str) -> None:
        # --cores caps the shards at once (default 4, as E and T first ran). A rerun of shards the
        # kernel's memory limit killed goes at 1: a stations shard peaks near 7.3 GB, a fish247
        # one near 5.3, and two such beside A's check pass the container's 14.3 GB limit.
        j = self.job(self.SPF, cores=self.a.cores)
        names = [n for n in self.J.shard_names(self.cfg) if self.J.condition_of(n) == cond]
        tasks = []
        for n in names:
            t = j.shard_task(n)
            t.done = self.keeper(j, j.shard_task)
            tasks.append(t)
        self.run(j, tasks)
        for n in names:  # E's deal rows, compressed beside
            csv = os.path.join(self.out, f"{n}.csv")
            if os.path.exists(csv) and not os.path.exists(csv + ".gz"):
                with open(csv, "rb") as f, gzip.open(csv + ".gz", "wb") as g:
                    shutil.copyfileobj(f, g)

    def acheck(self) -> None:
        if not self.a.b:
            raise SystemExit("acheck needs --b, the folder with (b)'s s1b-b-a-0k files")
        j = self.job(self.SPF, cores=self.a.cores)
        names = ["a-00", "a-01", "a-02"]
        tasks = []
        for n in names:
            t = j.shard_task(n)
            t.done = self.keeper(j, j.shard_task)
            tasks.append(t)
        self.run(j, tasks)
        report = {}
        for n in names:
            report[n] = a_same(self.J, os.path.join(self.out, n),
                               os.path.join(self.a.b, f"s1b-b-{n}"))
        ok = all(r["same"] for r in report.values())
        write_json(os.path.join(self.out, "acheck.json"), {"same": ok, "shards": report})
        print(json.dumps(report, indent=1))
        if not ok:
            raise SystemExit("STOP: A's check differs from (b)'s (acheck.json)")


def unpf(v):
    """S_pf's name written as S's in every string; the preflop_* keys out (and returned)."""
    taken = {}

    def go(x, path=""):
        if isinstance(x, dict):
            out = {}
            for k, y in x.items():
                if isinstance(k, str) and k.startswith("preflop_"):
                    taken[f"{path}.{k}" if path else k] = y
                    continue
                out[k.replace(PF, "") if isinstance(k, str) else k] = go(y, f"{path}.{k}" if path else k)
            return out
        if isinstance(x, list):
            return [go(y, f"{path}[{i}]") for i, y in enumerate(x)]
        if isinstance(x, str):
            return x.replace(PF, "")
        return x
    return go(v), taken


def a_same(J, mine: str, theirs: str) -> dict:
    """One A shard of S_pf against (b)'s: rows, digest, the preflop counts."""
    r = {}
    with open(mine + ".rows", "rb") as f:
        mh, mb = f.read().split(b"\n", 1)
    with open(theirs + ".rows", "rb") as f:
        th, tb = f.read().split(b"\n", 1)
    rows_same = mb == tb
    first = None
    if not rows_same:
        width = 8 * len(json.loads(th)["fields"])
        for i in range(0, min(len(mb), len(tb)), width):
            if mb[i:i + width] != tb[i:i + width]:
                first = i // width
                break
    head_same = unpf(json.loads(mh))[0] == json.loads(th)
    mj, taken = unpf(json.load(open(mine + ".json")))
    norm = mine + ".unpf.json"
    with open(norm, "w") as f:
        json.dump(mj, f)
    d_mine = J.piece_digest({"json": norm})["digest"]
    d_theirs = J.piece_digest({"json": theirs + ".json"})["digest"]
    os.remove(norm)
    # The searcher's counts (preflop_* among them) are in table-match's stdout line
    # (`other_seats`), not in --out's JSON: S_pf's, its name written as S's and the preflop_*
    # keys out, must equal (b)'s seat by seat.
    def seats(path):
        return json.loads(open(path).read().strip().splitlines()[-1]).get("other_seats") or []
    ms, more = unpf(seats(mine + ".out"))
    taken.update(more)
    ts = seats(theirs + ".out")
    counts_same = bool(ms) and ms == ts
    counts_first = None if counts_same else next(
        ({"seat": i, "key": k, "mine": a.get(k), "theirs": b.get(k)}
         for i, (a, b) in enumerate(zip(ms, ts)) for k in sorted(set(a) | set(b))
         if a.get(k) != b.get(k)), {"seats": [len(ms), len(ts)]})
    zero = ("preflop_off_menu", "preflop_two", "preflop_searched", "preflop_fallback",
            "preflop_solves")
    nonzero = {k: v for k, v in taken.items() if k.rsplit(".", 1)[-1] in zero and v != 0}
    r.update(rows=rows_same, rows_bytes=[len(mb), len(tb)], first_row_differing=first,
             header=head_same, digest=[d_mine, d_theirs], digest_same=d_mine == d_theirs,
             counts_same=counts_same, counts_first_differing=counts_first,
             preflop=taken, preflop_nonzero=nonzero)
    r["same"] = (rows_same and head_same and d_mine == d_theirs and counts_same
                 and not nonzero and bool(taken))
    return r


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["pfleaf", "eqoff", "pilot", "speed", "e", "t", "acheck"])
    p.add_argument("--repo", required=True)
    p.add_argument("--engine", required=True)
    p.add_argument("--pe", required=True, help="the folder holding pokerscribe_engine")
    p.add_argument("--out", required=True)
    p.add_argument("--play", required=True, help="lab_n.bps and its leaf tables")
    p.add_argument("--py311", default="")
    p.add_argument("--b", default="")
    p.add_argument("--set", default="")
    p.add_argument("--cores", type=int, default=4,
                   help="shards at once: acheck (1 while T runs beside it), and e or t"
                        " (default 4; 1 to rerun memory-killed shards)")
    a = p.parse_args()
    run = Runner(a)
    run.log(f"start {a.step}: search {sha256_of(a.engine)}")
    {"pfleaf": run.pfleaf, "eqoff": run.eqoff, "pilot": run.pilot, "speed": run.speed,
     "e": lambda: run.shards("es"), "t": lambda: run.shards("t"), "acheck": run.acheck}[a.step]()
    run.log(f"done {a.step}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
