"""One look, no bar: at which spots a form moves otherwise than another on the rows of MORE_DICE_REAL.md, and what that wins (../WHERE_DARING_PAYS.md). python3 -I why.py FOLDER (the folder with rows.tar.xz)."""
import collections, math, os, runpy, sys
R = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "read.py"), run_name="read")
TABLES, FIRST, mean, ROUNDS = R["TABLES"], R["FIRST"], R["mean"], 64
kind = lambda m: "raise" if m[0] == "r" else {"f": "fold", "k": "check", "c": "call"}[m]

def way(a, b):
    """Which way a move goes from another one."""
    x, y = kind(a), kind(b)
    if y == "raise":
        return "raises more" if x != "raise" or int(b[1:]) > int(a[1:]) else "raises smaller"
    if y == "call":
        return "calls, not folds" if x == "fold" else "calls, not raises"
    return "folds" if y == "fold" else "checks, not raises"

def by(got, form, base, key):
    """By table and key: bb/100 with its error, and at how many of 100 hands."""
    cells, n = collections.defaultdict(lambda: [0.0] * ROUNDS), collections.Counter()
    for t in TABLES:
        for i in range(ROUNDS):
            for r in got[t, FIRST + i]:
                if r[5 + form] != r[5 + base]:
                    k = t, key(r, r[5 + base], r[5 + form]); cells[k][i] += (float(r[10 + form]) - float(r[10 + base])) / 3; n[k] += 1
    return cells, n

def show(title, got, form, base, key):
    print("==", title); cells, n = by(got, form, base, key)
    for k in sorted({k for _, k in cells}, key=lambda k: -sum(abs(sum(cells[t, k])) for t in TABLES if (t, k) in cells)):
        print("  %-30s" % k, "  ".join("%s %+6.2f ± %4.2f (%4.1f)" % ((t,) + mean(cells[t, k]) + (n[t, k] / ROUNDS / 3,)) for t in TABLES if (t, k) in cells))

if __name__ == "__main__":
    got = R["gather"](sys.argv[1]); street = lambda r: "before the flop: " if r[2] == "0" else "after it: "
    print("bb/100 ± error (at how many of 100 hands)")
    show("both together over our best bot", got, 4, 1, lambda r, a, b: way(a, b))
    show("the same, before and after the flop", got, 4, 1, lambda r, a, b: street(r) + way(a, b))
    show("the same, by the hands of the evening", got, 4, 1, lambda r, a, b: way(a, b) + ", hands %d01 to %d00" % (int(r[1]) // 100, int(r[1]) // 100 + 1))
    show("our best bot over the council without a plan", got, 1, 0, lambda r, a, b: street(r) + way(a, b))
    print("== less care alone (margin=0.7 over 1): the mean of the two pairs with the same dice")
    three = lambda r, a, b: way(a, b) if way(a, b) in ("raises more", "calls, not folds") else "the rest"
    one, two = by(got, 3, 1, three)[0], by(got, 4, 2, three)[0]
    for k in ("calls, not folds", "raises more", "the rest"):
        m = {t: mean([(x + y) / 2 for x, y in zip(one[t, k], two[t, k])]) for t in TABLES}; a, f = m["amateur"], m["folk"]
        print("  %-30s" % k, "  ".join("%s %+6.2f ± %4.2f" % ((t,) + m[t]) for t in TABLES), "  amateur and folk %+6.2f ± %4.2f" % ((a[0] + f[0]) / 2, math.hypot(a[1], f[1]) / 2))
