"""The one reading of ../EACH.md: python3 -I read.py FOLDER [NAME OF A FURTHER FORM ...], where FOLDER holds TABLE-NUMBER.csv or a pack of them (*.tar.xz). No figure before all evenings are there. The unit is the evening.
Rows and reckoning are those of ../daring/read.py."""
import importlib.util, os, sys

spec = importlib.util.spec_from_file_location("daring", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daring", "read.py"))
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
FORMS = ["no plan", "both", "each=0"]
YES, NO, ERRORS = 1.5, 0.5, 2.5

def setup(further=()):
    forms = FORMS + list(further); n = len(forms)
    D.FORMS, D.N, D.FIRST = forms, n, 310
    D.WORTH, D.MS, D.HERE, D.TABLE = 5 + n, 5 + 3 * n, 6 + 4 * n, 6 + 5 * n
    return forms

def word(by):
    (x, e), (f, g) = by["weak"], by["folk"]
    if f <= -2 * g or x < NO:
        return "NO"
    return "YES" if x >= YES and x >= ERRORS * e else "NOT DECIDED"

def main():
    forms = setup(sys.argv[2:]); got = D.gather(sys.argv[1]); say = lambda x: "%+6.2f ± %4.2f" % x
    if any((t, D.FIRST + r) not in got for t in D.TABLES for r in range(D.ROUNDS)):
        return print(f"NOT YET: {len(got)} of {len(D.TABLES) * D.ROUNDS} evenings")
    print("bb/100 more than both together (deals=2&margin=0.7)")
    for f in range(len(forms)):
        if f != D.BASE:
            by = D.over(got, f); print(f"{forms[f]:<12} weak {say(by['weak'])}", *(f" {t} {say(by[t])}" for t in D.TABLES), "" if f < 2 else word(by))
            print(" " * 12, *(f"{s} {say(D.over(got, f, street=k)['weak'])} " for k, s in D.STREETS.items()))
    for t in D.TABLES:
        rows = [r for k, x in got.items() if k[0] == t for r in x if r[D.TABLE]]
        print(f"{t}: {len(rows)} decisions at the table; moves other than both's, of 100:", ", ".join(f"{forms[f]} {100 * sum(r[5 + f] != r[5 + D.BASE] for r in rows) / len(rows):.1f}" for f in range(len(forms)) if f != D.BASE),
              "; ms", ", ".join("%.0f" % (sum(r[D.MS + f] for r in rows) / len(rows)) for f in range(len(forms))))

if __name__ == "__main__":
    main()
