"""The reader of AT_256M.md: the rules of ../PLAN.md, "What could settle it", in force since 24 December 2026, 11:51 UTC.
    python3 -I at_256m.py OUT
Every number is bb/100, ± one standard error. The last line is the answer. A missing result is never a pass (status 1)."""
import json, math, os, sys

TEN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247", "formula", "amateur", "learned"]
WHO = {"M": "Route L's tree", "MWI": "this tree"}


def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"


def mean(rows): return sum(x for x, _ in rows) / len(rows), math.sqrt(sum(s * s for _, s in rows)) / len(rows)


def main(folder):
    paths = {t: os.path.join(folder, f"free-{t}.json") for t in TEN + ["raise"]}
    missing = [t for t, p in paths.items() if not os.path.exists(p)]
    if missing:
        print("ANSWER: NOT COMPLETE, so nothing is decided. Missing: " + ", ".join(missing))
        return 1
    got = {}
    for t, p in paths.items():
        with open(p) as f:
            got[t] = json.load(f)
    if any(x["illegal_at_the_table"] for r in got.values() for x in r["files"].values()):
        print("ANSWER: NOT COMPLETE, so nothing is decided. A file made an illegal move, so the program or a file is broken")
        return 1
    gap = {f: {t: r["minus"][f"{f} minus S"] for t, r in got.items()} for f in WHO}
    print("| Table | Route L's tree minus today's | This tree minus today's |\n| --- | --- | --- |")
    for t in paths:
        print(f"| {t} | {show(gap['M'][t])} | {show(gap['MWI'][t])} |")
    over = {f: (mean([g[t] for t in TEN]), mean([g[t] for t in TEN[7:]])) for f, g in gap.items()}
    for i, name in enumerate(("**All ten**", "**The exam's three kinds**")):
        print(f"| {name} | {show(over['M'][i])} | {show(over['MWI'][i])} |")
    ahead = {f: all(x > 2 * s for x, s in v) for f, v in over.items()}
    pot = gap["MWI"]["raise"]
    print()
    for n, f in ((1, "M"), (2, "MWI")):
        print(f"Rule {n}: {WHO[f]} is {'' if ahead[f] else 'NOT '}ahead of today's by 2 errors, over the ten and over the three")
    print(f"Rule 3: against the bots that always raise the pot, this tree is {show(pot)} against today's: "
          + ("the owner decides with that figure in view" if pot[0] < -2 else "not more than 2 behind"))
    if not ahead["M"]:
        print("\nANSWER: this lab can't answer, it misses what is known. The run stays stopped")
    elif not ahead["MWI"]:
        print("\nANSWER: this tree isn't trained")
    else:
        print("\nANSWER: the tables pass. If #302's own two conditions hold too (LAUNCH.md), the plan goes to the owner again"
              + (", with rule 3's figure as an open question" if pot[0] < -2 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
