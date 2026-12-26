"""Opens the rows of ../PLAN.md: python3 read.py FOLDER [FOLDER ...]   (every folder with ROW-FIRST-COUNT.jsonl files, unpacked)

Written before the first counted hand. bb/100 with one standard error; the unit is a table number of 20 hands. Prints every row, then the lines
of the reading rule in their order. "Clearly" is 2.8 errors."""

import glob
import json
import math
import sys

ARMS = {"outside": ["full", "yard", "yard, small pots"], "among-yards": ["full"], "among-ours": ["yard"], "ten": ["yard", "yard x10"]}
ARMS.update({k: ["full", "yard"] for k in ("formula", "amateur", "learned")})
CLEAR = 2.8


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def tell(name, m, e):
    word = ("ahead" if m > 0 else "behind") if abs(m) >= CLEAR * e else f"not told apart, {m - 2 * e:+.2f} to {m + 2 * e:+.2f}"
    print(f"  {name:58} {m:+7.2f} ± {e:5.2f}   z {m / e:+5.1f}   {word}")


rows = {}
for folder in sys.argv[1:]:
    for f in sorted(glob.glob(f"{folder}/**/*.jsonl", recursive=True)):
        name = f.split("/")[-1].rsplit("-", 2)[0]
        for r in map(json.loads, open(f)):
            assert r["hands"] == 20 and r["number"] not in rows.setdefault(name, {}), f"{f}: number {r['number']}"
            rows[name][r["number"]] = r

value, forks = {}, lambda a: lambda r: r["arms"][a]["ways"][2] / r["hands"]
for name, arms in ARMS.items():
    if name not in rows:
        continue
    r = [rows[name][n] for n in sorted(rows[name])]
    print(f"{name}: {len(r) * 20:,} hands")
    for a, arm in enumerate(arms):
        value[name, arm] = mean([forks(a)(x) for x in r])
        tell(f"{arm} minus the file", *value[name, arm])
        chips, gap = mean([x["arms"][a]["chips"] / 20 for x in r]), mean([forks(a)(x) - x["arms"][a]["chips"] / 20 for x in r])
        streets = ", ".join(f"{s} {mean([x['arms'][a]['streets'][k] / 20 for x in r])[0]:+.2f}" for k, s in enumerate(["preflop", "flop", "turn", "river"]))
        odd, think = sum(x["arms"][a]["odd"] for x in r), sum(x["arms"][a]["thinking"] for x in r) / len(r) / 20
        flag = "" if odd == 0 and abs(gap[0]) <= 3 * gap[1] else "   LOOK AT THE INSTRUMENT FIRST"
        print(f"      plain chips {chips[0]:+.2f} ± {chips[1]:.2f}, {gap[0] / gap[1] if gap[1] else 0:+.1f} errors away; odd {odd}; {streets}; {think:.1f} s a hand{flag}")
    for a in range(len(arms)):
        for b in range(a):
            value[name, arms[b], arms[a]] = mean([forks(b)(x) - forks(a)(x) for x in r])
            tell(f"{arms[b]} minus {arms[a]}", *value[name, arms[b], arms[a]])

print("\nTHE READING RULE")
if ("outside", "full", "yard") in value:
    tell("1. strong strangers: full minus yard", *value["outside", "full", "yard"])
if ("among-yards", "full") in value and ("among-ours", "yard") in value:
    (a, ea), (b, eb) = value["among-yards", "full"], value["among-ours", "yard"]
    tell("2. face to face: half of (full's win minus yard's win)", (a - b) / 2, math.hypot(ea, eb) / 2)
weak = [value[k, "full", "yard"] for k in ("formula", "amateur", "learned") if (k, "full", "yard") in value]
if weak:
    tell(f"3. weak tables, the mean of {len(weak)} kinds: full minus yard", sum(m for m, _ in weak) / len(weak), math.hypot(*(e for _, e in weak)) / len(weak))
if ("outside", "yard", "yard, small pots") in value:
    tell("5. big pots: yard minus yard, small pots", *value["outside", "yard", "yard, small pots"])
if ("ten", "yard", "yard x10") in value:
    m, e = value["ten", "yard", "yard x10"]
    tell("6. the clock: yard x10 minus yard", -m, e)
