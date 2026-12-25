"""A stand-in for each of the engine's programs that council-3's kit calls (test_council_3.py). It is copied under the program's name, writes what that program writes, in the same files and
columns, and notes how it was called. ``SKILL`` in the environment says what the new forms can do; ``COLUMNS`` holds the head that `room` really writes."""
import json
import os
import random
import sys

me = os.path.basename(sys.argv[0])
words = sys.argv[1 + (me == "exam"):]
a = dict(zip([x[2:] for x in words[::2]], words[1::2]))
with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "calls.log"), "a") as f:
    f.write(json.dumps([me, a]) + "\n")
SKILL = json.loads(os.environ.get("SKILL", "{}"))
BAD = int(os.environ.get("ILLEGAL", 0))


def form(name):
    return ("V" if "agree=off" in name else "T") if "second=" in name else "V2" if "agree=off" in name else ""


def skill(name, where):
    """`where`, or `where T` for one form alone."""
    return SKILL.get(f"{where} {form(name)}", SKILL.get(where, 0.0)) if form(name) in ("T", "V") else 0.0


def rows(path, head, lines):
    with open(path, "w") as f:
        f.write(head + "\n" + "".join(lines))


if me == "warm":
    odds = []
    for s in range(int(a["sessions"])):
        for h in map(int, a["hands"].split(",")):
            for c in range(1, 6):
                paid = 7.5 + random.Random(1000 * s + 10 * h + c).random() * h / 5
                odds.append(f"{s} {h} {c} 0 {4.0 if h > 3 or c < 4 else 1.0} {paid:.4f}\n")
                odds += [f"{s} {h} {c} {o} -1.0 7.5\n" for o in range(1, 6) if o != c]
    if "odds" in a:
        open(a["odds"], "w").write("".join(odds))
    if a["out"] != os.devnull:
        open(a["out"], "w").write("notes of " + a["council"] + "\n")
    if "chips" in a:
        lost = SKILL.get("calls cost", 1.0)
        open(a["chips"], "w").write("".join(f"{s} {lost * (-10 + s % 7)} {lost * (-20 + s % 5)} {lost * (-40 + s % 9)}\n" for s in range(int(a["sessions"]))))
elif me == "strike":
    council = a.get("council", "plain")
    for k in range(int(a["count"])):
        slot = "" if council == "plain" else "_" + "_".join(next(x for x in open(a["slots"]) if x.startswith(f"{k} ")).split()[1:])
        for t, base in ((t, {"fcpa6": 1.0, "off6": 0.8, "trap6": 0.9}[t]) for t in a["settings"].split(",")):
            path = f"{a['to']}_{t}_{k}{slot}.csv"
            if os.path.exists(path):
                continue
            more = 0.1 if "five" in a else 0.0 if council == "plain" else 0.2 + skill(council, "strike")
            n = int(a["deals"])
            luck, own = random.Random(k), random.Random(k * 7 + len(council) % 5)
            rows(path, "deal,hands,actual,all_in_equity,a6,averaged", [f"{d},6,0,{600 * (base + more + luck.gauss(0, 1) + own.gauss(0, 0.05)):.3f},0,0\n" for d in range(k * n, k * n + n)])
            open(path.replace(".csv", ".books"), "w").write(f"{6 * n} {-0.03 + (0.01 if more else 0.0):.6f} 0.002000\n")
elif me == "planner":
    for who in a["who"].split(","):
        lines, more = [], float(who.rpartition(":")[2]) if who.startswith("books") else 0.0
        for s in range(int(a["sessions"])):
            rng = random.Random(s)
            lines += [f"{s},{h},0,0,0,{rng.gauss(0.05, 2) - 0.03 * more:.3f},1,{rng.gauss(-0.03, 0.5) + 0.12 * more:.4f},,,\n" for h in range(int(a["hands"]))]
        name = "plays_" + who[6:].partition("?")[0].rpartition("/")[2].removesuffix(".bps") if who.startswith("plays:") else who.replace(":", "_")
        rows(os.path.join(a["to"], name + ".csv"), "session,hand,seat,class,tenth,won,shown,booked,sure,open,account", lines)
elif me == "account":
    def dangers(text):
        return [float(x[0]) + 2 * float(x[1]) for x in (y.split(":") for y in text.split(","))]

    def at(p, c):
        """Made up: the more a hand costs, the less is won. Twice the price, half the win."""
        by = [max(0.6 * x / p, 0.0 if c is None else 0.6 * max(dangers(a["second"])) / c) for x in dangers(a["open"])]
        return {"P": p, "c": c, "bound": max(by), "middle": max(by) - 1, "worst fixed plan": max(by) - 2, "by": [{"middle": x - 1, "bound": x} for x in by]}
    if "at" in a:
        print(json.dumps({"at": [at(float(x.split(":")[0]), float(x.split(":")[1]) if ":" in x else None) for x in a["at"].split(",")]}))
    else:
        n, second = len(dangers(a["open"])), "second" in a
        bars = [tuple(map(float, x.split(":"))) for x in a["bars"].split(",")] if "bars" in a else [(float("inf"), float(a["bar"]))] * n
        assert len(bars) == n

        def holds(p, c):
            return all(x["middle"] <= m and x["bound"] <= top for x, (m, top) in zip(at(p, c)["by"], bars))
        p = next((p for p in range(1, 51) if holds(p / 100, min(p, 15) / 100 if second else None)), None)
        c = next((c for c in range(1, min(p, 15) + 1) if holds(p / 100, c / 100)), None) if p and second else None
        print(json.dumps({"lowest": at(p / 100, c / 100 if c else None) if p else None}))
elif me == "lone":
    more = SKILL.get("lone", 0.0)
    rng = random.Random(4)
    rows(a["out"], "attacker,session,deal,with_second,with_file", [f"{t},{s},{d},{6 * more + rng.gauss(1, 0.1):.3f},{rng.gauss(1, 0.1):.3f}\n" for t in a["settings"].split(",") for s in range(int(a["sessions"])) for d in range(int(a["deals"]))])
elif me == "gifts":
    rng = random.Random(3)
    lines = [f"{w},{s},{h},{rng.gauss(0.8, 1):.4f},0,0,0,0,1,0\n" for w in a["who"].split(",") for s in range(int(a["sessions"])) for h in range(int(a["hands"]))]
    rows(a["out"], "who,session,hand,gift,error,strict,clear,gain,shown,won", lines)
elif me == "room":
    first, columns, size = int(a.get("first", 0)), os.environ["COLUMNS_OF_ROOM"].split(","), int(a["hands"]) / 100
    lines = []

    def row(s, arm, **known):
        known = {"table": a["table"], "session": s, "hands": a["hands"], "arm": arm, "moves": 1000, "illegal": 0, **known}
        lines.append(",".join(str(known.get(c, 0)) for c in columns) + "\n")
    for s in range(first, first + int(a["sessions"])):
        luck = random.Random(s).gauss(0, 100)
        row(s, "plain", played=round(luck * size, 3))
        for i, arm in enumerate(a["arms"].split(",")):
            own, top = random.Random(f"{a['table']} {s} {i}"), 8.0 + skill(arm, a["table"])
            share = "share b" if a.get("five", "").startswith("plcp:") else "share"
            second = int(a["hands"]) * (SKILL.get(share, 0.1) if a["table"] == "files" else 0.3) if form(arm) in ("T", "V") else 0
            wide = 0.15 if a["table"] == "files" else 1.0       # two councils lie nearer to each other among strong files
            row(s, arm, played=round((luck + top + own.gauss(0, 30 * wide)) * size, 3), priced=round((8.0 + own.gauss(0, 8 * wide)) * size, 3), switched=round((top - 8.0 + own.gauss(0, 4 * wide)) * size, 3) if second else 0.0, changed=20 + 30 * i,
                second=int(second), open=int(second // 2), illegal=BAD)
    rows(a["out"], ",".join(columns), lines)
    who = ["plain", *a["arms"].split(",")]
    print("file:x, tables 0, cards 1: 9 sessions, 300 hands an arm, 5 s\nplain   played   +1.00 ±  1.00  priced   +0.00 ±  0.00  changed  0.00%    0.010 ms a move")
    print("one decision, in milliseconds: the middle one, 95%, 99%, the slowest; how many above 250; how often the time was up; the notes")
    for i, x in enumerate(who):
        print(f"{x:75} {i + 0.001:8.3f} {i + 1.5:8.2f} {i + 2.5:8.2f} {i + 300.5 + first:8.2f}  {i} and 0 of {1000 + i}  0.250")
    print("the same by street, and how many decisions")
    for i, x in enumerate(who):
        for k, street in enumerate(("preflop", "flop", "turn", "river")):
            print(f"{x:75} {street:7} {i + k / 10:8.3f} {i + 1.5:8.2f} {i + 2.5:8.2f} {i + 90.5:8.2f}  {100 * k + i}")
elif me == "exam":
    n, arms, table = int(a["sessions"]), a["arms"].split(","), a["table"].partition(":")[0]
    luck = [random.Random(s).gauss(0, 100) for s in range(n)]
    if all(x.startswith("blueprint:") for x in arms):       # our file and the second one in every hand
        tops, apart = [0.0, SKILL.get("every hand b" if "plcp:" in a["table"] else "every hand", -3.0)], 20
    else:       # at `lone` the figure is the stranger's
        where = "exam " + table if table in ("formula", "amateur", "learned") else "turned" if table == "lone" else "strangers" if "second" in a["table"] else "ours"
        tops, apart = [skill(x, where) for x in arms], 30 if where.startswith("exam") else 5
    kept = [[round(luck[s] + random.Random(f"{a['table']} {s} {i}").gauss(0, apart) + top, 3) for s in range(n)] for i, top in enumerate(tops)]
    print(json.dumps({"sessions": n, "kept": kept, "illegal": [BAD] * len(arms)}))
