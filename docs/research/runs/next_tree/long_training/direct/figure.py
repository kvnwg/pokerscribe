"""The direct test's tables, and ../DIRECT.md's one figure for each candidate: what four times the practice of `five` should win at full size, and the exam's chance from it.

    python3 figure.py early DIR                             # DIR: the run's results. What each doubling brought at full size
    python3 figure.py figure DIR LONG_PRACTICE.py OUT...    # and with the lab's rows (OUT: every set's folder, after the lab's own reading): the figures and the word

The rule stands on ../DIRECT.md and was written before a row of the direct test or of the lab was open. Standard library only."""
import importlib.util
import json
import math
import os
import random
import sys
from typing import Dict, List, Optional, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, ROOT)
from tools.exam import read as R  # noqa: E402


def module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


M = module("direct_make", os.path.join(HERE, "make.py"))
STRANGERS, WEAK = tuple(M.STRANGERS), M.WEAK
FIRST, SECOND, LAST = M.FILES
QUARTER = 0.75          # what is left of the lab's gain from finer cards at full size (LONG.md)
BAR, BETTER = 0.50, 0.05        # the exam's chance that a candidate needs, and by how much the dearer one has to be ahead
TWICE, LONGER = False, 0.10     # twice as long is shown and never proposed (../DIRECT.md, part 2b: the manager's no), and by how much four times has to be ahead of twice
SEED, DRAWS = 1320121, 40000
FADES = [k / 100 for k in range(101)]           # a doubling brings this share of what the one before it brought
Figure = Tuple[float, float]


# --- the direct test ------------------------------------------------------------------------------

def load(folder: str) -> Dict[str, dict]:
    got = {}
    for name, part, _ in M.tables():
        path = os.path.join(os.path.expanduser(folder), f"after-early--{name}.json")
        if not os.path.exists(path):
            raise SystemExit(f"NOT FINISHED: {name} is missing")
        with open(path, encoding="utf-8") as f:
            got[name] = {**json.load(f), "names": list(M.FILES)}
        if got[name]["sessions"] != M.SESSIONS[part] or sum(got[name]["illegal"]) or len(got[name]["arms"]) != len(M.FILES):
            raise SystemExit(f"{name}: another number of sessions or files, or an illegal move")
    return got


def ahead(got: dict, a: str, b: str, over: Sequence[str] = STRANGERS) -> R.Fig:
    """File ``a`` over ``b`` among strangers: half of it alone among five of each, less half of what each wins alone among five of it."""
    return R.average([x for t in over for x in (R.minus(got[f"strong-{t}"], a, b), R.minus(got[f"lone-{t}"], b, a))])


def weak(got: dict, a: str, b: str, over: Sequence[str] = WEAK) -> R.Fig:
    return R.average([R.minus(got[f"weak-{t}"], a, b) for t in over])


def early(got: dict) -> str:
    pairs = ((SECOND, FIRST), (LAST, SECOND), (LAST, FIRST))
    lines = ["| bb/100, ± one error | 409M over 204M | **818M over 409M** | 818M over 204M |", "| --- | --- | --- | --- |"]
    for what, f, over in (("**Among the three strangers**", ahead, STRANGERS), *((f"`{t}`", ahead, (t,)) for t in STRANGERS), ("**At the three weak kinds**", weak, WEAK), *((f"`{t}`", weak, (t,)) for t in WEAK)):
        lines.append(f"| {what} | " + " | ".join(R.show(f(got, a, b, over)) for a, b in pairs) + " |")
    return "\n".join(lines)


def doublings(got: dict, f) -> Tuple[List[float], List[List[float]]]:
    """The two doublings at full size and how their errors hang together: both have the file in the middle."""
    one, two, both = f(got, SECOND, FIRST), f(got, LAST, SECOND), f(got, LAST, FIRST)
    c = (both.se ** 2 - one.se ** 2 - two.se ** 2) / 2
    return [one.mean, two.mean], [[one.se ** 2, c], [c, two.se ** 2]]


# --- the lab ----------------------------------------------------------------------------------------

def lab(L, outs: Sequence[str]) -> dict:
    """From the lab's own reader (``L``, long_practice.py): the doublings with 200 groups, what finer cards add, and its other two conditions."""
    sets, end = L.whole(outs, "through"), L.whole(outs, "end")
    if len(sets) < L.LEAST:
        raise SystemExit(f"{len(sets)} sets are whole, {L.LEAST} are asked for: not read")
    late, got = len(end) >= L.LEAST_END, L.attacks(outs)

    def table(which, t, a, b) -> Figure:
        return tuple(L.over([L.strangers(h, a, b) if t == "strangers" else L.gap(h, list(WEAK) if t == "weak" else [t], a, b) for h in which]))

    def steps(t: str) -> Tuple[List[float], List[List[float]]]:
        d = [table(sets, t, "k200-50", "k200-25"), table(sets, t, "k200-100", "k200-50")]
        v = [x[1] ** 2 for x in d]
        c = (table(sets, t, "k200-100", "k200-25")[1] ** 2 - v[0] - v[1]) / 2
        if not late:
            return [x[0] for x in d], [[v[0], c], [c, v[1]]]
        last, before = table(end, t, "k200-200", "k200-100"), table(end, t, "k200-100", "k200-50")
        e = (table(end, t, "k200-200", "k200-50")[1] ** 2 - last[1] ** 2 - before[1] ** 2) / 2 * len(end) / len(sets)
        return [*(x[0] for x in d), last[0]], [[v[0], c, 0.0], [c, v[1], e], [0.0, e, last[1] ** 2]]

    def candidate(arm: str, n: int, which) -> dict:
        met = [L.attacked(got, f"{arm}-{m}", "k200-25") for m in ((25, 100) if n == 50 else (n,))]       # nobody attacked the files after 50 million: the worse of its neighbours
        worse = None if None in met else max(met)
        return {"finer": {t: table(which, t, f"{arm}-{n}", f"k200-{n}") for t in ("strangers", *WEAK)} if arm != "k200" else {},
                "folk": tuple(L.over([L.gap(h, ["folk"], f"{arm}-{n}", "k200-25") for h in which])), "fcpa6": None if worse is None else worse[0]}
    return {"sets": len(sets), "end": len(end), "steps": {t: steps(t) for t in ("strangers", "weak")},
            2: {"flopturn": candidate("flopturn", 50, sets)}, 4: {a: candidate(a, 100, sets) for a in ("k200", "flopturn")}, 8: {a: candidate(a, 200, end) for a in ("k200", "flopturn")} if late else None}


# --- the figure ---------------------------------------------------------------------------------------

def inverse(m: List[List[float]]) -> List[List[float]]:
    n = len(m)
    a = [[*map(float, row), *(float(i == j) for j in range(n))] for i, row in enumerate(m)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        if abs(a[i][i]) < 1e-15:
            raise SystemExit("the errors don't fit together: stop")
        a[i] = [x / a[i][i] for x in a[i]]
        for r in range(n):
            if r != i:
                a[r] = [x - a[r][i] * y for x, y in zip(a[r], a[i])]
    return [row[n:] for row in a]


def misfit(steps: Tuple[List[float], List[List[float]]], fade: float) -> float:
    """How badly doublings that shrink by ``fade`` each time fit these, whatever the first one was (chi squared)."""
    y, w = steps[0], inverse(steps[1])
    x = [fade ** k for k in range(len(y))]
    dot = lambda p, q: sum(p[i] * w[i][j] * q[j] for i in range(len(y)) for j in range(len(y)))      # noqa: E731
    return dot(y, y) - dot(x, y) ** 2 / dot(x, x)


def fades(*sources) -> List[float]:
    """The weight of every fade from 0 to 1: they start equal, and each source counts by how well it fits."""
    bad = [sum(misfit(s, f) for s in sources) for f in FADES]
    w = [math.exp((min(bad) - b) / 2) for b in bad]
    return [x / sum(w) for x in w]


def middle(w: List[float]) -> Figure:
    m = sum(x * f for x, f in zip(w, FADES))
    return m, math.sqrt(sum(x * (f - m) ** 2 for x, f in zip(w, FADES)))


def practice(last: Figure, w: List[float], times: int) -> Figure:
    """What the next doublings bring (one for twice, two for four times, three for eight), from the last one at full size and the fade."""
    rng, n = random.Random(SEED), {2: 1, 4: 2, 8: 3}[times]
    xs = [rng.gauss(*last) * sum(f ** k for k in range(1, n + 1)) for f in rng.choices(FADES, w, k=DRAWS)]
    m = sum(xs) / DRAWS
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (DRAWS - 1))


def plus(p: Figure, c: Optional[Figure]) -> Figure:
    """Practice and finer cards together. A quarter of a gain is lost before full size, a loss is not made smaller."""
    if c is None:
        return p
    left = QUARTER if c[0] > 0 else 1.0
    return p[0] + left * c[0], math.hypot(p[1], left * c[1])


def figures(got: dict, x: dict, times: int, arm: str) -> Dict[str, Figure]:
    out = {}
    for t in ("strangers", *WEAK):
        f, group = (ahead, "strangers") if t == "strangers" else (weak, "weak")
        w = fades(doublings(got, f), x["steps"][group])
        out[t] = plus(practice(tuple(f(got, LAST, SECOND) if t == "strangers" else weak(got, LAST, SECOND, (t,))), w, times), x[times][arm]["finer"].get(t))
    return out


def chance(figs: Dict[str, Figure], repeats: int = 10000) -> float:
    """The exam's chance with these figures at full size, nothing more taken off (../../one_tree/chances.py)."""
    C = module("one_tree_chances", os.path.join(HERE, "..", "..", "one_tree", "chances.py"))
    return C.chance(figs, 1.0, repeats, random.Random(1))["adopt"]


def why_not(odds: float, folk: Figure, fcpa6: Optional[float]) -> List[str]:
    out = [f"the exam's chance is {odds:.2f}, {BAR:.2f} is asked for"] if odds < BAR else []
    out += ["behind at the folk by 2 errors in the lab"] if folk[0] < -2 * folk[1] else []
    return out + (["fcpa6 hasn't played it"] if fcpa6 is None else [f"fcpa6 wins {fcpa6:.1f} more in the lab, 5 allowed"] if fcpa6 > 5 else [])


def choice(said: Dict[str, Tuple[bool, float]]) -> Optional[str]:
    k, f = said["k200"], said["flopturn"]
    if k[0] and f[0]:
        return "flopturn" if f[1] >= k[1] + BETTER else "k200"
    return "k200" if k[0] else "flopturn" if f[0] else None


def length(four: Optional[str], said: Dict[str, Tuple[bool, float]], two: Tuple[bool, float]) -> int:
    """The addition: 2, 4 or 0 times the practice. Four has to be worth its price beside a twice that would do."""
    if not two[0]:
        return 4 if four else 0
    return 4 if four and said[four][1] >= two[1] + LONGER else 2


NAMES = {"k200": "200 groups", "flopturn": "finer cards"}


def page(got: dict, x: dict) -> str:
    show = lambda f: R.show(R.Fig(*f))      # noqa: E731
    out = [early(got), "", f"The lab: {x['sets']} sets through 100 million rounds, {x['end']} through 200 million.", "",
           "| Each doubling brings this share of the one before it | at full size | in the lab | **both, which counts** |", "| --- | --- | --- | --- |"]
    for name, f, t in (("Among strangers", ahead, "strangers"), ("At the weak kinds", weak, "weak")):
        full, small = doublings(got, f), x["steps"][t]
        out.append(f"| {name} | " + " | ".join("{:.2f} ± {:.2f}".format(*middle(fades(*s))) for s in ((full,), (small,), (full, small))) + " |")
    out += ["", "| Over `five`, bb/100 at full size | strangers | " + " | ".join(WEAK) + " | the exam's chance | |", "| --- |" + " --- |" * (len(WEAK) + 3)]
    said, two = {}, (False, 0.0)
    for times in (2, 4, 8):
        for arm in x[times] or ():
            figs = figures(got, x, times, arm)
            odds, c = chance(figs), x[times][arm]
            no = why_not(odds, c["folk"], c["fcpa6"])
            if times == 4:
                said[arm] = (not no, odds)
            elif times == 2:
                two = (not no, odds)
            out.append(f"| {dict({2: 'Two', 4: 'Four', 8: 'Eight'})[times]} times, {NAMES[arm]} | " + " | ".join(show(figs[t]) for t in ("strangers", *WEAK)) + f" | **{odds:.2f}** | "
                       + ("shown only" if times == 8 or times == 2 and not TWICE else "**YES**" if not no else "**NO**: " + "; ".join(no)) + " |")
    best = choice(said)
    n = length(best, said, two if TWICE else (False, 0.0))
    if TWICE:
        word = {0: "NO. No longer training is proposed", 2: "twice the practice, finer cards, may be proposed", 4: f"four times the practice, {NAMES.get(best or '')}, may be proposed"}[n]
    else:
        word = f"four times the practice, {NAMES[best]}, may be proposed" if best else "NO. Four times the practice is not proposed"
    return "\n".join([*out, "", f"**ANSWER: {word}**"])


def main(argv: List[str]) -> None:
    if argv[:1] == ["early"] and len(argv) == 2:
        return print(early(load(argv[1])))
    if argv[:1] == ["figure"] and len(argv) > 3:
        sys.path.insert(0, os.path.dirname(os.path.abspath(argv[2])))
        return print(page(load(argv[1]), lab(module("long_practice", argv[2]), argv[3:])))
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
