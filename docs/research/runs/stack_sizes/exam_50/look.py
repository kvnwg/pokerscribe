"""The free look at five `formula` before the exam (PLAN.md, "Before 16 machines"): the best bot of 30 December in both chairs, whole, everybody with 50 blinds, on practice cards that no exam uses. It adopts nothing. look.sh plays it on N free machines.

    look.py files                 # every file against its sha256, and the card tables
    look.py share 3/5             # which sessions the third of five machines plays
    look.py play 3/5              # plays what is missing of them; the same line goes on after a stop. BIN=where the programs are, T=threads
    look.py tables 1/2            # which kinds of tables the first of two machines measures, the ones that matter most first
    look.py collect BRANCH ..     # brings the machines' rows here, unread
    look.py read                  # the figure and what follows from it, once, when all sessions are there. It says nothing before

TRY=1: a try of the scripts, one session of 10 hands a machine on cards of its own, never counted."""
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exam50 as X  # noqa: E402

K = X.K
os.environ.pop("PRACTICE", None)
SESSIONS, PIECE, SEEDS = 200, 8, {"deals": 1320798, "players": [1316605, 1316605]}
ROWS = X.ME + "/look-B-rows"
trying = lambda: bool(os.environ.get("TRY"))


def folder():
    return os.path.join(K.work(), "look-B-try" if trying() else "look-B")


def at(first):
    return os.path.join(folder(), f"formula.{first}-{PIECE}.jsonl")


def share(which):
    """The first sessions of the pieces that machine K of N plays: every N-th, so that all of them come forward together."""
    if not (m := re.fullmatch(r"(\d+)/(\d+)", which)) or not 1 <= int(m[1]) <= int(m[2]) <= SESSIONS // PIECE:
        sys.exit(f"MACHINE=3/5, and at most {SESSIONS // PIECE} machines")
    return list(range(0, SESSIONS, PIECE))[int(m[1]) - 1::int(m[2])][:1 if trying() else None]


def tables(which):
    """The kinds of tables that machine K of N measures with ``exam50.py measure``: those where our best bot plans the most first. Five `formula` is the look itself, and the check at 100 blinds is a small one."""
    names = [x.format(*K.settings()["with a shelf"]) for x in X.LOOKS if x not in ("formula-1", "same-100-weak")]
    first = lambda n: (not n.startswith(("amateur", "learned")), not n.startswith(("uneven-f", "uneven-a")))
    k, n = map(int, which.split("/"))
    return sorted(names, key=first)[k - 1::n]


def rows():
    out = {}
    for first in range(0, SESSIONS, PIECE):
        if os.path.exists(at(first)):
            with open(at(first), encoding="utf-8") as f:
                out.update({r["number"]: r for r in map(json.loads, f)})
    return out


def part_of(cfg):
    return {**X.parts(cfg)["formula-1"], "place": 0, "from": 0, **({"hands": 10} if trying() else {})}     # exactly the look's own seed, sessions from 0


def files(cfg):
    bins = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release")
    for name in X.needs(cfg, part_of(cfg)):
        try:
            K.ready(cfg, name, bins)
        except K.Waits as why:
            sys.exit(f"MISSING: {why}")


def play(cfg, which="1/1"):
    bins, threads = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), os.environ.get("T", "4")
    os.makedirs(folder(), exist_ok=True)
    files(cfg)
    seeds = {**SEEDS, "deals": SEEDS["deals"] + 1} if trying() else SEEDS
    for first in share(which):
        if os.path.exists(at(first)):
            continue
        t = time.time()
        with open(at(first) + ".new", "w", encoding="utf-8") as out, open(at(first) + ".err", "w", encoding="utf-8") as err:
            done = subprocess.run(X.command(cfg, part_of(cfg), first, 1 if trying() else PIECE, seeds, os.path.join(bins, "examples/forks"), threads), stdout=out, stderr=err)
        if done.returncode:
            sys.exit(f"sessions from {first} stopped, code {done.returncode}: {at(first)}.err")
        os.replace(at(first) + ".new", at(first))
        print(f"{time.strftime('%H:%M', time.gmtime())} sessions {first} to {first + PIECE - 1}, {(time.time() - t) / 60:.0f} minutes", flush=True)


def same(one, other):
    """Two copies of a piece say the same but for the seconds."""
    bare = lambda text: [{**{k: v for k, v in r.items() if k != "seconds"}, "arms": [{k: v for k, v in a.items() if k not in ("thinking", "pricing", "seconds")} for a in r["arms"]]} for r in map(json.loads, text.splitlines())]
    return bare(one) == bare(other)


def collect(branches):
    """Every branch's packs, unpacked beside the rows here. A piece that two machines played has to be the same twice."""
    os.makedirs(folder(), exist_ok=True)
    git = lambda *a: subprocess.run(["git", "-C", K.ROOT, *a], capture_output=True, check=True).stdout
    for b in branches:
        git("fetch", "-q", "origin", f"refs/heads/{b}")
        for pack in git("ls-tree", "-r", "--name-only", "FETCH_HEAD", "--", ROWS).decode().split():
            if not pack.endswith(".tar.xz"):
                continue                # what somebody measured: no rows of the look
            with tarfile.open(fileobj=io.BytesIO(git("show", f"FETCH_HEAD:{pack}")), mode="r:xz") as t:
                for m in t.getmembers():
                    if not m.isfile() or not re.fullmatch(rf"(\./)?formula\.\d+-{PIECE}\.jsonl", m.name):
                        sys.exit(f"{b}: {pack} has something else in it: {m.name}")
                    text, to = t.extractfile(m).read().decode(), os.path.join(folder(), os.path.basename(m.name))
                    if os.path.exists(to):
                        with open(to, encoding="utf-8") as f:
                            if not same(f.read(), text):
                                sys.exit(f"{b}: {m.name} is another one than the one that is here already")
                        continue
                    with open(to, "w", encoding="utf-8") as f:
                        f.write(text)
    print(f"{len(rows())} of {SESSIONS} sessions are here. Unread")


def read(cfg):
    got = rows()
    if sorted(got) != list(range(SESSIONS)):
        sys.exit(f"{len(got)} of {SESSIONS} sessions are here. Nothing is read before")
    part = X.parts(cfg)["formula-1"]
    all_, w = [got[n] for n in sorted(got)], X.best_way(cfg, part)
    more, same_ = X.names_of(cfg, part) == ["more", "same"], all(r["arms"][1]["chips"] == 0 and r["arms"][1]["ways"] == [0, 0, 0] for r in all_)
    if not more or not same_ or any(a["odd"] for r in all_ for a in r["arms"]):
        sys.exit("something is wrong with the rows: the file under a second name didn't read 0, or a bot said something else than it played")
    fig = lambda get: K.of_sessions(all_, get)
    won = fig(lambda r: r["arms"][0]["ways"][w])
    print(f"Five formula, everybody with 50 blinds, the best bot of 30 December in both chairs, {sum(r['hands'] for r in all_):,} hands: the shelf wins {won} bb/100 more. In plain chips {fig(lambda r: r['arms'][0]['chips'])}; "
          f"the two are {fig(lambda r: r['arms'][0]['ways'][w] - r['arms'][0]['chips'])} apart.")
    print("THE EXAM ISN'T PLAYED: it is two errors or more behind." if won.z <= -2 else "THE EXAM STARTS: it isn't two errors behind.")


if __name__ == "__main__":
    os.environ["W"] = os.environ.get("W") or os.path.expanduser("~/exam-50")
    what, rest = sys.argv[1] if len(sys.argv) > 1 else "", sys.argv[2:]
    if what not in ("files", "share", "play", "tables", "collect", "read"):
        sys.exit(__doc__)
    if what == "share":
        print(*share(rest[0]))
    elif what == "tables":
        print(*(tables(rest[0]) if not trying() else ["mwi50-1"]))
    elif what == "collect":
        collect(rest)
    else:
        {"play": play, "read": read, "files": files}[what](K.settings(), *rest)
