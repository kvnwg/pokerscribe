"""The limp alternatives' measurement on Mark 3, on one machine, $0 (`../MAC_LIMPS.md`, the brief
for Kevin's 8 GB Mac, with what this container measured running it end to end on a stand-in).

    python docs/research/runs/phase8b/s1a/limp_alternatives/mac_limps.py [--file FILE] STEP [STEP ...]

From the repository's root, with the project's Python (`.venv/bin/python`). FILE is Mark 3, the
six-max 1,024M strategy file; --tables its k200 bucket tables. Everything goes to --work
(default ~/limps): each step's outputs, its logs in `logs/`, and one line a command in
`steps.jsonl` (seconds, exit, peak memory). A step whose outputs are there already is skipped,
so a stopped step runs again from where it was (a table's run at a time; the training from its
last save).

Steps, in order:
  check     Mark 3's size, the k200 tables, the disk, the programs and the bindings
  k10       the lab's k10 bucket tables (abstraction-build, about a minute), in --k10
  train     the lab blueprint S (six-lean, k10, the pre-registered spec), 64M iterations on 4
            threads (45 to 80 minutes; 0.9 GB): the reference Mark 3 is compared with
  tables    limp_tables.py at each training table (simulate.py's TUNING_TABLES), S against
            Mark 3, 6,000 hands, original and twin (every bot's limp a fold): 14 runs
  report    analyze.py: G(Mark 3 over S), per table and pooled (report.txt)
  pack      results.zip: steps, logs, the runs' JSON and the report

Never the held-out tables. It prints `WARNING:` lines and goes on, `STOP:` lines when it stops,
and `DONE: ...` at the end. Each command runs under `/usr/bin/time -l` on macOS, or under
--cap-gb's memory cap on Linux (runs/a4/capped.py, a cgroup v1 cap standing in for the Mac).

Seeds (docs/research/seeds.json, s1a-limp-alternatives): the tables 1,301,761 to 1,301,767 (one a
table, by its place in TUNING_TABLES); training seed 1.
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import zipfile

REPO = os.getcwd()
HERE = os.path.join(REPO, "docs", "research", "runs", "phase8b", "s1a", "limp_alternatives")
CAPPED = os.path.join(REPO, "docs", "research", "runs", "a4", "capped.py")
RELEASE = os.path.join(REPO, "engine", "target", "release")
MARK3_BYTES = 5_881_958_696  # strategy-1024000000.bps (runs/a4/MAC.md)
TABLE_SEED = 1301761  # s1a-limp-alternatives: the Mac's tables, plus the table's place
TRAIN_UNTIL = 64_000_000
# The lab's k10 tables as this container built them (abstraction-build --buckets 10).
K10_CHECKSUMS = {"river": "dcea9e9f1c2c1500", "turn": "b472b71710cced64", "flop": "2e5a07f7749f10bd"}
# The pre-registered spec of S (experiments.md): the free check's training settings.
SPEC = {"players": 6, "stack_bb": 100, "menu": "six-lean",
        "training": {"seed": 1, "threads": 4, "compact_scale": 100.0, "regret_floor": -3100000.0,
                     "linear": [437500, 17500000],
                     "pruning": {"warmup": 8750000, "threshold": -3000000.0, "probability": 0.95}}}


def say(msg):
    print(msg, flush=True)


def fail(msg):
    say("STOP: " + msg)
    say("STOP: the run has stopped. Send the manager this log's last 25 lines; run the same command again "
        "once it is fixed (it goes on from where it was).")
    sys.exit(2)


def warn(msg):
    say("WARNING: " + msg)


def parse_time_l(text):
    """macOS /usr/bin/time -l: the two memory lines, in bytes."""
    out = {}
    for key, name in (("maximum resident set size", "max_rss_bytes"), ("peak memory footprint", "peak_footprint_bytes")):
        m = re.search(r"(\d+)\s+" + key, text)
        if m:
            out[name] = int(m.group(1))
    return out


def swap_used():
    """macOS: swap in use, in bytes (sysctl vm.swapusage), or None."""
    try:
        out = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"used = ([\d.]+)M", out)
        return float(m.group(1)) * 2**20 if m else None
    except (OSError, subprocess.SubprocessError):
        return None


class Runner:
    def __init__(self, a):
        self.a = a
        self.work = os.path.abspath(os.path.expanduser(a.work))
        self.k10 = os.path.abspath(os.path.expanduser(a.k10))
        self.logs = os.path.join(self.work, "logs")
        os.makedirs(self.logs, exist_ok=True)
        self.mac = platform.system() == "Darwin"
        sys.path.insert(0, os.path.join(REPO, "tools"))
        import simulate as sim  # noqa: E402
        self.tables = list(sim.TUNING_TABLES)
        if a.only:
            self.tables = [t for t in self.tables if t in a.only.split(",")]
        assert not set(self.tables) & set(sim.HELD_OUT_TABLES)

    def run(self, name, argv, ok=(0,)):
        """Runs argv, logs it, records seconds and peak memory in steps.jsonl. Returns the exit."""
        out_path = os.path.join(self.logs, name + ".out")
        err_path = os.path.join(self.logs, name + ".err")
        stats_path = os.path.join(self.logs, name + ".stats")
        full = list(argv)
        if self.mac:
            full = ["/usr/bin/time", "-l"] + full
        elif self.a.cap_gb:
            full = [sys.executable, CAPPED, "--limit-gb", str(self.a.cap_gb), "--out", stats_path, "--"] + full
        say(f"[{time.strftime('%H:%M:%S')}] {name}: {' '.join(argv)}")
        t0 = time.time()
        swap0 = swap_used() if self.mac else None
        with open(out_path, "w") as so, open(err_path, "w") as se:
            code = subprocess.call(full, stdout=so, stderr=se, cwd=REPO)
        rec = {"step": name, "exit": code, "seconds": round(time.time() - t0, 1), "command": argv}
        err = open(err_path, errors="replace").read()
        if self.mac:
            rec.update(parse_time_l(err))
            rec["swap_used_start_bytes"], rec["swap_used_end_bytes"] = swap0, swap_used()
        elif self.a.cap_gb and os.path.exists(stats_path):
            st = json.loads(open(stats_path).read())
            code = rec["exit"] = st["exit"]
            rec.update({k: st[k] for k in ("cgroup_peak_bytes", "peak_private_bytes", "peak_resident_bytes",
                                            "oom_kills", "limit_bytes") if k in st})
        with open(os.path.join(self.work, "steps.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
        gib = lambda k: f"{rec[k] / 2**30:.2f} GiB" if rec.get(k) is not None else "?"  # noqa: E731
        if self.mac:
            mem = f", peak footprint {gib('peak_footprint_bytes')} (its largest process), swap {gib('swap_used_end_bytes')}"
            grew = (rec.get("swap_used_end_bytes") or 0) - (rec.get("swap_used_start_bytes") or 0)
            if grew > 2 * 2**30:
                warn(f"swap grew by {grew / 2**30:.1f} GiB during {name}: the Mac ran short of memory (close other apps)")
        elif "cgroup_peak_bytes" in rec:
            mem = (f", cgroup peak {gib('cgroup_peak_bytes')} (file pages included), private "
                   f"{gib('peak_private_bytes')}, oom kills {rec.get('oom_kills')}")
        else:
            mem = ""
        say(f"    exit {code}, {rec['seconds']} s{mem}")
        if code not in ok:
            tail = "".join(open(err_path, errors="replace").readlines()[-15:])
            fail(f"{name} exited with {code}; the end of {err_path}:\n{tail}")
        return code

    # -- the steps ------------------------------------------------------------------------------

    def s_file(self):
        return os.path.join(self.work, "S", f"strategy-{self.a.train_until}.bps")

    def check(self):
        f, k = os.path.expanduser(self.a.file), os.path.expanduser(self.a.tables_k200)
        if not os.path.isfile(f):
            fail(f"no strategy file at {f}")
        size = os.path.getsize(f)
        say(f"strategy file: {size:,} bytes")
        if size != MARK3_BYTES and not self.a.standin:
            fail(f"{f} is {size:,} bytes, not {MARK3_BYTES:,} (Mark 3): a partial download?")
        for t in ("river.abs", "turn.abs", "flop.abs"):
            if not os.path.isfile(os.path.join(k, t)):
                fail(f"no {t} in {k}: Mark 3's k200 tables are missing")
        free = shutil.disk_usage(self.work).free
        say(f"free disk where --work is: {free / 1e9:.1f} GB")
        if free < 4e9:
            fail(f"only {free / 1e9:.1f} GB free; this needs 4 GB: empty the Trash or ~/Downloads")
        for b in ("blueprint", "abstraction-build"):
            if not os.path.isfile(os.path.join(RELEASE, b)):
                fail(f"engine/target/release/{b} is missing: build it first (the brief, step 1)")
        try:
            import numpy, treys, pokerscribe_engine  # noqa: F401
        except ImportError as e:
            fail(f"this Python lacks a package ({e}): run with ~/pokerscribe/.venv/bin/python, after the brief's step 1")
        rec = {"system": platform.system(), "release": platform.release(), "machine": platform.machine(),
               "cpus": os.cpu_count(), "python": platform.python_version()}
        with open(os.path.join(self.work, "machine.json"), "w") as fh:
            json.dump(rec, fh, indent=1)
        say("machine: " + ", ".join(f"{k} {v}" for k, v in rec.items()))
        say("check: done")

    def build_k10(self):
        if all(os.path.isfile(os.path.join(self.k10, s + ".abs")) for s in K10_CHECKSUMS):
            say(f"k10: there already in {self.k10}")
        else:
            os.makedirs(self.k10, exist_ok=True)
            self.run("k10", [os.path.join(RELEASE, "abstraction-build"), "build", "--out", self.k10, "--buckets", "10"])
        got = {}
        log = os.path.join(self.k10, "build_log.jsonl")
        for line in open(log) if os.path.exists(log) else []:
            r = json.loads(line).get("report", {})
            if "street" in r:
                got[r["street"]] = r.get("checksum")
        same = got == K10_CHECKSUMS
        say(f"k10 checksums {got}: {'the same as the container' if same else 'not the container' + chr(39) + 's'}")
        if not same:
            warn("the k10 tables differ from the container's: fine for this run (S is trained here on them), "
                 "reported in the results")

    def train(self):
        if os.path.isfile(self.s_file()):
            say(f"train: {self.s_file()} there already")
            return
        spec = dict(SPEC, abstraction=self.k10)
        path = os.path.join(self.work, "S.json")
        with open(path, "w") as fh:
            json.dump(spec, fh, indent=1)
        self.run("train-S", [os.path.join(RELEASE, "blueprint"), "train", "--spec", path, "--dir",
                             os.path.join(self.work, "S"), "--until", str(self.a.train_until),
                             "--every-minutes", "10"])
        if not os.path.isfile(self.s_file()):
            fail(f"training ended without {self.s_file()}")

    def table_runs(self):
        sys.path.insert(0, os.path.join(REPO, "tools"))
        import simulate as sim  # noqa: E402
        if not os.path.isfile(self.s_file()):
            fail("no lab S yet: run the train step first")
        k200 = os.path.expanduser(self.a.tables_k200)
        mark3 = f"blueprint:{os.path.expanduser(self.a.file)}?tables={k200}&map=1"
        s = f"blueprint:{self.s_file()}?tables={self.k10}&map=1"
        root = os.path.join(self.work, "tables")
        os.makedirs(root, exist_ok=True)
        for t in self.tables:
            for twin in ("none", "fold"):
                out = os.path.join(root, f"{twin}-{t}.json")
                if os.path.exists(out):
                    say(f"tables {twin}-{t}: there already")
                    continue
                seed = TABLE_SEED  # limp_tables.py adds the table's place in TUNING_TABLES
                self.run(f"tables-{twin}-{t}", [self.a.python, os.path.join(HERE, "limp_tables.py"), mark3, s,
                                               "--tables", t, "--hands", str(self.a.hands), "--seed", str(seed),
                                               "--twin", twin, "--jobs", str(self.a.jobs), "--out", out])
        say(f"tables: done ({len(self.tables)} tables, seeds {TABLE_SEED + sim.TUNING_TABLES.index(self.tables[0])} on)")

    def report(self):
        root = os.path.join(self.work, "tables")
        orig = [os.path.join(root, f"none-{t}.json") for t in self.tables]
        twin = [os.path.join(root, f"fold-{t}.json") for t in self.tables]
        have = [i for i, (o, w) in enumerate(zip(orig, twin)) if os.path.exists(o) and os.path.exists(w)]
        if not have:
            fail("no table has both runs yet: run the tables step")
        self.run("report", [self.a.python, os.path.join(HERE, "analyze.py"), "--original"] + [orig[i] for i in have]
                 + ["--twin"] + [twin[i] for i in have] + ["--name", "Mark 3 over S", "--json",
                                                            os.path.join(self.work, "report.json")])
        shutil.copy(os.path.join(self.logs, "report.out"), os.path.join(self.work, "report.txt"))
        say(open(os.path.join(self.work, "report.txt")).read())

    def pack(self):
        path = os.path.join(self.work, "results.zip")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for base, _, files in os.walk(self.work):
                for name in files:
                    full = os.path.join(base, name)
                    rel = os.path.relpath(full, self.work)
                    if rel == "results.zip" or rel.startswith("S" + os.sep) and not rel.endswith(".json"):
                        continue  # the strategy file and checkpoint stay on the Mac
                    z.write(full, rel)
        say(f"pack: {path} ({os.path.getsize(path) / 1e6:.1f} MB)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("steps", nargs="+", choices=["check", "k10", "train", "tables", "report", "pack"])
    ap.add_argument("--file", default="~/phase8/six-lean-1/strategy-1024000000.bps")
    ap.add_argument("--tables-k200", default="~/abstraction/k200")
    ap.add_argument("--k10", default="~/abstraction/k10")
    ap.add_argument("--work", default="~/limps")
    ap.add_argument("--hands", type=int, default=6000)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--train-until", type=int, default=TRAIN_UNTIL)
    ap.add_argument("--only", help="a comma-separated subset of the training tables (the dry run)")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--cap-gb", type=float, help="Linux only: run each command under this memory cap")
    ap.add_argument("--standin", action="store_true", help="the dry run: accept a file that isn't Mark 3")
    a = ap.parse_args()
    r = Runner(a)
    steps = {"check": r.check, "k10": r.build_k10, "train": r.train, "tables": r.table_runs,
             "report": r.report, "pack": r.pack}
    for s in a.steps:
        steps[s]()
    say("DONE: " + " ".join(a.steps))


if __name__ == "__main__":
    main()
