"""What fcpa6 wins more from one file than from another, on the same deals (FINER_FIVE.md, "the attacker"): python3 -I finer_fcpa6.py FOLDER
bb/100 for one seat, ± one error of the deals; one training stands behind each file, so its luck isn't in the error. Standard library only."""
import csv, glob, math, os, sys


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


files = {}
for path in sorted(glob.glob(sys.argv[1] + "/fcpa6-*.csv")):
    arm, _, when = os.path.basename(path)[6:-4].split("-")
    files[when, arm] = {int(r["deal"]): float(r["a6"]) / 6 for r in csv.DictReader(open(path))}
for when, words in (("late", "20 million rounds"), ("early", "7 million rounds")):
    print(words)
    for arm in ("k200", "flopturn", "turn"):
        if (when, arm) in files:
            print("  {}: fcpa6 wins {:.2f} ± {:.2f} outright, {} deals".format(arm, *mean(list(files[when, arm].values())), len(files[when, arm])))
    for a, b in (("flopturn", "k200"), ("turn", "k200"), ("turn", "flopturn")):
        x, y = files.get((when, a)), files.get((when, b))
        if x and y:
            assert x.keys() == y.keys()
            print("  {} minus {}: {:+.2f} ± {:.2f}".format(a, b, *mean([x[k] - y[k] for k in sorted(x)])))
