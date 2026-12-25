"""Which sizes do others bet, and which menu knows them? Reads the lines of engine/crates/folk/examples/folk_bet_sizes.rs.
  sizes.py show FILE...            each place: how often, and where the sizes lie (tenths by pot)
  sizes.py knows MENUS FILE...     MENUS: lines "NAME place=size,size ..." ; the share of bets (by the chips in the pot) within 10% of a known size,
                                   and how far off the others are on average (as a factor)
All in counts as known everywhere. An open's size is in big blinds, a 3-bet's and 4-bet's times the bet faced, after the flop shares of the pot."""
import json, math, sys

PLACES = ["open.0", "open.limped", "3bet", "4bet"] + [f"{s}.{r}.{n}" for n in ("two", "more") for s in ("flop", "turn", "river") for r in ("first", "raise")]


def load(path):
    with open(path) as f: return json.loads(f.readlines()[-1])


def value(size): return None if size == "a" else float(size[1:])


def show(d):
    print(f"\n{d['at']} ({d['players']}), {d['hands']} hands. Per 100 hands; all in; then the sizes below which a tenth, quarter, half, three quarters, nine tenths of the pots lie")
    for place in PLACES:
        b = d["bets"].get(place)
        if not b: continue
        n = sum(v[0] for v in b.values()); w = sum(v[1] for v in b.values())
        sizes = sorted((value(k), v[1]) for k, v in b.items() if k != "a"); total = sum(x[1] for x in sizes) or 1
        cuts, run, at = [0.1, 0.25, 0.5, 0.75, 0.9], 0, []
        for s, x in sizes:
            run += x
            while cuts and run >= cuts[0] * total: at.append(s); cuts.pop(0)
        print(f"  {place:18} {100 * n / d['hands']:6.1f}  pot {w / n:5.1f}  all in {b.get('a', [0, 0])[1] / w:4.0%}   " + "  ".join(f"{x:.2f}" for x in at))


def knows(menu, d):
    """By place: share of the pots whose bet is known, the mean factor by which the others are off, and big blinds of pots a hand."""
    out = {}
    for place, b in d["bets"].items():
        have = menu.get(place)
        if have is None: continue
        w = known = off = 0
        for k, (n, pot) in b.items():
            s = value(k); w += pot
            # Rounding of the counts: a size within 10%, or within half a step.
            far = 1 if s is None else min((abs(math.log(max(s, 0.05) / h)) for h in have), default=9)
            if s is None or far <= math.log(1.1) + 1e-9: known += pot
            else: off += pot * min(far, math.log(4))
        out[place] = (known / w, math.exp(off / (w - known)) if w > known else 1, w / d["hands"])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "show":
        for f in sys.argv[2:]: show(load(f))
    else:
        menus = {}
        for line in open(sys.argv[2]):
            name, *items = line.split()
            menus[name] = {k: [float(x) for x in v.split(",")] for k, v in (i.split("=") for i in items)}
        for f in sys.argv[3:]:
            d = load(f); print(f"\n{d['at']} ({d['players']})\n  {'place':18}" + "".join(f"{m:>16}" for m in menus) + "   bb of pots a hand")
            r = {m: knows(menu, d) for m, menu in menus.items()}
            for p in PLACES:
                if p in d["bets"]: print(f"  {p:18}" + "".join(f"{r[m][p][0]:9.0%} x{r[m][p][1]:4.2f} " if p in r[m] else " " * 16 for m in menus) + f"   {next(iter(r.values()))[p][2]:.2f}")
            tot = lambda m: sum(v[2] for v in r[m].values())
            print(f"  {'all places':18}" + "".join(f"{sum(v[0] * v[2] for v in r[m].values()) / tot(m):9.0%}       " for m in menus))
