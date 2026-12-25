"""The reading of `train_on` (README.md has the rules, written before the first fresh training). python3 -I read_fresh.py FOLDER NAME...
Every number is bb/100, ± one standard error. Over several trainings: the mean, and the larger of two errors, how far the trainings lie apart and the cards alone."""
import csv, json, math, sys

NAMES = {"X": "X", "B": "b", "C": "c", "D": "d", "Dh": "d, harder holes"}
def last(p): return json.loads([l for l in open(p) if l.startswith("{")][-1])
def mean(v): m = math.fsum(v) / len(v); return [m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v)) if len(v) > 1 else 0.0]
def over(parts): m, apart = mean([p[0] for p in parts]); return [m, max(apart, math.sqrt(sum(p[1] ** 2 for p in parts)) / len(parts))]
def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"

def among(f):
    """Each file's edge: half of (alone among five strangers, minus a stranger alone among five of it), and what the pairs of files differ by on the same deals."""
    import array, glob
    deals = {}
    for x in NAMES:
        d = deals[x] = {}
        for path in glob.glob(f"{f}/lab/duel-{x}-{x}-*.f32"):
            a, start = array.array("f", open(path, "rb").read()), int(path.rsplit("-", 1)[1][:-4])
            for i in range(len(a) // 2): d[start + i] = 50 * (a[2 * i] - a[2 * i + 1])
    assert len({len(d) for d in deals.values()}) == 1 and deals["X"], "not the same deals"
    return {"edge": {x: mean(list(d.values())) for x, d in deals.items()},
            "minus": {(x, y): mean([deals[x][k] - deals[y][k] for k in deals[x]]) for x, y in (("B", "X"), ("C", "X"), ("D", "X"), ("Dh", "X"), ("D", "C"), ("D", "B"))}}

def table(f, name):
    s = [last(f"{f}/{name}-{i}.json")["report"]["results"][i] for i in (0, 1)]; assert all(x["seats"] == 1 and x["illegal_actions"] == 0 for x in s)
    return [(s[0]["bb_per_100"] - s[1]["bb_per_100"]) / 2, math.hypot(s[0]["se"], s[1]["se"]) / 2]

def attacker(f):
    r = {x: {int(q["deal"]): float(q["a6"]) / 6 for q in ({k.lower(): v for k, v in l.items()} for l in csv.DictReader(open(f"{f}/fcpa6-{x}.csv")))} for x in ("X", "D", "Dh")}  # 100 chips a big blind, 6 seats a deal
    assert r["X"].keys() == r["D"].keys() == r["Dh"].keys()
    return {"X": mean(list(r["X"].values())), **{x: mean([r[x][k] - r["X"][k] for k in r["X"]]) for x in ("D", "Dh")}}

def free(f, t, a, b):
    r = last(f"{f}/free-{t}.json"); assert not any(v["illegal_at_the_table"] for v in r["files"].values()); m = r["minus"]
    return m[f"{a} minus {b}"] if f"{a} minus {b}" in m else [-m[f"{b} minus {a}"][0], m[f"{b} minus {a}"][1]]

def main():
    root, names = sys.argv[1], sys.argv[2:]; fs = [f"{root}/{n}" for n in names]; A = [among(f) for f in fs]; F = [attacker(f) for f in fs]
    print("| | " + " | ".join(f"Training {i + 1}" for i in range(len(fs))) + " | Together |\n| --- |" + " --- |" * (len(fs) + 1))
    def row(name, parts): x = over(parts); print(f"| {name} | " + " | ".join(f"{p[0]:+.2f}" for p in parts) + f" | **{show(x)}** |"); return x
    for x, n in NAMES.items(): row(f"{n}: edge among strangers", [a["edge"][x] for a in A])
    g = {p: row(f"{NAMES[p[0]]} minus {NAMES[p[1]]}, among strangers", [a["minus"][p] for a in A]) for p in A[0]["minus"]}
    row("fcpa6 wins from X", [f["X"] for f in F]); six = {x: row(f"fcpa6 wins more from {NAMES[x]} than from X", [f[x] for f in F]) for x in ("D", "Dh")}
    row("d against X at one table", [table(f, "D-X") for f in fs]); row("d against c at one table", [table(f, "D-C") for f in fs])
    for a, b in (("D", "X"), ("B", "X"), ("D", "C"), ("Dh", "X")):
        weak = [[free(f, t, a, b) for t in ("formula", "amateur", "learned")] for f in fs]     # one machine's three kinds share their cards: their errors are added straight
        row(f"The three weak kinds, {NAMES[a]} minus {NAMES[b]}", [[sum(x[0] for x in w) / 3, sum(x[1] for x in w) / 3] for w in weak])
    for t in ("formula", "amateur", "learned", "odd", "minraise", "raise"): row(f"{t}, d minus X", [free(f, t, "D", "X") for f in fs])
    print()
    for d in ("D", "Dh"):
        one, two, three = g[(d, "X")][0] > 2.5 * g[(d, "X")][1], g[(d, "X")][0] >= 0.5 * g[("B", "X")][0], six[d][0] <= 2.5 * six[d][1]
        print(f"{NAMES[d]}: 1. ahead of X by 2.5 errors: {'yes' if one else 'NO'} ({g[(d, 'X')][0] / g[(d, 'X')][1]:.1f}). 2. at least half of b's gain: {'yes' if two else 'NO'} ({g[(d, 'X')][0] / g[('B', 'X')][0]:.0%}). "
              f"3. fcpa6 doesn't win 2.5 errors more: {'yes' if three else 'NO'} ({six[d][0] / six[d][1]:+.1f}). {'HOLDS' if one and two and three else 'FAILS'}")
if __name__ == "__main__": main()
