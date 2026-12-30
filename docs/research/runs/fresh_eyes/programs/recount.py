"""Four figures of ../README.md, worked out again from the rows that lie in the repository. Shares no code with the pages' own readers.

    python3 docs/research/runs/fresh_eyes/programs/recount.py       # about 10 seconds, standard library only

bb/100 with one standard error by session (or table number)."""
import csv
import glob
import io
import json
import os
import tarfile
from collections import defaultdict
from statistics import mean, stdev

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
P = lambda *x: os.path.join(R, *x)


def se(x):
    return stdev(x) / len(x) ** 0.5


def members(path, end):
    with tarfile.open(path) as t:
        for m in t:
            if m.isfile() and m.name.endswith(end):
                yield m.name, t.extractfile(m).read().decode()


def sessions(texts):
    """By kind of table and arm: {session: what it won more than the plain file, priced}."""
    out = defaultdict(lambda: defaultdict(dict))
    for name, text in texts:
        for r in csv.DictReader(io.StringIO(text)):
            out[r["table"]][r["arm"]][(name.split("/")[0], r["tables"], r["seed"], r["session"])] = float(r["priced"]) * 100 / float(r["hands"])
    return out


def pool(cells):
    return mean(m for m, _ in cells), sum(e * e for _, e in cells) ** 0.5 / len(cells)


def say(name, cells, kinds):
    m, e = pool(cells)
    print(f"{name:34} {m:+7.1f} ± {e:.1f}   " + ", ".join(f"{k} {a:+.1f} ± {b:.1f}" for k, (a, b) in zip(kinds, cells)))


THREE, C = ("formula", "amateur", "learned"), "salt=1&home=seat"
V0, V2 = C + "&pays=0.06&credit=7.5", C + "&pays=0.19&credit=5&agree=off&bluffs=agree"

print("1. The room (council/room/): more than the plain file")
room = sessions((n, x) for n, x in members(P("council/room/rows.tgz"), ".csv") if n.lstrip("./").startswith("1/") and "confirm" not in n and "moves" not in n)
for name, arm in (("somebody who knows the players", "see=truth&margin=0&hedge=0"), ("our models without any caution", C + "&agree=off&margin=0&hedge=0&gate=off"), ("today's council", V0)):
    say(name, [(mean(x), se(x)) for x in (list(room[k][arm].values()) for k in THREE)], THREE)

print("2. V2 less today's council, on the same cards")


def less(rows, kinds):
    out = []
    for k in kinds:
        # At some tables the arm's name also says which kinds of model sit there (`kinds=`).
        a, b = (next(x for arm, x in rows[k].items() if set(want.split("&")) == {w for w in arm.split("&") if not w.startswith("kinds=")}) for want in (V0, V2))
        d = [b[s] - a[s] for s in a if s in b]
        out.append((mean(d), se(d)))
    return out


exam = sessions((n, x) for n, x in members(P("council/next_version/exam_kinds_2/rows.tar.xz"), ".csv") if "moves" not in n)
say("as the exam seats them", less(exam, THREE), THREE)
FIVE = THREE + ("gut", "folk")
for name, where in (("its lab test, relatives sit out", "v2"), ("the tables before it", "weak")):
    say(name, less(sessions(("", open(f).read()) for f in glob.glob(P("council/planner", where, "*.csv"))), FIVE), FIVE)

print("3. 1,000 tables of real people (exam/after/)")
people = defaultdict(dict)
texts = [(("ours", "the file", "sibling of V2", "R4"), x) for n, x in members(P("exam/after/results/raw.tar.xz"), ".jsonl") if "folk--part" in n]
for names, text in texts + [(("B0",), open(P("exam/after/b0-rows.jsonl")).read())]:
    for r in map(json.loads, text.splitlines()):
        if "session" in r:
            for n, v in zip(names, r["bb_per_100"]):
                people[n][r["session"]] = v
for n, x in people.items():
    print(f"{n:34} {mean(x.values()):+7.1f} ± {se(list(x.values())):.1f}   {len(x)} tables")
for a, b in (("sibling of V2", "ours"), ("ours", "B0")):
    d = [people[a][s] - people[b][s] for s in people[a]]
    print(f"{a + ' less ' + b:34} {mean(d):+7.1f} ± {se(d):.1f}")

print("4. Face to face with the yardstick (pluribus_yardstick/): D alone among five of it, one of it among five D")
sides = []
for part in ("d-among-yards", "yard-among-d"):
    x = [r["arms"][0]["ways"][2] / r["hands"] for f in glob.glob(P("pluribus_yardstick/rows/d-*/rows.tar.gz")) for n, text in members(f, ".jsonl") if os.path.basename(n).startswith(part) for r in map(json.loads, text.splitlines())]
    sides.append((mean(x), se(x)))
    print(f"{part:34} {mean(x):+7.2f} ± {se(x):.2f}   {len(x)} tables")
print(f"{'half the difference':34} {(sides[0][0] - sides[1][0]) / 2:+7.2f} ± {(sides[0][1] ** 2 + sides[1][1] ** 2) ** 0.5 / 2:.2f}")
