"""How many places a two-player tree has, counted here so that no core of the exam is needed.

    python3 places.py [--buckets 200] [NAME ...]      the menus of menus.txt (all, or these)
    python3 places.py --check                         against the counts on record (standard and rich, 100 and 200 blinds)

The rules are `abstract_game`'s: whole chips (the big blind is 100), a size under the smallest raise becomes that raise, one over the stack becomes all in, equal amounts count once. The button is the small
blind and acts first before the flop; its first raise comes from `pre_hu`, the big blind's raise over a limp from `open_sb` (seat 1's own list). `blueprint size --players 2` has the last word.
"""
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
BB, SB = 100, 50


def size(word):
    if word == "a":
        return ("all",)
    if word == "min":
        return ("min",)
    if m := re.fullmatch(r"([\d.]+)x\+([\d.]+)l", word):
        return ("times", float(m[1]))              # `+1.5l` is for each limper, and a small blind that only completes counts as none (`isolated_limpers`): never with two players
    return ("times", float(word[:-1])) if word.endswith("x") else ("pot", float(word))


def menu(text):
    """pre_hu, open_sb, flop_hu, turn_hu, river_hu: levels split by `/`, `-` for no raise."""
    out = {}
    for part in text.replace("spec:", "").split():
        key, value = part.split("=")
        if key != "limp":
            out[key] = [[] if level == "-" else [size(w) for w in level.split(",")] for level in value.split("/")]
    return out


def half_up(x):
    return int(x + 0.5)


def count(m, stack_bb):
    stack, streets = stack_bb * BB, [m["pre_hu"], m["flop_hu"], m["turn_hu"], m["river_hu"]]

    @lru_cache(maxsize=None)
    def walk(street, before, mine, his, raises, least, acted, seat):
        """The player to act has put `mine` in on this street, the other `his`; `before`: each one's chips of the streets before; `least`: the smallest raise on top; `acted`: the other has acted.
        (decisions, actions) by street, eight numbers."""
        total = [0] * 8
        moves = (1 if his > mine else 0) + 1       # fold, and check or call
        # check or call
        if his >= stack - before or mine >= stack - before:
            pass                                   # somebody is all in and is called: only cards are left
        elif acted:
            if street < 3:
                add(total, walk(street + 1, before + his, 0, 0, 0, BB, False, 1))
        else:                                      # the first check of a street, or the limp
            add(total, walk(street, before, his, max(mine, his), raises, least, True, 1 - seat))
        # raises
        left = stack - before
        if his < left and left > his:
            low, high = min(his + least, left), left
            if high > his:
                sizes = m["open_sb"][0] if street == 0 and raises == 0 and seat == 1 and "open_sb" in m else streets[street][min(raises, len(streets[street]) - 1)] if streets[street] else []
                pot, seen = 2 * before + mine + his + (his - mine), set()
                for s in sizes:
                    if s[0] == "times" and his == 0:
                        continue
                    to = {"pot": lambda: his + s[1] * pot, "times": lambda: s[1] * his, "all": lambda: high, "min": lambda: low}[s[0]]()
                    seen.add(min(max(half_up(to), low), high))
                for to in seen:
                    moves += 1
                    add(total, walk(street, before, his, to, raises + 1, max(least, to - his), True, 1 - seat))
        total[street] += 1
        total[4 + street] += moves
        return tuple(total)

    def add(total, more):
        for i, x in enumerate(more):
            total[i] += x
    return walk(0, 0, SB, BB, 0, BB, False, 0)


def places(counted, buckets):
    b = [169, buckets, buckets, buckets]
    return sum(counted[s] * b[s] for s in range(4)), sum(counted[4 + s] * b[s] for s in range(4)), [counted[4 + s] * b[s] for s in range(4)]


LATER = "flop_hu=0.33,0.75,1.5,a/0.75,a/a turn_hu=0.33,0.75,1.5,a/0.75,a/a river_hu=0.33,0.75,1.5,a/0.75,a/a"
STANDARD = "pre_hu=2x,2.5x,3x,a/3x,4x,a/2.2x,2.75x,a/a " + LATER
RICH = "pre_hu=2x,2.25x,2.5x,2.75x,3x,3.5x,4x,5x,a/2.5x,3x,3.5x,4x,5x,a/2x,2.25x,2.5x,3x,a/2x,2.5x,a/a " + LATER

if __name__ == "__main__":
    args = sys.argv[1:]
    buckets = int(args.pop(args.index("--buckets") + 1)) if "--buckets" in args else 200
    args = [a for a in args if a != "--buckets"]
    if args == ["--check"]:
        # docs/research/runs/phase5_100bb/README.md: 7,215,672 situations and 19,207,309 places (standard, 100 blinds, 200 groups); 374,912 and 1,002,269 with 10 groups;
        # at 20 blinds 1,098,940 situations. docs/research/runs/phase6/README.md: 97,158,404 situations (rich, 200 blinds, 200 groups).
        for text, stack, b, want in ((STANDARD, 100, 200, (7215672, 19207309)), (STANDARD, 100, 10, (374912, 1002269)), (STANDARD, 20, 200, (1098940, None)), (RICH, 200, 200, (97158404, None))):
            got = places(count(menu(text), stack), b)
            assert got[0] == want[0] and want[1] in (None, got[1]), (stack, b, got[:2], want)
            print(f"{stack} blinds, {b} groups: {got[0]:,} situations, {got[1]:,} places, as on record")
        sys.exit()
    menus = dict(line.rstrip("\n").split("\t")[:2] for line in open(os.path.join(HERE, "menus.txt")) if line.strip() and not line.startswith("#"))
    for name in args or menus:
        situations, slots, by = places(count(menu(menus[name]), 100), buckets)
        print(f"{name:12} {situations / 1e6:9.1f}M situations {slots / 1e6:9.1f}M places  " + " ".join(f"{x / 1e6:.1f}" for x in by))
