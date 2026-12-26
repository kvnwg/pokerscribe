"""D face to face with the yardstick, by ../PLAN.md, "D face to face": python3 d_read.py FOLDER [FOLDER ...]   (every folder with d-among-yards-FROM.jsonl and
yard-among-d-FROM.jsonl, unpacked). Written before the first counted hand. bb/100 with one standard error, the unit is a table number of 20 hands.
    python3 d_read.py --practice FOLDER     what must be in order before counted hands; it never prints who won
    python3 d_read.py --same FOLDER         the practice hands against d_practice.txt, to the last digit"""

import glob
import json
import math
import os
import sys

CLEAR, ROWS = 2.8, ("d-among-yards", "yard-among-d")
KEYS = ("chips", "ways", "noise", "streets", "decisions", "forks", "odd")


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def lines(pattern):
    return [json.loads(line) for f in sorted(glob.glob(pattern)) for line in open(f)]


def digits(r):
    return json.dumps([r["number"]] + [r["arms"][0][k] for k in KEYS])


def word(m, e):
    return ("AHEAD" if m > 0 else "BEHIND") if abs(m) >= CLEAR * e else "NOT TOLD APART"


if sys.argv[1] in ("--practice", "--same"):
    good, here = True, os.path.join(os.path.dirname(os.path.abspath(__file__)), "d_practice.txt")
    for row in ROWS:
        r = lines(f"{sys.argv[2]}/practice-{row}.jsonl")
        if sys.argv[1] == "--same":
            want = [x.rstrip("\n").split(" ", 1)[1] for x in open(here) if x.startswith(row + " ")]
            ok = bool(r) and all(digits(x) in want for x in r)
            print(row, "the same to the last digit" if ok else "DIFFERENT")
        else:
            m = [mean([get(x["arms"][0]) / 20 for x in r]) for get in (lambda a: a["ways"][2], lambda a: a["ways"][2] - a["chips"])]
            odd, spread = sum(x["arms"][0]["odd"] for x in r), m[0][1] * math.sqrt(len(r) * 20) / 100
            ok = odd == 0 and spread < 1.5 and abs(m[1][0]) <= 3 * m[1][1]
            print(f"{row}: {len(r) * 20} hands, spread {spread:.2f} bb, odd {odd}, chips {abs(m[1][0] / m[1][1]):.1f} errors from the forks, "
                  f"{sum(x['arms'][0]['thinking'] for x in r) / len(r) / 20:.1f} s of thinking a hand: {'fine' if ok else 'NOT FINE'}")
            for x in sorted(r, key=lambda x: x["number"]):
                print("  digits", row, digits(x), file=sys.stderr)
        good &= ok
    print("PRACTICE PASSED" if good else "PRACTICE FAILED")
    sys.exit(not good)

value = {}
for row in ROWS:
    # Every machine's numbers in their order, cut into a first and a second half; the halves of all machines together.
    halves, everything = ([], []), []
    for folder in sys.argv[1:]:
        for f in sorted(glob.glob(f"{folder}/**/{row}-[0-9]*.jsonl", recursive=True)):
            r = sorted(map(json.loads, open(f)), key=lambda x: x["number"])
            halves[0].extend(r[: len(r) // 2]), halves[1].extend(r[len(r) // 2:]), everything.extend(r)
    assert len({r["number"] for r in everything}) == len(everything), "a table number was played twice"
    get = lambda r: r["arms"][0]["ways"][2] / r["hands"]
    value[row] = [mean([get(r) for r in x]) for x in (everything, *halves)]
    a = [r["arms"][0] for r in everything]
    chips, gap = mean([x["chips"] / 20 for x in a]), mean([(x["ways"][2] - x["chips"]) / 20 for x in a])
    odd = sum(x["odd"] for x in a)
    streets = ", ".join("{} {:+.2f} ± {:.2f}".format(s, *mean([x["streets"][k] / 20 for x in a])) for k, s in enumerate(["preflop", "flop", "turn", "river"]))
    print("{}: {:,} hands, {:+.2f} ± {:.2f}   (first half {:+.2f} ± {:.2f}, second half {:+.2f} ± {:.2f})".format(row, len(a) * 20, *value[row][0], *value[row][1], *value[row][2]))
    print(f"   {streets}")
    print(f"   plain chips {chips[0]:+.2f} ± {chips[1]:.2f}, {gap[0] / gap[1]:+.1f} errors away; odd {odd}" + ("" if odd == 0 and abs(gap[0]) <= 3 * gap[1] else "   LOOK AT THE INSTRUMENT FIRST"))
print("\nTHE READING RULE: D minus the yardstick, half of (what D wins alone among five yardsticks minus what one yardstick wins among five D)")
for k, name in enumerate(["all hands", "first halves", "second halves"]):
    (a, ea), (b, eb) = value["d-among-yards"][k], value["yard-among-d"][k]
    m, e = (a - b) / 2, math.hypot(ea, eb) / 2
    print(f"  {name:14} {m:+6.2f} ± {e:4.2f}   z {m / e:+4.1f}   two errors to either side {m - 2 * e:+.2f} to {m + 2 * e:+.2f}" + (f"   {word(m, e)}" if k == 0 else "   shown, no rule"))
