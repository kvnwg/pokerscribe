"""Step X: today's best bot whose rule rests after strange bets (`unless=odd`) against today's best bot, both in one chair (README.md). Standard library only, $0.

    SET=3 python3 x.py play      # what set 3 plays. It finds or makes everything it needs, saves by itself, and the same command goes on after a stop
    python3 x.py sets            # who plays what, and about how long it takes
    python3 x.py times           # how far the rows here are and what they cost, never a result
    python3 x.py collect BRANCH [BRANCH ..]   # fetches the rows that the machines pushed, unread
    python3 x.py read            # the page with the answer. It says nothing until every row is there
    python3 x.py read --now      # once, if the machines are needed before they are through: what is there, if it is half of every table that the rule asks (README.md)

SET=0: a trial on practice seeds with two sessions a table, on big-tree (BASE=big-tree), never counted. W: the folder for programs, tables and rows (~/step-x-lab). HOMEREPO: where the
rows are committed, on the branch that is checked out there. NOPUSH=1 keeps them here. T: threads. BIN: programs that are built already (a trial only).
"""
import glob
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../../../.."))
os.environ["W"] = W = os.path.abspath(os.path.expanduser(os.environ.get("W") or "~/step-x-lab"))
HOME = os.environ.get("HOMEREPO") or "/home/user/pokerscribe"
KIT = os.path.join(ROOT, "docs/research/runs/exam/thinker/kit")
sys.path.insert(0, KIT)
import kit as K        # noqa: E402  the exam's own kit: files by their sha256, card tables by their recipe

MINE = json.load(open(os.path.join(HERE, "settings.json"), encoding="utf-8"))
SET = os.environ.get("SET", "")
TRIAL = SET == "0"
ROWS = os.path.join(W, "trial" if TRIAL else "rows")
PLACE = "docs/research/runs/adapting/x/rows"


def exam():
    """The files, the card tables and the words of the bots, as the exam's kit has them."""
    cfg = json.load(open(os.path.join(KIT, "settings-NEXT.json"), encoding="utf-8"))
    return {**cfg, "file": os.environ.get("BASE", cfg["file"]) if TRIAL else cfg["file"]}


def bots(cfg):
    """Today's best bot without its mend for very big raises, as it sat its exam, and the same with the rule that rests."""
    file = "{}?tables={}&read={}&map=1".format(*K.place_of(cfg, cfg["file"]), cfg["read"])
    best = lambda more: f"both:council:{file}&{cfg['council']}|over:{cfg['searchers']['D']['search']}{more}@blueprint:{file}"
    return "blueprint:" + file, best("&" + MINE["word"]), best("")


def command(cfg, table, first, count, program):
    t, seeds = MINE["tables"][table], MINE["practice" if TRIAL else "counted"]
    plain, new, old = bots(cfg)
    who = t.get("table")
    if not who:
        at, cards = K.place_of(cfg, table)
        who = f"strong:plcp:{at}?tables={cards}" if at.endswith(".plcp") else f"strong:blueprint:{at}?tables={cards}&read={cfg['strangers read']}&map=1"
    return [str(x) for x in [program, "--plain", plain, "--arms", f"more:{new} than {old}", "--table", who, "--players", seeds["people" if who.startswith("folk") else "players"],
                             "--seed", seeds["deals"], "--hands", MINE["session"], "--first", t["from"] + first, "--count", count, "--pairs", cfg["pairs"], "--ways", t["ways"],
                             "--whole-from", cfg["whole_from"], "--rivers", "whole", "--threads", threads(), *([] if TRIAL else ["--each", "no"])]]


def threads():
    return int(os.environ.get("T", 4))


def plays(which):
    if which == "0":
        return [[t, 0, 1] for t in MINE["tables"] if t != "bot" and (t not in ("small", "second") or os.path.exists(K.place_of(exam(), t)[0]))]
    return MINE["sets"][which]["plays"]


def log(text):
    os.makedirs(W, exist_ok=True)
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + text
    print(line, flush=True)
    with open(os.path.join(W, "steps.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def git(*what, where=ROOT):
    return subprocess.run(["git", "-C", where, *what], capture_output=True, text=True)


def fail(text):
    log("FAILED: " + text)
    save("FAILED")
    sys.exit(1)


def save(headline):
    """The rows so far as one archive, unread, on the branch that is checked out in HOMEREPO."""
    if TRIAL or os.environ.get("NOPUSH") or not SET:
        return
    to = os.path.join(HOME, PLACE)
    os.makedirs(to, exist_ok=True)
    shutil.copyfile(os.path.join(W, "steps.txt"), os.path.join(to, f"set-{SET}.steps.txt"))
    with tarfile.open(os.path.join(to, f"set-{SET}.tar.xz"), "w:xz") as tar:
        for g in sorted(glob.glob(os.path.join(ROWS, "*.jsonl"))) + sorted(glob.glob(os.path.join(ROWS, "*.json"))):
            tar.add(g, os.path.basename(g))
    end = os.environ.get("TRAILER") or "Co-Authored-By: Claude <noreply@anthropic.com>"
    for wait in (5, 10, 20, 0):
        git("add", PLACE, where=HOME)
        if git("diff", "--cached", "--quiet", "--", PLACE, where=HOME).returncode:
            git("commit", "-qm", f"STEP X, set {SET}: {headline}, unread", "-m", end, "--", PLACE, where=HOME)
        if not git("push", "-q", "origin", "HEAD", where=HOME).returncode:
            return
        time.sleep(wait)
    log(f"PUSH FAILED, the rows are committed in {HOME}: push that branch by hand")


def find(cfg, needed):
    """Card tables and the outside bot's file that a machine has already from the exams, linked into W. Card tables are held against their sha256s, the file by ``kit.ready``."""
    for name in sorted({cfg["files"][f]["cards"] for f in needed} & set(cfg["cards"])):
        to = os.path.join(W, "cards", name)
        for at in [] if os.path.exists(to) else sorted(glob.glob(os.path.expanduser(f"~/*/cards/{name}")) + glob.glob(os.path.expanduser(f"~/cards/{name}"))):
            if all(os.path.exists(os.path.join(at, x)) and K.sha256(os.path.join(at, x)) == s for x, s in cfg["cards"][name]["sha256"].items()):
                os.makedirs(os.path.dirname(to), exist_ok=True)
                os.symlink(os.path.realpath(at), to)
                log(f"card tables {name}: {at}")
                break
    to = os.path.join(W, "B")
    for at in sorted(glob.glob(os.path.expanduser("~/*/B/B-small.plcp"))) if "bot" in needed and not os.path.exists(to) else []:
        if os.path.exists(os.path.join(os.path.dirname(at), "buckets-200")):
            os.symlink(os.path.realpath(os.path.dirname(at)), to)
            log(f"the outside bot's file: {at}")
            break


def build(cfg, needed):
    bins = os.environ.get("BIN")
    if bins:
        if not TRIAL:
            fail("a counted hand is played by the programs built here from this checkout: no BIN=")
        return bins
    if not TRIAL and git("status", "--porcelain", "engine", "docs/research/runs/adapting/x/x.py", "docs/research/runs/adapting/x/settings.json").stdout.strip():
        fail("this checkout is edited: a counted hand is played from the commit as it is")
    log("build the programs (minutes the first time, nothing the next)")
    env = {**os.environ, "CARGO_TARGET_DIR": os.path.join(W, "target")}
    for what in (["-p", "exam", "--example", "forks"], ["-p", "abstraction"], *([["-p", "outside"]] if "bot" in needed else [])):
        with open(os.path.join(W, "build.txt"), "w") as out:
            if subprocess.run(["cargo", "build", "--release", *what], cwd=os.path.join(ROOT, "engine"), env=env, stdout=out, stderr=out).returncode:
                fail("build: " + open(os.path.join(W, "build.txt")).read()[-300:])
    return os.path.join(W, "target/release")


def play():
    if not TRIAL and SET not in MINE["sets"]:
        sys.exit(f"SET is one of {', '.join(MINE['sets'])} (0 is a trial)")
    cfg, mine = exam(), plays(SET)
    needed = {cfg["file"]} | {t for t, *_ in mine if "table" not in MINE["tables"][t]}
    os.makedirs(ROWS, exist_ok=True)
    log(f"set {SET} starts: {os.cpu_count()} cores")
    find(cfg, needed)
    bins = build(cfg, needed)
    made = {"engine": git("rev-parse", "HEAD:engine").stdout.strip(), "settings": git("hash-object", os.path.join(HERE, "settings.json")).stdout.strip()}
    try:
        made["files"] = {f: K.ready(cfg, f, bins) for f in sorted(needed)}
    except K.Waits as why:
        fail(str(why))
    head = os.path.join(ROWS, f"set-{SET}.json")
    if os.path.exists(head) and json.load(open(head)) != made:
        fail(f"the rows in {ROWS} were begun with another engine, other settings or other files. Nothing is mixed: give another W")
    json.dump(made, open(head, "w"))
    log("everything is here")
    save("everything is here")
    saved = time.time()
    for table, first, last in mine:
        size = threads() * max(1, round(600 / (MINE["tables"][table]["seconds"] * MINE["session"])))        # about ten minutes
        for at in range(first, last + 1, size):
            count = min(size, last + 1 - at)
            to = os.path.join(ROWS, f"{table}.{at}-{count}.jsonl")
            if os.path.exists(to):
                continue
            log(f"{table}: sessions {at} to {at + count - 1}")
            with open(to + ".new", "w") as out, open(os.path.join(W, "err.txt"), "w") as err:
                code = subprocess.run(command(cfg, table, at, count, os.path.join(bins, "examples/forks")), stdout=out, stderr=err).returncode
            if code:
                fail(f"{table}: " + open(os.path.join(W, "err.txt")).read()[-300:])
            os.replace(to + ".new", to)
            if time.time() - saved > 3000:
                save(f"through {table} {at + count - 1}")
                saved = time.time()
    log("ALL DONE")
    save("ALL DONE")


def load():
    """Every row here, by table and session, and what is wrong with them. A session that two machines played must be the same to the last digit."""
    out, heads, wrong = {}, {}, []
    for path in sorted(glob.glob(os.path.join(HERE, "rows", "set-*.tar.xz"))):
        with tarfile.open(path) as tar:
            for m in tar.getmembers():
                text = io.TextIOWrapper(tar.extractfile(m), encoding="utf-8").read()
                if m.name.endswith(".json"):
                    heads[m.name] = json.loads(text)
                    continue
                table = m.name.split(".")[0]
                rows = out.setdefault(table, {})
                for r in map(json.loads, text.splitlines()):
                    n = r["number"] - MINE["tables"][table]["from"]
                    if n in rows and K.told(rows[n]) != K.told(r):
                        wrong.append(f"{table} {n} came out different on another machine")
                    rows[n] = r
    if len({(h["engine"], h["settings"]) for h in heads.values()}) > 1:
        wrong.append("the rows were made with different settings or engines")
    for f in {f for h in heads.values() for f in h["files"]}:
        if len({h["files"][f] for h in heads.values() if f in h["files"]}) > 1:
            wrong.append(f"two different files played as {f}")
    return out, wrong


def wanted():
    want = {}
    for s in MINE["sets"].values():
        for t, a, b in s["plays"]:
            want.setdefault(t, set()).update(range(a, b + 1))
    return want


def missing(rows):
    want = wanted()
    return {t: len(x - set(rows.get(t, {}))) for t, x in want.items() if x - set(rows.get(t, {}))}


def figure(rows, table, of=None):
    w = {"own": 1, "own,all": 2}[MINE["tables"][table]["ways"]]
    return K.of_sessions(list(rows[table].values()), of or (lambda r: r["arms"][0]["ways"][w]))


def verdict(figs):
    """README.md, "The rule": who is asked, his figure, the most he may lose, and whether that holds with 2.5 errors."""
    ask = [("the strangers together", K.average([figs[t] for t in MINE["strangers"]]), MINE["bar"]), ("the weak kinds together", K.average([figs[t] for t in MINE["weak"]]), MINE["bar"]),
           *((f"{t} alone", figs[t], MINE["bar alone"]) for t in MINE["strangers"] + MINE["weak"])]
    return [(name, f, bar, f.mean - MINE["errors"] * f.se > bar) for name, f, bar in ask]


def read(now=False):
    rows, wrong = load()
    want, gone = wanted(), missing(rows)
    if now:
        gone = {t: n for t, n in gone.items() if t in MINE["strangers"] + MINE["weak"] and n > (1 - MINE["enough"]) * len(want[t]) or len(rows.get(t, {})) < 2}
    if gone:
        sys.exit("not yet: " + ", ".join(f"{t} lacks {n} sessions" for t, n in gone.items()))
    if wrong:
        sys.exit("nothing is read: " + "; ".join(wrong))
    figs = {t: figure(rows, t) for t in rows}
    print("| Table | Hands | `unless=odd` less today's | In plain chips | Flop, turn, river | Decisions a thousand hands that differ |\n| --- | --- | --- | --- | --- | --- |")
    for t in MINE["tables"]:
        r = list(rows[t].values())
        hands = sum(x["hands"] for x in r)
        streets = ", ".join(f"{sum(x['arms'][0]['streets'][i] for x in r) / hands:+.2f}" for i in (1, 2, 3))
        print(f"| {t} | {hands:,} | **{figs[t]}** | {figure(rows, t, lambda x: x['arms'][0]['chips'])} | {streets} | {1000 * sum(x['arms'][0]['forks'] for x in r) / hands:.1f} |")
    if odd := sum(x["arms"][0]["odd"] for t in rows for x in rows[t].values()):
        print(f"\n**{odd} times a bot said something else about its hand than it played: the figures don't count.**")
    asked = verdict(figs)
    print()
    for name, f, bar, holds in asked:
        print(f"- {name}: {f}, at worst {f.mean - MINE['errors'] * f.se:+.2f} (allowed {bar:+.2f}): {'holds' if holds else 'DOES NOT HOLD'}")
    print(f"\n**Step X says {'YES' if all(a[3] for a in asked) and not odd else 'NO'}.** A yes counts only if step W said that resting mends something.")


def collect(branches):
    os.makedirs(os.path.join(HERE, "rows"), exist_ok=True)
    for b in branches:
        if git("fetch", "-q", "origin", b).returncode:
            print(f"{b}: can't be fetched")
            continue
        for path in git("ls-tree", "-r", "--name-only", "FETCH_HEAD", PLACE + "/").stdout.split():
            if path.endswith(".tar.xz"):
                data = subprocess.run(["git", "-C", ROOT, "cat-file", "blob", f"FETCH_HEAD:{path}"], capture_output=True, check=True).stdout
                with open(os.path.join(HERE, "rows", os.path.basename(path)), "wb") as f:
                    f.write(data)
                print(f"{b}: {os.path.basename(path)}, {len(data):,} bytes")
    times()


def times():
    rows, wrong = load()
    for t, r in rows.items():
        hands = sum(x["hands"] for x in r.values())
        print(f"{t}: {len(r)} sessions, {sum(x['arms'][0]['thinking'] + x['arms'][0]['pricing'] for x in r.values()) / hands:.2f} core seconds a hand")
    print("missing:", missing(rows) or "nothing", "| wrong:", wrong or "nothing")


def sets():
    for n, s in MINE["sets"].items():
        hours = sum((b - a + 1) * MINE["session"] * MINE["tables"][t]["seconds"] for t, a, b in s["plays"]) / 3600 / 4
        needs = [t for t, *_ in s["plays"] if "table" not in MINE["tables"][t]]
        print(f"| {n} | {', '.join(f'{t} {a} to {b}' for t, a, b in s['plays'])} | {', '.join(['five', *dict.fromkeys(needs)])} | {hours:.1f} |")


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["help"]
    if what == "collect" and rest:
        collect(rest)
    elif what == "read" and rest == ["--now"]:
        read(now=True)
    elif not rest and what in ("play", "sets", "times", "read"):
        {"play": play, "sets": sets, "times": times, "read": read}[what]()
    else:
        sys.exit(__doc__)
