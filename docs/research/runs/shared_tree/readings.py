"""Reads readings.sh: the same files with other readings of foreign bets, on the same cards (DECIDE.md, "Which reading of foreign bets decides what").
  readings.py long OUT OUT ...      out folders of the main test
  readings.py quick OUT OUT ...     out folders of the quick test
Run decide.py read or six.py read first: they decide, and this only stands beside them. Every figure is bb/100 on the same cards, ± one error.
The same file read twice has the same training, so its luck (0.2 a pair) is left out there, and kept between two files."""
import csv, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read as R

SAME = "  (one file, two readings)"


def attacker(out, who, x, y):
    """As read.py's, on the deals that both have: the readings of small bets play the first deals only."""
    paths = [f"{out}/{who}-{a}.csv" for a in (x, y)]
    if not all(map(os.path.exists, paths)): return None
    a, b = ({int(r["deal"]): float(r["a6"]) for r in csv.DictReader(open(p))} for p in paths); both = sorted(a.keys() & b.keys()); assert len(both) == min(len(a), len(b))
    return R.mean([(a[k] - b[k]) / 6 for k in both])


def over(pairs, one_file):
    if None in pairs: return None
    if not one_file: return R.over(pairs)
    if len(pairs) == 1: return pairs[0]
    m, apart = R.mean([p[0] for p in pairs]); return [m, max(apart, math.sqrt(sum(p[1] ** 2 for p in pairs)) / len(pairs))]


def main(how, outs):
    if how == "long":
        import decide as T
        T.attacker = attacker; against, few = T.against, "after "
        pairs = [("six-nearest", "wide"), ("six-nearest", "six"), ("six-small", "six"), ("wide-small", "wide"), ("six-small", "wide-small")]
    else:
        import six as T
        def rows(out, table):
            got = {}
            for group in ("first", "six", "nearest"):
                path = f"{out}/{table}-{group}.jsonl"
                for line in open(path) if os.path.exists(path) else ():
                    r = R.json.loads(line); assert r["illegal"] == 0, (path, r["arm"], "an illegal move"); got[r["arm"]] = r
            return got
        R.rows, R.attacker = rows, attacker; against, few = R.against, "    one among"
        pairs = [("six-nearest", "six"), ("six-nearest", "five"), ("six-nearest", "rich"), ("six-nearest", "mwi")]
    one = lambda p: p[0].split("-")[0] == p[1].split("-")[0]
    each = [{p: against(o, *p) for p in pairs} for o in outs]; d = {p: {k: over([e[p][k] for e in each], one(p)) for k in each[0][pairs[0]] if not k.startswith(few)} for p in pairs}
    print(f"{len(outs)} machines\n"); R.table({f"{a} minus {b}{SAME if one((a, b)) else ''}": d[a, b] for a, b in pairs}, [f"{a} minus {b}{SAME if one((a, b)) else ''}" for a, b in pairs])
    if how == "long":
        r = T.rule(d["six-nearest", "wide"]); print("\nThe four points for six-nearest minus wide. They count only if six itself fails point 2 or 3 and no other:")
        for k, v in r.items(): print(f"  {k}: {'not played' if v is None else 'yes' if v else 'NO'}")
        if len(outs) < 3 or None in r.values(): print("  (the rule needs three complete machines)")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
