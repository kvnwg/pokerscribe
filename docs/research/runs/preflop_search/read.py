"""Reads the lines of engine/crates/exam/examples/preflop_forks.rs.
  read.py piles ARM FIVE.jsonl LONE.jsonl    where arm number ARM (0, 1, ...) wins more than our file: bb/100, one of ours among five strangers, and
                                             one stranger among five of ours (there: how much less the stranger wins)
  read.py sum FILE...                        every arm's whole gain a file: by its forks, and in chips
  read.py match FOLDER ARM,ARM,...           the match (match.sh): each arm at each table, both seatings together, bb/100
  read.py judge FOLDER ARM,ARM,...           the judge (judge.sh): first cards, fresh cards and both, each arm and the last arm less the first
  read.py learn PLAIN PATCHED ...            part 7's question 1: what learners win from five of the plain file (PLAIN: ../adapting's folder with evals/) and from five
                                             of a patched one (each PATCHED: a folder of learn.sh), and the share of it that is gone. Errors: the larger of the one
                                             between trainings and the one by deal; of a difference the two together
  read.py council FOLDER ARM,ARM,...         part 7's question 3 under the council (council.sh): what the council wins more than our file, and what it wins more still on each patched file
  read.py rule FOLDER                        part 8: every question of the rule with its bar, from what next.sh has left in FOLDER
  read.py attack FOLDER NAME NAME...         part 7's question 2 (attack.sh): what LBR6 wins from each, and from the later ones more than from the first, deal by deal
Errors are over table numbers (attack: over deals)."""
import glob, json, math, os, re, sys

RAISES = ["the first raise", "the second raise", "a third or later raise"]
FAR = ["nearer than one blind", "further than one blind"]
STILL = ["two", "three", "four or more"]


def load(path): return sorted((json.loads(l) for l in open(path)), key=lambda r: r["number"])


def mean(xs):
    """Mean and error of figures a table number, all of the same size."""
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) if len(xs) > 1 else float("nan")


def cell(rows, arm, piles, sign, what=3):
    return mean([sign * sum(r["arms"][arm]["piles"][p][what] for p in piles) / r["hands"] for r in rows])


def show(x): return f"{x[0]:+7.3f} ± {x[1]:.3f}"


def both(tables, arm, piles):
    a, b = (cell(rows, arm, piles, sign) for rows, sign in tables)
    return a, b, ((a[0] + b[0]) / 2, math.hypot(a[1], b[1]) / 2)


def piles(arm, five, lone):
    tables = [(load(five), 1), (load(lone), -1)]
    print("hands:", *(sum(r["hands"] for r in t[0]) for t in tables))
    print(f"{'':58}{'ours among five':>18}{'one among ours':>18}{'together':>18}   asked and changed, per 100 hands")
    def line(name, ps):
        a, b, c = both(tables, arm, ps)
        often = [100 * sum(r["arms"][arm]["piles"][p][k] for r in rows for p in ps) / sum(r["hands"] for r in rows) for rows, _ in tables for k in (0, 2)]
        print(f"{name:58}{show(a):>18}{show(b):>18}{show(c):>18}   " + " ".join(f"{x:6.2f}" for x in often))
    line("everything", range(20))
    line("the search's place: two still in, further than one blind", [9 + 3 * r for r in range(3)])
    line("two still in, nearer", [3 * r for r in range(3)])
    line("three or more, further than one blind", [9 + 3 * r + s for r in range(3) for s in (1, 2)])
    line("three or more, nearer", [3 * r + s for r in range(3) for s in (1, 2)])
    line("no foreign size", [18, 19])
    for r in range(3):
        line(RAISES[r], [9 * f + 3 * r + s for f in (0, 1) for s in range(3)])
        for f in (0, 1):
            for s in range(3): line(f"   {FAR[f]}, {STILL[s]} still in", [9 * f + 3 * r + s])


def total(paths):
    for p in paths:
        rows = load(p); print(p, sum(r["hands"] for r in rows), "hands")
        for i in range(len(rows[0]["arms"])):
            v = mean([r["arms"][i]["value"] / r["hands"] for r in rows]); c = mean([r["arms"][i]["chips"] / r["hands"] for r in rows])
            print(f"  arm {i}: forks {show(v)}   chips {show(c)}")


def match(folder, arms):
    """TABLE-five.jsonl and TABLE-lone.jsonl: a strong table's two seatings. TABLE.jsonl: a weak one."""
    import os
    names = sorted(f[:-6] for f in os.listdir(folder) if f.endswith(".jsonl"))
    tables = {n: load(f"{folder}/{n}.jsonl") for n in names}
    arms = arms.split(",")
    print(f"{'':28}" + "".join(f"{a:>20}" for a in arms))
    def line(name, cells): print(f"{name:28}" + "".join(f"{show(c) if c else '':>20}" for c in cells))
    gain = lambda n, i, sign=1: cell(tables[n], i, range(20), sign) if i < len(tables[n][0]["arms"]) else None
    weak = []
    for n in names:
        if n.endswith("-lone"): continue
        a = [gain(n, i) for i in range(len(arms))]
        if n.endswith("-five") and n[:-5] + "-lone" in tables:
            b = [gain(n[:-5] + "-lone", i, -1) for i in range(len(arms))]
            c = [x and y and ((x[0] + y[0]) / 2, math.hypot(x[1], y[1]) / 2) for x, y in zip(a, b)]
            line(n[:-5] + ", ours among five", a); line(n[:-5] + ", one among ours", b); line(n[:-5] + ", TOGETHER", c)
        else:
            line(n, a); weak += [a] if n.split("-")[0] in ("formula", "amateur", "learned") else []
    if weak: line("the weak kinds, TOGETHER", [None if None in x else (sum(y[0] for y in x) / len(x), math.sqrt(sum(y[1] ** 2 for y in x)) / len(x)) for x in zip(*weak)])


def judge(folder, arms):
    """Each arm's gain, and the last arm's less the first's (the same cards)."""
    arms = arms.split(",")
    print(f"{'':28}" + "".join(f"{a:>20}" for a in arms + ([f"{arms[-1]} - {arms[0]}"] if len(arms) > 1 else [])))
    def of(name, sign):
        rows = [[sign * sum(p[3] for p in a["piles"]) / r["hands"] for a in r["arms"]] for r in load(f"{folder}/{name}.jsonl")]
        return [r + [r[-1] - r[0]] * (len(arms) > 1) for r in rows]
    every = []
    for part, name in (("", "first cards"), ("2", "fresh cards")):
        tables = [of("five" + part, 1), of("lone" + part, -1)]; every.append(tables)
        report(name, tables)
    report("all of them", [every[0][i] + every[1][i] for i in range(2)])


def learners(folder):
    """What the learners of a folder of curve.sh win: grid and hands of the training -> how they play -> what each training wins, and its error by deal."""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "evals", "*.json"))):
        name = re.fullmatch(r".+-(wide|before|after|under)-(\d+)-\d+@(\d+)-(sample|greedy)", os.path.basename(path)[:-5])
        if name and name[2] == name[3]:
            r = json.load(open(path)); out.setdefault((name[1], int(name[2])), {}).setdefault(name[4], []).append((r["bb_per_100"], r["error"]))
    return out


def won(plays):
    """Mean and error of the trainings: the same deals for all of them, so the error by deal doesn't shrink with their number."""
    by_deal = sum(e for _, e in plays) / len(plays)
    m, e = mean([v for v, _ in plays])
    return m, by_deal if math.isnan(e) else max(e, by_deal)


def learn(plain, *patched):
    plain = learners(plain)
    for folder in patched:
        print(folder)
        for key, ways in sorted(learners(folder).items(), key=lambda x: (x[0][0] != "wide", x[0][1])):
            for how, plays in sorted(ways.items(), reverse=True):
                b, was = won(plays), plain.get(key, {}).get(how)
                line = f"  {dict(wide='many sizes', before='many sizes before the flop only', after='many after it only', under='many sizes, the open to 5 at 4.9')[key[0]]}, {key[1]:>9,} hands, {how:6}: patched {b[0]:+7.1f} ± {b[1]:4.1f} ({len(plays)}: {', '.join(f'{v:+.0f}' for v, _ in plays)})"
                if was:
                    a = won(was); d, e = a[0] - b[0], math.hypot(a[1], b[1])
                    line += f"   plain {a[0]:+7.1f} ± {a[1]:4.1f} ({len(was)})   less by {d:+7.1f} ± {e:4.1f}, {d / e:4.1f} errors, {100 * d / a[0]:3.0f}% gone"
                print(line)


def council(folder, arms):
    arms = arms.split(","); every = []
    print(f"{'':12}{'hands':>9}{'the council':>20}" + "".join(f"{a + ' more':>20}" for a in arms) + "    bb/100; the council: more than the plain file")
    for kind in ("formula", "amateur", "learned"):
        if not os.path.exists(f"{folder}/{kind}.jsonl"): continue
        rows = load(f"{folder}/{kind}.jsonl"); won = [[a["ways"][2] / r["hands"] for a in r["arms"]] for r in rows]
        cells = [mean([w[0] for w in won])] + [mean([w[i + 1] - w[0] for w in won]) for i in range(len(arms))]
        print(f"{kind:12}{sum(r['hands'] for r in rows):9,}" + "".join(f"{show(c):>20}" for c in cells)); every.append(cells)
    print(f"{'the three':21}" + "".join(f"{show((sum(x[0] for x in m) / len(m), math.hypot(*(x[1] for x in m)) / len(m))):>20}" for m in zip(*every)))


def attack(folder, *names):
    """The figure is LBR6's own best one, `a6`; the same deals for all."""
    chips = [[float(l.split(",")[4]) for l in open(f"{folder}/{n}.csv").read().split()[1:]] for n in names]
    hands = json.load(open(f"{folder}/{names[0]}.json"))["replays_per_deal"]
    for n, rows in zip(names, chips):
        assert len(rows) == len(chips[0]), "not the same deals"
        print(f"{n:24}{show(mean([x / hands for x in rows]))}   less the first {show(mean([(x - y) / hands for x, y in zip(rows, chips[0])]))}   {len(rows):,} deals")


def rule(folder):
    """The words of part 8's rule, one line a question. A question that isn't played, or on fewer hands than the rule asks, says so, and then there is no yes."""
    said = []
    def says(question, figure, bar, yes, had=1, asked=1):
        few = had < asked
        said.append(None if few else yes)
        print(f"{question:44}{figure:42}{bar:26}{f'too few: {had:,} of {asked:,}' if few else 'yes' if yes else 'NO'}")
    def there(*names):
        gone = [n for n in names if not os.path.exists(os.path.join(folder, n))]
        if gone: said.append(None); print(f"not played yet: {', '.join(gone)}")
        return not gone
    plain, patched = (learners(os.path.join(folder, "learn-" + n)) for n in ("plain", "patched"))
    for grid, hands, seeds, name in (("wide", 1_000_000, 4, "1. a learner of a million hands wins less"), ("wide", 100_000, 8, "1. of 100,000 hands, no more"), ("before", 1_000_000, 2, "   sizes only before the flop (shown)")):
        a, b = (x.get((grid, hands), {}).get("sample", []) for x in (plain, patched))
        if min(len(a), len(b)) < 2: grid == "wide" and said.append(None); print(f"not played yet: {name[3:]}"); continue
        (x, e), (y, f) = won(a), won(b); d, s = x - y, math.hypot(e, f); figure = f"{x:+.0f} ± {e:.0f} to {y:+.0f} ± {f:.0f}, {d / s:.1f} errors"
        if grid == "before": print(f"{name:44}{figure}"); continue
        says(name, figure, *(("by 2.5 errors", d >= 2.5 * s) if hands == 1_000_000 else ("not more by 2 errors", d >= -2 * s)), min(len(a), len(b)), seeds)
    if there("attack/wide-t-plain.json", "attack/wide-t-from=1.6.json", "attack/wide-t-plain.csv", "attack/wide-t-from=1.6.csv"):
        a, b = ([float(l.split(",")[4]) for l in open(f"{folder}/attack/wide-t-{n}.csv").read().split()[1:]] for n in ("plain", "from=1.6"))
        assert len(a) == len(b), "not the same deals"
        m, e = mean([(y - x) / json.load(open(f"{folder}/attack/wide-t-plain.json"))["replays_per_deal"] for x, y in zip(a, b)])
        says("2. LBR6-wide-T wins no more", f"{m:+.1f} ± {e:.1f}", "not more by 2 errors", m <= 2 * e, len(a), 22_000)
    alone, council = (lambda r: sum(p[3] for p in r["arms"][0]["piles"])), (lambda r: r["arms"][1]["ways"][2] - r["arms"][0]["ways"][2])
    for name, sub, gain, asked in (("3. alone at ", "match/weak", alone, (300_000,) * 3), ("3. under the council at ", "council", council, (18_000, 48_000, 36_000))):
        for kind, least in zip(("formula", "amateur", "learned"), asked):
            if there(f"{sub}/{kind}.jsonl"):
                rows = load(f"{folder}/{sub}/{kind}.jsonl"); m, e = mean([gain(r) / r["hands"] for r in rows])
                says(name + kind, f"{m:+.2f} ± {e:.2f}, down to {m - 2 * e:+.2f}", "not down to -2", m - 2 * e > -2, sum(r["hands"] for r in rows), least)
    parts = [f"outside/{p}.jsonl" for p in ("five", "five2", "lone", "lone2")]
    if there(*parts):
        rows = [[r for n in names for r in load(f"{folder}/{n}")] for names in (parts[:2], parts[2:])]
        a, b = (mean([sign * alone(r) / r["hands"] for r in x]) for sign, x in zip((1, -1), rows)); m, e = (a[0] + b[0]) / 2, math.hypot(a[1], b[1]) / 2
        says("4. among the outside bot", f"{m:+.3f} ± {e:.3f}", "not behind by 2 errors", m >= -2 * e, sum(r["hands"] for x in rows for r in x), 1_200_000)
    if there("match/weak/copies-five.jsonl"):
        rows = load(f"{folder}/match/weak/copies-five.jsonl"); n = sum(p[2] for r in rows for p in r["arms"][0]["piles"])
        says("5. among copies", f"{n:.0f} forks in {sum(r['hands'] for r in rows):,} hands", "none", n == 0, sum(r["hands"] for r in rows), 40_000)
    made = sorted(os.listdir(os.path.join(folder, "made"))) if os.path.isdir(os.path.join(folder, "made")) else []
    print(f"the patch: sha256 {', '.join(m[:16] for m in made) or 'not noted'}")
    if len(made) > 1: said = [None]; print("These rows come from different patches, so they aren't read together.")
    print("THE PATCH " + ("DOES NOT PASS" if False in said else "PASSES" if all(said) else "isn't judged yet"))


def report(name, tables):
    cells = [[mean(x) for x in zip(*t)] for t in tables]
    for seating, row in zip(("ours among five", "one among ours"), cells): print(f"{name + ', ' + seating:28}" + "".join(f"{show(x):>20}" for x in row))
    print(f"{name + ', TOGETHER':28}" + "".join(f"{show(((a[0] + b[0]) / 2, math.hypot(a[1], b[1]) / 2)):>20}" for a, b in zip(*cells)))


if __name__ == "__main__":
    if sys.argv[1] == "piles": piles(int(sys.argv[2]), *sys.argv[3:5])
    elif sys.argv[1] == "match": match(*sys.argv[2:4])
    elif sys.argv[1] == "judge": judge(*sys.argv[2:4])
    elif sys.argv[1] == "council": council(*sys.argv[2:4])
    elif sys.argv[1] == "attack": attack(*sys.argv[2:])
    elif sys.argv[1] == "rule": rule(sys.argv[2])
    elif sys.argv[1] == "learn": learn(*sys.argv[2:])
    else: total(sys.argv[2:])
