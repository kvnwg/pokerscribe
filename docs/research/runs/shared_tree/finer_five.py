"""Reads FINER_FIVE.md's test: which finer cards should `five` get at full size? The rule is there, written before any training.
  finer_five.py look1 OUT OUT ...    the early look, once, as soon as 5 sets and one known step are in (OUT is finer_five.sh's folder of results)
  finer_five.py look2 N OUT OUT ...  the last reading, over all sets of all machines, once. N is how many sets look 1 had (0: there was none)
  finer_five.py early OUT OUT ...    after look 1: the same files after 7 million rounds, no rule, a warning light
  finer_five.py light OUT OUT ...    the warning light with the manager's rule: M, the mean of flopturn's four leads over k200 (strangers and weak tables, 20 and 7 million rounds), once
  finer_five.py turn OUT OUT ...     "Turn alone": 200 / 550 / 200 against flopturn and k200, once, with 5 sets, or from 17:00 UTC on with 4
  finer_five.py count OUT OUT ...    how many sets and known steps are complete, opens no figure
Every figure is bb/100, the first file minus the second on the same cards, ± one error."""
import glob, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read import BOTH, LUCK, PEOPLE, STRONG, WEAK, mean, over as several, show

ARMS = {"flop": "1,000 / 200 / 200", "flopturn": "1,000 / 550 / 200", "flopriver": "1,000 / 200 / 300"}
LEAST = 1 if os.environ.get("TINY") else 5       # complete sets, fewer aren't read
BARS = {0: (None, 2.5), 5: (3.28, 2.52), 6: (2.96, 2.53), 7: (2.71, 2.57)}      # sets at look 1: its bar and look 2's, in errors. tools/sequential.py, spending_bars([n / 8, 1]), rounded up


def over(pairs):
    """The pairs together, with 0.2 for the luck of one pair's trainings. read.py leaves that out for a pair that stands alone, and look 1 may have a single known step."""
    return several(pairs) if len(pairs) > 1 or None in pairs else [pairs[0][0], math.hypot(pairs[0][1], LUCK)]


def rows(out, table, group, s, arm):
    for g in (group, "early") if group.endswith("early") else (group, "late"):       # the known step's first file is a set's own
        path = f"{out}/{table}-{g}-{s}.jsonl"
        for line in open(path) if os.path.exists(path) else ():
            r = json.loads(line)
            if r["arm"] == arm: assert r["illegal"] == 0, (path, "an illegal move"); return r
    return None


def gap(out, tables, group, s, a, b):
    each = []
    for t in tables:
        x, y = rows(out, t, group, s, a), rows(out, t, group, s, b)
        if x is None or y is None: return None
        assert x["seed"] == y["seed"] and len(x["rows"]) == len(y["rows"]), (out, t); each.append([p - q for p, q in zip(x["rows"], y["rows"])])
    return mean([sum(v) / len(v) for v in zip(*each)])


def weak(out, group, s, a, b):
    folk, kinds = gap(out, ["folk"], group, s, a, b), gap(out, PEOPLE, group, s, a, b)
    return None if None in (folk, kinds) else [(folk[0] + 3 * kinds[0]) / 4, math.hypot(folk[1], 3 * kinds[1]) / 4]


HELPED = {"fine-2": "2", "fine-3": "2"}      # machine 2's and 3's second set counts only from the helper's folders, fine-2-set-2 and fine-3-set-2


def sets(outs, group="late", last="learned"):
    name = lambda o: os.path.basename(os.path.dirname(os.path.abspath(o)))      # .../fine-2/out is "fine-2"
    have = [(o, p.rsplit("-", 1)[1][:-6]) for o in outs for p in sorted(glob.glob(f"{o}/{last}-{group}-*.jsonl"))]
    have = [(o, s) for o, s in have if HELPED.get(name(o)) != s]
    seeds = [json.loads(open(f"{o}/{last}-{group}-{s}.jsonl").readline())["seed"] for o, s in have]; assert len(set(seeds)) == len(seeds), "the same set twice"
    return have


def lines(have, group, a, b):
    d = {"among strangers": [gap(o, BOTH, group, s, a, b) for o, s in have], **{f"  {t}, both seatings": [gap(o, [f"five-{t}", f"in-{t}"], group, s, a, b) for o, s in have] for t in STRONG}}
    if group != "early": d.update({"weak tables": [weak(o, group, s, a, b) for o, s in have], **{f"  {t}": [gap(o, [t], group, s, a, b) for o, s in have] for t in WEAK}})
    return d


def answer(lead, mild, than_flop, bar=2.5):
    """The rule of FINER_FIVE.md. `lead`, `mild`: each arm minus 200 groups among strangers and at the weak tables; `than_flop`: minus the arm `flop`, among strangers."""
    good = [a for a in ARMS if lead[a][0] >= bar * lead[a][1] and mild[a][0] >= -2 * mild[a][1]]
    if not good: return None
    best = max(good, key=lambda a: lead[a][0])
    return "flop" if best != "flop" and "flop" in good and than_flop[best][0] < than_flop[best][1] else best


def law(first, second):
    """The loss to endless cards as c / k^p, from the gains 36 to 60 and 60 to 200: (c, p). p is kept between 0.05 (a doubling is always worth the same) and 3."""
    part = lambda p: (60 ** -p - 200 ** -p) / (36 ** -p - 60 ** -p)      # falls as p grows
    low, high = 0.05, 3.0; ratio = second / first if first > 0 else math.inf
    for _ in range(60):
        p = (low + high) / 2; low, high = (p, high) if part(p) > ratio else (low, p)
    return first / (36 ** -p - 60 ** -p), p


ROOM = {"200 to 400 (one doubling)": 400, "today's machine, all of its room (305)": 305, "twice the memory (623)": 623, "four times the memory (1,257)": 1257}


def curve(first, second, draws=20000):
    """What more groups than 200 are worth by that law, the middle and the range that holds two thirds. The three files' lucks are drawn anew each time. Decides nothing."""
    rng = random.Random(1); out = {n: [] for n in ROOM}; each = [x[1] / math.sqrt(2) for x in (first, second)]
    while len(out[next(iter(ROOM))]) < draws:
        a, b, c = (rng.gauss(0, e) for e in (each[0], math.sqrt(each[0] * each[1]), each[1])); g, h = first[0] + b - a, second[0] + c - b
        if g <= 0 or h <= 0: continue       # more groups never hurt a law of this form
        c, p = law(g, h)
        for n, k in ROOM.items(): out[n].append(c * (200 ** -p - k ** -p))
    return {n: [sorted(v)[int(len(v) * q)] for q in (0.5, 1 / 6, 5 / 6)] for n, v in out.items()}


def verdict(lead, mild, than_flop, feels, bar, first):
    """What a look says. feels: does the small tree feel the known step (None: not played)? first: is it look 1?"""
    a = answer(lead, mild, than_flop, bar)
    if first and all(lead[x][0] < lead[x][1] for x in ARMS): return "none: no row is ahead by even one error, `five` stays at 200 / 200 / 200"
    if first and (a is None or not feels): return "goes on"
    if not feels: return "the test says nothing, `five` stays at 200 / 200 / 200"
    return "none, `five` stays at 200 / 200 / 200" if a is None else f"{a}: `five` gets {ARMS[a]} groups on the flop, turn and river"


def read(outs, look, before=0):
    have = sets(outs); print(f"{len(have)} sets of trainings, look {look}\n")
    if len(have) < LEAST: sys.exit(f"fewer than {LEAST} sets: not read")
    if look == 1 and (len(have) > 7 or not sets(outs, "known")): sys.exit("all 8 sets are in: read look 2 with N = 0" if len(have) > 7 else "no known step yet: not read")
    bar = BARS.get(len(have), BARS[5])[0] if look == 1 else BARS[before][1]
    pairs = [(a, "k200") for a in ARMS] + [("flopturn", "flop"), ("flopriver", "flop")]; f = {p: {n: over(v) for n, v in lines(have, "late", *p).items()} for p in pairs}
    print("| | " + " | ".join(f"{a} minus {b}" for a, b in pairs) + " |\n| --- |" + " --- |" * len(pairs))
    for n in f[pairs[0]]: print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(f[p][n]) for p in pairs) + " |")
    print("\nSet by set, among strangers:")
    for p in pairs: print(f"  {p[0]} minus {p[1]}: " + ", ".join(show(gap(o, BOTH, "late", s, *p)) for o, s in have))
    known = sets(outs, "known"); feels = None
    if known:
        x = over([gap(o, BOTH, "known", s, "k60", "k36") for o, s in known]); y = over([gap(o, BOTH, "known", s, "k200", "k60") for o, s in known]); feels = x[0] >= 2 * x[1]
        print(f"\nThe known step, {len(known)} sets, among strangers: 60 less 36 groups {show(x)} (today's tree in the lab: +1.09 ± 0.10); 200 less 60 groups {show(y)}")
    print("The small tree feels the known step by 2 errors: " + {None: "NOT PLAYED", True: "yes", False: "NO, so the test says nothing"}[feels])
    if known and x[0] > 0 and y[0] > 0:
        print("What more groups on every street are worth beyond 200, by the curve through the three points (decides nothing; the small tree's figures; two thirds of the chances):")
        for n, v in curve(x, y).items(): print(f"  {n}: {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f})")
    early = sets(outs, "early", "in-lean")
    if early:
        print(f"\nAfter a third of the training, {len(early)} sets, among strangers (shown, no rule):")
        for p in pairs: print(f"  {p[0]} minus {p[1]}: {show(over([gap(o, BOTH, 'early', s, *p) for o, s in early]))}")
    lead = {a: f[(a, "k200")]["among strangers"] for a in ARMS}; print(f"\nThe bar at this look: {bar} errors. " + ", ".join(f"{a} {x / e:+.2f}" for a, (x, e) in lead.items()))
    print(f"\n{'LOOK 1' if look == 1 else 'ANSWER'}: " + verdict(lead, {a: f[(a, "k200")]["weak tables"] for a in ARMS}, {a: f[(a, "flop")]["among strangers"] for a in ("flopturn", "flopriver")}, feels, bar, look == 1))




def both(o, s, a, b, group="turn"):
    """The plain mean of a lead among strangers and at the weak tables, one set."""
    x, y = gap(o, BOTH, group, s, a, b), weak(o, group, s, a, b)
    return [(x[0] + y[0]) / 2, math.hypot(x[1], y[1]) / 2]


def turn_rule(k_strong, k_weak, f_both, f_strong):
    """FINER_FIVE.md, "Turn alone". turn minus k200 (strangers, weak tables), turn minus flopturn (the mean of the two leads, strangers)."""
    return [("1. ahead of k200 among strangers by 2.5 errors, and not behind at the weak tables by 2", k_strong[0] >= 2.5 * k_strong[1] and k_weak[0] >= -2 * k_weak[1]),
            ("2. the mean of its two leads over flopturn is above zero by one error", f_both[0] >= f_both[1] and f_both[0] > 0), ("3. among strangers not more than 0.25 behind flopturn", f_strong[0] >= -0.25)]


def turn(outs):
    have = sets(outs, "turn"); print(f"{len(have)} sets with the turn alone\n")
    if len(have) < (1 if os.environ.get("TINY") else 4): sys.exit("fewer than 4 sets: not read")
    pairs = [("turn", "k200"), ("turn", "flopturn"), ("flopturn", "k200")]; f = {p: {n: over(v) for n, v in lines(have, "turn", *p).items()} for p in pairs}; mix = over([both(o, s, "turn", "flopturn") for o, s in have])
    print("| | " + " | ".join(f"{a} minus {b}" for a, b in pairs) + " |\n| --- |" + " --- |" * len(pairs))
    for n in f[pairs[0]]: print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(f[p][n]) for p in pairs) + " |")
    print(f"| mean of strangers and weak tables | | {show(mix)} | |\n\nSet by set, among strangers, then the weak tables:")
    for p in pairs: print(f"  {p[0]} minus {p[1]}: " + ", ".join(show(gap(o, BOTH, "turn", s, *p)) for o, s in have) + " | " + ", ".join(show(weak(o, "turn", s, *p)) for o, s in have))
    said = turn_rule(f[pairs[0]]["among strangers"], f[pairs[0]]["weak tables"], mix, f[pairs[1]]["among strangers"]); print()
    for what, ok in said: print(f"  {what}: {'yes' if ok else 'NO'}")
    print("\nTURN ALONE: " + ("turn: `five` gets 200 / 550 / 200 groups on the flop, turn and river" if all(ok for _, ok in said) else "flopturn stays, 1,000 / 550 / 200"))


def early(outs):
    """The files after a third of the training, no rule. A column stands on the sets that have both of its files; the weak tables on fewer sets than the strangers."""
    pairs = [("flopturn", "k200"), ("turn", "k200"), ("turn", "flopturn"), ("flop", "k200"), ("flopriver", "k200")]; f, one = {}, {}
    for p in pairs:
        g = "turnearly" if "turn" in p else "early"; have = sorted(set(sets(outs, g, "in-lean")) | set(sets(outs, g)))
        cells = {"among strangers": [gap(o, BOTH, g, s, *p) for o, s in have], **{f"  {t}": [gap(o, [f"five-{t}", f"in-{t}"], g, s, *p) for o, s in have] for t in STRONG},
                 "weak tables": [weak(o, g, s, *p) for o, s in have], **{f"  {t}": [gap(o, [t], g, s, *p) for o, s in have] for t in WEAK}}
        one[p] = {n: [x for x in v if x] for n, v in cells.items()}; f[p] = {n: over(v) if v else None for n, v in one[p].items()}
    print("After 7 million rounds, no rule\n\n| | " + " | ".join(f"{a} minus {b}" for a, b in pairs) + " |\n| --- |" + " --- |" * len(pairs))
    for n in f[pairs[0]]: print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(f[p][n]) for p in pairs) + " |")
    print("| sets among strangers, at the weak tables | " + " | ".join(f"{len(one[p]['among strangers'])}, {len(one[p]['weak tables'])}" for p in pairs) + " |\n\nSet by set, among strangers | weak tables | folk:")
    for p in pairs: print(f"  {p[0]} minus {p[1]}: " + " | ".join(", ".join(map(show, one[p][n])) for n in ("among strangers", "weak tables", "  folk")))


def light(outs):
    """FINER_FIVE.md, "The files after 7 million rounds": above zero `five` gets flopturn's cards, otherwise 200 groups on every street."""
    p = ("flopturn", "k200"); late = sets(outs); early = [(o, s) for o, s in sets(outs, "early") if gap(o, BOTH, "early", s, *p) and weak(o, "early", s, *p)]
    if len(early) < (1 if os.environ.get("TINY") else 3): sys.exit(f"{len(early)} complete sets after 7 million rounds: not read")
    names = ["among strangers", "weak tables", *[f"  {t}" for t in WEAK]]; cell = lambda n, g, o, s: gap(o, BOTH, g, s, *p) if n == names[0] else weak(o, g, s, *p) if n == names[1] else gap(o, [n.strip()], g, s, *p)
    f = {(n, g): [cell(n, g, o, s) for o, s in have] for n in names for g, have in (("late", late), ("early", early))}; same = [(o, s) for o, s in late if (o, s) in early]
    print(f"flopturn minus k200 (`five`: 1,000 / 550 / 200 or 200 / 200 / 200)\n\n| | After 20 million rounds, {len(late)} sets | After 7 million, {len(early)} sets | 7 minus 20 million, the {len(same)} sets with both |\n| --- | --- | --- | --- |")
    for n in names:
        d = [(cell(n, "early", o, s), cell(n, "late", o, s)) for o, s in same]
        print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | {show(over(f[n, 'late']))} | {show(over(f[n, 'early']))} | {show(over([[a[0] - b[0], math.hypot(a[1], b[1])] for a, b in d]))} |")
    four = [over(f[n, g]) for g in ("late", "early") for n in names[:2]]; m = sum(x[0] for x in four) / 4; e = (math.hypot(four[0][1], four[1][1]) + math.hypot(four[2][1], four[3][1])) / 4
    print("\nSet by set, among strangers | weak tables | folk:")
    for g, w in (("late", "20 million"), ("early", "7 million")): print(f"  {w}: " + " | ".join(", ".join(map(show, f[n, g])) for n in (names[0], names[1], "  folk")))
    print(f"\nM = {m:+.3f} ± {e:.2f} (the error if the luck after 7 and after 20 million rounds is the same luck; no rule on it)\nFINER FIVE, EARLY FILES: M = {m:+.2f}, so " + ("`five` gets 1,000 / 550 / 200" if m > 0 else "`five` gets 200 / 200 / 200"))


if __name__ == "__main__":
    if sys.argv[1] == "count": print(len(sets(sys.argv[2:])), len(sets(sys.argv[2:], "known")))
    elif sys.argv[1] == "early": early(sys.argv[2:])
    elif sys.argv[1] == "turn": turn(sys.argv[2:])
    elif sys.argv[1] == "light": light(sys.argv[2:])
    elif sys.argv[1] == "look1": read(sys.argv[2:], 1)
    elif sys.argv[1] == "look2": read(sys.argv[3:], 2, int(sys.argv[2]))
    else: sys.exit(__doc__)
