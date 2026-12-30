"""What more bet sizes are worth on paper (README.md, "The plan of the paper"): python3 paper.py ROWS.jsonl [...]

ROWS are what `more_sizes` wrote, one file a street or several. Everything is in bb/100 for our bot, plus or minus one standard error over the spots.
"""
import json
import math
import sys


def load(path):
    head, *rows = [json.loads(line) for line in open(path)]
    failed = [r for r in rows if "failed" in r]
    return head, [r for r in rows if "failed" not in r], failed


def total(rows, k, hands):
    """The gain of set `k` over all the spots that these stand for, for 100 hands. Each spot was drawn by itself, with the chance 1 / times."""
    gains = [(r["more"][k][0] - r["today"][0]) * r["times"] for r in rows]
    return 100 * sum(gains) / hands, 100 * math.sqrt(sum(g * g for g in gains)) / hands


def main(paths):
    runs = [load(p) for p in paths]
    names = runs[0][0]["sets"]
    assert all(h["sets"] == names for h, _, _ in runs), "the same sets in every file"
    parts = []
    for street, word in enumerate(["turns", "rivers"]):
        for h, rows, failed in runs:
            mine = [r for r in rows if r["street"] == street]
            if mine:
                parts += [(f"{word}, first to act", h, [r for r in mine if not r["in_position"]]), (f"{word}, last to act", h, [r for r in mine if r["in_position"]])]
                print(f"{word}: {h[word] / h['hands'] * 100:.1f} in 100 hands, {len(mine)} solved, {len(failed)} failed; the middle is known to about "
                      f"{sum(r['today'][1] for r in mine) / sum(r['pot'] for r in mine) * 100:.3f}% of the pot; slowest {max(x[4] for r in mine for x in [r['today'], *r['more']]):.0f} s")
    width = max(12, *(len(n) for n in names))
    print("\n" + " " * width + "".join(f"{p[0]:>24}" for p in parts) + f"{'in all':>18}")
    for k, name in enumerate(names):
        got = [total(rows, k, h["hands"]) for _, h, rows in parts]
        everything = sum(g[0] for g in got), math.sqrt(sum(g[1] ** 2 for g in got))
        print(f"{name:{width}}" + "".join(f"{g:+17.3f} ± {e:.3f}" for g, e in got) + f"{everything[0]:+11.3f} ± {everything[1]:.3f}")


if __name__ == "__main__":
    main(sys.argv[1:])
