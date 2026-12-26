#!/usr/bin/env python3
"""Prints the review's rows (`review_exact`, `review_money`): python3 read.py FILE.jsonl ... Every file is a table of its own; ± is
one standard error over the flops, and beside a way stands its difference to `--against WAY` on the same flops."""
import json, math, sys

def ms(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / max(len(x) - 1, 1) / len(x))

args = sys.argv[1:]
base = args.pop(args.index("--against") + 1) if "--against" in args else None
for p in [a for a in args if a != "--against"]:
    rows = [json.loads(l) for l in open(p)]
    print(f"\n{p}: {len(rows)} flops, pots {sorted(r['pot'] for r in rows)}")
    if "file_chips" in rows[0]:
        for k in ("value_error", "depth_off_by"):
            print(f"  {k} {ms([r[k] for r in rows])[0]:.2f} ± {ms([r[k] for r in rows])[1]:.2f}")
        for k in ("exploitable", "other_wins"):
            a, b = ([r[w][k] for r in rows] for w in ("file_chips", "real_chips"))
            print(f"  {k}: file's chips {ms(a)[0]:.2f}, real chips {ms(b)[0]:.2f}, minus {ms([x - y for x, y in zip(a, b)])[0]:+.2f} ± {ms([x - y for x, y in zip(a, b)])[1]:.2f}")
        for lo, hi in ((0, .25), (.25, .5), (.5, 99)):
            some = [r for r in rows if lo <= r["depth_off_by"] < hi]
            if some:
                d = ms([r["file_chips"]["exploitable"] - r["real_chips"]["exploitable"] for r in some])
                print(f"  depth off by {lo:.0%} to {hi:.0%}: {len(some)} flops, value error {ms([r['value_error'] for r in some])[0]:.2f}, minus {d[0]:+.2f} ± {d[1]:.2f}")
        continue
    ways = list(rows[0]["ways"])
    for w in ways:
        out = f"  {w:22}"
        for k in rows[0]["ways"][w]:
            v = [r["ways"][w][k] for r in rows]
            if isinstance(v[0], list):
                v = [sum(x) / 2 for x in v]
            m, e = ms(v)
            out += f" {k} {m:.2f} ± {e:.2f}"
            if base and w != base and k in rows[0]["ways"].get(base, {}) and k in ("exploitable", "gives_up", "other_wins"):
                b = [r["ways"][base][k] for r in rows]
                b = [sum(x) / 2 for x in b] if isinstance(b[0], list) else b
                m, e = ms([x - y for x, y in zip(v, b)])
                out += f" ({m:+.2f} ± {e:.2f})"
        print(out)
