"""read.py lab FOLDER EVENINGS: the answer of ../planning_cheat.md by its rule. FOLDER: that of ../fifth_cheat/run.sh and run.sh, EVENINGS: ../../alone/among_strangers/rows.tar.xz unpacked.
read.py real FOLDER EVENINGS: the same on the real files, FOLDER with the machines' packs (free.sh) unpacked, all into one."""
import importlib.util
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


price = load("fifth_price", HERE.parents[1] / "fifth_cheat" / "price.py"); mine = price.mine
mine.FORMS = ("trim", "ahead"); mine.NAMES["ahead"] = "B that plans ahead"; mine.real.WORDS["ahead"] = mine.real.WORDS["trim"]
PRICES = (.19, .21, .23, .25, .28, .30, .38, .45)
LAB = [(f"strangers-{t}", w, f"among four {n}, {w}") for t, n in (("lean", "of the other file"), ("ours", "plain files of ours")) for w in mine.CHEATS]
REAL = [(f"x-{t}", w[0], f"among four of `{t}`, {w}") for t in ("small", "second", "bot") for w in mine.CHEATS]


def main(what, to, evenings):
    at = Path(to) / "strikes" if what == "lab" else Path(to); found = {}
    for table, who, name in LAB if what == "lab" else REAL:
        if x := mine.lone(at, table, who): found[name] = x; mine.line(name, x)
    for w in mine.CHEATS[:2] if what == "real" else ():
        if x := mine.lone(at, "k-*", w[0]): mine.line(f"beside weak players, {w} (a warning at most)", x)
    fives = [(w, x) for w in ("perfect", "clever") if what == "lab" and (x := mine.five(at, w))]
    b = {n: 100 * price.share(evenings, .19, x[4]["trim"]) * x[0]["trim"][0] for n, x in found.items()}
    print("\nAn evening among strong players, bb/100 (upper end); 'more' than from B at 0.19. The rule: at most 5.0 and at most 2.0")
    print("B, pays=0.19: " + "; ".join(f"{n} {b[n]:+.1f} ({100 * price.share(evenings, .19, x[4]['trim']) * (x[0]['trim'][0] + 1.96 * x[0]['trim'][1]):+.1f})" for n, x in found.items()))
    for p in PRICES:
        out, top, most = [], -99.0, -99.0
        for n, x in found.items():
            s = 100 * price.share(evenings, p, x[4]["ahead"]); g, e = x[0]["ahead"]; up, more = s * (g + 1.96 * e), s * g - b[n]
            out.append(f"{n} {s * g:+.1f} ({up:+.1f}) more {more:+.1f}"); top, most = max(top, up), max(most, more)
        print(f"plans ahead, pays={p:.2f}, struck in {s:.1f}%: " + "; ".join(out) + f" | highest upper end {top:+.1f}, most more {most:+.1f}: {'HOLDS' if top <= 5 and most <= 2 else 'fails'}")
    for who, x in fives:
        mine.line(f"five of ours, {who}", x); h = "" if who == "perfect" else "-his"
        told = {f: mine.real.evening(Path(to), ["five"], h, f, x[0][f], (x[4][f], 0.0), 5) for f in mine.FORMS}
        share = mean(t[2][3] for t in told.values()); m, e = 100 * share * x[1][0], 100 * share * x[1][1]
        for f in mine.FORMS: print(f"    {mine.NAMES[f]}: {mine.real.tell(told[f])}")
        print(f"    more an evening {m:+.1f} ± {e:.1f}; the rule: at most 2.0, one error included: {'HOLDS' if m + e <= 2 else 'fails'}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
