"""The free check's reader: README.md and OPTION_B.md have the rules, written before the first result.
    python3 -I read.py RESULTS_DIR
Every number is bb/100, ± one standard error."""
import csv, json, math, os, sys

D = sys.argv[1]
TEN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247", "formula", "amateur", "learned"]
OFF = ["odd-S", "odd-MWI", "minraise", "raise"]
LUCK = math.sqrt(1.5) / math.sqrt(2)  # one file against the average of two, from the gap between those two


def last(name):
    with open(os.path.join(D, name)) as f:
        return json.loads([x for x in f if x.startswith("{")][-1])


def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"


def mean(rows): return sum(x for x, _ in rows) / len(rows), math.sqrt(sum(s * s for _, s in rows)) / len(rows)


def free():
    print("| Table | MWI minus S | S wins | MWI wins | Off the tree: S | MWI |\n| --- | --- | --- | --- | --- | --- |")
    rows, bad = [], []
    for t in TEN + OFF:
        r = last(f"free-{t}.json"); d, f = r["minus"]["MWI minus S"], r["files"]
        print(f"| {t} | {show(d)} | {f['S']['bb_per_100'][0]:+.1f} | {f['MWI']['bb_per_100'][0]:+.1f} | {f['S']['off_tree_share']:.2%} | {f['MWI']['off_tree_share']:.2%} |")
        if t in TEN:
            rows.append(d)
            if d[0] < -3 * d[1]: bad.append(f"MWI is behind by 3 errors at {t}")
        if any(x["illegal_at_the_table"] for x in f.values()): bad.append(f"an illegal move at {t}")
        if t in TEN[7:] and f["MWI"]["off_tree_share"] > 0.05: bad.append(f"over 5% off the tree at {t}")
    m = mean(rows)
    if m[0] < -2 * m[1]: bad.append("MWI is behind over the ten tables")
    print(f"\nThe ten tables together: {show(m)}. Rule: {'; '.join(bad) or 'nothing to stop for'}")
    print("\nHow each file enters a pot nobody is in yet (fold, limp, raise), at the table `formula`:")
    for n, x in last("free-formula.json")["files"].items():
        print(f"  {n}: " + "; ".join(f"{p} " + "/".join(f"{y:.0%}" for y in v) for p, v in zip(("UTG", "HJ", "CO", "BTN", "SB"), x["first_in_fold_limp_raise"])))
    s = last("search.json"); print("\nSearch on MWI, illegal moves:", [x["illegal_actions"] for x in s["report"]["results"]], {k: s["other_seats"][0][k] for k in ("decisions", "searched", "solves", "multiway", "unsolved", "fallback")})


def against(a, b):
    """x minus the average of the two files at 100, from (x minus a) and (x minus b), whose difference is the gap between a and b."""
    return (a[0] + b[0]) / 2, max((a[1] + b[1]) / 2, LUCK * abs(a[0] - b[0]))


def seat(a, among):
    r = last(f"m-{a}-among-{among}.json")["report"]["results"][1]
    assert r["seats"] == 1 and r["illegal_actions"] == 0
    return r["bb_per_100"], r["se"]


def copies(a, b):
    x, y = seat(a, b), seat(b, a)
    return (x[0] - y[0]) / 2, math.hypot(x[1], y[1]) / 2


def deals(name):
    with open(os.path.join(D, f"{name}.csv")) as f:
        return {r["deal"]: float(r["a6"]) / float(r["hands"]) for r in csv.DictReader(f)}


def paired(a, b):
    assert a.keys() == b.keys()
    d = [a[k] - b[k] for k in a]; m = sum(d) / len(d)
    return m, math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d))


def scale():
    print("\n| Against the two files at 100 | At 25 | At 1.25 | The two at 100 apart |\n| --- | --- | --- | --- |")
    wins, values = {n: deals(f"wide-t-{n}") for n in ("MWI", "MWIb", "MWI25", "MWI1")}, {n: last(f"br6-{n}.json")["value"] for n in ("MWI", "MWIb", "MWI25", "MWI1")}
    b6 = lambda a, b: (values[a]["bb_per_100"] - values[b]["bb_per_100"], math.hypot(values[a]["std_err"], values[b]["std_err"]))
    ten = lambda a, b: mean([last(f"scale-{t}.json")["minus"][f"{a} minus {b}"] for t in TEN])
    for name, f, ok in (("In a seat among copies", copies, lambda v: v[0] - 1.96 * v[1] > -0.5),
                              ("The ten tables", ten, lambda v: v[0] - 1.96 * v[1] > -2),
                              ("What wide-T wins", lambda a, b: paired(wins[a], wins[b]), lambda v: v[0] <= 2 * v[1]),
                              ("What BR6 wins", b6, lambda v: v[0] <= 2 * v[1])):
        out, gap = [], f("MWIb", "MWI")
        for n in ("MWI25", "MWI1"):
            v = against(f(n, "MWI"), f(n, "MWIb")); out.append(f"{show(v)} ({'passes' if ok(v) else 'fails'})")
        print(f"| {name} | {out[0]} | {out[1]} | {show(gap)} |")
    for t in TEN:
        r = last(f"scale-{t}.json")["files"]; print(f"  {t}: " + ", ".join(f"{n} {x['bb_per_100'][0]:+.1f}" for n, x in r.items()))


def strangers():
    print("\n| One seat among five strangers | Of today's tree | That know limps | Both |\n| --- | --- | --- | --- |")
    got = {f: [seat(f, x) for x in ("Sb", "Mb")] for f in ("MWI", "S", "S-early", "M")}
    for f, v in got.items(): print(f"| {f} | {show(v[0])} | {show(v[1])} | {show(mean(v))} |")
    # The two share their cards but not their play, so adding the errors as if they didn't is on the safe side.
    gaps = {}
    for f, what in (("S", "after the same time"), ("S-early", "with as much training a situation"), ("M", "after the same time")):
        d = [(a[0] - b[0], math.hypot(a[1], b[1])) for a, b in zip(got["MWI"], got[f])]; m = gaps[f] = mean(d)
        print(f"| MWI minus {f} {what} | {show(d[0])} | {show(d[1])} | {show(m)} |")
    m = gaps["S-early"]
    print("Rule:", "MWI is behind S's early file: stop and report" if m[0] < -2 * m[1] and m[0] < -0.5 else "nothing to stop for")
    return gaps["M"]


def route_l(among):
    """What the two extra raises add to Route L's tree, M. The seats' figures are M minus MWI, so they are turned round."""
    d = {t: last(f"free-{t}.json")["minus"]["M minus MWI"] for t in TEN}; ten = mean(list(d.values())); ten = -ten[0], ten[1]
    wins = {n: deals(f"fcpa6-{n}") for n in ("S", "M", "MWI")}; f6 = paired(wins["M"], wins["MWI"])
    print("\nMWI minus M (Route L's tree), table by table: " + ", ".join(f"{t} {show((-x[0], x[1]))}" for t, x in d.items()))
    print(f"The ten together {show(ten)}; among strangers {show(among)}; fcpa6 wins {show(f6)} more from M than from MWI, "
          f"{show(paired(wins['M'], wins['S']))} more from M than from S, {show(paired(wins['MWI'], wins['S']))} more from MWI than from S")
    ahead = ten[0] < -2 * ten[1] or among[0] < -2 * among[1]
    print("Rule:", "M is ahead and no easier to attack: stop and report" if ahead and not f6[0] > 2 * f6[1] else "nothing to stop for")


def discounts():
    d = {(a, b): copies(a, b) for a in ("LONG", "LONG2") for b in ("MWI", "MWI2")}; m = mean(list(d.values()))
    v = lambda a, b: d[a, b][0]
    long = (v("LONG", "MWI") + v("LONG", "MWI2") - v("LONG2", "MWI") - v("LONG2", "MWI2")) / 2
    short = (v("LONG", "MWI") + v("LONG2", "MWI") - v("LONG", "MWI2") - v("LONG2", "MWI2")) / 2
    m = m[0], max(m[1], math.hypot(long, short) / 2)    # one training's variance, from the two gaps
    print("\nDiscounts to 27% minus to 8%:", ", ".join(f"{a}-{b} {show(x)}" for (a, b), x in d.items()), f"; together {show(m)}.")
    print("Rule:", "they end at 27%" if m[0] > 2.5 * m[1] else "they end at 8%")


free()
if os.path.exists(os.path.join(D, "fcpa6-MWI.csv")): route_l(strangers())
if os.path.exists(os.path.join(D, "m-MWI2-among-LONG2.json")): discounts()
if os.path.exists(os.path.join(D, "wide-t-MWI1.csv")): scale()
