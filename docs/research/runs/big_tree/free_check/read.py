"""The free check's reader: README.md has the rules, written before the first result.
    python3 -I read.py RESULTS_DIR
Every number is bb/100, ± one standard error. The last line is the answer. A missing result is never a pass (status 1)."""
import csv, importlib.util, json, math, os, sys

D = sys.argv[1]
SAID = {}       # each rule's name and what it says: "", or how it stops, asks or changes the discounts
TEN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247", "formula", "amateur", "learned"]
OFF = ["odd-S", "odd-MWI", "minraise", "raise"]
FILES = [f"free-{t}.json" for t in TEN + OFF] + ["search.json"] + [f"fcpa6-{f}.csv" for f in ("S", "M", "MWI", "M-early", "MWI-early", "LONG")] \
    + [f"m-{f}-among-{x}.json" for f in ("S", "S-early", "M", "MWI", "LONG") for x in ("Sb", "Mb")] \
    + [f"m-{a}-among-{b}.json" for x in ("LONG", "LONG2") for y in ("MWI", "MWI2") for a, b in ((x, y), (y, x))]
STOP, ASK, TEN_PERCENT = "STOP: ", "ASK THE OWNER: ", "THE 10% CONFIG: "


def rule(name, *said):
    """The first thing said is the answer; the worst comes first."""
    assert name not in SAID
    SAID[name] = next((x for x in said if x), "")
    print(f"Rule, {name}: {SAID[name] or 'nothing to stop for'}")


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
    three = mean(rows[7:])
    print(f"\nThe ten tables together: {show(m)}. The exam's three kinds: {show(three)}")
    rule("today's tree at the ten tables", bad and STOP + "; ".join(bad))
    none = [w for w, x in (("the ten tables", m), ("the exam's three kinds", three)) if not x[0] > 2 * x[1]]
    rule("a gain at the weak tables", none and STOP + "this tree isn't ahead of today's by 2 errors over " + " and ".join(none))
    off = [t for t in OFF for x in [last(f"free-{t}.json")["minus"]["MWI minus S"]] if x[0] < -3 * x[1] and x[0] < -2]
    rule("bets off the menu", off and ASK + "this tree is behind today's by 3 errors and by more than 2 at " + ", ".join(off))
    print("\nHow each file enters a pot nobody is in yet (fold, limp, raise), at the table `formula`:")
    for n, x in last("free-formula.json")["files"].items():
        print(f"  {n}: " + "; ".join(f"{p} " + "/".join(f"{y:.0%}" for y in v) for p, v in zip(("UTG", "HJ", "CO", "BTN", "SB"), x["first_in_fold_limp_raise"])))
    s = last("search.json"); illegal = [x["illegal_actions"] for x in s["report"]["results"]]; seats = s["other_seats"][0]
    print("\nSearch on MWI, illegal moves:", illegal, {k: seats[k] for k in ("decisions", "searched", "solves", "multiway", "unsolved", "fallback")})
    rule("search", any(illegal) and ASK + "the searcher made an illegal move", not seats["searched"] and ASK + "the searcher never searched")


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


def strangers():
    print("\n| One seat among five strangers | Of today's tree | That know limps | Both |\n| --- | --- | --- | --- |")
    got = {f: [seat(f, x) for x in ("Sb", "Mb")] for f in ("MWI", "S", "S-early", "M", "LONG")}
    for f, v in got.items(): print(f"| {f} | {show(v[0])} | {show(v[1])} | {show(mean(v))} |")
    # The two share their cards but not their play, so adding the errors as if they didn't is on the safe side.
    gaps = {}
    for f, what in (("S", "after the same time"), ("S-early", "with as much training a situation"), ("M", "after the same time"),
                    ("LONG", "whose discounts end at 27%")):
        d = [(a[0] - b[0], math.hypot(a[1], b[1])) for a, b in zip(got["MWI"], got[f])]; m = gaps[f] = mean(d)
        print(f"| MWI minus {f} {what} | {show(d[0])} | {show(d[1])} | {show(m)} |")
    m = gaps["S-early"]
    rule("today's early file among strangers", m[0] < -2 * m[1] and m[0] < -0.5 and STOP + "this tree is behind it by 2 errors and by more than 0.5",
         m[0] < -0.1 and ASK + "this tree reads more than 0.1 behind it")
    return gaps


def chances(cost, weak, drop):
    """The plan's own sum (../chances.py) with what was measured here."""
    spec = importlib.util.spec_from_file_location("chances", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chances.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.adopted(cost, weak, drop)


def route_l(among):
    """What the two extra raises add to Route L's tree, M. The seats' figures are M minus MWI, so they are turned round."""
    d = {t: last(f"free-{t}.json")["minus"]["M minus MWI"] for t in TEN}; ten = mean(list(d.values())); ten = -ten[0], ten[1]
    wins = {n: deals(f"fcpa6-{n}") for n in ("S", "M", "MWI")}; f6 = paired(wins["M"], wins["MWI"])
    print("\nMWI minus M (Route L's tree), table by table: " + ", ".join(f"{t} {show((-x[0], x[1]))}" for t, x in d.items()))
    print(f"The ten together {show(ten)}; among strangers {show(among)}; fcpa6 wins {show(f6)} more from M than from MWI, "
          f"{show(paired(wins['M'], wins['S']))} more from M than from S, {show(paired(wins['MWI'], wins['S']))} more from MWI than from S")
    ahead = ten[0] < -2 * ten[1] or among[0] < -2 * among[1]
    rule("Route L's tree ahead", ahead and not f6[0] > 2 * f6[1] and STOP + "it is ahead, and no easier to attack")
    behind = [w for w, x, most in (("among strangers", among, 0.3), ("over the ten tables", ten, 2)) if x[0] < -most]
    rule("the price of the two raises", behind and ASK + f"more behind Route L's tree than allowed {' and '.join(behind)}")
    rule("fcpa6 again", not f6[0] > 2 * f6[1] and STOP + "fcpa6 doesn't win less from this tree than from Route L's")
    # The weak tables' price at full size: this tree's gap to Route L's here, times what limps gave at full size (3.33) over what they give here, at most 1.
    limps = [last(f"free-{t}.json")["minus"]["M minus S"] for t in TEN]; limps = mean(limps)[0]
    cost, weak = max(0.0, -among[0]), min(0.0, ten[0]) * min(1.0, 3.33 / limps if limps > 0 else 1.0)
    p = chances(cost, weak, max(0.0, f6[0]))
    print(f"Measured here: {cost:.2f} behind among strong files, {weak:+.2f} at the weak tables (at full size), fcpa6 wins {f6[0]:.2f} less. "
          f"Adopted: {', '.join(f'case {k} {v:.2f}' for k, v in p.items())}")
    rule("the chances with these figures", min(p.values()) < 0.5 and ASK + "the exam would adopt it in fewer than half of the made-up exams, in case 1 or 2")
    half = {n: paired(deals(f"fcpa6-{n}-early"), wins[n]) for n in ("M", "MWI")}
    print("fcpa6 wins less after twice the training: " + ", ".join(f"{n} {show(x)}" for n, x in half.items()))
    print("Reported only (training Route L's file further is out on #297's figures): more training "
          + ("clearly helps" if half["M"][0] > 2 * half["M"][1] else "doesn't clearly help") + " Route L's tree here")


def discounts(among):
    d = {(a, b): copies(a, b) for a in ("LONG", "LONG2") for b in ("MWI", "MWI2")}; m = mean(list(d.values()))
    v = lambda a, b: d[a, b][0]
    long = (v("LONG", "MWI") + v("LONG", "MWI2") - v("LONG2", "MWI") - v("LONG2", "MWI2")) / 2
    short = (v("LONG", "MWI") + v("LONG2", "MWI") - v("LONG", "MWI2") - v("LONG2", "MWI2")) / 2
    m = m[0], max(m[1], math.hypot(long, short) / 2)    # one training's variance, from the two gaps
    print("\nDiscounts to 27% minus to 8%:", ", ".join(f"{a}-{b} {show(x)}" for (a, b), x in d.items()), f"; together {show(m)}.")
    rule("when the discounts end", m[0] <= -m[1] and TEN_PERCENT + "8% is ahead by 1 error or more")
    f6 = paired(deals("fcpa6-LONG"), deals("fcpa6-MWI"))
    print(f"The 27% file LONG minus MWI: among strangers {show((-among[0], among[1]))}, fcpa6 wins {show(f6)} more from it")
    bad = [w for w, x in (("fcpa6 wins more from the 27% file by 2 errors", f6[0] > 2 * f6[1]), ("the 27% file is over 0.3 behind among strangers", among[0] > 0.3)) if x]
    rule("the 27% file beside others", bad and TEN_PERCENT + "; ".join(bad))


def main():
    missing = [f for f in FILES if not os.path.exists(os.path.join(D, f))]
    failed = [f for f in (os.path.join(D, "failed.txt"), os.path.join(D, "..", "failed.txt")) if os.path.exists(f)]
    if missing or failed:
        print("ANSWER: NOT COMPLETE, so no launch. " + "; ".join(["missing: " + ", ".join(missing)] * bool(missing) + [f"{os.path.basename(f)} is there" for f in failed]))
        return 1
    free(); gaps = strangers(); route_l(gaps["M"]); discounts(gaps["LONG"])
    assert len(SAID) == 11
    for word, answer in ((STOP, "stop and report, nothing is trained"), (ASK, "ask the owner before anything else")):
        why = [f"{k} ({v[len(word):]})" for k, v in SAID.items() if v.startswith(word)]
        if why:
            break
    print(f"\nANSWER: {answer if why else 'nothing to stop for'}{': ' * bool(why)}{'; '.join(why)}")
    print("The config, if it is trained: the discounts end at " + ("10%" if any(v.startswith(TEN_PERCENT) for v in SAID.values()) else "27%"))
    return 0


sys.exit(main())
