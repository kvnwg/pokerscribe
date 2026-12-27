"""Reads tiny_five.sh: tiny_five.py NEW OLD. `five` with the free rule `tiny-first` minus the same file without it, bb/100 on the same cards, ± one error (the cards' alone: it is one file).
OLD is the quick test's folder: the plain file's new hands must be its old ones."""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read as R

NEW, OLD = sys.argv[1:3]


def rows(out, table):
    got = {}
    for line in open(f"{out}/{table}.jsonl"): r = json.loads(line); assert r["illegal"] == 0, (table, "an illegal move"); got[r["arm"]] = r
    return got


same = 0
for t in R.BOTH + ["five-odd"] + R.WEAK:
    old = {r["arm"]: r for r in map(json.loads, open(f"{OLD}/{t}-six.jsonl"))}["five"]; new = rows(NEW, t)["five"]
    assert (old["seed"], old["rows"]) == (new["seed"], new["rows"]), (t, "the plain file plays other hands than in the quick test"); same += 1
print(f"{same} tables: the plain file plays the quick test's hands, digit for digit\n")
for s in ("fcpa6", "wide-t"): shutil.copy(f"{OLD}/{s}-five.csv", f"{NEW}/{s}-five.csv")
R.rows = rows; f = R.against(NEW, "tiny-first", "five")
R.table({"`tiny-first` minus plain": f}, ["`tiny-first` minus plain"])
kinds = [f[f"  {t}"] for t in R.WEAK]
fails = [k for k in ("among strangers", "weak tables") if f[k][0] < -2 * f[k][1]] + [t for t, x in zip(R.WEAK, kinds) if x[0] < -3 * x[1]]
print("\nANSWER: " + (f"it costs something: {', '.join(fails)}" if fails else "it costs nothing"))
