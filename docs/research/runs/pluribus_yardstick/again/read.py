"""The one reading of PLAN.md: python3 read.py OUT   (the folder with rows/, as play.py wrote it). Written before the first counted hand. Standard library only.

    python3 read.py --counts OUT        which numbers are there, nothing else
    python3 read.py --practice OUT      whether practice hands are in order: never who won
    python3 read.py --minutes OUT       how long the plan takes by the seconds of the practice hands
    python3 read.py --old FOLDER        the practice hands of 26 December (../programs/d.sh practice) against ../programs/d_practice.txt

A row and its cheap twin (table.py): the twin says how lucky the files alone were on the row's cards, and that luck is taken off (with_twin). The mean stays the same.
A twin that isn't longer than its row isn't used, and the page says so.

bb/100 with one standard error; the unit is a table number. A row that the clock cut is read up to its first missing number: later ones that happen to be there were the quick ones."""
import glob
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import table as T

CLEAR, FAR, LEAST = 2.8, 3.0, 0.5      # "ahead" or "behind" from here on; the chips and the forks may lie so many errors apart; a row with less than this share of its hands isn't read
CALLED = {"ours": "our new bot", "yard": "the yardstick", "plain-four": "the new file alone", "plain-big": "the yardstick's file alone"}


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.inf


def load(folder, name):
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, f"{name}.*.jsonl"))):
        for r in map(json.loads, open(f, encoding="utf-8")):
            assert r["number"] not in out, f"{name}: number {r['number']} was played twice"
            out[r["number"]] = r
    return out


def unbroken(name, had):
    """The numbers from the row's first one on, up to the first that is missing."""
    n = first = T.ROWS[name].get("first", 0)
    while n in had:
        n += 1
    return [had[k] for k in range(first, n)]


def wins(r, arm, name):
    return r["arms"][arm]["ways"][2 if T.ROWS[name]["ways"].endswith("all") else 1] / r["hands"]


def with_twin(row, files):
    """The mean of a row, less the luck that its twin shows. ``row`` and ``files`` begin with the same number. On the row's own numbers the files won a little more or less than on all
    of the twin's; ``share`` of that is taken off the row's mean. ``share`` is the slope of the row on the twin, so a twin that has nothing in common with its row changes nothing.
    The error counts what each number adds to the sum, so numbers that stand in both are no trouble."""
    n, m = len(row), len(files)
    if m <= n or n < 10:
        return mean(row)
    x, own, all_ = sum(row) / n, sum(files[:n]) / n, sum(files) / m
    over = sum((f - own) ** 2 for f in files[:n])
    share = sum((a - x) * (f - own) for a, f in zip(row, files)) / over if over else 0.0
    adds = [((a - x) - share * (f - own)) / n + share * (f - all_) / m for a, f in zip(row, files)] + [share * (f - all_) / m for f in files[n:]]
    return x - share * (own - all_), math.sqrt(sum(a * a for a in adds) * n / (n - 2))


def word(m, e):
    if abs(m) >= CLEAR * e:
        return "**AHEAD**" if m > 0 else "**BEHIND**"
    return f"not told apart, {m - 2 * e:+.2f} to {m + 2 * e:+.2f}"


def fig(x):
    return f"{x[0]:+.2f} ± {x[1]:.2f}"


def instrument(name, rows, arm):
    """What must be 0, and how many errors the plain chips lie from the forks."""
    odd = sum(r["arms"][arm]["odd"] for r in rows)
    m, e = mean([wins(r, arm, name) - r["arms"][arm]["chips"] / r["hands"] for r in rows])
    return odd, m / e if e else 0.0 if m == 0 else math.inf


def reading(out):
    said, rows, short, faults = [], {}, [], []
    for name, x in T.ROWS.items():
        got = unbroken(name, load(os.path.join(out, "rows"), name))
        if name in T.TWINS and len(got) < LEAST * x["count"]:
            short.append(f"{name}: {len(got)} of {x['count']} numbers")
        rows[name] = got
    if any(s.startswith(("ours-among-yards:", "yard-among-ours:", "outside:")) for s in short):
        raise SystemExit("nothing is read: " + "; ".join(short))
    unused = [t for n, t in T.TWINS.items() if len(rows[t]) <= len(rows[n])]
    lacks = [n for n in T.WEAK if any(s.startswith(n + ":") for s in short)]
    value = {}
    said.append("| Row | Hands | Bot | Over the plain file, or won from the five | Preflop, flop, turn, river | Chips, errors away |\n| --- | --- | --- | --- | --- | --- |")
    for name, got in rows.items():
        if name.removesuffix("-files") in lacks:
            continue
        for a, bot in enumerate(T.ROWS[name]["arms"]):
            value[name, bot] = [wins(r, a, name) for r in got]
            odd, far = instrument(name, got, a)
            if odd or abs(far) > FAR:
                faults.append(f"{name}, {CALLED[bot]}: odd {odd}, the chips lie {far:+.1f} errors away")
            streets = ", ".join(f"{mean([r['arms'][a]['streets'][k] / r['hands'] for r in got])[0]:+.2f}" for k in range(4))
            said.append(f"| {name} | {len(got) * T.ROWS[name]['hands']:,} | {CALLED[bot]} | {fig(mean(value[name, bot]))} | {streets} | {far:+.1f} |")

    def files(name, bot):
        """What the file under a bot wins alone in the row's twin; nothing where that is the row's own plain file."""
        return value.get((T.TWINS[name], T.OF[bot])) or [0.0] * len(rows[T.TWINS[name]])

    def alone(name, a):
        return with_twin(value[name, a], files(name, a))

    def minus(name, a, b):
        return with_twin([x - y for x, y in zip(value[name, a], value[name, b])], [x - y for x, y in zip(files(name, a), files(name, b))])

    (a, ea), (b, eb) = alone("ours-among-yards", "ours"), alone("yard-among-ours", "yard")
    lines = [("1. Face to face: half of (what ours wins alone among five yardsticks, less what one yardstick wins among five of ours)", ((a - b) / 2, math.hypot(ea, eb) / 2)),
             ("2. Among five of the outside bot, on the same hands", minus("outside", "ours", "yard"))]
    kinds = [k for k in T.WEAK if k not in lacks]
    pooled = lambda x, y: (lambda f: (sum(m for m, _ in f) / len(f), math.hypot(*(e for _, e in f)) / len(f)))([minus(k, x, y) for k in kinds])
    if kinds:
        lines.append((f"3. Weak tables, the mean of {', '.join(kinds)}, on the same hands", pooled("ours", "yard")))
    said.append("\n## The rule: our new bot minus the yardstick\n\n| Question | bb/100 | The word |\n| --- | --- | --- |")
    said += [f"| {q} | {fig(f)} | {word(*f)} |" for q, f in lines]
    beside = [("What our new bot wins alone among five yardsticks", (a, ea)), ("What one yardstick wins among five of ours", (b, eb))]
    if kinds:
        beside += [(f"Our new bot minus the yardstick, {k}", minus(k, "ours", "yard")) for k in kinds]
    said.append("\n## Beside it, no rule\n\n| | bb/100 |\n| --- | --- |")
    said += [f"| {q} | {fig(f)} |" for q, f in beside]
    real = guess()
    said.append(f"\n## The estimate for the real Pluribus\n\nThe real one minus the yardstick stays the sum of guesses of 26 December: {fig(real)} (`../programs/estimate.py`).\n\n| Ours minus the real one | bb/100 | The word |\n| --- | --- | --- |")
    for q, (m, e) in zip(("Face to face", "Among strong strangers", "Weak tables"), (f for _, f in lines)):
        m, e = m - real[0], math.hypot(e, real[1])
        said.append(f"| {q} | {fig((m, e))} | {'about level' if abs(m) < 2 * e else 'ours ahead' if m > 0 else 'ours behind'}, {m - 2 * e:+.1f} to {m + 2 * e:+.1f} |")
    head = ["# The yardstick again: the reading\n"]
    head += ["**LOOK AT THE INSTRUMENT FIRST:** " + "; ".join(faults) + "\n"] if faults else ["The instrument held: `odd` is 0 everywhere, and the plain chips lie within 3 errors of the forks.\n"]
    head += ["**Not read, too short:** " + "; ".join(short) + "\n"] if short else []
    head += ["**Twins not used, too short:** " + ", ".join(unused) + "\n"] if unused else []
    return "\n".join(head + said)


def guess():
    """What estimate.py says the real one is ahead of the yardstick: its line "together"."""
    text = subprocess.run([sys.executable, os.path.join(HERE, "../programs/estimate.py"), *"010101"], capture_output=True, text=True, check=True).stdout
    line = next(x for x in text.splitlines() if x.split()[0:1] == ["together"]).split()
    return float(line[1]), float(line[3])


def counts(out):
    for name, x in T.ROWS.items():
        had = load(os.path.join(out, "rows"), name)
        print(f"{name}: {len(had)} of {x['count']} numbers, {len(unbroken(name, had))} without a gap, {len(had) * x['hands']:,} hands")


def practice(out):
    good = True
    for name, x in T.ROWS.items():
        got = list(load(os.path.join(out, "practice"), name).values())
        if len(got) < 2:
            continue
        hands = got[0]["hands"]
        for a, bot in enumerate(x["arms"]):
            odd, far = instrument(name, got, a)
            spread = mean([wins(r, a, name) for r in got])[1] * math.sqrt(len(got) * hands) / 100
            ok = odd == 0 and abs(far) <= 1.5 * FAR      # wider than the reading's: a few hands, and a false alarm would end the job
            good &= ok
            print(f"{name}, {bot}: {len(got) * hands} hands, spread {spread:.2f} bb a hand, {sum(r['arms'][a]['thinking'] for r in got) / len(got) / hands:.2f} s of thinking and "
                  f"{sum(r['arms'][a]['pricing'] for r in got) / len(got) / hands:.2f} of counting a hand, odd {odd}, chips {abs(far):.1f} errors away: {'fine' if ok else 'NOT FINE'}")
        for i, a in enumerate(x["arms"]):
            for j in range(i):
                d = mean([wins(r, j, name) - wins(r, i, name) for r in got])[1]
                print(f"   {x['arms'][j]} beside {a}: spread {d * math.sqrt(len(got) * hands) / 100:.2f}")
        twin = load(os.path.join(out, "practice"), T.TWINS.get(name, "-"))
        for a, bot in enumerate(x["arms"]) if len(twin) > 1 else ():
            if T.OF[bot] in (own := T.ROWS[T.TWINS[name]]["arms"]):
                both = [(wins(r, a, name), wins(twin[r["number"]], own.index(T.OF[bot]), T.TWINS[name])) for r in got if r["number"] in twin]
                print(f"   {bot} less its file in the twin: spread {mean([p - q for p, q in both])[1] * math.sqrt(len(both) * hands) / 100:.2f}")
        print(f"   {sum(r['seconds'] for r in got) / len(got) / hands:.2f} core seconds a hand in all, the slowest number {max(r['seconds'] for r in got):.0f} s")
    print("PRACTICE PASSED" if good else "PRACTICE FAILED")
    return good


def minutes(out):
    """How long the planned hands take by the seconds of the practice: on 64 rented cores, each about 1.6 of the ones that practised."""
    for step in (["ours-among-yards", "yard-among-ours"], ["outside"], list(T.WEAK)):
        total, lacks = 0.0, []
        for name in [n for row in step for n in (row, T.TWINS[row])]:
            got = list(load(os.path.join(out, "practice"), name).values())
            if not got:
                lacks.append(name)
                continue
            total += sum(r["seconds"] for r in got) / sum(r["hands"] for r in got) * T.ROWS[name]["count"] * T.ROWS[name]["hands"]
        print(f"{', '.join(step)}: about {total / 1.6 / 64 / 60:.0f} minutes as planned" + (f" (not measured: {', '.join(lacks)})" if lacks else ""))


def old(folder):
    """The digits of 26 December. The rented machine has another kind of processor, so one or two of the eight may differ in a last digit and what follows from it."""
    keys = ("chips", "ways", "noise", "streets", "decisions", "forks", "odd")
    want = {(x.split()[0], json.loads(x.split(" ", 1)[1])[0]): json.loads(x.split(" ", 1)[1]) for x in open(os.path.join(HERE, "../programs/d_practice.txt"), encoding="utf-8")}
    same = 0
    for (row, number), w in sorted(want.items()):
        got = [r for f in glob.glob(f"{folder}/practice-{row}.jsonl") for r in map(json.loads, open(f, encoding="utf-8")) if r["number"] == number]
        ok = bool(got) and [number] + [got[0]["arms"][0][k] for k in keys] == w
        same += ok
        print(row, number, "the same to the last digit" if ok else "DIFFERENT" if got else "isn't there")
    print(f"{same} of {len(want)} practice numbers are the old ones: " + ("OLD DIGITS PASSED" if same >= len(want) - 2 else "OLD DIGITS FAILED"))
    return same >= len(want) - 2


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--practice"]:
        sys.exit(not practice(a[1]))
    if a[:1] == ["--old"]:
        sys.exit(not old(a[1]))
    if a[:1] == ["--minutes"]:
        sys.exit(minutes(a[1]))
    if a[:1] == ["--counts"]:
        sys.exit(counts(a[1]))
    if len(a) != 1:
        sys.exit(__doc__)
    print(reading(a[0]))
