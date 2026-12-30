"""README.md: the reading of the lab test for even finer card groups. The rule is on that page, written before any counted training. Standard library only.
  finer_still.py sums TABLES NAME      are these card tables the right ones? (sums.txt; a name without a line there passes and prints its sums)
  finer_still.py trained SAID          a training's own lines without its folders
  finer_still.py count ROWS            which sets are whole, how long everything took. It opens no figure
  finer_still.py read ROWS             the reading, once: ROWS is the folder with the sets' results. Needs a whole checkout (the exam's chance comes from ../../next_tree/one_tree/chances.py)
  finer_still.py lead                  which lead among strangers makes a chance of 0.50, at once and at twice today's hands
Every figure is bb/100, the first file less the second on the same cards, ± one error."""
import glob, hashlib, importlib.util, json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from read import BOTH, LUCK, PEOPLE, STRONG, mean, over as several, show

BASE, CANDIDATES, WHEN = "flopturn", ("turn15", "all15"), (50, 100)
KINDS, STRANGERS = "the exam's three weak kinds", "among strangers"
ENOUGH, CHANCE, NEARER, TIMES, ATTACK = 4, 0.50, 0.05, 2, 5.0       # sets for a word, the chance asked for, what the larger one must be better by, times today's hands, what fcpa6 may win more


def sums(folder, name):
    got = {s: hashlib.sha256(open(f"{folder}/{s}.abs", "rb").read()).hexdigest()[:16] for s in ("river", "turn", "flop")}
    want = {w[2]: w[3] for w in (l.split() for l in open(f"{HERE}/sums.txt")) if w and w[0] == "sum" and w[1] == name}
    for s, x in got.items(): print("sum", name, s, x)
    return not want or got == want


def trained(path):
    for r in (json.loads(l) for l in open(path) if l.startswith("{")):
        if "file" in r: print(json.dumps({**r, "file": os.path.basename(r["file"])}))


def lines_of(rows, n, table):
    path = f"{rows}/{table}-{n}.jsonl"
    return {r["arm"]: r for r in map(json.loads, open(path))} if os.path.exists(path) else {}


def whole(rows): return sorted(int(re.search(r"whole-(\d+)\.txt$", p)[1]) for p in glob.glob(f"{rows}/whole-*.txt"))


def gap(rows, n, tables, a, b):
    """One set: the mean of several tables, block by block, so what they share is counted. None if a table wasn't played."""
    each = []
    for t in tables:
        got = lines_of(rows, n, t)
        if a not in got or b not in got: return None
        x, y = got[a], got[b]
        assert x["illegal"] == y["illegal"] == 0, (t, n, "an illegal move")
        assert x["seed"] == y["seed"] and len(x["rows"]) == len(y["rows"]), (t, n); each.append([p - q for p, q in zip(x["rows"], y["rows"])])
    return mean([sum(v) / len(v) for v in zip(*each)])


def over(pairs):
    """Several sets together, with 0.2 for the luck of a pair of trainings."""
    pairs = [p for p in pairs if p]
    return None if not pairs else several(pairs) if len(pairs) > 1 else [pairs[0][0], math.hypot(pairs[0][1], LUCK)]


def strangers(rows, n, a, b): return gap(rows, n, [t for t in BOTH if lines_of(rows, n, t)], a, b)      # two or three of them: without the outside bot the other two


def figures(rows, sets, a, b):
    return {STRANGERS: over([strangers(rows, n, a, b) for n in sets]), **{f"  {t}": over([gap(rows, n, [f"five-{t}", f"in-{t}"], a, b) for n in sets]) for t in STRONG},
            KINDS: over([gap(rows, n, PEOPLE, a, b) for n in sets]), **{f"  {t}": over([gap(rows, n, [t], a, b) for n in sets]) for t in PEOPLE}, "folk": over([gap(rows, n, ["folk"], a, b) for n in sets])}


def attacked(rows, sets, a, b):
    """What fcpa6 wins more from a than from b: the deals are the same in every set, so their error is taken after the mean over the sets."""
    got, csv = {}, lambda arm, n: f"{rows}/fcpa6-{arm}-{n}.csv"
    sets = [n for n in sets if os.path.exists(csv(a, n)) and os.path.exists(csv(b, n))]       # it plays in sets 1 and 2
    if not sets: return None
    for arm in (a, b):
        for n in sets:
            text = [l.rstrip("\n").split(",") for l in open(csv(arm, n))]; d, x = text[0].index("deal"), text[0].index("a6"); got[arm, n] = {int(l[d]): float(l[x]) / 6 for l in text[1:]}
    return mean([sum(got[a, n][k] - got[b, n][k] for n in sets) / len(sets) for k in sorted(got[a, sets[0]])])


def chances(figs, times, repeats=10000):
    """chances.py's own simulation, a quarter of the lead lost on the way to full size, with `times` today's sessions in the exam."""
    spec = importlib.util.spec_from_file_location("one_tree_chances", os.path.join(HERE, "..", "..", "next_tree", "one_tree", "chances.py")); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
    plain = C.N.config

    def larger():
        cfg = plain()
        for r in cfg["rows"].values(): r["sessions"] = {k: n * times for k, n in r["sessions"].items()}
        return cfg
    C.N.config = larger; return C.chance(figs, C.COUNTS, repeats, random.Random(1))["adopt"]


def chance_of(f, times=TIMES): return chances({"strangers": tuple(f[STRANGERS]), **{k: tuple(f[f"  {k}"]) for k in PEOPLE}}, times)


def verdict(f, odds, worse):
    """The rule for one candidate: (yes or no, why)."""
    why = []
    if odds < CHANCE: why.append(f"the exam's chance is {odds:.2f}, {CHANCE:.2f} is asked for")
    for name in ("folk", KINDS):
        if f[name][0] < -2 * f[name][1]: why.append(f"behind by 2 errors at {name}")
    if worse is None: why.append("fcpa6 hasn't played")
    elif worse[0] > ATTACK: why.append(f"fcpa6 wins {worse[0]:.1f} more, {ATTACK:g} allowed")
    return not why, "; ".join(why) or "all conditions hold"


def choice(said):
    """said: {candidate: (yes, chance)}. The larger file only if its chance is higher by 0.05."""
    (small, a), (large, b) = said["turn15"], said["all15"]
    if small and large: return "all15" if b >= a + NEARER - 1e-9 else "turn15"
    return "turn15" if small else "all15" if large else None


def table(title, rows, sets, pairs):
    f = {p: figures(rows, sets, *p) for p in pairs}
    print(f"\n### {title} ({len(sets)} sets)\n\n| | " + " | ".join(f"{a} less {b}" for a, b in pairs) + " |\n| --- |" + " --- |" * len(pairs))
    for n in f[pairs[0]]: print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(f[p][n]) or "not played" for p in pairs) + " |")
    return f


def read(rows):
    sets = whole(rows); base = f"{BASE}-100"
    if not sets: sys.exit("no set is whole: nothing is read")
    print(f"{len(sets)} whole sets: {', '.join(map(str, sets))}. With the outside bot: {', '.join(str(n) for n in sets if lines_of(rows, n, 'five-b')) or 'none'}")
    f, said = table("The candidates after 100 million rounds", rows, sets, [(f"{c}-100", base) for c in CANDIDATES]), {}
    for c in CANDIDATES:
        lead, worse = f[f"{c}-100", base], attacked(rows, sets, f"{c}-100", base); odds = chance_of(lead); yes, why = verdict(lead, odds, worse); said[c] = (yes, odds)
        print(f"\n**{c}: {'YES' if yes else 'NO'}** ({why}). Chance {odds:.2f} with an exam of twice today's hands, {chance_of(lead, 1):.2f} with one of today's. fcpa6 wins more: {'not played' if worse is None else f'{worse[0]:+.1f} ± {worse[1]:.1f}'}")
    best = choice(said); print(f"\n**ANSWER: {best or 'none of the two'}**" + ("" if len(sets) >= ENOUGH else f" - PROVISIONAL, only {len(sets)} of at least {ENOUGH} sets"))
    print("\nSet by set, among strangers | the three weak kinds:")
    for c in CANDIDATES: print(f"  {c}: " + ", ".join(show(strangers(rows, n, f"{c}-100", base)) for n in sets) + " | " + ", ".join(show(gap(rows, n, PEOPLE, f"{c}-100", base)) for n in sets))
    print("\nShown without a rule")
    table("After 50 million rounds", rows, sets, [(f"{c}-50", f"{BASE}-50") for c in CANDIDATES])
    table("The streets: the finer turn, then the finer flop and river on top of it", rows, sets, [("turn15-100", base), ("all15-100", "turn15-100")])
    table("What the second 50 million rounds bring", rows, sets, [(f"{a}-100", f"{a}-50") for a in (BASE, *CANDIDATES)])


def count(rows):
    sets = whole(rows); print(f"whole sets: {', '.join(map(str, sets)) or 'none'} (read them with finer_still.py read, no figure is shown here)")
    for p in sorted(glob.glob(f"{rows}/train-*.jsonl")):
        r = [json.loads(l) for l in open(p)][-1]; print(f"{os.path.basename(p)[:-6]}: {r['rounds'] / 1e6:g} million rounds in {r['seconds'] / 60:.1f} minutes, {r['rounds'] / max(1, r['seconds']):,.0f} a second, {r['gb']} GB")
    for n in sorted({p[:-6].rsplit("-", 1)[1] for p in glob.glob(f"{rows}/*-*.jsonl")}):
        got = [(t, lines_of(rows, n, t)) for t in (*BOTH, "folk", *PEOPLE)]; bad = sum(r["illegal"] for _, x in got for r in x.values())
        print(f"set {n}: tables {', '.join(t for t, x in got if x) or 'none'}; {sum(r.get('seconds', 0) for _, x in got for r in x.values()) / 60:.1f} minutes of games, {bad} illegal moves, fcpa6 against {len(glob.glob(f'{rows}/fcpa6-*-{n}.csv'))} files")


def lead():
    print("| Lead among strangers, ± 0.10, level at the weak kinds | " + " | ".join(f"{t} times today's hands" for t in (1, 2)) + " |\n| --- | --- | --- |")
    for x in (0.2, 0.3, 0.4, 0.45, 0.5, 0.6, 0.7): print(f"| {x:+.2f} | " + " | ".join(f"{chances({'strangers': (x, 0.1), **{k: (0.0, 0.13) for k in PEOPLE}}, t):.2f}" for t in (1, 2)) + " |")


if __name__ == "__main__":
    what, args = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "sums": sys.exit(not sums(*args))
    elif what in ("trained", "count", "read"): globals()[what](*args)
    elif what == "lead": lead()
    else: sys.exit(__doc__)
