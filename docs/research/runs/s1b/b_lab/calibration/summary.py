"""One line per kind of decision (street and pot type) for each calibration report given."""
import json
import sys

for path in sys.argv[1:]:
    r = json.load(open(path))
    print(f"== {path}: {r['run']['agent'].split('?', 1)[-1]}")
    g = r["groups"]
    for k in sorted(g):
        if k == "all" or "/pot:" in k:
            x = g[k]
            print(f"  {k:32s} n {x['n']:4d}  mean {x['mean_ms']:8.1f}  median {x['median_ms']:8.1f}  "
                  f"p95 {x['p95_ms']:8.1f}  max {x['max_ms']:8.1f}  fallbacks {x['fallbacks']}")
    for label, c in (r.get("seats") or {}).items():
        d = max(c["decisions"], 1)
        print(f"  counts: decisions {c['decisions']} searched {c['searched']} multiway {c['multiway']} "
              f"solves {c['solves']} fallback {c['fallback']} unsolved {c['unsolved']} pruned {c['pruned']} "
              f"unmet {c['unmet']} past_leaf {c['past_leaf']} ({c['past_leaf'] / d:.1%}) "
              f"work_capped {c['work_capped']} clock_stopped {c['clock_stopped']}")

# Solving decisions (over 50 ms; a cached solve answers in milliseconds), by kind.
import statistics

for path in sys.argv[1:]:
    ms_path = path[:-5] + ".ms.json"
    rows = json.load(open(ms_path))
    kinds = {}
    for r in rows:
        kind = f"{r['street']}/{'multiway' if r['players_in'] > 2 else 'two-player'}"
        kinds.setdefault(kind, []).append(r["ms"])
    print(f"-- solving decisions (>50 ms) in {ms_path}")
    for k in sorted(kinds):
        t = sorted(kinds[k])
        s = [x for x in t if x > 50]
        if s:
            print(f"  {k:22s} decisions {len(t):4d}  solving {len(s):4d}  median {statistics.median(s):8.1f} ms  "
                  f"mean {statistics.mean(s):8.1f}  max {s[-1]:8.1f}  all-decisions mean {statistics.mean(t):8.1f}")
        else:
            print(f"  {k:22s} decisions {len(t):4d}  solving 0")
