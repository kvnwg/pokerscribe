"""The braver council on the real file, on one machine (README.md): one queue of small pieces for several workers. A piece is one call of the two workers' own scripts
(../fielded/run.sh, ../safety/run.sh) in a folder of its own, with their rules, seeds and forms. Here is only who plays which piece when.

    play.py build                 # the council's programs
    play.py play                  # every piece that isn't there yet, the safety's first, then the forms, then the credits
    play.py list                  # the queue and its minutes, as reckoned in README.md
    play.py gather FROM TO        # at home: the archives in FROM (after `lab.py rows`: FROM/rows), laid out in TO as the two workers' readers want them

OUT: the job's folder. T: the machine's cores. EACH: cores a worker. NAMES: the folder with NAME.bps and NAME.cards, NAME in FILE_NAME. SMALL=1: a few pieces in miniature, on practice seeds.

A finished piece is one archive, rows/PIECE.tar.xz, and goes to the bucket at once. A machine that takes over plays what isn't there. A piece that fails is played once more at the end; if it
fails again, all the others are played and then this step says that it failed. steps.txt and times.txt say which pieces are whole and how long they took, never a figure. Standard library only."""
import json
import os
import shutil
import subprocess
import sys
import tarfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
FIELDED, SAFETY = (os.path.join(HERE, "..", x) for x in ("fielded", "safety"))
SMALL = os.environ.get("SMALL") == "1"
KINDS = ["formula", "amateur", "learned", "gut", "folk"]            # the order of ../fielded/run.sh, whose cards go up by one a kind
WEAK = {"small:1": "small1", "gives:6": "gives6", "limps:1": "limps1", "stays": "stays", "stabs:6": "stabs6"}
OLD, NEW = "trap6+fcpa6", "fc6+trap-turn+trap-half+trap-river+half6+trap-all"
SEARCH, PRICES, PAY, BESIDE, LIVE, LIVE_BESIDE = (1320411, 1320412, 1320413, 1320414, 1320415, 1320416) if SMALL else (1320362, 1320363, 1320364, 1320365, 1320366, 1320367)
READ = "never-all-in+near-all-in+tiny-first"


# --- the pieces ---------------------------------------------------------------------------------------------------

def safety(name, *steps, needs=(), env=None, cost=1.0):
    return {"name": name, "script": "safety", "steps": list(steps), "needs": list(needs), "env": env or {}, "cost": cost}


def tables(part, kind, k, forms, cost):
    """The K-th 20 sessions of one kind, as one round of ../fielded/run.sh: the same sessions as its own rounds of 8, in fewer starts."""
    env = {"FORMS": forms, "FIRST": str(70000 + 20 * k), "N": "20", "KINDS": kind, "ROUNDS": "1", "ROWS": "rows", **({"PRACTICE": "1", "N": "2"} if SMALL else {})}
    return {"name": f"{part}-{kind}-{k:02d}", "script": "fielded", "steps": ["tables"], "needs": [], "env": env, "cost": cost, "to": (part, kind, k)}


def parts(count, each):
    return [(k, min(each, count - k)) for k in range(0, count, each)]


def queue():
    S = SMALL
    weak = [safety(f"weak-{n}", f"weak:{how}", cost=COST["weak"]) for how, n in WEAK.items()]
    slots, few, wide, two = (2, 2, 2, 2) if S else (16, 8, 50, 2)       # sessions of notes, of the search, wide-T's deals, and how many sessions a piece plays
    look = 4 if S else 100
    search, more, price = [], [], []
    for k, n in parts(few, two):
        at = {"FIRST": str(k)}
        for w, who, d in (("", f"{OLD}+{NEW}", look), ("-wide", f"{OLD}+wide-t", wide)):
            search += [safety(f"search{w}-file-{k:02d}", f"plainfile:{who}:{SEARCH}:{d}:{n}", env=at, cost=COST["strike" + w] * n * d * len(who.split("+"))),
                       safety(f"search{w}-small1-{k:02d}", f"strike:small1:agreed:{who}:{SEARCH}:{d}:{n}", needs=["weak-small1"], env=at, cost=COST["strike" + w] * n * d * len(who.split("+")))]
        for n_ in list(WEAK.values())[1:]:
            more.append(safety(f"more-{n_}-{k:02d}", f"strike:{n_}:agreed:trap6+{{first}}+{{second}}:{SEARCH}:{look}:{n}", needs=[f"weak-{n_}", "search"], env=at, cost=COST["strike"] * n * look * 3))
    for k, n in parts(slots, two):
        at = {"FIRST": str(k)}
        for deals, ways, most in ((6, ("agreed", "plain"), 2),) if S else ((300, ("today", "agreed"), 16), (200, ("average", "plain"), 8)):
            if k >= most:
                continue
            price.append(safety(f"price-{deals}-file-{k:02d}", f"plainfile:{OLD}+{{first}}:{PRICES}:{deals}:{n}", needs=["search"], env=at, cost=COST["strike"] * n * deals * 3))
            for way, (notes, who) in ((w, x) for w in ways for x in (("small1", f"{OLD}+{{first}}"), ("gives6", "trap6+{first}"))):
                price.append(safety(f"price-{way}-{notes}-{k:02d}", f"strike:{notes}:{way}:{who}:{PRICES}:{deals}:{n}", needs=[f"weak-{notes}", "search"], env=at, cost=COST["strike"] * n * deals * len(who.split("+"))))
    pay = [safety(f"pay-five-{k:03d}", f"pay:{PAY}:{n} --first {k}", cost=COST["pay"] * n) for k, n in parts(2 if S else 600, 1 if S else 100)]
    pay += [safety(f"pay-{kind}", f"paybeside:{BESIDE}:{1 if S else 100}", env={"KINDS": kind}, cost=COST["pay"] * 100) for kind in KINDS[:3]]
    lone = [safety(f"lone-{way}-{kind}-{k}", f"lone:{way}:{OLD}+{{first}}:{4 if S else 300}:{n} --first {k}", needs=["search"], env={"KINDS": kind}, cost=COST["lone"] * n)
            for way in ("today", "agreed") for kind in KINDS[:3] for k, n in parts(2 if S else 8, 4)]
    live, n = [], 2 if S else 20
    for k in range(0, 1 if S else 40, n):
        for who, m in (("file", "0.5"), *((w, m) for m in ("0.5", "1") for w in ("today", "bold", "v2"))):
            live.append(safety(f"live-{who}-{m}-{k:02d}", f"live:{who}:trap6:{m}:{LIVE}:{n} --first {k}", cost=COST["live"] * n))
            live += [safety(f"live-{who}-{m}-{kind}-{k:02d}", f"livebeside:{who}:trap6:{m}:{LIVE_BESIDE}:{n} --first {k}", env={"KINDS": kind}, cost=COST["beside"] * n) for kind in KINDS[:3] if m == "0.5"]
    rounds = 1 if S else 20
    forms = [tables("forms", kind, k, os.path.join(FIELDED, "forms.txt"), COST[kind] * 2.5) for k in range(rounds) for kind in KINDS]
    credit = [tables("credit", kind, k, os.path.join(HERE, "credit.txt"), COST[kind] * .86 * 2.5) for k in range(1 if S else 4) for kind in KINDS]
    first = weak + [x for x in forms if x["name"].endswith("-00")]          # one piece of each kind at once: what can't be played shows early
    rest = search + more + price + pay + live + lone + forms + credit
    every = first + [x for x in rest if x not in first]
    return [x for x in every if x["name"] in TRIED] if S else every


# In miniature: one piece of every kind, two where the next sessions are joined to the first
TRIED = """weak-small1 weak-gives6 forms-formula-00 forms-folk-00 search-file-00 search-small1-00 search-wide-file-00 search-wide-small1-00 more-gives6-00 price-6-file-00 price-agreed-small1-00
price-plain-gives6-00 pay-five-000 pay-five-001 pay-formula live-file-0.5-00 live-file-0.5-amateur-00 live-bold-0.5-00 live-v2-1-00 live-bold-0.5-amateur-00 lone-agreed-formula-0 credit-formula-00 credit-folk-00""".split()


# Core minutes (README.md, "The time"): eight sessions at a table with the six forms, the notes of one way to look weak, a deal from six seats for one attacker, or a session
COST = {"formula": 9, "amateur": 9, "learned": 6, "gut": 15, "folk": 19, "weak": 6, "strike": 0.017, "strike-wide": 0.055, "pay": 0.4, "lone": 8, "live": 1, "beside": 1}
RENTED = 1.2        # so many minutes of a rented core for one of ours, when all 64 are busy


# --- one piece ----------------------------------------------------------------------------------------------------

def out(*x):
    return os.path.join(os.environ["OUT"], *x)


LOCK = threading.Lock()


def say(line, to="steps.txt"):
    with LOCK, open(out(to), "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%FT%TZ ', time.gmtime()) if to == 'steps.txt' else ''}{line}\n")


def archive(name):
    return out("rows", f"{name}.tar.xz")


def unpack(name, to):
    with tarfile.open(archive(name)) as tar:
        tar.extractall(to)


def a_piece(x, each):
    """The script's own call in an empty folder, looked over, and packed whole."""
    at = out("work", x["name"])
    shutil.rmtree(at, ignore_errors=True)
    os.makedirs(at)
    choice = {}
    for n in x["needs"]:
        if n == "search":
            choice = chosen()
        else:
            unpack(n, at)           # the notes that this strike is dealt against
    before = {os.path.join(d, f) for d, _, fs in os.walk(at) for f in fs}
    file = os.path.join(os.environ["NAMES"], os.environ["FILE_NAME"])
    steps = [y for s in x["steps"] if (y := with_notes(s.format(**choice) if choice else s, at, int(x["env"].get("FIRST", 0))))]
    env = {**os.environ, **x["env"]}
    if x["script"] == "safety":
        env.update(OUT=at, T=str(each), FILE=file + ".bps", TABLES=file + ".cards", BIN=os.path.join(ROOT, "engine/target/release"))
        cmd = ["bash", os.path.join(SAFETY, "run.sh"), *steps] if steps else ["true"]
    else:
        os.symlink(os.path.join(ROOT, "engine/target/release/examples"), os.path.join(at, "bin"))
        env.update(THREADS=str(each), FILE=f"{file}.bps?tables={file}.cards&read={READ}&map=1")
        cmd = ["bash", os.path.join(FIELDED, "run.sh"), at, *steps]
    with open(os.path.join(at, "said.txt"), "w") as log:
        child = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        _, status, used = os.wait4(child.pid, 0)
        child.returncode = os.waitstatus_to_exitcode(status)
    made = sorted(f for d, _, fs in os.walk(at) for n in fs if (f := os.path.join(d, n)) not in before and not os.path.islink(f) and os.path.dirname(f) != at and "/bin/" not in f)
    if steps:
        whole(x, at, made, child.returncode)
    os.makedirs(out("rows"), exist_ok=True)
    with tarfile.open(archive(x["name"]) + ".part", "w:xz") as tar:
        for f in made:
            tar.add(f, os.path.relpath(f, at))
    os.replace(archive(x["name"]) + ".part", archive(x["name"]))
    shutil.rmtree(at)
    return used


def with_notes(step, at, first):
    """The strike with as many sessions of notes as there are: in some, the councils never open, and then a way to look weak has fewer than were asked for. None: not one of them is there."""
    if not step.startswith("strike:"):
        return step
    head, count = step.rsplit(":", 1)
    with open(os.path.join(at, "notes", step.split(":")[1] + ".slots"), encoding="utf-8") as f:
        count = min(int(count), sum(1 for y in f if y.strip()) - first)
    return f"{head}:{count}" if count > 0 else None


def whole(x, at, made, code):
    """The scripts go on after a failure and end well, so what they wrote is looked at: every line of their log, and the rows."""
    with open(os.path.join(at, "steps.txt"), encoding="utf-8") as f:
        lines = f.read().split("\n")[:-1]
    if x["name"].startswith("weak"):
        good = not any(": 0 sessions" in s for s in lines) and any(f.endswith(".txt") and os.path.getsize(f) for f in made)
    elif x["script"] == "safety":
        good = all(s.endswith(": 0") for s in lines) and len([f for f in made if f.endswith(".csv") and os.path.getsize(f)]) > 0
    else:
        good = [os.path.getsize(f) > 0 for f in made if f.endswith(".csv")] == [True]
    if code or not good:
        logs = [os.path.join(d, f) for d, _, fs in os.walk(at) for f in fs if f.endswith((".log", ".txt")) and "notes" not in d]
        tail = " | ".join(open(f, encoding="utf-8", errors="replace").read()[-200:] for f in logs)
        raise RuntimeError(" ".join(tail.split())[-600:])


def chosen():
    """Which new strikes are priced, by ../safety/README.md: the best of the new ones against `agreed` in the search, and the second best. wide-T is told in the reading and never priced here."""
    with CHOICE:
        at = out("work", "choice")
        if not os.path.exists(os.path.join(at, "choice.json")):
            shutil.rmtree(at, ignore_errors=True)
            for n in ("weak-small1", *(y["name"] for y in ALL if y["name"].startswith(("search-file", "search-small1")))):
                unpack(n, at)
            code = ("import sys, json; sys.path.insert(0, sys.argv[1]); import read as R; s = R.Strikes(sys.argv[2]); "
                    "x = {k[2]: s.worth(k)['worth'][0] for k in s.rows if k[2] not in R.USUAL}; print(json.dumps(sorted(x, key=lambda k: -x[k])[:2]))")
            folder = os.path.join(at, "strikes", os.listdir(os.path.join(at, "strikes"))[0])
            got = json.loads(subprocess.run([sys.executable, "-c", code, SAFETY, folder], check=True, capture_output=True, text=True).stdout)
            with open(os.path.join(at, "choice.json"), "w", encoding="utf-8") as f:
                json.dump(dict(zip(("first", "second"), got)), f)
            say("the new strikes are chosen")
        with open(os.path.join(at, "choice.json"), encoding="utf-8") as f:
            return json.load(f)


CHOICE, ALL = threading.Lock(), []
LOOKS = ("search-file", "search-small1", "weak-small1")        # the pieces that must be whole before a strike is chosen


# --- the queue ----------------------------------------------------------------------------------------------------

def play():
    ALL[:] = queue()
    cores, each = int(os.environ["T"]), int(os.environ.get("EACH", 4))
    workers = max(1, cores // each)
    there = {x["name"] for x in ALL if os.path.exists(archive(x["name"]))}
    left, turn, lost, busy = [x for x in ALL if x["name"] not in there], threading.Condition(), {}, set()
    looks = {x["name"] for x in ALL if x["name"].startswith(LOOKS)}
    say(f"{len(ALL)} pieces, {len(there)} of them there already, {workers} workers with {each} threads each")
    asks = lambda x: set().union(*(looks if n == "search" else {n} for n in x["needs"]))

    def take():
        with turn:
            while True:
                for x in list(left):
                    if gone := asks(x) & set(lost):
                        left.remove(x)
                        lost[x["name"]] = f"it needs {', '.join(sorted(gone))}"
                    elif asks(x) <= there:
                        left.remove(x)
                        busy.add(x["name"])
                        return x
                if not left and not busy:
                    return None
                turn.wait(5)

    def work(worker):
        while x := take():
            name, began, why = x["name"], time.time(), None
            try:
                used = a_piece(x, each)
            except Exception as e:      # noqa: BLE001  whatever it was, the other pieces are played
                why = " ".join(f"{type(e).__name__}: {e}".split())[-700:]
            with turn:
                busy.discard(name)
                if why is None:
                    there.add(name)
                elif x.get("again"):
                    lost[name] = why
                else:
                    left.append({**x, "again": True})
                turn.notify_all()
            if why is None:
                took = time.time() - began
                say(json.dumps({"piece": name, "began": round(began), "seconds": round(took, 1), "cpu": round(used.ru_utime + used.ru_stime, 1), "gb": round(used.ru_maxrss / 1e6, 2), "worker": worker}), "times.txt")
                say(f"{name}: whole, {took / 60:.1f} minutes")
            else:
                say(f"{name}: IT FAILED" + (" TWICE" if x.get("again") else ", and is played once more at the end"))
                with open(out("work", "failed.txt"), "a", encoding="utf-8") as f:
                    f.write(f"{name}: {why}\n")

    threads = [threading.Thread(target=work, args=(w,)) for w in range(1, workers + 1)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    if lost:
        sys.exit(f"NOT PLAYED: {', '.join(sorted(lost))}. The first reason: {next(iter(lost.values()))}")
    say("ALL PIECES ARE WHOLE")


def listed():
    total, by = 0.0, {}
    for x in queue():
        part = x["name"].split("-")[0]
        n, m = by.get(part, (0, 0.0))
        by[part] = n + 1, m + x["cost"]
        total += x["cost"]
    for part, (n, m) in by.items():
        print(f"{part}: {n} pieces, {m:.0f} core minutes, {m * RENTED / 64:.1f} minutes of the machine")
    print(f"together {total:.0f} core minutes, {total * RENTED / 64:.0f} minutes of 64 cores")


def gather(from_, to):
    """safety/: as ../safety/run.sh lays its rows out. forms/: the sessions of ../fielded/run.sh. credit/: the credits beside the same sessions of the forms, for ../fielded/read.py."""
    here, missing = [], []
    for x in queue():
        (here if os.path.exists(os.path.join(from_, x["name"] + ".tar.xz")) else missing).append(x)
    for x in here:
        with tarfile.open(os.path.join(from_, x["name"] + ".tar.xz")) as tar:
            for m in tar.getmembers():
                if x["script"] == "safety":
                    at = os.path.join(to, "safety", m.name)
                else:
                    part, kind, k = x["to"]
                    at = os.path.join(to, part, f"{kind}-{k:02d}.{m.name.rsplit('.', 1)[1]}")
                os.makedirs(os.path.dirname(at), exist_ok=True)
                data = tar.extractfile(m).read()
                if os.path.exists(at) and at.endswith(".csv"):      # the next sessions of the same table: under the same head
                    with open(at, "rb") as f:
                        head = f.readline()
                    if not data.startswith(head):
                        sys.exit(f"{at}: another head in {x['name']}")
                    data = data[len(head):]
                with open(at, "ab") as f:
                    f.write(data)
    beside(to)
    print(f"{len(here)} pieces are here" + (f", {len(missing)} aren't: {' '.join(x['name'] for x in missing)}" if missing else ", and none is missing"))


def beside(to):
    """The plain file plays in both parts on the same cards. If its rows differ anywhere, the two parts can't be compared, and nothing is laid out."""
    folder = os.path.join(to, "credit")
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
        if not f.endswith(".csv") or f.startswith("with-") or not os.path.exists(os.path.join(to, "forms", f)):
            continue
        a, b = (open(os.path.join(to, x, f), encoding="utf-8").read().splitlines() for x in ("forms", "credit"))
        arm = a[0].split(",").index("arm")
        plain = lambda rows: [r for r in rows[1:] if r.split(",")[arm] == "plain"]
        if a[0] != b[0] or not plain(a) or plain(a) != plain(b):
            sys.exit(f"{f}: the plain file's rows differ between the forms and the credits")
        os.makedirs(os.path.join(to, "together"), exist_ok=True)
        with open(os.path.join(to, "together", f), "w", encoding="utf-8") as g:
            g.write("\n".join(a + [r for r in b[1:] if r.split(",")[arm] != "plain"]) + "\n")
    forms, more = (dict(x.split() for x in open(p, encoding="utf-8") if x.strip()) for p in (os.path.join(FIELDED, "forms.txt"), os.path.join(HERE, "credit.txt")))
    of = {"today": forms["today"], "agreed-7.5": forms["bold-agreed"], "V2-5": forms["V2"], **more}
    for name, first in (("less-today", "today"), ("less-agreed-7.5", "agreed-7.5"), ("less-V2-5", "V2-5")):
        family = [k for k in of if name == "less-today" or k.split("-")[0] == first.split("-")[0]]
        with open(os.path.join(to, f"{name}.txt"), "w", encoding="utf-8") as g:
            g.writelines(f"{k} {of[k]}\n" for k in [first, *(k for k in family if k != first)])


if __name__ == "__main__":
    what = sys.argv[1:]
    if what == ["build"]:
        subprocess.run(["cargo", "build", "--release", "--locked", "-p", "council", "--examples"], cwd=os.path.join(ROOT, "engine"), check=True)
    elif what == ["play"]:
        play()
    elif what == ["list"]:
        listed()
    elif what[:1] == ["gather"] and len(what) == 3:
        gather(*what[1:])
    else:
        sys.exit(__doc__)
