"""Reads the runs of PLAN.md.

    python3 read.py curve DIR             what the learner wins, by its hands of experience (evals/*.json, runs/*/purse.jsonl)
    python3 read.py whole DIR             the same learners against five of the whole best bot and five of the file (step F, whole/*.csv)
    python3 read.py thinks DIR            the same learners against five of the file that thinks and five of the file as it is (step I, thinks/*.csv)
    python3 read.py learned DIR           step U: who has learned from a bot that thinks, beside the ten-million learner as it was before (learned/*.csv, runs/thinker-*/purse.jsonl)
    python3 read.py settings DIR          step V: which setting of the thinking gives the tiny bettor more (settings/ARM-FIRST.csv)
    python3 read.py rests DIR             step W: today's best bot with the rule against rare moves, with the rule resting after odd raises, without it (rests/ARM-FIRST.csv)
    python3 read.py people CSV [CSV ...]  what the bot wins from people who learn, by hands at the table (rows of folk's example `adapting`)
    python3 read.py weak DIR              step P: the arms at the weak kinds, beside the first arm on the same cards (KIND.jsonl of folk's example `arms`)

Errors: of the curve by training seed and by deal, whichever is larger; of the people by session.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path


def mean(x):
    x = list(x)
    return sum(x) / len(x)


def error(x):
    x = list(x)
    m = mean(x or [0.0])
    return (sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)) ** 0.5 if len(x) > 1 else float("nan")


def show(x):
    x = list(x)
    return f"{mean(x):+7.1f} ± {error(x):4.1f}"


def curve(folder):
    """Rows: against, grid, hands. A run's name is AGAINST-GRID-HANDS-SEED, an evaluation's RUN@POINT-PICK."""
    folder = Path(folder)
    evals, own = defaultdict(list), {}
    for path in sorted(folder.glob("evals/*.json")):
        against, grid, hands, seed, point, pick = re.fullmatch(r"(.+)-(menu|wide|before|after)-(\d+)-(\d+)@(\d+)-(sample|greedy)", path.stem).groups()
        r = json.loads(path.read_text())
        evals[against, grid, int(hands), int(point), pick].append((r["bb_per_100"], r["error"]))
    for path in sorted(folder.glob("runs/*/purse.jsonl")):
        against, grid, hands, seed = re.fullmatch(r"(.+)-(menu|wide|before|after)-(\d+)-(\d+)", path.parent.name).groups()
        for r in map(json.loads, path.open()):
            if r["hands"]:
                own.setdefault((against, grid, int(hands), r["point"]), []).append(100 * r["bb"] / r["hands"])
    out = {}
    for (against, grid, hands, point, pick), x in sorted(evals.items()):
        values = [v for v, _ in x]
        by_deal = mean(e for _, e in x)  # the same deals for every seed: more seeds don't make it smaller
        e = max(error(values), by_deal) if len(x) > 1 else by_deal
        out[against, grid, hands, point, pick] = mean(values), e, len(x)
        paid = own.get((against, grid, hands, point))
        print(f"{against:10} {grid:6} told {hands:>10,} hands, after {point:>10,}, {pick:6}: {mean(values):+7.1f} ± {e:4.1f} ({len(x)} seeds: {', '.join(f'{v:+.0f}' for v in values)})"
              + (f"; while learning {show(paid) if len(paid) > 1 else f'{paid[0]:+7.1f}'}" if paid else ""))
    return out


def whole(folder):
    out = {}
    for path in sorted(Path(folder).glob("whole/best-*.csv"), key=lambda p: int(p.stem.split("-")[1])):
        hands = int(path.stem.split("-")[1])
        best, file = ({int(r["session"]): float(r["learner"]) for r in csv.DictReader(open(p, newline=""))} for p in (path, path.with_name(f"file-{hands}.csv")))
        assert best.keys() == file.keys(), "not the same sessions"
        out[hands] = less = [best[s] - file[s] for s in sorted(best)]
        print(f"after {hands:>10,} hands of learning: from five of the best bot {show(best.values())}, from five of the file {show(file.values())}, difference {show(less)} ({len(best)} sessions)")
    return out


def thinks(folder):
    """Rows come in blocks of sessions, FILE-HANDS-FIRST*.csv; a session that was played twice has to be the same. today/: step T, the best bot of 27 December on the same cards."""
    won = defaultdict(dict)
    for path in sorted([*Path(folder).glob("thinks/*.csv"), *Path(folder).glob("today/today-*.csv")]):
        who, hands = path.stem.split("-")[:2]
        for r in csv.DictReader(open(path, newline="")):
            assert r["illegal"] == "0", f"{path}: an illegal move"
            row = {k: float(v) for k, v in r.items() if k not in ("session", "illegal")}
            assert won[who, int(hands)].setdefault(int(r["session"]), row) == row, f"{path}: session {r['session']} came out another"
    for hands in sorted({h for _, h in won}):
        five = {who: won[who, hands] for who in ("file", "think", "today") if (who, hands) in won}
        s = sorted(five["file"])
        assert all(sorted(x) == s for x in five.values()), "not the same sessions"
        print(f"after {hands:>10,} hands of learning, {len(s)} sessions")
        for part in ("learner", "before_flop", "checked_down", "flop", "turn", "river"):
            line = [f"{who} {show([x[i][part] for i in s])}" for who, x in five.items()]
            line += [f"{who} less {than} {show([five[who][i][part] - five[than][i][part] for i in s])}" for who, than in (("think", "file"), ("today", "file"), ("today", "think")) if who in five]
            print(f"    {part:12} " + ", ".join(line))


def learned(folder):
    """Step U. Rows in blocks of sessions, BOT-LEARNER-FIRST.csv: BOT is think or today, LEARNER goeson, before or nothing. The words are the plan's: more than before by 2.5 errors, over zero by 2.5 errors."""
    won = defaultdict(dict)
    for path in sorted(Path(folder).glob("learned/*.csv")):
        bot, who, _ = path.stem.split("-")
        for r in csv.DictReader(open(path, newline="")):
            assert r["illegal"] == "0", f"{path}: an illegal move"
            assert int(r["session"]) not in won[bot, who], f"{path}: session {r['session']} twice"
            won[bot, who][int(r["session"])] = {k: float(v) for k, v in r.items() if k not in ("session", "illegal")}
    for who in ("goeson", "nothing"):
        for bot in ("think", "today"):
            if (bot, who) not in won:
                continue
            new, old = won[bot, who], won[bot, "before"]
            s = sorted(new)
            assert s == sorted(old), f"{bot} {who}: not the same sessions as before"
            print(f"{who} against {bot}, {len(s)} sessions")
            for part in ("learner", "before_flop", "checked_down", "flop", "turn", "river"):
                x, more = [new[i][part] for i in s], [new[i][part] - old[i][part] for i in s]
                line = f"    {part:12} {show(x)}, before {show([old[i][part] for i in s])}, more {show(more)}"
                if part == "learner":
                    line += f": it has {'' if mean(more) > 2.5 * error(more) else 'NOT shown that it has '}learned something against it; it {'beats it' if mean(x) > 2.5 * error(x) else 'has NOT shown that it beats it'}"
                print(line)
    for path in sorted(Path(folder).glob("runs/thinker-*/purse.jsonl")):
        rows, line = [json.loads(x) for x in path.open()], []
        for a, b in zip(rows, rows[1:]):  # the purse adds up: a stretch is what came between two points, its error is by hand
            n, bb, squares = (b[k] - a[k] for k in ("hands", "bb", "squares"))
            line.append(f"{a['hands']:,} to {b['hands']:,}: {100 * bb / n:+.0f} ± {100 * ((squares / n - (bb / n) ** 2) / n) ** 0.5:.0f}")
        if line:
            print(f"{path.parent.name}, while it learns, by hands: " + ", ".join(line))


def settings(folder):
    """Step V. What the learner wins from the thinking file with neither setting, with tiny-first, with known=0.01, with both. The words are the plan's, at 2.5 errors."""
    won = defaultdict(dict)
    for path in sorted(Path(folder).glob("settings/*.csv")):
        arm = path.stem.split("-")[0]
        for r in csv.DictReader(open(path, newline="")):
            assert r["illegal"] == "0" and int(r["session"]) not in won[arm], f"{path}: session {r['session']}"
            won[arm][int(r["session"])] = {k: float(v) for k, v in r.items() if k not in ("session", "illegal")}
    s = sorted(won["both"])
    assert len(won) == 4 and all(sorted(x) == s for x in won.values()), "not the same sessions"
    print(f"{len(s)} sessions")
    for part in ("learner", "before_flop", "checked_down", "flop", "turn", "river"):
        n, t, k, b = ([won[arm][i][part] for i in s] for arm in ("neither", "tiny", "known", "both"))
        more = {"both less neither": [w - z for z, w in zip(n, b)], "tiny-first's main effect": [(x - z + w - y) / 2 for z, x, y, w in zip(n, t, k, b)],
                "known's main effect": [(y - z + w - x) / 2 for z, x, y, w in zip(n, t, k, b)]}
        print(f"    {part:12} neither {show(n)}, tiny-first {show(t)}, known {show(k)}, both {show(b)}")
        print("                 " + ", ".join(f"{name} {show(x)}" + (" (over 2.5 errors)" if part == "learner" and mean(x) > 2.5 * error(x) else "") for name, x in more.items()))


def rests(folder):
    """Step W. What the learner wins from today's best bot (rule), from it with unless=odd (odd), from it without the rule (none). The words are the plan's, at 2.5 errors."""
    won = defaultdict(dict)
    for path in sorted(Path(folder).glob("rests/*.csv")):
        arm = path.stem.split("-")[0]
        for r in csv.DictReader(open(path, newline="")):
            assert r["illegal"] == "0" and int(r["session"]) not in won[arm], f"{path}: session {r['session']}"
            won[arm][int(r["session"])] = {k: float(v) for k, v in r.items() if k not in ("session", "illegal")}
    s = sorted(won["rule"])
    assert len(won) == 3 and all(sorted(x) == s for x in won.values()), "not the same sessions"
    print(f"{len(s)} sessions")
    for part in ("learner", "before_flop", "checked_down", "flop", "turn", "river"):
        x = {arm: [won[arm][i][part] for i in s] for arm in ("rule", "odd", "none")}
        less = {f"the rule costs (rule less {arm})" if arm == "none" else f"resting mends (rule less {arm})": [a - b for a, b in zip(x["rule"], x[arm])] for arm in ("none", "odd")}
        print(f"    {part:12} " + ", ".join(f"{arm} {show(v)}" for arm, v in x.items()))
        print("                 " + ", ".join(f"{name} {show(v)}" + (" (over 2.5 errors)" if part == "learner" and mean(v) > 2.5 * error(v) else "") for name, v in less.items()))


def people(paths):
    won, levels, illegal = defaultdict(dict), defaultdict(list), 0
    for path in paths:
        for r in csv.DictReader(open(path, newline="")):
            key, s, hands = (r["bot"], r["who"]), int(r["session"]), int(r["hands"])
            assert s not in won[key, hands], f"{path}: {key} {s} {hands} twice"
            won[key, hands][s] = 100 * float(r["bot_won"]) / hands
            levels[key, hands].append([float(r[k]) for k in ("on", "rises", "calls", "bets")])
            illegal += int(r["illegal"])
    bots, sorts = (sorted({k[0][i] for k in won}) for i in (0, 1))
    ends = sorted({k[1] for k in won})
    print(f"illegal moves: {illegal}\n\nWhat the bot wins, bb/100, in all hands up to there")
    for bot in bots:
        for sort in sorted(sorts, key=lambda x: (x != "still", x)):
            cells = [won.get(((bot, sort), h)) for h in ends]
            if any(cells):
                print(f"  {bot:8} {sort:16} | " + " | ".join(f"{h:,}: {show(c.values())} ({len(c)})" for h, c in zip(ends, cells) if c))
    print("\nLess the still ones, on the same cards")
    for bot in bots:
        for sort in sorts:
            if sort == "still" or ((bot, sort), ends[-1]) not in won:
                continue
            line = []
            for h in ends:
                a, b = won.get(((bot, sort), h), {}), won.get(((bot, "still"), h), {})
                both = sorted(a.keys() & b.keys())
                if len(both) > 1:
                    line.append(f"{h:,}: {show([a[s] - b[s] for s in both])}")
            print(f"  {bot:8} {sort:16} | " + " | ".join(line))
    if "file" in bots and len(bots) > 1:
        print("\nHow much more a bot wins than the file, on the same cards (its lead), and how much bigger that lead is than at the still people")
        for bot in bots:
            for sort in sorts if bot != "file" else ():
                line = []
                for h in ends:
                    a, b = won.get(((bot, sort), h), {}), won.get((("file", sort), h), {})
                    more = {s: a[s] - b[s] for s in a.keys() & b.keys()}
                    c, d = won.get(((bot, "still"), h), {}), won.get((("file", "still"), h), {})
                    change = [more[s] - (c[s] - d[s]) for s in sorted(more.keys() & c.keys() & d.keys())]
                    if len(more) > 1:
                        line.append(f"{h:,}: {show(more.values())}" + (f", the lead is bigger by {show(change)}" if sort != "still" and len(change) > 1 else ""))
                if line:
                    print(f"  {bot:8} {sort:16} | " + " | ".join(line))
    print("\nHow far their habits have turned (play on, raise, call, bet), mean of the five and how far tables differ")
    for (key, h), x in sorted(levels.items()):
        if key[1] in ("learn", "coin"):
            print(f"  {key[0]:8} {key[1]:6} {h:>6,}: " + ", ".join(f"{mean(v[i] for v in x):+.2f} (±{error(v[i] for v in x) * len(x) ** 0.5:.2f})" for i in range(4)))


def weak(folder):
    """By kind and arm: what it wins, and what it wins more than the first arm. The mean over the kinds has their errors, not their spread."""
    more = defaultdict(dict)
    for path in sorted(Path(folder).glob("*.jsonl")):
        arms = [json.loads(line) for line in path.open()]
        first = arms[0]
        assert not any(a["illegal"] for a in arms) and len({len(a["rows"]) for a in arms}) == 1
        for a in arms:
            line = f"{path.stem:8} {a['arm']:8} {mean(a['rows']):+7.2f} ± {error(a['rows']):4.2f} ({len(a['rows'])} sessions)"
            if a is not first:
                less = [x - y for x, y in zip(a["rows"], first["rows"])]
                more[a["arm"]][path.stem] = mean(less), error(less)
                line += f"; more than {first['arm']}: {mean(less):+.2f} ± {error(less):.2f}, other than it in {sum(x != 0 for x in less)} sessions"
            print(line)
    for arm, kinds in more.items():
        values = list(kinds.values())
        m, e = mean(v for v, _ in values), sum(e * e for _, e in values) ** 0.5 / len(values)
        behind = [k for k, (v, e) in kinds.items() if v < -2 * e]
        print(f"{arm}: mean over {', '.join(kinds)} {m:+.2f} ± {e:.2f}; behind by 2 errors at: {', '.join(behind) or 'none'}")
    return dict(more)


if __name__ == "__main__":
    {"curve": lambda a: curve(a[0]), "whole": lambda a: whole(a[0]), "thinks": lambda a: thinks(a[0]), "learned": lambda a: learned(a[0]), "settings": lambda a: settings(a[0]), "rests": lambda a: rests(a[0]), "people": people, "weak": lambda a: weak(a[0])}[sys.argv[1]](sys.argv[2:])
