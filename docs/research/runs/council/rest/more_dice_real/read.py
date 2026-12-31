"""The one reading of MORE_DICE_REAL.md: python3 -I read.py FOLDER, where FOLDER holds the machines' packs (*.tar.xz) or their unpacked rows, however deep.

It takes the first 48 rounds (an evening at each of the four tables), and only if those are too few for an error of 1.0, the first 64, 80 or 96. Before that it says how many evenings and
errors there are, and no figure. The unit is the evening."""
import csv, glob, io, math, os, re, sys, tarfile

FORMS = ["no plan", "next", "deals=2", "margin=0.7", "both"]                  # the order of the columns
BASE, WEAK, TABLES = 1, ("formula", "amateur", "learned"), ("formula", "amateur", "learned", "folk")
FIRST, STEPS, ERROR, HANDS = 7000, (48, 64, 80, 96), 1.0, 300
STREETS = {0: "before the flop", 3: "flop", 4: "turn", 5: "river"}

def gather(folder):
    """The rows of every evening, by table and number. The same evening twice (a machine that was started anew elsewhere) counts once."""
    got = {}
    def take(name, text):
        m = re.fullmatch(r"(\w+)-(\d+)\.csv", os.path.basename(name))
        if m and m[1] in TABLES:
            got.setdefault((m[1], int(m[2])), list(csv.reader(io.StringIO(text))))
    for path in sorted(glob.glob(os.path.join(folder, "**", "*"), recursive=True)):
        if path.endswith(".tar.xz"):
            with tarfile.open(path) as pack:
                for x in pack:
                    if x.isfile() and x.name.endswith(".csv"):
                        take(x.name, pack.extractfile(x).read().decode())
        elif path.endswith(".csv"):
            take(path, open(path).read())
    return got

def leads(rows, form, base=BASE, street=None):
    """bb/100 that `form` wins more than `base` in one evening."""
    at = 5 + len(FORMS)
    return sum(float(r[at + form]) - float(r[at + base]) for r in rows if street is None or int(r[2]) == street) * 100 / HANDS

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x))

def over(got, rounds, form, base=BASE, street=None):
    """By table, and the mean of the three weak kinds, each counted alike."""
    by = {t: mean([leads(got[t, FIRST + r], form, base, street) for r in range(rounds)]) for t in TABLES}
    by["weak"] = sum(by[t][0] for t in WEAK) / 3, math.sqrt(sum(by[t][1] ** 2 for t in WEAK)) / 3
    return by

def enough(got):
    """How many rounds are read: the fewest that are whole and have an error of 1.0 for both single forms, or all 96. None: not yet. And the errors by the way."""
    errors = {}
    for rounds in STEPS:
        if any((t, FIRST + r) not in got for t in TABLES for r in range(rounds)):
            return None, errors
        errors[rounds] = [over(got, rounds, f)["weak"][1] for f in (2, 3)]
        if max(errors[rounds]) <= ERROR or rounds == STEPS[-1]:
            return rounds, errors

def holds(by):
    """Line 1 of the rule."""
    (x, e), (f, g) = by["weak"], by["folk"]
    return x >= 3.0 and x >= 2.5 * e and f > -2 * g

def verdict(got, rounds):
    """Lines 1 to 3 of the rule: the form that goes on, or None."""
    ok = {f: holds(over(got, rounds, f)) for f in (2, 3, 4)}
    ahead = lambda a, b: (lambda x: x[0] >= 2 * x[1] and x[0] > 0)(over(got, rounds, a, b)["weak"])
    best = 2 if ok[2] and ahead(2, 3) else 3 if ok[3] else None
    if ok[4] and all(ahead(4, f) for f in ([best] if best else [2, 3])):
        best = 4
    return ok, best

if __name__ == "__main__":
    got = gather(sys.argv[1]); say = lambda x: "%+6.2f ± %4.2f" % x
    print("evenings:", ", ".join(f"{t} {sum(k[0] == t for k in got)}" for t in TABLES))
    rounds, errors = enough(got)
    for n, e in errors.items():
        print(f"the first {n} rounds: an error of {e[0]:.2f} (deals=2) and {e[1]:.2f} (margin=0.7) in the mean of the three weak kinds")
    if rounds is None:
        sys.exit("NOT YET: no figure is shown before the rounds are whole and the error is 1.0")
    print(f"READ on the first {rounds} rounds; bb/100 more than our best bot, by street behind it")
    for f in (2, 3, 4, 0):
        by = over(got, rounds, f); parts = {s: over(got, rounds, f, BASE, s)["weak"] for s in STREETS}
        rows = [r for t in WEAK for n in range(rounds) for r in got[t, FIRST + n]]; ms = lambda k: sum(float(r[5 + 3 * len(FORMS) + k]) for r in rows) / len(rows)
        print(f"{FORMS[f]:<11}", "weak", say(by["weak"]), *(f" {t} {say(by[t])}" for t in TABLES)); print(" " * 11, *(f"{STREETS[s]} {say(x)} " for s, x in parts.items()), f"{ms(f):.0f} ms a move, our best bot {ms(BASE):.0f}")
    for a, b in ((2, 3), (4, 2), (4, 3)):
        print(f"{FORMS[a]} over {FORMS[b]}: weak", say(over(got, rounds, a, b)["weak"]))
    ok, best = verdict(got, rounds)
    print("line 1 holds for:", ", ".join(FORMS[f] for f in ok if ok[f]) or "none"); print("GOES ON:", FORMS[best] if best else "none")
