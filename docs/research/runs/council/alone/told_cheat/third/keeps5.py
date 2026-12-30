"""Question 5 against the rule: what he keeps at the told council less what the same cheat gets from our best bot untold, on the same cards. README.md here.

    python3 keeps5.py ROWS [WORD ...]      ROWS as for costume.py; WORD: the lock's folder name after the suit (0.04 and so on)

By evening, bb/100. "Best of": the way (suit and T) is picked on one half of the evenings and counted on the other, and the other way round."""
import csv, glob, os, sys
from collections import defaultdict
from statistics import mean, stdev


def evenings(f):
    by = defaultdict(float)
    for r in csv.DictReader(open(f)):
        by[int(r["session"])] += float(r["his"] or 0) / 3
    return dict(by)


def show(x):
    return f"{mean(x):+.1f} ± {stdev(x) / len(x) ** .5:.1f} ({len(x)})"


def main(at, *words):
    for word in words or ["0.04"]:
        every = []
        for beside in ("small", "bot"):
            untold = [evenings(f) for f in glob.glob(os.path.join(at, "*-untold", beside, "0", "*.csv")) if not f.endswith(".moves.csv")]
            base = {s: x for u in untold for s, x in u.items()}
            ways = {f.split(os.sep)[-4] + " " + os.path.basename(f)[:-4]: evenings(f) for f in sorted(glob.glob(os.path.join(at, f"*-{word}", beside, "0", "*.csv"))) if not f.endswith(".moves.csv")}
            if not ways:
                continue
            got = []
            for half in (0, 1):
                best = max(ways, key=lambda w: mean(x for s, x in ways[w].items() if s % 2 == half))
                got += [x - base.get(s, 0.0) for s, x in ways[best].items() if s % 2 != half]
            all_ = [mean(w[s] for w in ways.values() if s in w) - base.get(s, 0.0) for s in sorted(set().union(*ways.values()))]
            every.append((all_, got))
            print(f"{word}, beside {beside}: at our best bot untold {show(list(base.values())) if base else '?'}; mean of {len(ways)} ways less that {show(all_)}; best of them {show(got)}")
        if len(every) == 2:
            print(f"{word}, both: mean of the ways {show(every[0][0] + every[1][0])}; best of them {show(every[0][1] + every[1][1])}")


if __name__ == "__main__":
    main(*sys.argv[1:])
