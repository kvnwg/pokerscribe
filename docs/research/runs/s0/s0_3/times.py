"""Seconds and iterations only, never a loss: the timing pilot's read (PREREG.md, section 9).

    python3 times.py RESULTS.jsonl[,...]

Prints each spot's stratum, hands, the reference's iterations and seconds, each student's
seconds, the total; then the mean total seconds by stratum. No figure of an error is printed.
"""
import json
import sys
from collections import defaultdict


def main(paths):
    by = defaultdict(list)
    for path in paths.split(","):
        for line in open(path):
            if not line.strip():
                continue
            e = json.loads(line)
            s = e["attributes"]["stratum"]
            parts = {
                "bucket": (e.get("bucket") or {}).get("seconds"),
                "menu": (e.get("menu") or {}).get("seconds"),
                "translation": sum(n["student"]["seconds"] for n in (e.get("translation") or {}).get("neighbors", [])) or None,
            }
            print(f"{s:16s} {e['solver']:8s} hands {e['hands']:5d} {str(e['others']):14s} "
                  f"ref {e['reference_iterations']:>10d} it {e['reference_seconds']:8.1f} s  "
                  + "  ".join(f"{k} {v:7.1f} s" for k, v in parts.items() if v is not None)
                  + f"  total {e['seconds']:8.1f} s")
            by[s].append(e["seconds"])
    print()
    for s in sorted(by):
        v = by[s]
        print(f"{s:16s} {len(v):3d} spots  mean {sum(v) / len(v):8.1f} s  max {max(v):8.1f} s")


if __name__ == "__main__":
    main(sys.argv[1])
