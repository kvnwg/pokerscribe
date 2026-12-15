"""R+'s first parting bets after the flop at one table, as a spots file that spots.py --from can
reread with any strategy (DIAGNOSIS.md, section 2, "The lab stand-in").

    python -I docs/research/runs/s1b/r0_search/diagnosis/bet_spots.py RESULTS REC TABLE OUT.json [--per-group 200]

Hands with a single surviving line (after analyze.py's label reconciliation) whose first parting
decision is after the flop and where R+ bets or raises while B0 checks or calls, grouped by the
hand's strength there (weak: a weaker pair, a draw or nothing; strong: top pair or better) and
the players still in. The first --per-group hands of each group, in hand order.
"""
import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as an  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("rec")
    ap.add_argument("table")
    ap.add_argument("out")
    ap.add_argument("--per-group", type=int, default=200)
    a = ap.parse_args()
    rows = an.load(a.rec, a.table)
    an.reconcile(rows, an.t_labels(a.results, a.table))
    groups = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["k"]):
        if not r["diverged"] or len(r["lines"]) != 1 or r["lines"][0].get("b0"):
            continue
        m = r["lines"][0]
        g = an.action_group(r, m)
        if not g.startswith("after the flop: R+ bets"):
            continue
        weak = "weak" in g
        label = f"R+ bets after the flop where B0 checks or calls | {'weak hand' if weak else 'strong hand'} | {an.players(r, m)}"
        if len(groups[label]) < a.per_group:
            groups[label].append({"k": r["k"], "pos": r["pos"], "cards": r["cards"], "base": r["base"],
                                  "other": r["other"], "resampled": r["resampled"],
                                  "spots": [{"decision": m["split"], "moves": m["moves"], "node": None,
                                             "menu": [], "same_as_b0": False, "abstract_line": [],
                                             "real_log": []}]})
    out = [{"table": a.table, "label": label, "count": len(found), "cls": None, "found": found}
           for label, found in sorted(groups.items())]
    json.dump(out, open(a.out, "w"), separators=(",", ":"))
    print({label: len(found) for label, found in groups.items()})


if __name__ == "__main__":
    main()
