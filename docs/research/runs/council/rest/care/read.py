"""The one reading of CARE.md: python3 -I read.py FOLDER, where FOLDER holds the machines' packs (*.tar.xz) or their unpacked rows, however deep.

It takes the first 32 rounds (six evenings each: two at `amateur`, two at the folk, one at `formula`, one at `learned`), and only if those are too few for an error of 0.4, the first 48, 64 or 80.
Before that it says how many evenings and errors there are, and no figure. The unit is the evening."""
import csv, glob, io, math, os, re, sys, tarfile

FORMS = ["no plan", "both", "push=1", "push=1:people", "push=1:stays"]                  # the order of the columns
N, BASE, ASKED = len(FORMS), 1, (2, 3, 4)
TABLES, EACH = ("formula", "amateur", "learned", "folk"), {"formula": 1, "amateur": 2, "learned": 1, "folk": 2}
PEOPLE, MADE = ("amateur", "folk"), ("formula", "learned")
FIRST, STEPS, ERROR, HANDS = 7200, (32, 48, 64, 80), 0.4, 300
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

def leads(rows, form, base=BASE, street=None, own=True):
    """bb/100 that `form` wins more than `base` in one evening. `own`: each on its own way through the hands (the figure that counts); else as the rulers before, at the table's decisions alone.
    Behind the prices' time a row has a number for each form, whether it is the table's, and how many deals the ways are followed on (../more_planning/more_price.rs, `write`)."""
    def one(r, f):      # what the row says of `f` against `both`
        at, w = int(r[6 + 4 * N + f]), lambda k: float(r[5 + N + k])
        if r[6 + 5 * N] == "1":
            return w(f) - w(BASE) if at or not own else 0.0
        return (w(f) if at > 0 else -w(BASE) if at < 0 else 0.0) / int(r[7 + 5 * N]) if own and f != BASE else 0.0
    return sum(one(r, form) - one(r, base) for r in rows if street is None or int(r[2]) == street) * 100 / HANDS

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x))

def over(got, rounds, form, base=BASE, street=None, own=True):
    """By table, and the mean of `amateur` and the folk, that of the other two, that of all four, and that of the three weak kinds of the exam, each counted alike."""
    by = {t: mean([leads(got[t, FIRST + n], form, base, street, own) for n in range(rounds * EACH[t])]) for t in TABLES}
    for name, of in (("people", PEOPLE), ("made", MADE), ("all", TABLES), ("weak", TABLES[:3])):
        by[name] = sum(by[t][0] for t in of) / len(of), math.sqrt(sum(by[t][1] ** 2 for t in of)) / len(of)
    return by

def enough(got):
    """How many rounds are read: the fewest that are whole and have an error of 0.4 for every form, or all 80. None: not yet. And the errors by the way."""
    errors = {}
    for rounds in STEPS:
        if any((t, FIRST + n) not in got for t in TABLES for n in range(rounds * EACH[t])):
            return None, errors
        errors[rounds] = [over(got, rounds, f)["people"][1] for f in ASKED]
        if max(errors[rounds]) <= ERROR or rounds == STEPS[-1]:
            return rounds, errors

def holds(by):
    """Line 1 of the rule."""
    (x, e), (y, f) = by["people"], by["made"]
    return x >= 1.0 and x >= 2.5 * e and y >= -f

def verdict(got, rounds):
    """Lines 1 and 2 of the rule: which forms hold, and the one that goes on, or None."""
    ok, best = {f: holds(over(got, rounds, f)) for f in ASKED}, None
    for f in ASKED:
        if ok[f] and (best is None or (lambda x: x[0] > 0 and x[0] >= 2 * x[1])(over(got, rounds, f, best)["all"])):
            best = f
    return ok, best

if __name__ == "__main__":
    got = gather(sys.argv[1]); say = lambda x: "%+6.2f ± %4.2f" % x
    print("evenings:", ", ".join(f"{t} {sum(k[0] == t for k in got)}" for t in TABLES))
    rounds, errors = enough(got)
    for n, e in errors.items():
        print(f"the first {n} rounds: errors of", ", ".join(f"{x:.2f} ({FORMS[f]})" for f, x in zip(ASKED, e)), "in the mean of amateur and the folk")
    if rounds is None:
        sys.exit("NOT YET: no figure is shown before the rounds are whole and the errors are 0.4")
    print(f"READ on the first {rounds} rounds; bb/100")
    def show(form, base):
        by = over(got, rounds, form, base)
        print(f"{FORMS[form]} over {FORMS[base]}: amateur and the folk {say(by['people'])}, formula and learned {say(by['made'])}, all four {say(by['all'])}, three weak kinds {say(by['weak'])}")
        print("   ", *(f"{t} {say(by[t])} " for t in TABLES)); print("   ", *(f"{STREETS[s]} {say(over(got, rounds, form, base, s)['all'])} " for s in STREETS))
        old = over(got, rounds, form, base, None, False)
        print("    as the rulers before would say it, at the table's decisions alone:", *(f"{t} {say(old[t])} " for t in TABLES))
    for f in ASKED:
        show(f, BASE)
    for a, b in ((3, 2), (4, 2), (4, 3), (BASE, 0)):
        show(a, b)
    ok, best = verdict(got, rounds)
    print("line 1 holds for:", ", ".join(FORMS[f] for f in ok if ok[f]) or "none"); print("GOES ON:", FORMS[best] if best else "none, both stays as it is")
