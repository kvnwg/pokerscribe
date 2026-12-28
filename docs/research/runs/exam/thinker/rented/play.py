"""The exam of a bot that thinks on one rented machine (README.md): one queue of small pieces, several workers beside each other. The kit (../kit/kit.py) says what a piece is, checks every
file and plays it. Here is only who plays which piece when. Nothing here looks into a row.

    play.py build                     # the engine's programs, as kit.sh builds them
    play.py play PART[:MINUTES] ..    # the first piece of each of these parts, then the rest of them in this order, in pieces of so many minutes of a free machine's cores (without a number, MINUTES). ``*`` for all parts that aren't named
    play.py closed                    # before a launch: is anything of the exam's settings still open, or the engine another than ENGINE? Then it ends badly, and lab.py launches nothing
    play.py times                     # what times.txt says about each part's speed: seconds, never a result
    play.py look                      # the same for files as they lie in the bucket (after-lab--times.txt in OUT)
    play.py missing FROM              # at home: which sessions of which parts aren't in FROM, and the commit that free machines have to play them from
    play.py gather FROM TO            # at home: the pieces' archives in FROM as one archive a part in TO, the form in which free machines hand in theirs

OUT: the job's folder. T: the machine's cores. EACH: cores a worker. NAMES: the folder with the job's files as NAME.bps and NAME.cards. BOT, BOT_CARDS: the outside bot's file as it comes from the
public page, and its card groups. WITHOUT: the kit's names of files whose parts are left out knowingly (their pieces stay to be played). ALONE=1: nothing plays while that file is made small (a machine with little memory).
EXAM, PRACTICE, SMALL, MADE_FROM: the kit's own words.

A finished piece is one archive, rows/PART.from-FIRST.tar.xz, and goes to the bucket at once. A machine that takes over plays what isn't there. A piece that fails is played once more at the end.
If it fails again, or a file isn't the right one, all the others are played and then this step says that it failed. Standard library only."""
import glob
import json
import os
import subprocess
import sys
import tarfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
CALLED = {"four-flopturn": "four-flopturn", "five": "five-small", "small": "stranger", "second": "second"}      # the kit's names for the files, and the lab job's
BOT = "bot"


def build(kit):
    for what in (["-p", "abstraction", "-p", "outside"], ["-p", "exam", "--example", "forks"]):
        subprocess.run(["cargo", "build", "--release", "--locked", *what], cwd=os.path.join(kit.ROOT, "engine"), check=True)


def link(to, at):
    os.makedirs(os.path.dirname(at), exist_ok=True)
    if not os.path.lexists(at):
        os.symlink(os.path.realpath(to), at)


def lay_out(kit, cfg):
    """The job's files at the places where the kit looks for them. The kit holds each against its checksum itself."""
    for name, called in CALLED.items():
        file, cards = os.path.join(os.environ["NAMES"], called + ".bps"), os.path.join(os.environ["NAMES"], called + ".cards")
        if name in cfg["files"] and os.path.exists(file):
            at, tables = kit.place_of(cfg, name)
            link(file, at)
            for f in sorted(os.listdir(cards)):
                if f.endswith(".abs"):
                    link(os.path.join(cards, f), os.path.join(tables, f))


def make_small(kit, cfg, bins, threads):
    """The outside bot's file in its small form, the one that the settings name (../../../outside_bot/SMALL.md): always the same bytes."""
    at, cards = kit.place_of(cfg, BOT)
    link(os.environ["BOT_CARDS"], cards)
    if not os.path.exists(at):
        kit.say("the outside bot's file: making it small")
        subprocess.run([os.path.join(bins, "outside-small"), "make", os.environ["BOT"], at + ".part", cards, str(threads)], check=True, stdout=subprocess.DEVNULL)
        os.replace(at + ".part", at)
        kit.say("the outside bot's file is small")


def archive_of(kit, part, first):
    return os.path.join(kit.work(), "rows", f"{part}.from-{first}.tar.xz")


def put_away(kit, part, first, count):
    """The rows of a piece and the head that says what played them, whole or not there. The times inside stay those of the playing."""
    to, rows = archive_of(kit, part, first), kit.rows_at()
    os.makedirs(os.path.dirname(to), exist_ok=True)
    with tarfile.open(to + ".part", "w:xz") as tar:
        for f in (f"{part}.json", f"{part}.{first}-{count}.jsonl"):
            tar.add(os.path.join(rows, f), f)
    os.replace(to + ".part", to)


class Queue:
    """The pieces in their order. One that waits for the outside bot's file is passed over until it is there. A part that is played again goes to another worker than the first time."""

    def __init__(self, pieces, waits, workers):
        self.left, self.waits, self.workers, self.of = list(pieces), waits, workers, {}
        self.turn, self.failed, self.why = threading.Condition(), [], []

    def next(self, worker):
        with self.turn:
            while True:
                for x in self.left:
                    if not (self.waits and x["bot"]) and not (self.workers > 1 and x["again"] and self.of.get((x["again"], 0)) == worker):
                        self.left.remove(x)
                        self.of[x["part"], x["first"]] = worker
                        return x
                if not self.left:       # a piece that fails later is played again by whoever had it
                    return None
                self.turn.wait(5)

    def over(self, x, why=None):
        """``x`` has ended. If it failed, it comes once more, behind all the others."""
        with self.turn:
            if why:
                self.why.append(f"{x['part']} from {x['first']}: {why}")
                (self.failed if x.get("second time") else self.left).append({**x, "second time": True})
            self.turn.notify_all()

    def file_is_here(self, why=None):
        with self.turn:
            self.waits = False
            if why:
                self.why.append(f"the outside bot's file: {why}")
                self.failed += [x for x in self.left if x["bot"]]
                self.left = [x for x in self.left if not x["bot"]]
            self.turn.notify_all()


def what_went_wrong(e):
    return " ".join(f"{type(e).__name__}: {e}".split())[-600:]


def play(kit, cfg, words):
    cores, each = int(os.environ["T"]), int(os.environ.get("EACH", 4))
    workers, bins, minutes = max(1, cores // each), os.path.join(kit.ROOT, "engine/target/release"), os.environ.get("MINUTES", "10")
    all_ = kit.parts(cfg, kit.small())
    asked = dict((w.split(":") + [minutes])[:2] for w in words if w != "*")
    if "*" in words:
        asked.update({p: minutes for p in all_ if p not in asked})
    if wrong := [p for p in asked if p not in all_]:
        sys.exit(f"no part is called {', '.join(wrong)}. There are: {', '.join(all_)}")
    without = set(os.environ.get("WITHOUT", "").split())
    if out := [p for p in asked if without & set(kit.needs(cfg, all_[p]))]:
        kit.say(f"LEFT OUT, as asked: {', '.join(out)}")
        asked = {p: m for p, m in asked.items() if p not in out}
    of_bot = {p for p in asked if BOT in kit.needs(cfg, all_[p])}
    pieces = [{"part": p, "first": a, "count": n, "bot": p in of_bot, "again": all_[p].get("again")} for p, m in asked.items()
              for a, n in kit.in_pieces(cfg, all_[p], each, seconds=60 * float(m)) if not os.path.exists(archive_of(kit, p, a))]
    pieces.sort(key=lambda x: x["first"] > 0)       # the first piece of every part comes first: whatever can't be played shows in the first half hour, and so does each part's speed
    todo, bad = {x["part"] for x in pieces}, {}
    kit.say(f"{len(pieces)} pieces of {len(todo)} parts, {workers} workers with {each} threads each")
    lay_out(kit, cfg)
    for p in asked:
        if p in todo - of_bot:
            try:
                kit.begin(cfg, [p], bins)
            except (Exception, SystemExit) as e:    # noqa: BLE001  a file that isn't there or isn't the right one: whoever needs it isn't played, and the others are
                bad[p] = what_went_wrong(e)
    if todo and len(bad) == len(todo - of_bot) > 0:
        sys.exit(f"NOTHING PLAYED: {next(iter(bad.values()))}")      # what is wrong for all of them is wrong for the outside bot's parts too
    q = Queue([x for x in pieces if x["part"] not in bad], bool(todo & of_bot), workers)
    q.failed, q.why = [x for x in pieces if x["part"] in bad], [f"{p}: {why}" for p, why in bad.items()]

    def the_file():
        try:
            make_small(kit, cfg, bins, cores if os.environ.get("ALONE") else max(each, cores // 4))
            kit.begin(cfg, [p for p in asked if p in todo & of_bot], bins)
            q.file_is_here()
        except (Exception, SystemExit) as e:        # noqa: BLE001  whatever it was, the other parts are played
            q.file_is_here(what_went_wrong(e))

    def work(worker):
        while x := q.next(worker):
            p, a, n = x["part"], x["first"], x["count"]
            try:
                t = time.time()
                used = kit.a_piece(cfg, all_[p], a, n, bins, each)
                put_away(kit, p, a, n)
                if used:
                    note(kit, part=p, first=a, sessions=n, hands=n * all_[p]["hands"], began=round(t), seconds=round(time.time() - t, 1), threads=each, cpu=round(used.ru_utime + used.ru_stime, 1),
                         gb=round(used.ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2), worker=worker, workers=workers)
                q.over(x)
            except (Exception, SystemExit) as e:    # noqa: BLE001
                q.over(x, what_went_wrong(e))
                kit.say(f"{p} from {a}: IT FAILED" + (" TWICE" if x.get("second time") else ", and is played once more at the end"))

    waits = threading.Thread(target=the_file) if q.waits else None
    if waits:
        waits.start()
        if os.environ.get("ALONE"):
            waits.join()
    threads = [threading.Thread(target=work, args=(w,)) for w in range(1, workers + 1)]
    for t in threads:
        t.start()
    for t in [*threads, *([waits] if waits else [])]:
        t.join()
    print(times(kit))
    for why in q.why:
        kit.say(why)
    if q.failed or q.left:
        sys.exit(f"NOT PLAYED: {', '.join(sorted({x['part'] for x in q.failed + q.left}))}. " + "; ".join(q.why)[-900:])
    kit.say("ALL PLAYED" + (" BUT FOR WHAT WAS LEFT OUT" if out else ""))


def closed(kit, cfg):
    """The kit refuses every counted hand while something is open. It is asked here, before a machine is paid for."""
    if cfg.get("open"):
        sys.exit(f"the exam isn't closed: {', '.join(cfg['open'])}. python3 docs/research/runs/exam/thinker/kit/deal_four.py close GO (or G), then commit")
    if not cfg["judging"]:
        sys.exit("the exam has no judging seeds yet")
    if (tried := os.environ.get("ENGINE")) and (now := kit.git("rev-parse", "HEAD:engine")) != tried:
        sys.exit(f"this checkout's engine is {now[:12]}, and the one that was tried, and that played today's best exactly as in its own exam, is {tried[:12]}: launch from the commit on the exam's page")
    return f"closed: the candidate is {cfg['candidate']}, judging seeds from {cfg['judging']['deals']}"


LOCK = threading.Lock()


def note(kit, **what):
    with LOCK, open(os.path.join(kit.work(), "times.txt"), "a", encoding="utf-8") as f:
        f.write(json.dumps(what) + "\n")


def times(kit, name="times.txt"):
    """Each part's speed. ``core seconds a hand``: the worker's cores for as long as it had them, the start of the program too, so that hands times this is what the machine is paid for."""
    if not os.path.exists(at := os.path.join(kit.work(), name)):
        return "nothing was played yet"
    with open(at, encoding="utf-8") as f:
        got = [json.loads(x) for x in f if x.strip()]
    lines = ["part | pieces | hands | minutes a piece | core seconds a hand | of them busy | GB at most"]
    for p in dict.fromkeys(x["part"] for x in got):
        its = [x for x in got if x["part"] == p]
        hands, cores = sum(x["hands"] for x in its), max(0.1, sum(x["seconds"] * x["threads"] for x in its))
        lines.append(f"{p} | {len(its)} | {hands:,} | {sum(x['seconds'] for x in its) / len(its) / 60:.1f} | {cores / hands:.4f} | {sum(x['cpu'] for x in its) / cores:.0%} | {max(x['gb'] for x in its):.1f}")
    return "\n".join(lines)


def missing(kit, cfg, from_):
    """What isn't there, by the archives' names and what lies in them. Nobody looks into a row. The commit stands first: the reader wants the same one beside all rows, not only the same engine."""
    out, commits = [], set()
    for p, x in kit.parts(cfg, kit.small()).items():
        have, left = set(), []
        for f in glob.glob(os.path.join(from_, f"{p}.from-*.tar.xz")):
            with tarfile.open(f) as tar:
                commits.add(json.loads(tar.extractfile(f"{p}.json").read())["commit"])
                for a, n in (map(int, m[len(p) + 1:-len(".jsonl")].split("-")) for m in tar.getnames() if m.endswith(".jsonl")):
                    have |= set(range(a, a + n))
        for i in range(x["sessions"]):
            if i not in have:
                left[-1:] = [[left[-1][0], i]] if left and left[-1][1] == i - 1 else [*left[-1:], [i, i]]
        out += [f'PART="{p}" SHARE={a}-{b}' for a, b in left]
    if len(commits) > 1:
        sys.exit(f"the rows that are there were played from {len(commits)} commits, and the reader refuses that: {', '.join(sorted(commits))}")
    if not out:
        return "nothing is missing"
    return "\n".join([*(f"git fetch -q origin {c} && git checkout -q {c}      # exactly this commit, or the reader refuses every row" for c in commits),
                      *(f"EXAM={os.environ.get('EXAM', '')} {x} bash docs/research/runs/exam/thinker/kit/kit.sh" for x in out)])


def gather(kit, from_, to):
    """One archive a part, unread. Every piece keeps its own time of finishing, and all pieces of a part must have been played by the same thing."""
    os.makedirs(to, exist_ok=True)
    at = {}
    for f in sorted(glob.glob(os.path.join(from_, "*.from-*.tar.xz"))):
        at.setdefault(os.path.basename(f).split(".from-")[0], []).append(f)
    for part, files in at.items():
        files.sort(key=lambda f: int(f.rsplit(".from-", 1)[1].split(".")[0]))
        path, head = os.path.join(to, f"{part}.from-{files[0].rsplit('.from-', 1)[1].split('.')[0]}.tar.xz"), None
        with tarfile.open(path + ".part", "w:xz") as tar:
            for f in files:
                with tarfile.open(f) as one:
                    for m in one.getmembers():
                        if m.name.endswith(".json"):
                            if head not in (None, now := one.extractfile(m).read()):
                                sys.exit(f"{f} was played with something else than the pieces before it. Nothing is mixed")
                            if head is not None:
                                continue
                            head = now
                        tar.addfile(m, one.extractfile(m))
        os.replace(path + ".part", path)
        print(f"{part}: {len(files)} pieces")


if __name__ == "__main__":
    what = sys.argv[1:]
    if os.environ.get("OUT"):
        os.environ["W"] = os.environ["OUT"]
    import kit as K
    if what[:1] == ["build"]:
        build(K)
    elif what[:1] == ["play"] and what[1:]:
        play(K, K.settings(), what[1:])
    elif what == ["closed"]:
        print(closed(K, K.settings()))
    elif what == ["times"]:
        print(times(K))
    elif what == ["look"]:
        print(times(K, "after-lab--times.txt"))
    elif what[:1] == ["missing"] and len(what) == 2:
        print(missing(K, K.settings(), what[1]))
    elif what[:1] == ["gather"] and len(what) == 3:
        gather(K, *what[1:])
    else:
        sys.exit(__doc__)
