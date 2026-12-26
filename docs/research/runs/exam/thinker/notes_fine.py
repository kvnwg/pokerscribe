"""Rule 14c in README.md: what the notes lose when small pots are looked at less often, counted without the noise of the draw. Standard library only.

    python3 notes_fine.py FOLDER SEEDS COUNT WHOLE_FROM [HANDS]     # SEEDS: formula=1,amateur=2,learned=3. FOLDER/formula-0.jsonl (every hand looked at) and formula-20.jsonl,
                                                                    # both by `forks ... --ways own --detail 1` on the same cards

`notes.py` holds the two rows against each other as they are. There a hand whose pot was 3.5 big blinds at the flop counts 5.7 times in one row and once in the
other, so nearly all of what lies between them is that draw and not the notes. Here the row in which every hand is looked at goes through the same draw: the same
die for the same hand, by its own pot at the flop. Its mean stays what it is, because a hand with the chance p counts 1/p times, and where the notes changed
nothing the two are now the same hand for hand. What is left is what the notes changed.
"""
import json
import math
import os
import sys

FULL = (1 << 64) - 1


def step(seed):
    """The first number of `nlhe::Rng::new(seed)` (engine/crates/nlhe/src/cards.rs)."""
    z = (seed + 0x9E3779B97F4A7C15) & FULL
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9 & FULL
    z = (z ^ (z >> 27)) * 0x94D049BB133111EB & FULL
    return z ^ (z >> 31)


def mix(a, b):
    return step(step(a) ^ b)


def die(seed, deal):
    """What `exam::forks` draws for a hand's small pot: below its pot over the limit, and the hand is looked at."""
    own = mix(mix(seed, 0x666F726B), deal)
    return (step(mix(mix(own, 150), 0)) >> 11) / (1 << 53)


def hands(path):
    """For every table number and bot: {deal: [pot at the flop, won before the flop, won after it]} of the hands in which it decided something."""
    sums, forks = {}, {}
    with open(path, encoding="utf-8") as f:
        for r in map(json.loads, f):
            (forks if "detail" in r else sums)[r["number"]] = r
    out = {}
    for n, r in sums.items():
        if any(a["odd"] for a in r["arms"]):
            sys.exit(f"{path}: a bot said something else about its hand than it played")
        out[n] = []
        for arm, each, detail in zip(r["arms"], r["each"], forks[n]["detail"]):
            got = {int(x[5]) + n * r["hands"]: [x[4], 0.0, 0.0] for x in each}
            for deal, street, _, _, _, value, *_ in detail:
                got[deal][1 if street == 0 else 2] += value
            if abs(sum(x[1] + x[2] for x in got.values()) - arm["ways"][1]) > 0.02 * (1 + len(detail)):
                sys.exit(f"{path}, number {n}: the single decisions don't add up to the row")
            out[n].append(got)
    return out


def drawn(got, seed, limit):
    """The bot's hands of a row in which every hand was looked at, put through the draw: chips by deal."""
    out = {}
    for deal, (flop, before, after) in got.items():
        share = min(1.0, flop / limit) if flop else 1.0
        out[deal] = before + (after / share if die(seed, deal) < share else 0.0)
    return out


def fig(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.inf


def table(folder, name, seed, count, whole_from, a_session):
    """For every table number what each bot wins more by the row with small pots less often than by the other one, in bb/100. And in how many hands anything differs."""
    whole, less = (hands(os.path.join(folder, f"{name}-{w}.jsonl")) for w in (0, whole_from))
    if not set(range(count)) <= set(whole) & set(less):
        sys.exit(f"{name}: {len(whole)} and {len(less)} of {count} numbers are here. Not read")
    out, apart, all_ = [], [0, 0], 0
    for n in range(count):
        gap = []
        for i, (w, s) in enumerate(zip(whole[n], less[n])):
            w = drawn(w, seed, 100 * whole_from)
            each = [(sum(s[d][1:]) if d in s else 0.0) - w.get(d, 0.0) for d in {*w, *s}]
            apart[i] += sum(abs(x) > 1.0 for x in each)       # more than a chip: the rows are rounded to a hundredth
            gap.append(math.fsum(each) / a_session)
        all_ += a_session
        out.append(gap)
    return out, apart, all_


def verdict(gaps):
    """The rule's two lines: the gap plus 2 errors below 0.5 over the tables together, and below 1.0 at each."""
    m, e = sum(d[0] for d in gaps) / len(gaps), math.sqrt(sum(d[1] ** 2 for d in gaps)) / len(gaps)
    all_, each = abs(m) + 2 * e, max(abs(d[0]) + 2 * d[1] for d in gaps)
    return (f"Over the {len(gaps)} together: {m:+.3f} ± {e:.3f}. The gap plus 2 errors is {all_:.2f} (below 0.5 is asked), at the worst table {each:.2f} (below 1.0 is asked).\n"
            f"**{'Holds' if all_ < 0.5 and each < 1.0 else 'Does not hold'}.**")


def main(folder, seeds, count, whole_from, a_session=300):
    gaps, page = [], ["| Table | Hands | The council: small pots less often minus every hand looked at | `cut` over it, the same | `cut` minus council: the lean | Errors | Hands with another figure, council and `cut` |\n| --- | --- | --- | --- | --- | --- | --- |"]      # printed when every table is there and in order
    for name, seed in (x.split("=") for x in seeds.split(",")):
        rows, apart, all_ = table(folder, name, int(seed), count, whole_from, a_session)
        a, b, d = fig([x[0] for x in rows]), fig([x[1] for x in rows]), fig([x[1] - x[0] for x in rows])
        if max(abs(x[0]) for x in rows) > 0.01:
            sys.exit(f"{name}: the council alone isn't the same in both rows, so the draw isn't copied. Not read")
        gaps.append(d)
        page.append(f"| `{name}` | {all_:,} | {a[0]:+.3f} ± {a[1]:.3f} | {b[0]:+.3f} ± {b[1]:.3f} | {d[0]:+.3f} ± {d[1]:.3f} | {abs(d[0]) / d[1] if d[1] else 0:.1f} | {apart[0]}, {apart[1]} |")
    print("\n".join(page) + "\n\n" + verdict(gaps))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:]))
