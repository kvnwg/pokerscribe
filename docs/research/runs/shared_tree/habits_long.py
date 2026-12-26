"""Reads habits_long.sh, DECIDE.md's point 5: habits_long.py ROWS [ROWS ...], one folder with five.jsonl, mwi.jsonl (and wide.jsonl) for each machine.
What the habit wins more than the file would in the same seat, bb/100, ± one error; `five` less today's tree by table number on the same cards. Over the machines as everywhere here."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read import mean, over, show

HABITS = ["re-raises to 5 times", "that, and opens to 6 blinds"]; ALL = 2      # `ways` of forks.rs: cards as dealt, own hand averaged, all hands averaged


def rows(folder, tree):
    path = f"{folder}/{tree}.jsonl"
    return {r["number"]: r for r in map(json.loads, open(path))} if os.path.exists(path) else None


def wins(r, a):
    assert not r["arms"][a].get("odd"), "an odd hand"; return r["arms"][a]["ways"][ALL] / r["hands"]


def main(folders):
    print(f"{len(folders)} machines\n\n| The habit | Among five of `five` | of today's tree | of `wide` (shown) | **`five` less today's** | Machine by machine |\n| --- | --- | --- | --- | --- | --- |"); held = []
    for a, name in enumerate(HABITS):
        each = {t: [rows(f, t) for f in folders] for t in ("five", "mwi", "wide")}
        one = {t: over([mean([wins(r, a) for r in d.values()]) for d in v]) if None not in v else None for t, v in each.items()}
        gaps = []
        for x, y in zip(each["five"], each["mwi"]): assert x.keys() == y.keys(); gaps.append(mean([wins(x[n], a) - wins(y[n], a) for n in x]))
        d = over(gaps); held.append(d[0] <= -2.5 * d[1])
        print(f"| {name} | {show(one['five'])} | {show(one['mwi'])} | {show(one['wide'])} | **{show(d)}** | " + ", ".join(map(show, gaps)) + " |")
    print("\nPOINT 5 (each habit wins less from `five` by 2.5 errors): " + ("no answer, it needs three machines" if len(folders) < 3 else "HOLDS" if all(held) else "FAILS, so `wide`"))


main(sys.argv[1:])
