"""LONG.md, "Holes and finer cards": the rule is there, written before a row was opened. Standard library only.
  long_holes.py count FOLDER ...    what is there, opens no figure (FOLDER is a set's folder of results, named after its number: .../3/out)
  long_holes.py read FOLDER ...     the reading
  long_holes.py ten FOLDER ...      the second look: ten times the rounds, seat by seat (long_holes10.sh)
bb/100 for one seat, ± one error."""
import csv, glob, json, math, os, random, sys

FIVE, RPLUS, LIMIT, ERROR = 5.55, 1.18, 5.0, 0.54       # BR6 in the check of `five`: what it wins from it, from R+, how much more is allowed, the error of one reading (../exam/fourth/RESULTS.md)
ROOM = (RPLUS + LIMIT) / FIVE - 1       # the share by which BR6 may win more than from `five`: +11%
LUCK = 0.05     # a guess: the luck of one pair of trainings, as a share. With three sets and more the sets' own spread counts, if it is larger
FILES = ("k200-25", "flopturn-100", "k200-100", "flopturn-25")
PAIRS = (("flopturn-100", "k200-25", "THE FIGURE: four times as long, finer cards, less the stand-in for `five`"), ("flopturn-100", "k200-100", "the cards alone, after 100 million"),
         ("flopturn-25", "k200-25", "the cards alone, after 25 million"), ("k200-100", "k200-25", "practice alone, 200 groups"), ("flopturn-100", "flopturn-25", "practice alone, finer cards"))


def mean(x):
    m = sum(x) / len(x); return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)) if len(x) > 1 else 0.0


def load(folders):
    got = {}
    for o in folders:
        s = os.path.basename(os.path.dirname(os.path.abspath(o)))
        for f in FILES:
            p = f"{o}/br6-{f}.json"
            if os.path.exists(p): v = json.loads(open(p).read().strip().splitlines()[-1])["value"]; got["br6", f, s] = (v["bb_per_100"], v["std_err"])
            p = f"{o}/wide-t-{f}.csv"
            if os.path.exists(p): got["wide", f, s] = {int(r["deal"]): float(r["a6"]) / 6 for r in csv.DictReader(open(p))}
    return got


def share(got, a, b):
    """BR6 wins from a over what it wins from b, less 1, over the sets that have both: (share, error, more in bb/100, its error, sets, what it wins from b)."""
    sets = sorted({s for k, f, s in got if k == "br6" and f == a} & {s for k, f, s in got if k == "br6" and f == b})
    if not sets: return None
    x, y = [got["br6", a, s] for s in sets], [got["br6", b, s] for s in sets]; n = len(sets); mx, my = (sum(v[0] for v in z) / n for z in (x, y)); r = mx / my - 1
    hands = math.sqrt(sum(v[1] ** 2 for v in x) + (1 + r) ** 2 * sum(v[1] ** 2 for v in y)) / n / my
    apart = mean([(u[0] - (1 + r) * v[0]) / my for u, v in zip(x, y)])[1] if n > 2 else 0.0
    more = math.sqrt(sum(v[1] ** 2 for v in x + y)) / n
    return r, max(apart, math.hypot(hands, LUCK / math.sqrt(n))), mx - my, max(more, mean([u[0] - v[0] for u, v in zip(x, y)])[1]), sets, my


def fails(r, e, draws=200000):
    """How often the check for holes would refuse the full-size file, if its share is the lab's: `five`'s reading and the new one's each have their error."""
    rng = random.Random(1); return sum(rng.gauss(FIVE, ERROR) * (1 + rng.gauss(r, e)) + rng.gauss(0, ERROR) > RPLUS + LIMIT for _ in range(draws)) / draws


LEAST = 3.0     # bb/100: if BR6 wins less than this from a base, a share of it means nothing, and the plain difference counts, against the same room in bb/100


def word(main, cards):
    """LONG.md, the rule. main: THE FIGURE's share(); cards: the cards alone after 100 million, or None. Shares, or differences where a base is under LEAST."""
    plain = min(x[5] for x in (main, cards) if x is not None) < LEAST; at, room = (2, FIVE * ROOM) if plain else (0, ROOM); r, e = main[at:at + 2]
    if r >= room: return "STOP"
    if r < 0 and r + 2 * e < room and cards is not None and cards[at] < room: return "HELPS"
    return "WARNING"


def read(folders):
    got = load(folders); f = {(a, b): share(got, a, b) for a, b, _ in PAIRS}; main = f[PAIRS[0][:2]]
    if main is None: sys.exit("THE FIGURE isn't in yet: not read")
    print("BR6 wins, bb/100, set by set:"); sets = sorted({s for _, _, s in got})
    for a in FILES: print(f"  {a}: " + ", ".join("set {} {:.2f} ± {:.2f}".format(s, *got["br6", a, s]) for s in sets if ("br6", a, s) in got))
    print("\n| BR6 | Sets | Wins more, bb/100 | As a share | The full-size check would refuse |\n| --- | --- | --- | --- | --- |")
    for a, b, what in PAIRS:
        x = f[a, b]
        if x: print(f"| {what} (`{a}` less `{b}`) | {len(x[4])} | {x[2]:+.2f} ± {x[3]:.2f} | " + (f"{x[0]:+.1%} ± {x[1]:.1%} | {fails(x[0], x[1]):.2f} |" if x[5] >= LEAST else "means nothing | |"))
    print(f"\nRoom for the full-size file over `five`: {ROOM:+.1%} ({FIVE * ROOM:+.2f} bb/100). With no change at all it would be refused with a chance of {fails(0.0, 0.0):.2f}.")
    print("\nLBR6-wide-T:")
    for a, b, what in PAIRS:
        both = [s for s in sets if ("wide", a, s) in got and ("wide", b, s) in got]
        if both:
            keys = sorted(got["wide", a, both[0]]); m = mean([sum(got["wide", a, s][k] - got["wide", b, s][k] for s in both) / len(both) for k in keys])
            print(f"  {what}: {m[0]:+.1f} ± {m[1]:.1f} more, {len(both)} sets, {len(keys)} deals (from {b} outright {mean([sum(got['wide', b, s][k] for s in both) / len(both) for k in keys])[0]:.0f})")
    if min(x[5] for x in (main, f[PAIRS[1][:2]]) if x) < LEAST: print(f"\nBR6 wins under {LEAST} from a base: the shares mean nothing, the plain differences count, with room for {FIVE * ROOM:+.2f} bb/100")
    print(f"\nTHE WORD: {word(main, f[PAIRS[1][:2]])}" + ("" if len(main[4]) > 2 else " (fewer than 3 sets: provisional)"))


SEATS = ("button", "small blind", "big blind", "first to act", "second", "third")


def ten(folders):
    """LONG.md, "The second look": BR6 with ten times the rounds. A seat's figure is the mean over the sets that have it, the whole is the mean of the six seats."""
    got = {}
    for o in folders:
        s = os.path.basename(os.path.dirname(os.path.abspath(o)))
        for p in sorted(glob.glob(f"{o}/x10-*.json")):
            f, k = os.path.basename(p)[4:-5].rsplit("-", 1); v = json.loads(open(p).read().strip().splitlines()[-1])["value"]["by_seat"][int(k)]; got[f, int(k), s] = (v[0], v[1])
    names = [f for f in FILES if any(g[0] == f for g in got)]; rows, whole = {}, {}
    if len(names) < 2: sys.exit("fewer than two files: not read")
    print("| BR6 in the seat | Sets | " + " | ".join(f"From `{f}`" for f in names) + f" | `{names[1]}` less `{names[0]}` |\n| --- | --- |" + " --- |" * (len(names) + 1))
    for k, name in enumerate(SEATS):
        sets = sorted({s for f, q, s in got if q == k and all((g, k, s) in got for g in names)})
        if not sets: print(f"| {name} | none | |"); continue
        for f in names: rows[f, k] = (mean([got[f, k, s][0] for s in sets])[0], math.sqrt(sum(got[f, k, s][1] ** 2 for s in sets)) / len(sets))
        a, b = rows[names[1], k], rows[names[0], k]; print(f"| {name} | {', '.join(sets)} | " + " | ".join("{:+.2f} ± {:.2f}".format(*rows[f, k]) for f in names) + f" | {a[0] - b[0]:+.2f} ± {math.hypot(a[1], b[1]):.2f} |")
    if any((f, k) not in rows for f in names for k in range(6)): sys.exit("\nnot all six seats: no word")
    for f in names: whole[f] = (sum(rows[f, k][0] for k in range(6)) / 6, math.sqrt(sum(rows[f, k][1] ** 2 for k in range(6))) / 6)
    base, x = whole["k200-25"], whole["flopturn-100"]; more, luck = x[0] - base[0], LUCK * FIVE; e = math.hypot(math.hypot(base[1], x[1]), luck)
    print("| **all six** | | " + " | ".join("**{:+.2f} ± {:.2f}**".format(*whole[f]) for f in names) + f" | **{more:+.2f} ± {e:.2f}** (with {luck:.2f} for the trainings' luck) |")
    if base[0] < 2 * base[1]: print("\nTHE WORD: NONE, BR6 still doesn't win from `k200-25`"); return
    print(f"\nroom {FIVE * ROOM:+.2f} bb/100" + (f", or {ROOM:+.1%} of what it wins from `k200-25`: here {more / base[0]:+.1%} ± {e / base[0]:.1%}" if base[0] >= LEAST else ""))
    over = max(more / (FIVE * ROOM), more / base[0] / ROOM if base[0] >= LEAST else -9); up = max((more + 2 * e) / (FIVE * ROOM), (more + 2 * e) / base[0] / ROOM if base[0] >= LEAST else -9)
    print("THE WORD: " + ("STOP" if over >= 1 else "HELPS" if more < 0 and up < 1 else "WARNING"))


if __name__ == "__main__":
    what, args = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "count":
        for o in args: print(o, " ".join(sorted(os.path.basename(p) for p in glob.glob(f"{o}/*"))))
    elif what == "read": read(args)
    elif what == "ten": ten(args)
    else: sys.exit(__doc__)
