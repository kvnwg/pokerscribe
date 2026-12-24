"""python3 -I read_duel.py FILE... : `vec_lab duel` lines pooled. x: X alone among five Y, y: Y alone among five X, d: half the difference
(what X is worth more than Y), in bb/100 with one standard error. Shards are kept apart by seed and first deal and never counted twice."""
import collections, json, math, os, sys

got = collections.defaultdict(dict)
for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        got[os.path.basename(r["x"])[:-4], os.path.basename(r["y"])[:-4]][r["seed"], r["from"]] = r
for (x, y), shards in got.items():
    n = sum(r["deals"] for r in shards.values())
    out = []
    for k in range(3):
        s, q = (sum(r["sums"][k][i] for r in shards.values()) for i in (0, 1))
        m = s / n
        out.append((100 * m, 100 * math.sqrt(max(q / n - m * m, 0) / n)))
    (a, ae), (b, be), (d, de) = out
    print(f"{x} - {y}: d {d:+.3f} ± {de:.3f} (z {d / de:+.1f}); alone {a:+.2f} ± {ae:.2f}, the other alone {b:+.2f} ± {be:.2f}; {n:,} deals, {sum(r['cpu'] for r in shards.values()):.0f} s of processor")
