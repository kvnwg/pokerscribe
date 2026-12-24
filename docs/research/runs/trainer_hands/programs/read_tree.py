"""read_tree.py DIR : the bigger tree's test (../NEXT.md): its four rules, written before the training, applied to what tree.sh wrote.
mwi = the bigger tree, lean = today's tree, both 128 hands and 40 minutes; today = today's trainer on today's tree, 40 minutes. bb/100, ± one error."""
import csv, json, math, os, sys
D = sys.argv[1]
OLD = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]; WEAK = ["formula", "amateur", "learned"]; OFF = ["odd", "minraise", "raise"]
def last(n):
    with open(os.path.join(D, n)) as f: return json.loads([x for x in f if x.startswith("{")][-1])
def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"
def mean(r): return sum(x for x, _ in r) / len(r), math.sqrt(sum(s * s for _, s in r)) / len(r)
said = []
def rule(name, passed): said.append(passed); print(f"RULE {name}: {'passed' if passed else 'NOT PASSED'}")
t = {n: last(n + ".json") for n in OLD + WEAK + OFF}
print("| Table | Bigger minus today's tree | Today's trainer minus 128 hands, today's tree | Today's tree wins | Bigger wins | Off its tree: today's | bigger |\n| --- | --- | --- | --- | --- | --- | --- |")
def neg(x): return -x[0], x[1]
for n, r in t.items():
    f, m = r["files"], r["minus"]
    print(f"| {n} | {show(m['mwi minus lean'])} | {show(m['today minus lean'])} | {f['lean']['bb_per_100'][0]:+.1f} | {f['mwi']['bb_per_100'][0]:+.1f} | {f['lean']['off_tree_share']:.2%} | {f['mwi']['off_tree_share']:.2%} |")
    assert not any(x["illegal_at_the_table"] for x in f.values()), n
gap = lambda names, k="mwi minus lean": mean([t[n]["minus"][k] for n in names])
ten, weak, old = gap(OLD + WEAK), gap(WEAK), gap(OLD)
print(f"\nBigger minus today's tree: ten tables {show(ten)}, the seven old ones {show(old)}, the exam's three weak kinds {show(weak)}")
print(f"Today's trainer minus 128 hands: ten tables {show(gap(OLD + WEAK, 'today minus lean'))}, three weak kinds {show(gap(WEAK, 'today minus lean'))}")
rule("1, ahead by 2 errors at the ten tables and at the three weak kinds", ten[0] > 2 * ten[1] and weak[0] > 2 * weak[1])
def edge(x):
    a, b = (last(f"among-{x}-{i}.json")["report"]["results"][i] for i in (0, 1)); assert a["seats"] == b["seats"] == 1
    # file i alone: with lineup 0,1,1,1,1,1 that is the file (index 0), with 1,0,0,0,0,0 the stranger (index 1)
    print(f"  {x}: alone {a['bb_per_100']:+.2f} ± {a['se']:.2f}, the stranger alone {b['bb_per_100']:+.2f} ± {b['se']:.2f}")
    return (a["bb_per_100"] - b["bb_per_100"]) / 2, math.hypot(a["se"], b["se"]) / 2
m, l = edge("mwi-128"), edge("six-128-2"); g = m[0] - l[0], math.hypot(m[1], l[1])
print(f"Among strangers, edge: bigger {show(m)}, today's {show(l)}, gap {show(g)} (error as if the cards weren't shared, so on the safe side)")
rule("2, not more than 0.75 behind among strangers (gap less 2 errors)", g[0] - 2 * g[1] > -0.75)
def deals(n):
    with open(os.path.join(D, n)) as f: return {r["deal"]: float(r["a6"]) / float(r["hands"]) for r in csv.DictReader(f)}
a, b = deals("fcpa6-mwi-128.csv"), deals("fcpa6-six-128-2.csv"); assert a.keys() == b.keys(); d = [a[k] - b[k] for k in a]
mu = sum(d) / len(d); f6 = mu, math.sqrt(sum((x - mu) ** 2 for x in d) / (len(d) - 1) / len(d))
print(f"fcpa6 wins {show(f6)} more from the bigger tree ({sum(a.values()) / len(a):+.1f} against {sum(b.values()) / len(b):+.1f})")
rule("3, fcpa6 doesn't win more by 2 errors", not f6[0] > 2 * f6[1])
bad = [n for n in OFF for x in [t[n]["minus"]["mwi minus lean"]] if x[0] < -3 * x[1] and x[0] < -2]
rule("4, not behind by 3 errors and more than 2 at a bet off the menu" + (" (" + ", ".join(bad) + ")") * bool(bad), not bad)
print("\nFirst into the pot (fold/limp/raise), at `formula`, UTG HJ CO BTN SB:")
for n, x in t["formula"]["files"].items():
    print(f"  {n}: " + "; ".join("/".join(f"{y:.0%}" for y in v) for v in x["first_in_fold_limp_raise"][:5]))
print("\nANSWER:", "all four hold" if all(said) else "NOT all four hold")
