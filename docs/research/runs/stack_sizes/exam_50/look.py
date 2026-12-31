"""The free look at five `formula` before the exam (PLAN.md, "Before 16 machines"): the two whole bots, everybody with 50 blinds, on practice cards that no exam uses. One machine. It adopts nothing.

    BIN=target/release W=~/exam-50 python3 look.py play      # plays what is missing, twenty sessions at a time; the same line goes on after a stop
    W=~/exam-50 python3 look.py read                         # the figure, once, when all sessions are there. It says nothing before
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exam50 as X  # noqa: E402

K = X.K
os.environ.pop("PRACTICE", None)
SESSIONS, PIECE, SEEDS = 200, 20, {"deals": 1320798, "players": [1316605, 1316605]}


def at(first):
    return os.path.join(K.work(), "look", f"formula.{first}-{PIECE}.jsonl")


def rows():
    out = {}
    for first in range(0, SESSIONS, PIECE):
        if os.path.exists(at(first)):
            with open(at(first), encoding="utf-8") as f:
                out.update({r["number"]: r for r in map(json.loads, f)})
    return out


def play(cfg):
    bins, threads = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), os.environ.get("T", "4")
    part = {**X.parts(cfg)["formula-1"], "place": 0, "from": 0}     # exactly the look's own seed, sessions from 0
    os.makedirs(os.path.dirname(at(0)), exist_ok=True)
    for name in X.needs(cfg, part):
        K.ready(cfg, name, bins)                # every file against its sha256
    for first in range(0, SESSIONS, PIECE):
        if os.path.exists(at(first)):
            continue
        t = time.time()
        with open(at(first) + ".new", "w", encoding="utf-8") as out, open(at(first) + ".err", "w", encoding="utf-8") as err:
            done = subprocess.run(X.command(cfg, part, first, PIECE, SEEDS, os.path.join(bins, "examples/forks"), threads), stdout=out, stderr=err)
        if done.returncode:
            sys.exit(f"sessions from {first} stopped, code {done.returncode}: {at(first)}.err")
        os.replace(at(first) + ".new", at(first))
        print(f"{time.strftime('%H:%M', time.gmtime())} sessions {first} to {first + PIECE - 1}, {(time.time() - t) / 60:.0f} minutes", flush=True)


def read(cfg):
    got = rows()
    if sorted(got) != list(range(SESSIONS)):
        sys.exit(f"{len(got)} of {SESSIONS} sessions are here. Nothing is read before")
    part = X.parts(cfg)["formula-1"]
    all_, w = [got[n] for n in sorted(got)], X.best_way(cfg, part)
    more, same = X.names_of(cfg, part) == ["more", "same"], all(r["arms"][1]["chips"] == 0 and r["arms"][1]["ways"] == [0, 0, 0] for r in all_)
    if not more or not same or any(a["odd"] for r in all_ for a in r["arms"]):
        sys.exit("something is wrong with the rows: the file under a second name didn't read 0, or a bot said something else than it played")
    fig = lambda get: K.of_sessions(all_, get)
    print(f"Five formula, everybody with 50 blinds, the two whole bots, {sum(r['hands'] for r in all_):,} hands: the shelf wins {fig(lambda r: r['arms'][0]['ways'][w])} bb/100 more. In plain chips {fig(lambda r: r['arms'][0]['chips'])}; "
          f"the two are {fig(lambda r: r['arms'][0]['ways'][w] - r['arms'][0]['chips'])} apart.")


if __name__ == "__main__":
    os.environ["W"] = os.environ.get("W") or os.path.expanduser("~/exam-50")
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what not in ("play", "read"):
        sys.exit(__doc__)
    {"play": play, "read": read}[what](K.settings())
