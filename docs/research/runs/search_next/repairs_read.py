"""The readings of repairs 1 and 2 (PLAN.md, step 6.2). `python3 repairs_read.py FOLDER river|blind|grow 1|2` puts the runs of repairs.sh
side by side, paired on the same spots or hands. ± is one standard error. `river`: what the played move gives up, in % of the pot and
in big blinds. `blind`, `grow`: every share against bar B, in bits over a blind guess."""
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


def spots(folder, i):
    """The page's file has losses in chips. Here: {iterations: {spot: (the file's loss, the searcher's, in shares of the pot; the pot in big blinds; seconds a solve)}}"""
    runs = {}
    for p in sorted(pathlib.Path(folder).glob(f"river-*-{i}.json")):
        kind, = json.loads(p.read_text())["a_spots"]
        mean = lambda x: sum(x) / len(x)
        runs[int(p.name.split("-")[1])] = {(s["table"], s["deal"]): (mean(s["file"]) / s["pot"], mean(s["searcher"]) / s["pot"], s["pot"] / 100,
                                                                  mean(s["seconds"]))
                                           for s in kind["spots"]}
    if any(r.keys() != next(iter(runs.values())).keys() for r in runs.values()):
        raise ValueError("the runs didn't score the same spots")
    return dict(sorted(runs.items()))


def enough(runs, least=0.1):
    """PLAN.md's rule: doubling stops paying when it gains under `least` big blinds a round. The number of iterations before that."""
    order = list(runs)
    for a, b in zip(order, order[1:]):
        if ratio([(x[1] - y[1]) * x[2] for x, y in zip(runs[a].values(), runs[b].values())], [1] * len(runs[a]))[0] < least:
            return a
    return order[-1]


def river(folder, i):
    runs = spots(folder, i)
    one = [1] * len(next(iter(runs.values())))
    pot = lambda r, k: "%.1f ± %.1f" % tuple(100 * x for x in ratio([v[k] for v in r.values()], one))
    big = lambda d: "%+.2f ± %.2f" % ratio(d, one)
    print("| Iterations | The file, % of the pot | The searcher | Less than the file | Bar A | In big blinds | Gained by the step, big blinds | Seconds a solve |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    before = None
    for n, r in runs.items():
        gain, error = ratio([v[0] - v[1] for v in r.values()], one)
        fine = gain >= 2 * error and ratio([v[1] for v in r.values()], one)[0] <= 0.05
        step = "" if before is None else big([(a[1] - b[1]) * a[2] for a, b in zip(before.values(), r.values())])
        print(f"| {n:,} | {pot(r, 0)} | {pot(r, 1)} | {100 * gain:+.1f} ± {100 * error:.1f} | {'passes' if fine else 'fails'} | "
              f"{big([v[1] * v[2] for v in r.values()])} | {step} | {sum(v[3] for v in r.values()) / len(one):.2f} |")
        before = r
    first = next(iter(runs.values()))
    for n, r in list(runs.items())[1:]:
        g = ratio([a[1] - b[1] for a, b in zip(first.values(), r.values())], one)
        print(f"{'' if n != list(runs)[1] else chr(10)}- {n:,} against {next(iter(runs)):,}: gives up {100 * g[0]:.1f} ± {100 * g[1]:.1f} % of the pot less"
              f" ({g[0] / g[1]:.1f} errors)")
    print(f"\nThe rule's choice: {enough(runs):,}")


def main(folder, part, i):
    if part == "river":
        return river(folder, i)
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
