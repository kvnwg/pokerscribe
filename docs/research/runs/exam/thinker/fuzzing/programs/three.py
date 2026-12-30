"""What the habits win where three or more were left, from rows with details (`forks --detail 1`). bb/100, the unit is a table number.

    python3 three.py FOLDER WORD                  step 1 of the mend: our plain file with WORD beside today's reading, on the same cards (rows of `mend.sh hole`)
    python3 three.py whole OLD NEW [--errors]     part A and B: two whole bots, OLD and NEW each a pattern of files in quotes, for instance 'rows/whole-t-ours-*.jsonl' 'rows/three/whole-today-*.jsonl'

The plan's line for "shut" (../MEND.md, 4 and 4b): what is left there less half of what it was, and two errors, under 0. In the file it is asked of every street, in the whole bot of
the flop and the turn (the river is the file's in both)."""

import glob
import json
import math
import sys


def read(paths, streets=(1, 2, 3)):
    """By habit, by table number: with two left, with more left on these streets, with more left on the others."""
    seeds, out, whole = set(), {}, {}
    for path in paths:
        head, *rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        seeds.add((head["seed"], head["hands"]))
        for row in rows:
            if "detail" not in row:
                for name, arm in zip(head["habits"], row["arms"]):
                    assert arm["odd"] == 0 and row["number"] not in whole.setdefault(name, {}), path
                    whole[name][row["number"]] = arm["ways"][2] / head["hands"]
                continue
            for name, forks in zip(head["habits"], row["detail"]):
                at = out.setdefault(name, {}).setdefault(row["number"], [0.0, 0.0, 0.0])
                for _, street, players, _, _, value, *_ in forks:
                    at[0 if players == 2 else 1 if street in streets else 2] += value / head["hands"]
    assert len(seeds) == 1, f"not one match: {seeds}"
    return seeds, out, whole


def show(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def step1(folder, word):
    (cards, old, _), (same, new, _) = (read([f"{folder}/hole-{w}-000.jsonl"]) for w in ("today", word))
    assert cards == same
    print(f"| Habit | Two left: today | with `{word}` | Three or more left: today | with `{word}` | less half of today's, and two errors |\n| --- | --- | --- | --- | --- | --- |")
    for name in old:
        assert old[name].keys() == new[name].keys()
        numbers = sorted(old[name])
        cells = [show([side[name][n][many] for n in numbers]) for many in (0, 1) for side in (old, new)]
        left, e = show([new[name][n][1] - old[name][n][1] / 2 for n in numbers])
        print(f"| {name} | " + " | ".join(f"{m:+.2f} ± {s:.2f}" for m, s in cells) + f" | {left:+.2f} ± {e:.2f}, {left + 2 * e:+.2f} |")


def whole(old, new, errors):
    (cards, was, all_was), (same, now, all_now) = (read(sorted(glob.glob(x)), (1, 2)) for x in (old, new))
    assert cards == same, "not the same cards"
    say = lambda m, e: f"± {e:.2f}" if errors else f"{m:+.2f} ± {e:.2f}"
    for name in now:
        for side, what, everything in ((was, "before", all_was), (now, "now", all_now)):
            if name in side:
                x = side[name].values()
                print(f"{name}, {what}: in all {say(*show(list(everything[name].values())))} ({len(everything[name])} numbers); of the {len(x)} with details: two left {say(*show([v[0] for v in x]))}, "
                      f"flop and turn with more {say(*show([v[1] for v in x]))}, river with more {say(*show([v[2] for v in x]))}")
        both = sorted(now[name].keys() & was.get(name, {}).keys())
        if both:
            left, e = show([now[name][n][1] - was[name][n][1] / 2 for n in both])
            change, s = show([now[name][n][1] - was[name][n][1] for n in both])
            print(f"  on the same {len(both)}: now less before {say(change, s)}; what is left less half of before {say(left, e)}" + ("" if errors else f", and two errors {left + 2 * e:+.2f}: {'shut' if left + 2 * e < 0 else 'NOT SHUT'}"))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--errors"]
    if args[0] == "whole":
        whole(args[1], args[2], "--errors" in sys.argv)
    else:
        step1(*args)
