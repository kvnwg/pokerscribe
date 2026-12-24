"""Repair 2's reading (PLAN.md, step 6.2). `python3 repairs_read.py FOLDER blind|grow 1|2` puts the runs of repairs.sh side by side: every
share against bar B, and against the others on the same hands. Bits over a blind guess, ± one standard error."""
import json
import math
import pathlib
import sys

STREETS = ("flop", "turn", "river")
COPIES, KEPT = "copies", 0.8


def ratio(values, looks):
    """Mean a look and its standard error, the hand as the unit."""
    n, total = len(values), sum(looks)
    m = sum(values) / total
    return m, math.sqrt(sum((v - m * k) ** 2 for v, k in zip(values, looks)) * n / max(n - 1, 1)) / total


def load(folder, part, i):
    runs = {}
    for p in sorted(pathlib.Path(folder).glob(f"{part}-*-{i}.json")):
        runs[p.name[len(part) + 1:-len(f"-{i}.json")]] = {t["table"]: t for t in json.loads(p.read_text())["b"]}
    looks = [{t: x["hand_looks"] for t, x in r.items()} for r in runs.values()]
    if any(l != looks[0] for l in looks):
        raise ValueError("the runs didn't look at the same hands")
    return runs


def table(run, name, reader=1):
    """The three streets' (mean, error) of the plain file (0) or the searcher (1)."""
    t = run[name]
    return [ratio(t["readers"][reader]["hands"][s], t["hand_looks"][s]) for s in range(3)]


def average(run, other=None):
    """The mean over the seven tables and the three streets, less `other`'s on the same hands. The streets of a table share their
    hands, so their errors are added up as if they moved together; the tables are independent."""
    means, square = [], 0.0
    for name in (t for t in run if t != COPIES):
        t, errors = run[name], []
        for s in range(3):
            v = t["readers"][1]["hands"][s]
            if other is not None:
                v = [a - b for a, b in zip(v, other[name]["readers"][1]["hands"][s])]
            m, e = ratio(v, t["hand_looks"][s])
            means.append(m)
            errors.append(e)
        square += (sum(errors) / 3) ** 2
    n = len(means) / 3
    return sum(means) / len(means), math.sqrt(square) / n


def bar(run):
    """(not clearly worse than blind everywhere, enough kept among copies), and what fails."""
    failed = [f"{t} {STREETS[s]}" for t in run for s, (m, e) in enumerate(table(run, t)) if m + 2 * e < 0]
    kept = [m / p for (m, _), (p, _) in zip(table(run, COPIES), table(run, COPIES, 0))]
    return not failed, all(k >= KEPT for k in kept), failed, kept


def chosen(runs):
    """PLAN.md's rule for the fixed shares: the smallest one after which no bigger one is better by 2 errors, among those that keep 80%
    among copies."""
    ok = sorted((float(s), s) for s, r in runs.items() if s != "0" and bar(r)[1])
    for k, (_, s) in enumerate(ok):
        better = (average(runs[b], runs[s]) for _, b in ok[k + 1:])
        if not any(m > 0 and m >= 2 * e for m, e in better):
            return s
    return None


def main(folder, part, i):
    runs = load(folder, part, i)
    show = lambda me: "%+.2f ± %.2f" % me
    order = sorted(runs, key=lambda s: (s != "0", s))
    print("| Table | " + " | ".join(["the plain file"] + [("no share" if s == "0" else s) for s in order]) + " |\n|" + " --- |" * (len(order) + 2))
    first = runs[order[0]]
    for t in first:
        for s in range(3):
            cells = [show(table(first, t, 0)[s])] + [show(table(runs[o], t)[s]) for o in order]
            print(f"| {t}, {STREETS[s]} | " + " | ".join(cells) + " |")
    print("| **The seven tables** | | " + " | ".join(show(average(runs[o])) for o in order) + " |")
    if "0" in runs:
        print("| Gained over no share | | " + " | ".join("" if o == "0" else show(average(runs[o], runs["0"])) for o in order) + " |")
    print()
    for o in order:
        fine, kept, failed, shares = bar(runs[o])
        print(f"- {o}: {'passes bar B' if fine and kept else 'fails bar B'}. Kept among copies: {', '.join(f'{100 * k:.0f}%' for k in shares)}."
              + (f" Clearly worse than blind: {', '.join(failed)}." if failed else ""))
    if part == "blind":
        print(f"\nThe rule's choice among the shares: {chosen(runs)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
