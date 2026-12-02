"""Mark 3's own measurements on one machine, memory-mapped, $0 (`../MAC_MARK3.md`, the brief for
Kevin's 8 GB Mac, with what a Linux container measured running it end to end on a stand-in).

    python docs/research/runs/s0/mac_mark3/mark3.py [--file FILE] [--tables K200] STEP [STEP ...]

From the repository's root, with the project's Python (`.venv/bin/python`). FILE is the six-max
1,024M strategy file, K200 the bucket tables it was trained with (by default where Kevin's Mac
keeps them). Everything goes to --work (default ~/mark3): each step's outputs, its logs in
`logs/`, and one line a command in `steps.jsonl` (seconds, exit, peak memory). A step whose
outputs are there already is skipped, so a stopped step runs again from where it was (a table's
run or a lineup at a time; the bank's build from its start).

Steps, in order (each says what it needs):
  check          the file's size, the tables, the disk, and 200 hands played from the mapped file
  bindings       the Python bindings with the G4 diagnosis's reading patch, in --work/py-reading
                 (the repository is left as it was)
  split-training S0-min item 7 on the training tables (tools/simulate.py's TUNING_TABLES): G4's
                 diagnosis (diag.py) as built and with no raise read as all in (main's read rule
                 never-all-in, the counterfactual G4 patched in), --split-hands hands a table
  split-heldout  the same on the held-out tables (reported only, never a choice)
  split-report   analyze.py, paired.py and split.py on every table run
  lbr6           LBR6 fcpa6 against the file
  bank-harvest   the spot bank's harvest: five lineups of the training set's bots, each trimmed at
                 once to the candidates mix.py keeps (one lineup's file on the disk at a time)
  bank-build     the bank from the harvest (the quotas of data/spot_bank's build)
  bank-check     the file on its own bank and on the repository's (the lab stand-in's) bank
  lbr6-wide      LBR6-wide-T against the file (the longest, and optional)
  pack           results.zip: everything but the harvest's files and the bindings

It prints `WARNING:` lines and goes on (the Mac short of memory or disk), `STOP:` lines when it
stops, and `DONE: STEP ...` when every step asked for has ended.

Each command runs under `/usr/bin/time -l` on macOS (maximum resident set size and peak memory
footprint), or under --cap-gb's memory cap on Linux (A4's capped.py, a cgroup v1 cap standing
in for the 8 GB Mac).

Seeds (docs/research/seeds.json): mark3-g4-split, mark3-bank-harvest and mark3-lbr6.
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import time
import zipfile

REPO = os.getcwd()
HERE = os.path.join(REPO, "docs", "research", "runs", "s0", "mac_mark3")
G4 = os.path.join(REPO, "docs", "research", "runs", "phase8", "g4_diagnosis")
BANK_DIR = os.path.join(REPO, "docs", "research", "runs", "s0", "spot_bank")
CAPPED = os.path.join(REPO, "docs", "research", "runs", "a4", "capped.py")
RELEASE = os.path.join(REPO, "engine", "target", "release")
MARK3_BYTES = 5_881_958_696  # strategy-1024000000.bps (runs/a4/MAC.md)
STANDIN_BYTES = 5_881_958_724  # runs/a4's stand-in: the same layout, a longer header

# The seeds (docs/research/seeds.json; tools/seeds.py check FIRST LAST --use NAME).
SPLIT_SEED = 1300801  # mark3-g4-split: diag.py's seed, every table, both runs
HARVEST_SEED = 1300811  # mark3-bank-harvest, to 1,300,815: one a lineup, in LINEUPS's order
FCPA6_SEED, WIDE_SEED = 1300821, 1300822  # mark3-lbr6

# The spot bank's lineups (runs/s0/spot_bank.md, "The harvest") and its build's quotas (run 3).
LINEUPS = ["tag,mixed,tag,mixed,random", "mixed,mixed,mixed,mixed,mixed", "tag,mixed,raise,tag,mixed",
           "tag,mixed,minraise,tag,mixed", "tag,tag,tag,tag,tag"]
QUOTAS = ("all-in-read:r2=8,off-tree:r2=8,limp-read:r2=4,all-in-read:t2=6,off-tree:t2=6,"
          "all-in-read:r3=6,off-tree:r3=6")
# G4's reading binding, refreshed for main's read rules (#139). The counterfactual needs no patch
# since #139: it is the read rule never-all-in (G4's no_all_in_reads.patch, built in).
PATCHES = {"reading": ["reading_binding_after_s1a.patch"]}


def say(msg):
    print(msg, flush=True)


def fail(msg):
    say("STOP: " + msg)
    say("STOP: the run has stopped. Send the manager this log's last 25 lines; run the same command again "
        "once it is fixed (it goes on from where it was).")
    sys.exit(2)


def warn(msg):
    say("WARNING: " + msg)


# Free disk: the harvest writes one lineup's file at a time (up to about 2.5 GB, trimmed to a few MB
# and deleted before the next), the builds and the rest about 1 GB, and macOS's swap lives on the
# same disk.
DISK_STOP, DISK_WARN, DISK_LINEUP = 6e9, 8e9, 4e9
DISK_HELP = ("free some space: empty the Trash, delete what you don't need from ~/Downloads (`du -sh ~/* | sort -h"
             " | tail` lists the largest folders), and `du -sh ~/pokerscribe/engine/target/debug`: that folder is"
             " only a cache of test builds and can go (rm -rf ~/pokerscribe/engine/target/debug). Never delete"
             " ~/phase8/six-lean-1, ~/abstraction or ~/mark3.")


def parse_time_l(text):
    """macOS /usr/bin/time -l: the two memory lines, in bytes."""
    out = {}
    for key, name in (("maximum resident set size", "max_rss_bytes"), ("peak memory footprint", "peak_footprint_bytes")):
        m = re.search(r"(\d+)\s+" + key, text)
        if m:
            out[name] = int(m.group(1))
    return out


def _sh(*argv):
    return subprocess.run(argv, capture_output=True, text=True, timeout=60).stdout


def _pageins():
    """vm_stat's pages read from the disk since boot, in bytes (macOS)."""
    out = _sh("vm_stat")
    page = re.search(r"page size of (\d+) bytes", out)
    n = re.search(r"Pageins:\s+(\d+)", out)
    return int(n.group(1)) * int(page.group(1)) if n and page else None


class MacWatch:
    """macOS, while a command runs, every 15 seconds: the most swap in use (sysctl vm.swapusage)
    and the least free memory (memory_pressure's system-wide free percentage); and the pages read
    from the disk over the command (vm_stat). /usr/bin/time -l measures the command's largest
    process only, so for diag.py's workers these say how the whole Mac fared."""

    def __init__(self):
        self.swap, self.free, self.start = 0.0, None, _pageins()
        self.swap0 = self.swap_used()
        self.done = threading.Event()
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

    @staticmethod
    def swap_used():
        try:
            m = re.search(r"used = ([\d.]+)M", _sh("sysctl", "-n", "vm.swapusage"))
            return float(m.group(1)) * 2**20 if m else None
        except (OSError, subprocess.SubprocessError):
            return None

    def sample(self):
        try:
            used = self.swap_used()
            if used is not None:
                self.swap = max(self.swap, used)
            m = re.search(r"free percentage: (\d+)%", _sh("memory_pressure"))
            if m:
                self.free = int(m.group(1)) if self.free is None else min(self.free, int(m.group(1)))
        except (OSError, subprocess.SubprocessError):
            pass

    def loop(self):
        while True:
            self.sample()
            if self.done.wait(15):
                return

    def stop(self):
        self.done.set()
        self.thread.join()
        end = _pageins()
        return {"swap_used_start_bytes": int(self.swap0 or 0), "swap_used_max_bytes": int(self.swap),
                "memory_free_min_percent": self.free,
                "pageins_bytes": end - self.start if end is not None and self.start is not None else None}


class Runner:
    def __init__(self, a):
        self.a = a
        self.work = os.path.abspath(os.path.expanduser(a.work))
        self.logs = os.path.join(self.work, "logs")
        os.makedirs(self.logs, exist_ok=True)
        self.mac = platform.system() == "Darwin"

    def run(self, name, argv, env=None, ok=(0,), stdout_file=None):
        """Runs argv, logs it, records seconds and peak memory in steps.jsonl. Returns the exit."""
        out_path = stdout_file or os.path.join(self.logs, name + ".out")
        err_path = os.path.join(self.logs, name + ".err")
        stats_path = os.path.join(self.logs, name + ".stats")
        full = list(argv)
        if self.mac:
            full = ["/usr/bin/time", "-l"] + full
        elif self.a.cap_gb:
            full = [sys.executable, CAPPED, "--limit-gb", str(self.a.cap_gb), "--out", stats_path, "--"] + full
        say(f"[{time.strftime('%H:%M:%S')}] {name}: {' '.join(argv)}")
        t0 = time.time()
        watch = MacWatch() if self.mac else None
        with open(out_path, "w") as so, open(err_path, "w") as se:
            code = subprocess.call(full, stdout=so, stderr=se, env=dict(os.environ, **(env or {})), cwd=REPO)
        rec = {"step": name, "exit": code, "seconds": round(time.time() - t0, 1), "command": argv}
        err = open(err_path, errors="replace").read()
        if self.mac:
            rec.update(parse_time_l(err))
            rec.update(watch.stop())
        elif self.a.cap_gb and os.path.exists(stats_path):
            st = json.loads(open(stats_path).read())
            code = rec["exit"] = st["exit"]  # capped.py itself exits 0 or 1
            rec.update({k: st[k] for k in ("cgroup_peak_bytes", "peak_private_bytes", "peak_resident_bytes",
                                            "oom_kills", "limit_bytes") if k in st})
        with open(os.path.join(self.work, "steps.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
        gib = lambda k: f"{rec[k] / 2**30:.2f} GiB" if rec.get(k) is not None else "?"
        if self.mac:
            mem = (f", peak footprint {gib('peak_footprint_bytes')} (its largest process), swap up to "
                   f"{gib('swap_used_max_bytes')} ({gib('swap_used_start_bytes')} at its start), free memory down "
                   f"to {rec.get('memory_free_min_percent')}%")
        elif "cgroup_peak_bytes" in rec:
            mem = (f", cgroup peak {gib('cgroup_peak_bytes')} (every process, file pages included), "
                   f"private {gib('peak_private_bytes')} (the command's own process), oom kills {rec.get('oom_kills')}")
        else:
            mem = ""
        say(f"    exit {code}, {rec['seconds']} s{mem}")
        if self.mac:
            grew = (rec.get("swap_used_max_bytes") or 0) - (rec.get("swap_used_start_bytes") or 0)
            if grew > 2 * 2**30:
                warn(f"swap grew by {grew / 2**30:.1f} GiB during {name}: the Mac ran short of memory (close other apps)")
            if rec.get("memory_free_min_percent") is not None and rec["memory_free_min_percent"] < 5:
                warn(f"free memory fell to {rec['memory_free_min_percent']}% during {name} (close other apps)")
        if code not in ok:
            tail = "".join(open(err_path, errors="replace").readlines()[-15:])
            fail(f"{name} exited with {code}; the end of {err_path}:\n{tail}")
        return code

    # -- the steps ------------------------------------------------------------------------------

    def agent(self, python=False, read=None):
        """The file as an agent's name: for Python with its tables, the read rules (which must
        come before map=) and memory-mapped; for the Rust tools the file alone."""
        f, k = self.a.file, self.a.tables
        if not python:
            return f"blueprint:{f}"
        return f"blueprint:{f}?tables={k}" + (f"&read={read}" if read else "") + "&map=1"

    def check(self):
        f, k = self.a.file, self.a.tables
        if not os.path.isfile(f):
            fail(f"no strategy file at {f}")
        size = os.path.getsize(f)
        want = {MARK3_BYTES} | ({STANDIN_BYTES} if self.a.standin else set())
        say(f"strategy file: {size:,} bytes")
        if size not in want:
            fail(f"{f} is {size:,} bytes, not {MARK3_BYTES:,} (the 1,024M file): a partial download?")
        for t in ("river.abs", "turn.abs", "flop.abs"):
            p = os.path.join(k, t)
            if not os.path.isfile(p):
                fail(f"no {t} in {k}: the k200 tables are missing (the brief, step 2, says how to build them)")
            say(f"tables: {t} {os.path.getsize(p):,} bytes")
        free = shutil.disk_usage(self.work).free
        say(f"free disk where --work is: {free / 1e9:.1f} GB")
        if free < DISK_STOP:
            fail(f"only {free / 1e9:.1f} GB free; this needs 6 GB (8 to be comfortable): " + DISK_HELP)
        if free < DISK_WARN:
            warn(f"{free / 1e9:.1f} GB free: enough, but 8 GB would be comfortable")
        try:
            import numpy, treys  # noqa: F401  (diag.py's packages)
        except ImportError as e:
            fail(f"this Python lacks a package ({e}): run the steps with ~/pokerscribe/.venv/bin/python")
        self.machine()
        if subprocess.run(["git", "status", "--porcelain", "--untracked-files=no", "--", "engine"], cwd=REPO,
                          capture_output=True, text=True).stdout.strip():
            fail("engine/ has changes: the bindings step patches it and needs it clean")
        for b in ("bank", "lbr6", os.path.join("examples", "play_bench")):
            if not os.path.isfile(os.path.join(RELEASE, b)):
                fail(f"engine/target/release/{b} is missing: build it first (the brief, step 1)")
        # Loading checks the tables' checksums against the file's; 200 hands play from the map.
        self.run("check-play", [os.path.join(RELEASE, "examples", "play_bench"), "--strategy", f, "--tables", k,
                                "--map", "on", "--hands", "200", "--seed", "1"])
        say("check: done")

    def machine(self):
        """The machine's record for the report (machine.json)."""
        rec = {"system": platform.system(), "release": platform.release(), "machine": platform.machine(),
               "cpus": os.cpu_count(), "python": platform.python_version()}
        if self.mac:
            rec["macos"] = platform.mac_ver()[0]
            for key, name in (("hw.memsize", "memory_bytes"), ("machdep.cpu.brand_string", "cpu"),
                              ("hw.model", "model")):
                try:
                    rec[name] = _sh("sysctl", "-n", key).strip()
                except (OSError, subprocess.SubprocessError):
                    pass
        with open(os.path.join(self.work, "machine.json"), "w") as f:
            json.dump(rec, f, indent=1)
        say("machine: " + ", ".join(f"{k} {v}" for k, v in rec.items()))

    def bindings(self):
        for name, patches in PATCHES.items():
            target = os.path.join(self.work, "py-" + name)
            if os.path.isdir(os.path.join(target, "pokerscribe_engine")):
                say(f"bindings {name}: there already")
                continue
            if subprocess.run(["git", "diff", "--quiet", "--", "engine"], cwd=REPO).returncode != 0:
                fail("engine/ has changes: the patches need it clean")
            applied = []
            try:
                for p in patches:
                    subprocess.run(["git", "apply", os.path.join(G4, p)], cwd=REPO, check=True)
                    applied.append(p)
                self.run(f"bindings-{name}", [self.a.python, "-m", "pip", "install", "--quiet", "--target", target,
                                              "./engine/crates/py"])
            finally:
                for p in reversed(applied):
                    subprocess.run(["git", "apply", "-R", os.path.join(G4, p)], cwd=REPO, check=True)
            if subprocess.run(["git", "diff", "--quiet", "--", "engine"], cwd=REPO).returncode != 0:
                fail("engine/ was not restored after the patches: git diff shows what is left")
            say(f"bindings {name}: built in {target}")

    def split(self, tables):
        sys.path.insert(0, os.path.join(REPO, "tools"))
        import simulate as sim  # noqa: E402
        tables = sim.TUNING_TABLES if tables == "training" else sim.HELD_OUT_TABLES
        if self.a.only:
            tables = [t for t in tables if t in self.a.only.split(",")]
        root = os.path.join(self.work, "split")
        os.makedirs(root, exist_ok=True)
        for t in tables:
            for v, read in (("r", None), ("n", "never-all-in")):
                out = os.path.join(root, f"{v}-{t}")
                if os.path.exists(os.path.join(out, "run.json")):
                    say(f"split {v}-{t}: there already")
                    continue
                shutil.rmtree(out, ignore_errors=True)  # a stopped run's partial records
                env = {"PYTHONPATH": os.path.join(self.work, "py-reading") + os.pathsep + REPO}
                self.run(f"split-{v}-{t}", [self.a.python, os.path.join(G4, "diag.py"),
                                            self.agent(python=True, read=read), t, str(SPLIT_SEED),
                                            str(self.a.split_hands), str(self.a.jobs), out], env=env)

    def split_report(self):
        root = os.path.join(self.work, "split")
        runs = sorted((d for d in os.listdir(root) if d[:2] in ("r-", "n-") and
                       os.path.exists(os.path.join(root, d, "run.json"))), key=lambda d: (d[2:], d[0] == "n"))
        if not runs:
            fail("no table runs in split/: run split-training first")
        dirs = [os.path.join(root, d) for d in runs]
        self.run("split-analyze", [self.a.python, os.path.join(G4, "analyze.py")] + dirs,
                 env={"BYHAND": "1", "DRAWS": "1"}, stdout_file=os.path.join(root, "analyze.txt"))
        with open(os.path.join(root, "paired.jsonl"), "w") as f:
            for d in runs:
                if d.startswith("r-") and "n-" + d[2:] in runs:
                    out = subprocess.run([self.a.python, os.path.join(G4, "paired.py"), os.path.join(root, d),
                                          os.path.join(root, "n-" + d[2:])], capture_output=True, text=True, check=True)
                    f.write(json.dumps(dict(json.loads(out.stdout), table=d[2:])) + "\n")
        self.run("split-split", [self.a.python, os.path.join(HERE, "split.py"), root, "--out",
                                 os.path.join(root, "split.json")], stdout_file=os.path.join(root, "split.txt"))
        say(open(os.path.join(root, "split.txt")).read())

    def bank_harvest(self):
        """Each lineup's harvest, then at once its trim: mix.py on that file alone keeps the first 16
        candidates of each stratum in hand order, exactly what mix.py keeps of it among the five, and
        the full file goes. mix.py on the five trimmed files then writes the same cand.jsonl as on the
        full ones (checked byte for byte on the stand-in's 6.9 GB harvest), with one lineup's file on
        the disk at a time instead of all five."""
        root = os.path.join(self.work, "bank")
        os.makedirs(root, exist_ok=True)
        kept = []
        for i, bots in enumerate(LINEUPS, 1):
            out, keep = os.path.join(root, f"L{i}.jsonl"), os.path.join(root, f"L{i}.keep.jsonl")
            kept.append(keep)
            if os.path.exists(keep + ".done"):
                say(f"harvest L{i}: there already")
                continue
            free = shutil.disk_usage(root).free
            if free < DISK_LINEUP:
                fail(f"only {free / 1e9:.1f} GB free before lineup {i}; a lineup's file takes up to about 2.5 GB: "
                     + DISK_HELP)
            self.run(f"bank-harvest-L{i}", [os.path.join(RELEASE, "bank"), "harvest", "--agent", self.a.file,
                                            "--tables", self.a.tables, "--load", "map", "--hands",
                                            str(self.a.harvest_hands), "--seed", str(HARVEST_SEED - 1 + i), "--bots",
                                            bots, "--out", out])
            size = os.path.getsize(out)
            self.run(f"bank-trim-L{i}", [self.a.python, os.path.join(BANK_DIR, "mix.py"), keep, "16", out])
            os.remove(out)
            open(keep + ".done", "w").close()
            say(f"harvest L{i}: {size / 1e9:.2f} GB harvested, {os.path.getsize(keep) / 1e6:.1f} MB kept, the rest deleted")
            with open(os.path.join(self.work, "steps.jsonl"), "a") as f:
                f.write(json.dumps({"step": f"bank-harvest-L{i}-size", "harvest_bytes": size,
                                    "kept_bytes": os.path.getsize(keep)}) + "\n")
        self.run("bank-mix", [self.a.python, os.path.join(BANK_DIR, "mix.py"), os.path.join(root, "cand.jsonl"),
                              "16"] + kept)

    def bank_build(self):
        root = os.path.join(self.work, "bank")
        spots = os.path.join(root, "spots")
        if os.path.exists(os.path.join(spots, "index.json")):
            say("bank build: there already")
            return
        if not os.path.exists(os.path.join(root, "cand.jsonl")):
            fail("no bank/cand.jsonl: run bank-harvest first")
        shutil.rmtree(spots, ignore_errors=True)
        self.run("bank-build", [os.path.join(RELEASE, "bank"), "build", "--candidates",
                                os.path.join(root, "cand.jsonl"), "--quotas", self.a.quotas, "--tries", str(self.a.tries), "--threads",
                                str(self.a.threads), "--out", spots])

    def bank_check(self):
        spots = os.path.join(self.work, "bank", "spots")
        for name, bank in (("own", spots), ("lab", os.path.join(REPO, "data", "spot_bank"))):
            if not os.path.exists(os.path.join(bank, "index.json")):
                say(f"bank check {name}: no bank at {bank}, skipped")
                continue
            # exit 1: some spot is over its tolerance (every one, on the bank found with this file)
            self.run(f"bank-check-{name}", [os.path.join(RELEASE, "bank"), "check", "--agent", self.agent(),
                                            "--tables", self.a.tables, "--load", "map", "--bank", bank], ok=(0, 1),
                     stdout_file=os.path.join(self.work, "bank", f"check-{name}.txt"))
            last = open(os.path.join(self.work, "bank", f"check-{name}.txt")).read().strip().splitlines()
            say(f"bank check {name}: " + (last[-1] if last else "no output"))

    def lbr6(self, settings, deals, seed):
        root = os.path.join(self.work, "lbr6")
        os.makedirs(root, exist_ok=True)
        out = os.path.join(root, f"{settings}.json")
        if os.path.exists(out):
            say(f"lbr6 {settings}: there already")
            return
        self.run(f"lbr6-{settings}", [os.path.join(RELEASE, "lbr6"), "--against", self.agent(), "--tables",
                                      self.a.tables, "--load", "map", "--settings", settings, "--deals", str(deals),
                                      "--seed", str(seed), "--threads", str(self.a.threads), "--out", out])
        first = open(os.path.join(self.logs, f"lbr6-{settings}.out")).read().strip().splitlines()
        say(f"lbr6 {settings}: " + (first[0] if first else "no output"))

    def pack(self):
        out = os.path.join(self.work, "results.zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for base, _dirs, names in os.walk(self.work):
                for n in names:
                    p = os.path.join(base, n)
                    rel = os.path.relpath(p, self.work)
                    # the bindings, and the harvest's files (cand.jsonl holds what the build used)
                    if (rel == "results.zip" or rel.startswith("py-") or re.fullmatch(r"bank/L\d\..*", rel)):
                        continue
                    z.write(p, rel)
        say(f"pack: {out}, {os.path.getsize(out) / 1e6:.1f} MB: send this file to the manager")


STEPS = ["check", "bindings", "split-training", "split-heldout", "split-report", "lbr6", "bank-harvest",
         "bank-build", "bank-check", "lbr6-wide", "pack"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("steps", nargs="+", choices=STEPS + ["all"], metavar="STEP")
    ap.add_argument("--file", default="~/phase8/six-lean-1/strategy-1024000000.bps",
                    help="the six-max 1,024M strategy file (default where Kevin's Mac has it)")
    ap.add_argument("--tables", default="~/abstraction/k200", help="the k200 bucket tables it was trained with")
    ap.add_argument("--work", default="~/mark3")
    ap.add_argument("--python", default=sys.executable, help="the project's Python (default this one)")
    ap.add_argument("--jobs", type=int, default=4, help="diag.py's processes")
    ap.add_argument("--threads", type=int, default=4, help="the bank's and lbr6's threads")
    ap.add_argument("--split-hands", type=int, default=6000, help="hands a table and run (whole decks of 6)")
    ap.add_argument("--only", help="split steps: only these tables (comma separated), for a trial")
    ap.add_argument("--harvest-hands", type=int, default=200_000, help="hands a lineup")
    ap.add_argument("--quotas", default=QUOTAS, help="the bank's quotas (default data/spot_bank's)")
    ap.add_argument("--tries", type=int, default=40, help="the bank's candidates solved at most a stratum")
    ap.add_argument("--fcpa6-deals", type=int, default=20_000)
    ap.add_argument("--wide-deals", type=int, default=20_000)
    ap.add_argument("--cap-gb", type=float, default=None, help="Linux only: a memory cap for each command")
    ap.add_argument("--standin", action="store_true", help="accept runs/a4's stand-in file (a dry run)")
    a = ap.parse_args()
    a.file = os.path.abspath(os.path.expanduser(a.file))
    a.tables = os.path.abspath(os.path.expanduser(a.tables))
    if not os.path.isdir(os.path.join(REPO, "docs", "research", "runs", "s0", "mac_mark3")):
        fail("run it from the repository's root")
    r = Runner(a)
    steps = STEPS if "all" in a.steps else a.steps
    for s in steps:
        say(f"== {s}")
        if s == "check":
            r.check()
        elif s == "bindings":
            r.bindings()
        elif s == "split-training":
            r.split("training")
        elif s == "split-heldout":
            r.split("heldout")
        elif s == "split-report":
            r.split_report()
        elif s == "bank-harvest":
            r.bank_harvest()
        elif s == "bank-build":
            r.bank_build()
        elif s == "bank-check":
            r.bank_check()
        elif s == "lbr6":
            r.lbr6("fcpa6", a.fcpa6_deals, FCPA6_SEED)
        elif s == "lbr6-wide":
            r.lbr6("wide-t", a.wide_deals, WIDE_SEED)
        elif s == "pack":
            r.pack()
    say("DONE: " + " ".join(steps))


if __name__ == "__main__":
    main()
