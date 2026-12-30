"""After the reading, decides nothing: the weak tables by plain chips alone, and where ruler and chips part. python3 chips.py ROWS"""
import sys
from second import *
_, rows, _, _ = load(sys.argv[1]); R = Rows(rows); K = ["formula", "amateur", "learned"]
for i, a in enumerate("AB"):
    chips = {(k, t): fig(R.of(f"{k}-{t}", lambda x: x[i]["chips"])) for k in K for t in "12"}
    print(f"{a} by chips: " + ", ".join(f"{k} {show(mean([chips[k, '1'], chips[k, '2']]))}" for k in K) + "; all three: " + ", ".join(f"test {t} {show(f)} ({z(f):.1f})" for t in "12" for f in [mean(chips[k, t] for k in K)]) + f", both {show(mean(chips.values()))}")
    gaps = {(k, t): R.gap(f"{k}-{t}", [i], "own") for k in K for t in "12"}
    print(f"{a}, ruler less chips: " + ", ".join(f"{k}-{t} {show(g)} ({z(g):.1f})" for (k, t), g in gaps.items()))
both = mean(fig(R.of(f"{k}-{t}", lambda x: x[0]["ways"][1] - x[0]["chips"] - x[1]["ways"][1] + x[1]["chips"])) for k in K for t in "12")
print("A's gap less B's:", show(both))
for name, i in (("A", 0), ("B", 1)):
    for p in ("tiny",): f = R.way(p, i, "own"); print(f"{name} at tiny: {show(f)} ({z(f):.1f} errors), chips {show(fig(R.of(p, lambda x: x[i]['chips'])))}")
for p in ("fcpa6", "wide-t", "fcpa6-long"): print(p, "alike to the last digit:", all(quiet(r["arms"][0]) == quiet(r["arms"][1]) == quiet(r["arms"][2]) for r in rows[p].values()))
for k in K + ["big-tree", "small", "second", "bot"]: print(k, "moves that differ in 100 hands, A and B:", *(f"{100 * sum(r['arms'][i]['forks'] for t in '12' for r in rows[f'{k}-{t}'].values()) / sum(r['hands'] for t in '12' for r in rows[f'{k}-{t}'].values()):.1f}" for i in (0, 1)))
