"""The one reading of ../STREETS.md: python3 -I read.py FOLDER, where FOLDER holds TABLE-NUMBER.csv or a pack of them (*.tar.xz). No figure before all evenings are there. The unit is the evening.
Rows and reckoning are those of ../each/read.py and ../daring/read.py; the folk are a look and no part of the rule."""
import importlib.util, math, os, sys

spec = importlib.util.spec_from_file_location("each", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "each", "read.py"))
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
D = E.D
FORMS = ["no plan", "both", "streets and boards"]
YES, NO, ERRORS = 1.5, 0.5, 2.5

def word(by):
    x, e = by["weak"]
    return "YES" if x >= YES and x >= ERRORS * e else "NO" if x + 2 * e < NO else "NOT DECIDED"

def times(ms):
    """The middle one, 95 of 100, the slowest and the mean."""
    ms = sorted(ms); at = lambda share: ms[min(len(ms) - 1, math.ceil(share * len(ms)) - 1)]
    return at(0.5), at(0.95), ms[-1], sum(ms) / len(ms)

def main():
    E.FORMS = FORMS; E.setup(); got = D.gather(sys.argv[1]); say = lambda x: "%+6.2f ± %4.2f" % x
    if any((t, D.FIRST + r) not in got for t in D.TABLES for r in range(D.ROUNDS)):
        return print(f"NOT YET: {len(got)} of {len(D.TABLES) * D.ROUNDS} evenings")
    print("bb/100 more than both together (deals=2&margin=0.7)")
    for f in (2, 0):
        by = D.over(got, f); print(f"{FORMS[f]:<19} weak {say(by['weak'])}", *(f" {t} {say(by[t])}" for t in D.TABLES), word(by) if f == 2 else "")
        print(" " * 19, *(f"{s} {say(D.over(got, f, street=k)['weak'])} " for k, s in D.STREETS.items()), "; the folk", *(f"{s} {say(D.over(got, f, street=k)['folk'])} " for k, s in D.STREETS.items()))
    rows = [r for x in got.values() for r in x if r[D.TABLE]]
    print("moves other than both's, of 100:", "; ".join(f"{s} {100 * sum(r[7] != r[6] for r in x) / len(x):.1f} ({len(x)})" for k, s in D.STREETS.items() for x in [[r for r in rows if int(r[2]) == k]]))
    for f in (1, 2):
        print(f"ms a decision (the middle, 95 of 100, the slowest, the mean), {FORMS[f]}:", "; ".join(f"{s} " + ", ".join(f"{v:.0f}" for v in times([r[D.MS + f] for r in x]))
              for s, x in [("all", rows)] + [(s, [r for r in rows if int(r[2]) == k]) for k, s in D.STREETS.items()]))

if __name__ == "__main__":
    main()
