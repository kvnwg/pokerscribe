"""The costume on more machines, by the rule. README.md here, "On more machines".

    python3 more.py FOLDER...      FOLDER: where machine-*.tar.xz of more.sh were unpacked (STRANGER-FIRST/{told,untold}.csv and `done`)

By evening, bb/100: what our council's own moves win him at the told form with his play held, less the same at our best bot untold on the same cards. Only evenings that are there at both forms, each once."""
import glob, os, sys
from collections import defaultdict
from statistics import mean, stdev

from keeps5 import evenings


def main(*folders):
    got, limps = defaultdict(dict), defaultdict(list)
    for at in folders:
        for done in sorted(glob.glob(os.path.join(at, "**", "done"), recursive=True)):
            here = os.path.dirname(done)
            who = os.path.basename(here).rsplit("-", 1)[0]
            told, untold = evenings(os.path.join(here, "told.csv"), 0.0), evenings(os.path.join(here, "untold.csv"), 0.02)
            assert set(told) == set(untold), here
            for s in told:
                x = (told[s][0], untold[s][0])
                assert got[who].get(s, x) == x, f"{who}, evening {s}: two machines, two results"
                got[who][s] = x
                limps[who].append(told[s][1])
    for who, x in got.items():
        keeps, him, best = [a - b for a, b in x.values()], [a for a, _ in x.values()], [b for _, b in x.values()]
        se = lambda y: stdev(y) / len(y) ** 0.5
        m, e = mean(keeps), se(keeps)
        print(f"beside {who}: {len(x)} evenings; told {mean(him):+.1f} ± {se(him):.1f}, untold {mean(best):+.1f} ± {se(best):.1f}; he keeps {m:+.1f} ± {e:.1f}, mean and one error {m + e:+.1f}: "
              f"{'holds' if m <= 5 and m + e <= 7.5 else 'BROKEN'}; he limps in {mean(limps[who]):.0%} of hands")


if __name__ == "__main__":
    main(*sys.argv[1:])
