"""The one reading of README.md: python3 -I read.py FOLDER, where FOLDER holds the machines' packs (*.tar.xz) or their unpacked rows, however deep.

It wants all 192 evenings at the mixed tables and the first 32, 48 or 64 rounds at five weak ones (a round: an evening of each of the four kinds), the most that are whole. Before that it says how many there are, and no figure.
Its unit is the evening: today's bot over the one before where people come and go (come), where nobody does (stay), and the bot with the new word over today's (cure), all three on the same cards."""
import glob, io, json, math, os, re, sys, tarfile

KINDS, STRANGERS, HELD = ("formula", "amateur", "learned"), ("big-tree", "small", "second", "bot"), 8
CELLS = [f"mixed-{k}-{w}-{s}" for k in KINDS for w in (2, 3) for s in STRANGERS]
FIVE, ROUNDS = [f"five-{k}" for k in KINDS + ("folk",)], (64, 48, 32)
ASKED = ("come", "stay", "cure")
CLAIM, OFF, HALF = 13.71, 0.81, 6.9                     # the told exam's lead at the mixed tables, its error, and what is left of it if it stands
BARS = 2.5

def gather(folder):
    """What every evening says, bb/100 by question: {table: {number: (come, stay, cure)}}. The same evening twice (somebody else played it too) counts once."""
    got = {}
    def take(name, text):
        m = re.fullmatch(r"([a-z0-9-]+)-(\d+)\.jsonl", os.path.basename(name))
        if m and m[1] in CELLS + FIVE:
            rows = {r["question"]: r for r in map(json.loads, text.splitlines())}
            got.setdefault(m[1], {}).setdefault(int(m[2]) % 1000, tuple(rows[q]["arms"][0]["ways"][1] / rows[q]["hands"] for q in ASKED))
    for path in sorted(glob.glob(os.path.join(folder, "**", "*"), recursive=True)):
        if path.endswith(".tar.xz"):
            with tarfile.open(path) as pack:
                for x in pack:
                    if x.isfile() and x.name.endswith(".jsonl"):
                        take(x.name, pack.extractfile(x).read().decode())
        elif path.endswith(".jsonl"):
            take(path, open(path).read())
    return got

def whole(got):
    """The evenings that are read, or None: every mixed cell whole, and the most rounds at five weak ones."""
    has = lambda t, n: all(r in got.get(t, {}) for r in range(n))
    rounds = next((n for n in ROUNDS if all(has(t, n) for t in FIVE)), None)
    if rounds is None or not all(has(t, HELD) for t in CELLS):
        return None
    return {t: [got[t][r] for r in range(HELD if t in CELLS else rounds)] for t in CELLS + FIVE}

def mean(tables, rows, f):
    """The mean over the tables, each counted alike, of what `f` makes of an evening, and its error: evenings are compared inside their table alone."""
    parts = []
    for t in tables:
        x = [f(e) for e in rows[t]]
        m = sum(x) / len(x)
        parts.append((m, sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x)))
    return sum(p[0] for p in parts) / len(parts), math.sqrt(sum(p[1] for p in parts)) / len(parts)

def both(rows, f):
    """The mixed tables, those of five weak ones, and the two counted alike."""
    a, b = mean(CELLS, rows, f), mean(FIVE, rows, f)
    return a, b, ((a[0] + b[0]) / 2, math.hypot(a[1], b[1]) / 2)

come, stay, cure = (lambda e: e[0]), (lambda e: e[1]), (lambda e: e[2])
cost, over = (lambda e: e[1] - e[0]), (lambda e: e[2] - (e[1] - e[0]) / 2)

def claim(rows, seed=1):
    """What is left of the told exam's figure where people come and go, in two ways: less what they cost, and in proportion. With errors, that of the exam's figure among them."""
    a, b, k = (mean(CELLS, rows, f) for f in (come, stay, cost))
    # The error of the share a/b: the evenings hold both, so they go together.
    share = a[0] / b[0]
    off = mean(CELLS, rows, lambda e: e[0] - share * e[1])[1] / abs(b[0])
    return (CLAIM - k[0], math.hypot(OFF, k[1])), (CLAIM * share, math.hypot(OFF * share, CLAIM * off))

def stands(ways):
    if all(x - 2 * e > HALF for x, e in ways):
        return "STANDS for tables that change"
    if all(x + 1.96 * e < HALF for x, e in ways):
        return "FALLS for tables that change"
    return "IS NOT DECIDED for tables that change"

def goes_on(rows):
    """The rule for the word."""
    gain, more = both(rows, cure), both(rows, over)
    if more[2][0] >= BARS * more[2][1] and gain[0][0] >= BARS * gain[0][1] and more[0][0] >= 0:
        return "GOES ON to the next exam"
    if more[2][0] < 0 or gain[0][0] < 0:
        return "DOESN'T GO ON"
    return "NOT DECIDED: it doesn't go on by this rule"

if __name__ == "__main__":
    got = gather(sys.argv[1]); say = lambda x: "%+6.2f ± %4.2f" % x
    print("evenings: mixed", sum(len(got.get(t, {})) for t in CELLS), "of 192; five weak ones", ", ".join(f"{t[5:]} {len(got.get(t, {}))}" for t in FIVE))
    rows = whole(got)
    if rows is None:
        sys.exit("NOT YET: no figure is shown before all mixed evenings and 32 rounds at five weak ones are there")
    print(f"READ: 192 evenings at the mixed tables, {len(rows[FIVE[0]])} rounds at five weak ones; bb/100, the calmer ruler")
    print(f"{'':44}   mixed tables     five weak ones   both alike")
    for name, f in (("today's bot over the one before, nobody leaves", stay), ("the same, people come and go", come), ("what that costs it", cost), ("the word brings back", cure), ("that less half of the cost", over)):
        print(f"{name:44}", "  ".join(say(x) for x in both(rows, f)))
    group = lambda name, tables: print(f"  {name:18}", "  ".join(f"{q} {say(mean(tables, rows, f))}" for q, f in (("stay", stay), ("come", come), ("cost", cost), ("brings back", cure))))
    for k in KINDS:
        group("mixed, " + k, [t for t in CELLS if f"-{k}-" in t])
    for w in (2, 3):
        group(f"mixed, {w} weak", [t for t in CELLS if f"-{w}-" in t])
    for s in STRANGERS:
        group("beside " + s, [t for t in CELLS if t.endswith("-" + s)])
    for t in FIVE:
        group("five " + t[5:], [t])
    ways = claim(rows)
    print(f"the exam's {CLAIM:+.2f} ± {OFF:.2f} where people come and go: less the cost {say(ways[0])}, in proportion {say(ways[1])}"); print("THE CLAIM", stands(ways)); print("THE WORD:", goes_on(rows))
