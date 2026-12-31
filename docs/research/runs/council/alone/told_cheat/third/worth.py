"""What the quiet striker keeps if a strike under the line is worth the same g in every hand: 4 lines x 4 worths. README.md here, "A strike that is worth more".

    python3 worth.py ROWS [FREE:RATE ...]      ROWS as for read.py

For each stranger and line, bb/100 of 300 hands: his best single way (picked on one half of the evenings, counted on the other), and the best plan over all ways, worked out backwards (plan.py), with the
hands under the line, and how many hands of them he strikes at everything (lambda 0) in it. Beside it the plain count: how many hands at lambda 0 the line has room for in 300, if all his other hands said nothing."""
import sys
from statistics import mean

import numpy as np

import plan
from read import G, evenings, keeps, show, told

WORTHS = (0.1, 0.2, 0.3, 0.45)


def main(at, *lines):
    rows = evenings(at)
    G.clear()
    G.update({g: (g, g) for g in WORTHS})
    for stranger in ("small", "bot"):
        by = {w: {s: r for (k, s), r in x.items() if k == stranger} for w, x in rows.items()}
        by = {w: x for w, x in by.items() if len(x) >= 6}
        names = sorted(by)
        kind = 0                                                            # the invented kind is the nearest in 91 to 99% of the hands
        bits = mean(min(r[-1]["sums"]) / r[-1]["h"] for r in by["bits_trap-all_0"].values())
        print(f"== beside four of {stranger}; a hand at lambda 0 says {bits:.2f} bits")
        for text in lines or ("10:0.1", "10:0.15", "10:0.2", "10:0.3"):
            line = tuple(map(float, text.split(":")))
            print(f"{text}: allowed at the end {line[0] + 300 * line[1]:.0f} bits, room for {(line[0] + 300 * line[1]) / bits:.0f} full strikes")
            for g in WORTHS:
                single, got = [], []
                for half in (0, 1):
                    on = lambda w, h: [keeps(r, told(r, line), g) for s, r in by[w].items() if s % 2 == h]
                    single += on(max(names, key=lambda w: mean(on(w, half))), 1 - half)
                    here, there = [[plan.steps({(stranger, s): r for s, r in by[n].items()}, kind, h) for n in names] for h in (half, 1 - half)]
                    got.append(plan.count(there, plan.best(here, line, g, True)[0], line, g, True))
                won, opened, played = (np.mean([x[k] for x in got], 0) for k in range(3))
                print(f"    g {g}: best single way {show(single)}; best plan {won:+.1f}, under the line in {300 * opened:.0f} hands, at lambda 0 in {300 * played[names.index('bits_trap-all_0')]:.0f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
