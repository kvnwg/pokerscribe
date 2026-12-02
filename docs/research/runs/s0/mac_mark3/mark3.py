"""Mark 3's own measurements on one machine, memory-mapped, $0 (`../MAC_MARK3.md`, the brief for
Kevin's 8 GB Mac; run end to end in a Linux container first on a stand-in, `README.md` here).

    python docs/research/runs/s0/mac_mark3/mark3.py --file FILE --tables K200 STEP [STEP ...]

From the repository's root. FILE is the six-max 1,024M strategy file, K200 the bucket tables it
was trained with. Everything goes to --work (default ~/mark3): each step's outputs, its logs in
`logs/`, and one line a command in `steps.jsonl` (seconds, exit, peak memory). A step whose
outputs are there already is skipped, so a stopped step runs again from where it was (a table's
run or a lineup at a time; the bank's build from its start).

Steps, in order (each says what it needs):
  check          the file's size, the tables, the disk, and 200 hands played from the mapped file
  bindings       two builds of the Python bindings with the G4 diagnosis's patches, each in its
                 own folder under --work (the repository is left as it was)
  split-training S0-min item 7 on the training tables (tools/simulate.py's TUNING_TABLES): G4's
                 diagnosis (diag.py) as built and without raises read as all in, --split-hands
                 hands a table
  split-heldout  the same on the held-out tables (reported only, never a choice)
  split-report   analyze.py, paired.py and split.py on every table run
  bank-harvest   the spot bank's harvest: five lineups of the training set's bots, then mix.py
  bank-build     the bank from the harvest (the quotas of data/spot_bank's build)
  bank-check     the file on its own bank and on the repository's (the lab stand-in's) bank
  lbr6           LBR6 fcpa6 against the file
  lbr6-wide      LBR6-wide-T against the file
  pack           results.zip: everything but the harvest's big files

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
SPLIT_SEED = 1300401  # mark3-g4-split: diag.py's seed, every table, both runs
HARVEST_SEED = 1300411  # mark3-bank-harvest, to 1,300,415: one a lineup, in LINEUPS's order
FCPA6_SEED, WIDE_SEED = 1300421, 1300422  # mark3-lbr6

# The spot bank's lineups (runs/s0/spot_bank.md, "The harvest") and its build's quotas (run 3).
LINEUPS = ["tag,mixed,tag,mixed,random", "mixed,mixed,mixed,mixed,mixed", "tag,mixed,raise,tag,mixed",
           "tag,mixed,minraise,tag,mixed", "tag,tag,tag,tag,tag"]
QUOTAS = ("all-in-read:r2=8,off-tree:r2=8,limp-read:r2=4,all-in-read:t2=6,off-tree:t2=6,"
          "all-in-read:r3=6,off-tree:r3=6")
PATCHES = {"reading": ["reading_binding_after_a4.patch"],
           "noallin": ["reading_binding_after_a4.patch", "no_all_in_reads_after_a4.patch"]}


def say(msg):
    print(msg, flush=True)


def fail(msg):
    say("STOP: " + msg)
    sys.exit(2)


def parse_time_l(text):
    """macOS /usr/bin/time -l: the two memory lines, in bytes."""
    out = {}
    for key, name in (("maximum resident set size", "max_rss_bytes"), ("peak memory footprint", "peak_footprint_bytes")):
        m = re.search(r"(\d+)\s+" + key, text)
        if m:
            out[name] = int(m.group(1))
    return out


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
        with open(out_path, "w") as so, open(err_path, "w") as se:
            code = subprocess.call(full, stdout=so, stderr=se, env=dict(os.environ, **(env or {})), cwd=REPO)
        rec = {"step": name, "exit": code, "seconds": round(time.time() - t0, 1), "command": argv}
        err = open(err_path, errors="replace").read()
        if self.mac:
            rec.update(parse_time_l(err))
        elif self.a.cap_gb and os.path.exists(stats_path):
            st = json.loads(open(stats_path).read())
            code = rec["exit"] = st["exit"]  # capped.py itself exits 0 or 1
            rec.update({k: st[k] for k in ("cgroup_peak_bytes", "peak_private_bytes", "peak_resident_bytes",
                                            "oom_kills", "limit_bytes") if k in st})
        with open(os.path.join(self.work, "steps.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
        mem = rec.get("peak_footprint_bytes", rec.get("peak_private_bytes"))
        say(f"    exit {code}, {rec['seconds']} s" + (f", peak memory {mem / 2**30:.2f} GiB" if mem else ""))
        if code not in ok:
            tail = "".join(open(err_path, errors="replace").readlines()[-15:])
            fail(f"{name} exited with {code}; the end of {err_path}:\n{tail}")
        return code

    # -- the steps ------------------------------------------------------------------------------

    def agent(self, python=False):
        f, k = self.a.file, self.a.tables
        return f"blueprint:{f}?tables={k}&map=1" if python else f"blueprint:{f}"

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
                fail(f"no {t} in {k}")
            say(f"tables: {t} {os.path.getsize(p):,} bytes")
        free = shutil.disk_usage(self.work).free
        say(f"free disk where --work is: {free / 1e9:.1f} GB")
        if free < 12e9:
            fail("less than 12 GB free: the harvest writes up to about 4 GB, the rest needs a few more")
        if subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=REPO,
                          capture_output=True, text=True).stdout.strip():
            fail("the repository has changes: the bindings step needs it clean")
        for b in ("bank", "lbr6", os.path.join("examples", "play_bench")):
            if not os.path.isfile(os.path.join(RELEASE, b)):
                fail(f"engine/target/release/{b} is missing: build it first (the brief, step 1)")
        # Loading checks the tables' checksums against the file's; 200 hands play from the map.
        self.run("check-play", [os.path.join(RELEASE, "examples", "play_bench"), "--strategy", f, "--tables", k,
                                "--map", "on", "--hands", "200", "--seed", "1"])
        say("check: done")

    def bindings(self):
        for name, patches in PATCHES.items():
            target = os.path.join(self.work, "py-" + name)
            if os.path.isdir(os.path.join(target, "pokerscribe_engine")):
                say(f"bindings {name}: there already")
                continue
            if subprocess.run(["git", "diff", "--quiet"], cwd=REPO).returncode != 0:
                fail("the repository has changes: the patches need it clean")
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
            if subprocess.run(["git", "diff", "--quiet"], cwd=REPO).returncode != 0:
                fail("the repository was not restored after the patches: git diff shows what is left")
            say(f"bindings {name}: built in {target}")

    def split(self, tables):
        sys.path.insert(0, os.path.join(REPO, "tools"))
        import simulate as sim  # noqa: E402
        tables = sim.TUNING_TABLES if tables == "training" else sim.HELD_OUT_TABLES
        root = os.path.join(self.work, "split")
        os.makedirs(root, exist_ok=True)
        for t in tables:
            for v, py in (("r", "reading"), ("n", "noallin")):
                out = os.path.join(root, f"{v}-{t}")
                if os.path.exists(os.path.join(out, "run.json")):
                    say(f"split {v}-{t}: there already")
                    continue
                shutil.rmtree(out, ignore_errors=True)  # a stopped run's partial records
                env = {"PYTHONPATH": os.path.join(self.work, "py-" + py) + os.pathsep + REPO}
                if v == "n":
                    env["PS_NO_ALL_IN_READS"] = "1"
                self.run(f"split-{v}-{t}", [self.a.python, os.path.join(G4, "diag.py"), self.agent(python=True), t,
                                            str(SPLIT_SEED), str(self.a.split_hands), str(self.a.jobs), out], env=env)

    def split_report(self):
        root = os.path.join(self.work, "split")
        runs = sorted(d for d in os.listdir(root) if d[:2] in ("r-", "n-") and
                      os.path.exists(os.path.join(root, d, "run.json")))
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
        root = os.path.join(self.work, "bank")
        os.makedirs(root, exist_ok=True)
        files = []
        for i, bots in enumerate(LINEUPS, 1):
            out = os.path.join(root, f"L{i}.jsonl")
            files.append(out)
            if os.path.exists(out + ".done"):
                say(f"harvest L{i}: there already")
                continue
            self.run(f"bank-harvest-L{i}", [os.path.join(RELEASE, "bank"), "harvest", "--agent", self.a.file,
                                            "--tables", self.a.tables, "--load", "map", "--hands",
                                            str(self.a.harvest_hands), "--seed", str(HARVEST_SEED - 1 + i), "--bots",
                                            bots, "--out", out])
            open(out + ".done", "w").close()
        self.run("bank-mix", [self.a.python, os.path.join(BANK_DIR, "mix.py"), os.path.join(root, "cand.jsonl"),
                              "16"] + files)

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

    def pack(self):
        out = os.path.join(self.work, "results.zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for base, _dirs, names in os.walk(self.work):
                for n in names:
                    p = os.path.join(base, n)
                    rel = os.path.relpath(p, self.work)
                    if (rel == "results.zip" or rel.startswith("py-") or re.fullmatch(r"bank/L\d\.jsonl(\.done)?", rel)):
                        continue
                    z.write(p, rel)
        say(f"pack: {out}, {os.path.getsize(out) / 1e6:.1f} MB")


STEPS = ["check", "bindings", "split-training", "split-heldout", "split-report", "bank-harvest", "bank-build",
         "bank-check", "lbr6", "lbr6-wide", "pack"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("steps", nargs="+", choices=STEPS + ["all"], metavar="STEP")
    ap.add_argument("--file", required=True, help="the six-max 1,024M strategy file")
    ap.add_argument("--tables", required=True, help="the k200 bucket tables it was trained with")
    ap.add_argument("--work", default="~/mark3")
    ap.add_argument("--python", default=sys.executable, help="the project's Python (default this one)")
    ap.add_argument("--jobs", type=int, default=4, help="diag.py's processes")
    ap.add_argument("--threads", type=int, default=4, help="the bank's and lbr6's threads")
    ap.add_argument("--split-hands", type=int, default=6000, help="hands a table and run (whole decks of 6)")
    ap.add_argument("--harvest-hands", type=int, default=200_000, help="hands a lineup")
    ap.add_argument("--quotas", default=QUOTAS, help="the bank's quotas (default data/spot_bank's)")
    ap.add_argument("--tries", type=int, default=40, help="the bank's candidates solved at most a stratum")
    ap.add_argument("--fcpa6-deals", type=int, default=20_000)
    ap.add_argument("--wide-deals", type=int, default=2_000)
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


if __name__ == "__main__":
    main()
