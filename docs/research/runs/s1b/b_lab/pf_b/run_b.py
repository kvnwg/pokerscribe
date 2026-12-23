"""S1b, option B of S_pf (docs/research/runs/s1b/b_lab/pf/NEXT.md, "Pass"; the method in
../PREREG_PF.md; the shard plan in PLAN.md here): ``compare.py S_pf --base S`` at the seven
training tables, at $0, in cloud containers, in seeded shards that merge hand for hand.

    python run_b.py STEP --repo CHECKOUT --pe BINDINGS --play DIR --out DIR
                    [--part P --parts 5 | --shards NAME,...] [--budget-gb G] [--cores N]

Every shard is one command, the form tools/s1b_b/job.py's ``compare`` builds (option A's)::

    python tools/compare.py S_pf HANDS --base S --tables TABLE --seed SEED --jobs 1
                            --first-hand FIRST --save {work}/result.json

run in PLAY (where lab_n.bps, lab_n.bps.leaf and lab_n.bps.pfleaf are), with PYTHONPATH the
bindings' folder, then CHECKOUT (job.py's ``child_env``). A shard's result depends only on its
table, seed and first hand: compare.py's --first-hand plays the hands the whole run plays there,
so a shard played again (a killed one, or one played in another container) plays the same hands.

Steps:
  verify   the files' sha256s (PLAN.md's table) and the bindings' import path; nothing runs.
  canary   ``cn-maniacs``: 60 hands at maniacs on the free check's seed from hand 0; its per-hand
           lists must equal the first 60 hands of ``fc-maniacs-0`` (CANARY.json, written by the
           first container that played both). Every container plays it first.
  merge    the merge test: maniacs 120 hands from 0 as one run (``mt-whole``) and as two shards
           of 60 (``mt-0``, ``mt-1``); joined, the shards' per-hand lists must equal the whole's.
  free     the free check (safeguard 2): ``fc-<table>-<k>``, two shards of 600 a table; --shards
           names some of them (the free check may be spread over the containers).
  judged   the judged run: ``t-<table>-<kkk>``, 100 shards of 600 a table; --part/--parts takes
           every shard whose number k has k % parts == part, or --shards names them.

Results go to OUT as ``<name>.json`` (compare.py's --save), ``<name>.out`` (its stdout),
``<name>.err``, and ``<name>.done.json`` written last (the command, exit, seconds, CPU, peak
memory, the files' sha256s). A step skips shards with a done file, so it can be stopped and
started again (a container restart: start the same command; running shards start over).

The pool runs shards largest memory estimate first (then longest) while cores and memory allow:
a shard starts only if the memory estimates of the running shards plus its own stay within
--budget-gb (the estimates per table are in PLAN.md, from the free check). Every 10 s it reads each running shard's resident
memory (anonymous and file pages, /proc/PID/status) and the container's MemAvailable, and keeps
the peaks. A shard that fails is played again once from its start, alone (nothing else running)
if it was killed by a signal (the memory limit's kill); a second failure is recorded
(``<name>.failed.json``) and the other shards go on; the step then exits 2.

STATUS.md in OUT is rewritten after every shard: done, running, failed, CPU so far.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
S = ("search6:lab_n.bps?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average"
     "&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1")
S_PF = S + "&preflop=two"
PLAN = json.load(open(os.path.join(HERE, "plan.json")))
CHECK = "import json, pokerscribe_engine as pe; print(json.dumps({'file': pe.__file__}))"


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
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# --- the shards ----------------------------------------------------------------------------------

def shard(name: str) -> dict:
    """A shard's table, seed, first hand and hands, from its name and plan.json."""
    p = PLAN
    if name == "cn-maniacs":
        return {"table": "maniacs", "seed": p["free"]["seed0"] + TABLES.index("maniacs"),
                "first": 0, "hands": p["canary"]["hands"]}
    if name in ("mt-whole", "mt-0", "mt-1"):
        h = p["merge"]["hands"]
        first, hands = {"mt-whole": (0, 2 * h), "mt-0": (0, h), "mt-1": (h, h)}[name]
        return {"table": "maniacs", "seed": p["merge"]["seed"], "first": first, "hands": hands}
    kind, rest = name.split("-", 1)
    table, k = rest.rsplit("-", 1)
    k = int(k, 10)
    c = p["free"] if kind == "fc" else p["judged"]
    if table not in TABLES or not 0 <= k < c["shards"]:
        raise SystemExit(f"no shard {name}")
    return {"table": table, "seed": c["seed0"] + TABLES.index(table), "first": k * c["hands"],
            "hands": c["hands"]}


def names(step: str, a) -> list:
    if step == "canary":
        return ["cn-maniacs"]
    if step == "merge":
        return ["mt-whole", "mt-0", "mt-1"]
    if a.shards:
        # free: the free check's shards named (they are seeded, so any container may play any);
        # judged: the judged shards named
        prefix = "fc-" if step == "free" else "t-"
        out = [s.strip() for s in a.shards.split(",") if s.strip()]
        for n in out:
            if not n.startswith(prefix):
                raise SystemExit(f"--shards takes {prefix} shards here: {n}")
            shard(n)
        return out
    if step == "free":
        return [f"fc-{t}-{k}" for k in range(PLAN["free"]["shards"]) for t in TABLES]
    if a.parts < 1 or not 0 <= a.part < a.parts:
        raise SystemExit("judged needs --part P --parts N (0 <= P < N), or --shards")
    return [f"t-{t}-{k:03d}" for k in range(PLAN["judged"]["shards"]) for t in TABLES
            if k % a.parts == a.part]


def command(a, name: str, work: str) -> list:
    s = shard(name)
    return [a.python, os.path.join(a.repo, "tools", "compare.py"), S_PF, str(s["hands"]),
            "--base", S, "--tables", s["table"], "--seed", str(s["seed"]), "--jobs", "1",
            "--first-hand", str(s["first"]), "--shared-cards", "--save", os.path.join(work, "result.json")]


# --- memory ------------------------------------------------------------------------------------

def proc_mem(pid: int) -> dict:
    out = {}
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                k, _, v = line.partition(":")
                if k in ("VmRSS", "RssAnon", "RssFile", "RssShmem"):
                    out[k] = int(v.split()[0]) * 1024
    except OSError:
        pass
    return out


def mem_available() -> int:
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    return 0


# --- the pool ----------------------------------------------------------------------------------

class Pool:
    def __init__(self, a, env):
        self.a, self.env = a, env
        self.out = os.path.abspath(a.out)
        self.scratch = os.path.join(self.out, "scratch")
        os.makedirs(self.scratch, exist_ok=True)
        self.running = {}     # name -> dict(proc, work, started, est, peaks, attempt, cmd)
        self.failed = {}
        self.stopping = False
        self.min_avail = None
        signal.signal(signal.SIGTERM, self.on_signal)
        signal.signal(signal.SIGINT, self.on_signal)

    def on_signal(self, signum, frame):
        self.stopping = True

    def est(self, name: str) -> float:
        return float(PLAN["memory_gb"][shard(name)["table"]])

    def cost(self, name: str) -> float:
        s = shard(name)
        return PLAN["cpu_s_per_hand"][s["table"]] * s["hands"]

    def done_path(self, name):
        return os.path.join(self.out, f"{name}.done.json")

    def start(self, name: str, attempt: int) -> None:
        work = os.path.join(self.scratch, name)
        subprocess.run(["rm", "-rf", work])
        os.makedirs(work)
        cmd = command(self.a, name, work)
        so = open(os.path.join(work, "stdout"), "w")
        se = open(os.path.join(work, "stderr"), "w")
        proc = subprocess.Popen(cmd, stdout=so, stderr=se, stdin=subprocess.DEVNULL,
                                cwd=self.a.play, env=self.env, start_new_session=True)
        so.close()
        se.close()
        self.running[name] = {"proc": proc, "work": work, "started": time.monotonic(),
                              "est": self.est(name), "peaks": {}, "attempt": attempt,
                              "cmd": cmd, "alone": False}
        self.log(f"start {name} (attempt {attempt}): {' '.join(cmd)}")

    def log(self, text: str) -> None:
        with open(os.path.join(self.out, "pool.log"), "a") as f:
            f.write(f"{now()} {text}\n")

    def sample(self) -> None:
        for r in self.running.values():
            m = proc_mem(r["proc"].pid)
            for k, v in m.items():
                r["peaks"][k] = max(r["peaks"].get(k, 0), v)
        av = mem_available()
        self.min_avail = av if self.min_avail is None else min(self.min_avail, av)

    def finish(self, name: str, rc: int, usage) -> str:
        r = self.running.pop(name)
        secs = time.monotonic() - r["started"]
        cpu = usage.ru_utime + usage.ru_stime
        peak = usage.ru_maxrss * 1024
        work = r["work"]
        if rc != 0:
            tail = open(os.path.join(work, "stderr")).read()[-3000:]
            rec = {"name": name, "exit": rc, "attempt": r["attempt"], "command": r["cmd"],
                   "seconds": secs, "peak_bytes": peak, "peaks": r["peaks"], "stderr": tail,
                   "at": now()}
            fails = os.path.join(self.out, "failed")
            os.makedirs(fails, exist_ok=True)
            write_json(os.path.join(fails, f"{name}.attempt{r['attempt']}.json"), rec)
            self.log(f"FAILED {name} exit {rc} attempt {r['attempt']}")
            return "retry" if r["attempt"] < 2 else "failed"
        files = {}
        for src, ext in (("result.json", "json"), ("stdout", "out"), ("stderr", "err")):
            dest = os.path.join(self.out, f"{name}.{ext}")
            with open(os.path.join(work, src), "rb") as f, open(dest + ".tmp", "wb") as g:
                g.write(f.read())
            os.replace(dest + ".tmp", dest)
            files[os.path.basename(dest)] = sha256_of(dest)
        write_json(self.done_path(name),
                   {"name": name, "shard": shard(name), "command": r["cmd"], "cwd": self.a.play,
                    "exit": 0, "attempt": r["attempt"], "seconds": secs, "cpu_seconds": cpu,
                    "peak_bytes": peak, "peaks": r["peaks"], "files": files, "at": now(),
                    "host": os.uname().nodename})
        subprocess.run(["rm", "-rf", work])
        self.log(f"done {name} {secs:.0f} s, CPU {cpu:.0f} s, peak {peak / 1e9:.2f} GB, "
                 f"anon {r['peaks'].get('RssAnon', 0) / 1e9:.2f} GB")
        return "done"

    def run(self, todo: list) -> int:
        # largest memory estimate first (then longest): the heavy shards spread over the run
        # instead of crowding its end (simulated on the free check's figures, PLAN.md)
        waiting = sorted((n for n in todo if not os.path.exists(self.done_path(n))),
                         key=lambda n: (-self.est(n), -self.cost(n)))
        retry_alone = []
        failed = []
        attempts = {}
        self.status(todo, failed)
        try:
            while (waiting or retry_alone or self.running) and not self.stopping:
                used = sum(r["est"] for r in self.running.values())
                alone_running = any(r["alone"] for r in self.running.values())
                if retry_alone and not self.running:
                    n = retry_alone.pop(0)
                    attempts[n] = attempts.get(n, 0) + 1
                    self.start(n, attempts[n])
                    self.running[n]["alone"] = True
                elif not alone_running:
                    for n in list(waiting):
                        if len(self.running) >= self.a.cores:
                            break
                        e = self.est(n)
                        if used + e <= self.a.budget_gb or not self.running:
                            waiting.remove(n)
                            attempts[n] = attempts.get(n, 0) + 1
                            self.start(n, attempts[n])
                            used += e
                time.sleep(10)
                self.sample()
                for n in list(self.running):
                    pid, st, usage = os.wait4(self.running[n]["proc"].pid, os.WNOHANG)
                    if pid == 0:
                        continue
                    rc = os.waitstatus_to_exitcode(st)
                    attempt = self.running[n]["attempt"]
                    what = self.finish(n, rc, usage)
                    if what == "retry":
                        # killed by a signal (the memory limit): again alone; otherwise again
                        # at the head of the queue
                        if rc < 0:
                            retry_alone.append(n)
                        else:
                            waiting.insert(0, n)
                    elif what == "failed":
                        failed.append(n)
                        write_json(os.path.join(self.out, f"{n}.failed.json"),
                                   {"name": n, "exit": rc, "attempts": attempt, "at": now()})
                    self.status(todo, failed)
        finally:
            for n, r in list(self.running.items()):
                try:
                    os.killpg(r["proc"].pid, signal.SIGKILL)
                except OSError:
                    pass
                r["proc"].wait()
                subprocess.run(["rm", "-rf", r["work"]])
                self.log(f"killed {n} (stopping)")
            self.running = {}
            self.status(todo, failed)
        if self.stopping:
            return 75
        return 2 if failed else 0

    def status(self, todo, failed) -> None:
        done = [n for n in todo if os.path.exists(self.done_path(n))]
        cpu = 0.0
        for n in done:
            try:
                cpu += json.load(open(self.done_path(n)))["cpu_seconds"]
            except (OSError, ValueError, KeyError):
                pass
        by = {}
        for n in todo:
            t = shard(n)["table"]
            d = by.setdefault(t, [0, 0])
            d[1] += 1
            d[0] += os.path.exists(self.done_path(n))
        lines = [f"# Option B shards: status ({now()})", "",
                 f"Step: {self.a.step}; part {self.a.part} of {self.a.parts}" if self.a.step == "judged"
                 else f"Step: {self.a.step}",
                 f"Done {len(done)} of {len(todo)}; CPU in done shards {cpu / 3600:.1f} core-hours.",
                 f"Running: {', '.join(sorted(self.running)) or 'none'}.",
                 f"Failed twice: {', '.join(failed) or 'none'}.",
                 f"Lowest MemAvailable seen: "
                 f"{(self.min_avail or 0) / 1e9:.2f} GB.", "", "| Table | Done | Of |",
                 "| --- | --- | --- |"]
        lines += [f"| {t} | {d[0]} | {d[1]} |" for t, d in sorted(by.items())]
        lines += ["", "Restart: run the same command again; done shards are skipped and a shard "
                      "that was running starts over (same seed, same hands)."]
        tmp = os.path.join(self.out, "STATUS.md.tmp")
        with open(tmp, "w") as f:
            f.write("\n".join(lines) + "\n")
        os.replace(tmp, os.path.join(self.out, "STATUS.md"))


# --- the checks ------------------------------------------------------------------------------

def check_pfleaf(path: str) -> dict:
    """The pfleaf's content, without its build's wall time (plan.json, "pfleaf_content")."""
    want = PLAN["pfleaf_content"]
    with open(path, "rb") as f:
        magic = f.read(8)
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n))
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    header.pop("seconds", None)
    got = {"magic": magic.decode(errors="replace"), "values_sha256": h.hexdigest(),
           "header_no_seconds_sha256": hashlib.sha256(
               json.dumps(header, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}
    for k in ("values_sha256", "header_no_seconds_sha256"):
        if got[k] != want[k]:
            raise SystemExit(f"{path}: {k} {got[k]}, not {want[k]}")
    return got


def verify(a, env) -> dict:
    got = {}
    for name, want in PLAN["files"].items():
        path = os.path.join(a.play, name) if not name.endswith(".abs") else \
            os.path.join(PLAN["k10"], name)
        if not os.path.exists(path):
            raise SystemExit(f"missing {path}")
        if name == "lab_n.bps.pfleaf":
            got[name] = check_pfleaf(path)
            continue
        h = sha256_of(path)
        got[name] = h
        if h != want:
            raise SystemExit(f"{path}: sha256 {h}, not {want}")
    so = os.path.join(a.pe, "pokerscribe_engine.abi3.so")
    h = sha256_of(so)
    got["pokerscribe_engine.abi3.so"] = h
    if h != PLAN["bindings_sha256"]:
        raise SystemExit(f"{so}: sha256 {h}, not {PLAN['bindings_sha256']}")
    r = subprocess.run([a.python, "-c", CHECK], env=env, cwd=a.play, capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise SystemExit(f"can't import the bindings: {r.stderr[-1000:]}")
    f = json.loads(r.stdout.strip().splitlines()[-1])["file"]
    if not os.path.realpath(f).startswith(os.path.realpath(a.pe)):
        raise SystemExit(f"the bindings come from {f}, not {a.pe}")
    got["import"] = f
    for rel, want in PLAN["tools"].items():
        h = sha256_of(os.path.join(a.repo, rel))
        got[rel] = h
        if h != want:
            raise SystemExit(f"{rel}: sha256 {h}, not {want} (the checkout differs)")
    return got


HAND_LISTS = ("diffs", "adjusted", "checked_down", "x", "decks", "resampled", "resampled_raw",
              "base", "other", "base_adjusted", "other_adjusted", "hidden", "eligible",
              "hand_over")


def lists(path: str, table: str) -> dict:
    d = json.load(open(path))["tables"][table]
    return {k: d.get(k) for k in HAND_LISTS}


def digest(v) -> str:
    return hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()


def check_canary(a) -> dict:
    mine = lists(os.path.join(a.out, "cn-maniacs.json"), "maniacs")
    rec = {"canary": digest(mine)}
    path = os.path.join(HERE, "CANARY.json")
    if os.path.exists(path):
        want = json.load(open(path))["canary"]
        rec["want"] = want
        rec["same"] = rec["canary"] == want
    return rec


def check_merge(a) -> dict:
    whole = lists(os.path.join(a.out, "mt-whole.json"), "maniacs")
    p0 = lists(os.path.join(a.out, "mt-0.json"), "maniacs")
    p1 = lists(os.path.join(a.out, "mt-1.json"), "maniacs")
    joined = {k: (p0[k] or []) + (p1[k] or []) for k in HAND_LISTS}
    same = {k: joined[k] == (whole[k] or []) for k in HAND_LISTS}
    return {"same": all(same.values()), "by_list": same, "hands": len(whole["resampled"])}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["verify", "canary", "merge", "free", "judged"])
    p.add_argument("--repo", required=True)
    p.add_argument("--pe", required=True, help="the folder holding pokerscribe_engine.abi3.so")
    p.add_argument("--play", required=True, help="lab_n.bps, its leaf and pfleaf tables")
    p.add_argument("--out", required=True)
    p.add_argument("--python", default=sys.executable)
    p.add_argument("--part", type=int, default=-1)
    p.add_argument("--parts", type=int, default=0)
    p.add_argument("--shards", default="")
    p.add_argument("--cores", type=int, default=os.cpu_count() or 4)
    p.add_argument("--budget-gb", type=float, default=PLAN["budget_gb"])
    a = p.parse_args()
    a.repo, a.pe, a.play = (os.path.abspath(x) for x in (a.repo, a.pe, a.play))
    os.makedirs(a.out, exist_ok=True)
    env = dict(os.environ, PYTHONUNBUFFERED="1")
    env["PYTHONPATH"] = os.pathsep.join((a.pe, a.repo))
    got = verify(a, env)
    write_json(os.path.join(a.out, "verify.json"), dict(got, at=now(), host=os.uname().nodename))
    if a.step == "verify":
        print(json.dumps(got, indent=1))
        return 0
    rc = Pool(a, env).run(names(a.step, a))
    if rc != 0:
        return rc
    if a.step == "canary":
        rec = check_canary(a)
        write_json(os.path.join(a.out, "canary.json"), rec)
        print(json.dumps(rec))
        if rec.get("same") is False:
            raise SystemExit("STOP: the canary differs from CANARY.json; report to the manager")
    if a.step == "merge":
        rec = check_merge(a)
        write_json(os.path.join(a.out, "merge.json"), rec)
        print(json.dumps(rec))
        if not rec["same"]:
            raise SystemExit("STOP: the shards don't join to the whole run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
