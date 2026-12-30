"""The real file `five` at 50 and at 200 blinds: what one free machine trains and plays, and how all of them are read (README.md here).

    python3 real.py plan [N]            which machine has which depth, and the sizes
    python3 real.py check | play        called by free.sh, with W, BIN, MACHINE=3/18, FIVE, CARDS in the environment
    python3 real.py read [FOLDER]       only when every machine's rows are there: rows/machine-*.tar.xz, or folders of unpacked rows

Only the standard library."""

import glob
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
# The small form and the form as it was trained: all numbers the same (../../exam/thinker/FROZEN_FIVE.md).
SHA = {"8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d", "836d65675576004277efe0c12a0a2ad554f00750efb26f654220a176e46afe7f"}
READ = "never-all-in+near-all-in+tiny-first"
THINK = "streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
FREE = THINK.replace("&known=0.01", "")
WEAK = {"formula": 1316672, "amateur": 1316673, "learned": 1316674}
STRONG = 1316601
# The cards: plain play, thinking among strangers, thinking at the weak tables. The seeds of the trainings are 1,320,765 with the machine's number behind it (132076503).
CARDS = {50: (1320759, 1320761, 1320762), 200: (1320760, 1320763, 1320764)}
TRAIN = 1320765
PRACTICE_CARDS = 1320780
# sessions of 300 hands among strangers, at each weak kind; numbers of 100 hands with the thinking among strangers, at each weak kind; rounds of the stranger, of the lender
SIZES = {50: (9000, 4000, 100, 50, 20_000_000, 40_000_000), 200: (9000, 4000, 100, 50, 20_000_000, 20_000_000)}
TINY = (24, 12, 1, 1, 60_000, 60_000)
PLAIN = ("five", "loan", "lab")                                    # the file; the file with the lender's play before the flop; the lender alone
ARMS = {"five": ("today", "free"), "loan": ("today", "free"), "lab": ("today",)}


def depth_of(machine):
    """Every other machine: 1, 3, 5 ... have 50 blinds, 2, 4, 6 ... have 200."""
    return 50 if machine % 2 else 200


class Machine:
    def __init__(self):
        self.w, self.bin = os.environ["W"], os.environ.get("BIN", "")
        self.number = int(os.environ["MACHINE"].split("/")[0])
        self.practice = bool(os.environ.get("PRACTICE"))
        self.depth = int(os.environ["DEPTH"]) if self.practice and "DEPTH" in os.environ else depth_of(self.number)
        self.sizes = TINY if self.practice else SIZES[self.depth]
        self.cards = (PRACTICE_CARDS,) * 3 if self.practice else CARDS[self.depth]
        self.threads = os.environ.get("T", "4")
        self.rows = os.path.join(self.w, "rows")
        os.makedirs(self.rows, exist_ok=True)

    def say(self, text):
        print(time.strftime("%FT%TZ", time.gmtime()), text, flush=True)
        with open(os.path.join(self.w, "steps.txt"), "a") as f:
            print(time.strftime("%FT%TZ", time.gmtime()), text, file=f)

    def run(self, out, *words):
        """Writes what a program says to `out`, which is there only when the program has ended well."""
        if os.path.exists(out) and os.path.getsize(out):
            return
        with open(out + ".part", "w") as f, open(out + ".err", "w") as err:
            code = subprocess.run(words, stdout=f, stderr=err).returncode
        if code:
            raise SystemExit(f"{os.path.basename(out)} FAILED ({code}): " + open(out + ".err").read()[-300:])
        os.replace(out + ".part", out)
        os.remove(out + ".err")

    # ----- the lab files -----

    def groups(self, name, seed):
        folder = os.path.join(self.w, name)
        if not os.path.exists(folder + ".done"):
            self.run(folder + ".txt", f"{self.bin}/abstraction-build", "build", "--buckets", "30", "--seed", str(seed), "--threads", self.threads, "--out", folder)
            open(folder + ".done", "w").write("ok")
        return folder

    def train(self, name, groups, seed, rounds):
        file = os.path.join(self.w, name + ".bps")
        if os.path.exists(file):
            return
        spec = {"players": 6, "stack_bb": self.depth, "menu": "six-mwi", "limp": "merged", "abstraction": os.path.abspath(groups),
                "training": {"seed": 1, "threads": int(self.threads), "compact_scale": 100.0, "regret_floor": -3100000.0, "dense": {}, "linear": [500, 20000]}}
        with open(os.path.join(self.w, name + ".json"), "w") as f:
            json.dump(spec, f)
        began = time.time()
        env = dict(os.environ, ROUNDS_IN_ALL=str(rounds))
        with open(os.path.join(self.w, name + ".jsonl"), "w") as out, open(os.path.join(self.w, name + ".err"), "w") as err:
            words = [f"{self.bin}/examples/hands_lab", "train", name + ".json", "128", str(seed), str(rounds), "20000", "1", name + ".bps"]
            code = subprocess.run(words, stdout=out, stderr=err, cwd=self.w, env=env).returncode
        if code:
            raise SystemExit(f"the training of {name} FAILED ({code}): " + open(os.path.join(self.w, name + ".err")).read()[-300:])
        os.replace(os.path.join(self.w, name + "-1.bps"), file)
        self.say(f"trained {name}: {rounds} rounds in {(time.time() - began) / 60:.0f} minutes")

    # ----- the names -----

    def file(self, name):
        path, tables = {"five": (os.environ["FIVE"], os.environ["CARDS"]), "lab": (f"{self.w}/lender.bps", f"{self.w}/k30"), "stranger": (f"{self.w}/stranger.bps", f"{self.w}/k30s")}[name]
        return f"blueprint:{path}?tables={tables}&read={READ}&map=1"

    def plain(self, name):
        return f"borrow:{self.file('five')}|{self.file('lab')}&when=pre" if name == "loan" else self.file(name)

    def play(self):
        d, (strong, weak, numbers, weak_numbers, stranger_rounds, lender_rounds) = self.depth, self.sizes
        self.say(f"machine {self.number}: {d} blinds")
        self.train("stranger", self.groups("k30s", 1320748), TRAIN * 100 + self.number, stranger_rounds)
        self.train("lender", self.groups("k30", 1), TRAIN * 100 + 50 + self.number, lender_rounds)
        tables = [("strong", "strong:" + self.file("stranger"), STRONG)] + [(k, k, s) for k, s in WEAK.items()]
        for name, table, players in tables:
            sessions = (strong if name == "strong" else weak) // 6
            for p in range(6):
                first = self.number * 1_000_000 + p * sessions
                self.run(f"{self.rows}/plain-{d}-{name}-{p}.json", f"{self.bin}/exam", "play", "--seed", str(players), "--table", table, "--stacks", str(d), "--stream", str(self.cards[0]),
                         "--arms", ",".join(self.plain(x) for x in PLAIN), "--sessions", str(sessions), "--first", str(first), "--threads", self.threads)
        self.say("the plain files have played")
        # In rounds over all tables and files, so that a machine that is stopped early has something of everything.
        for piece in range(0, max(numbers, weak_numbers), 10):
            for name, table, players in tables:
                most = numbers if name == "strong" else weak_numbers
                if piece >= most:
                    continue
                for base in PLAIN:
                    arms = ",".join(f"over:{THINK if a == 'today' else FREE}@{self.plain(base)}" for a in ARMS[base])
                    self.run(f"{self.rows}/think-{d}-{name}-{base}-{piece:03}.jsonl", f"{self.bin}/examples/forks", "--plain", self.plain(base), "--arms", arms,
                             "--seed", str(self.cards[1 if name == "strong" else 2]), "--table", table, "--players", str(players), "--stacks", str(d), "--ways", "own,all", "--whole-from", "20",
                             "--pairs", "20" if self.practice else "300", "--hands", "20" if self.practice else "100", "--first", str(self.number * 1000 + piece), "--count", str(min(10, most - piece)), "--threads", self.threads, "--each", "no")
            self.say(f"the thinking has played {piece + 10} numbers a table")


def check():
    m = Machine()
    if not m.practice:
        h = hashlib.sha256()
        with open(os.environ["FIVE"], "rb") as f:
            for block in iter(lambda: f.read(1 << 24), b""):
                h.update(block)
        if h.hexdigest() not in SHA:
            raise SystemExit(f"{os.environ['FIVE']} isn't `five`: sha256 {h.hexdigest()}")
        free = os.statvfs(m.w)
        if free.f_bavail * free.f_frsize < 20 << 30 and not os.path.exists(f"{m.w}/lender.bps"):
            raise SystemExit("under 20 GB of free disk")
    if m.depth == 200 and open("/proc/sys/vm/overcommit_memory").read().strip() != "1":
        raise SystemExit("the tree at 200 blinds reserves more memory than it touches: echo 1 > /proc/sys/vm/overcommit_memory (as root), then the start line again")
    print(f"machine {m.number}: {m.depth} blinds, {m.sizes}")


# ----- reading -----

def mean(x):
    n = len(x)
    m = sum(x) / n
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n) if n > 1 else float("nan")


def rows_of(source):
    """{file name: text} of one machine."""
    if os.path.isdir(source):
        return {os.path.basename(f): open(f).read() for f in glob.glob(os.path.join(source, "*.json*")) if not f.endswith((".part", ".err"))}
    with tarfile.open(source) as t:
        return {os.path.basename(x.name): io.TextIOWrapper(t.extractfile(x), "utf-8").read() for x in t if x.isfile()}


def machine_figures(rows, depth, table):
    """One machine's figures, bb/100 with one standard error over its sessions and numbers: what `free`, the loan, both and the lab's whole file win more than today's thinking over `five`."""
    plain = [json.loads(v) for k, v in rows.items() if k.startswith(f"plain-{depth}-{table}-")]
    if not plain:
        return None
    n = sum(p["sessions"] for p in plain)
    minus = {}
    for p in plain:
        for m in p["minus"]:
            s = minus.setdefault((m["a"], m["b"]), [0.0, 0.0])
            s[0] += m["sums"][0]
            s[1] += m["sums"][1]

    def played(a):          # arm a minus `five`, without the thinking
        s = minus[0, a]
        m = s[0] / n
        return -m, math.sqrt((s[1] / n - m * m) / (n - 1))

    adds = {}
    for base in PLAIN:
        lines = [json.loads(x) for k, v in sorted(rows.items()) if k.startswith(f"think-{depth}-{table}-{base}-") for x in v.splitlines()]
        for i, arm in enumerate(ARMS[base]):
            adds[base, arm] = {r["number"]: r["arms"][i]["ways"][2] / r["hands"] for r in lines}
    whole = sorted(set.intersection(*(set(a) for a in adds.values())))
    of = {k: [a[x] for x in whole] for k, a in adds.items()}
    today = of["five", "today"]

    def more(key, base=None):
        m, e = mean([x - y for x, y in zip(of[key], today)])
        if base is None:
            return m, e
        p = played(base)
        return p[0] + m, math.hypot(p[1], e)

    return {"numbers": len(whole), "sessions": n, "the thinking adds to five": mean(today),
            "without thinking: the loan minus five": played(1), "without thinking: the lab's file minus five": played(2),
            "free minus today": more(("five", "free")), "loan minus today": more(("loan", "today"), 1), "both minus today": more(("loan", "free"), 1),
            "THE LAB'S WHOLE FILE minus today": more(("lab", "today"), 2)}


def together(figures):
    """The machines' figures weigh alike. The error is the larger of two: what the hands say, and how far the machines, each with files of its own, lie apart."""
    m = sum(f[0] for f in figures) / len(figures)
    hands = math.sqrt(sum(f[1] ** 2 for f in figures)) / len(figures)
    apart = mean([f[0] for f in figures])[1]
    return m, max(hands, apart) if len(figures) > 2 else hands, hands, apart


def read(sources):
    machines = [rows_of(s) for s in sources]
    for depth in (50, 200):
        seen = {t: [x for m in machines if (x := machine_figures(m, depth, t))] for t in ("strong", *WEAK)}
        if not all(seen.values()):
            continue
        if len({(x["numbers"], x["sessions"]) for x in seen["strong"]}) > 1:
            print("THE MACHINES HAVE PLAYED DIFFERENT SIZES. Not every row is there")
        weak = [{k: ((a[k][0] + b[k][0] + c[k][0]) / 3, math.sqrt(a[k][1] ** 2 + b[k][1] ** 2 + c[k][1] ** 2) / 3) for k in a if isinstance(a[k], tuple)} for a, b, c in zip(*(seen[k] for k in WEAK))]
        for table, of in (("strong", seen["strong"]), ("weak, the mean of the three", weak), *((k, seen[k]) for k in WEAK)):
            print(f"\n{depth} blinds, {table} ({len(of)} machines)")
            for k in of[0]:
                if isinstance(of[0][k], tuple):
                    m, e, hands, apart = together([x[k] for x in of])
                    print(f"  {k:46} {m:+7.2f} ± {e:.2f}   (by the hands {hands:.2f}, by the machines {apart:.2f})")


def plan(n):
    for d, (a, b, c, e, f, g) in SIZES.items():
        who = [m for m in range(1, n + 1) if depth_of(m) == d]
        print(f"{d} blinds: machines {who}")
        print(f"  each: a stranger of {f:,} rounds and a lender of {g:,}; plain play {a:,} sessions among strangers, {b:,} at each weak kind; the thinking {c * 100:,} hands among strangers, {e * 100:,} at each weak kind, for each of five bots")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "plan":
        plan(int(sys.argv[2]) if len(sys.argv) > 2 else 18)
    elif what == "check":
        check()
    elif what == "play":
        Machine().play()
    elif what == "read":
        read(sys.argv[2:] or sorted(glob.glob(os.path.join(HERE, "rows", "machine-*.tar.xz"))))
    else:
        raise SystemExit(__doc__)
