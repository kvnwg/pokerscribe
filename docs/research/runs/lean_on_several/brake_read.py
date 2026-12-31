"""Reads the rows of BRAKE.md by its rule: brake_read.py DIR [noise]. `noise` prints only errors and seconds, never a mean, so that the size can be checked before the end."""
import glob, json, math, os, sys

TABLES = ["outside", "second", "small"]
WAYS = ["plain file", "today", "today, told", "a", "b", "c", "d"]      # as brake.sh names them: the first three are `truth attack`'s own
A = 3


def load(folder, table):
    """All rivers of one table, one list for each hand, and the number of hands."""
    hands, failed, seconds, seen, by = 0, 0, 0.0, set(), {}
    for f in sorted(glob.glob(os.path.join(folder, table + "-*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            assert r["number"] not in seen, (table, r["number"], "twice")
            seen.add(r["number"])
            hands, failed, seconds = hands + r["hands"], failed + r["failed"], seconds + r["seconds"]
            for x in r["rivers"]:
                assert len(x["values"]) == len(x["attack"]) == len(WAYS), (f, len(x["values"]))
                by.setdefault((r["number"], x["deal"]), []).append(x)
    return hands, failed, seconds, by


def figure(hands, by, of):
    """bb/100 with one standard error. A hand without a river counts as 0."""
    xs = [sum(of(x) for x in rivers) for rivers in by.values()]
    m = sum(xs) / hands
    return 100 * m, 100 * math.sqrt(max(0.0, sum(x * x for x in xs) - hands * m * m)) / hands


def won(way):
    return lambda x: x["values"][way] / 100


def enemy(way):
    return lambda x: x["attack"][way][0] / 100


def less(f, g):
    return lambda x: f(x) - g(x)


def alike(cells):
    return sum(m for m, _ in cells) / len(cells), math.sqrt(sum(e * e for _, e in cells)) / len(cells)


def answer(e_all, w_all, w_each):
    """The rule of BRAKE.md, line by line."""
    (E, eE), (W, eW) = e_all, w_all
    if W + 2 * eW < -0.3:
        return "NO: we lose to those who really sit there"
    if E > -2:
        return "NO: the enemy wins hardly less"
    if E <= -5 and E <= -3 * eE and W - 2 * eW > -0.3 and all(w + 2 * e >= -0.5 for w, e in w_each):
        return "YES"
    return "BETWEEN: 40,000 fresh hands a table more"


def main(folder, noise=False):
    data = {t: load(folder, t) for t in TABLES}
    data = {t: d for t, d in data.items() if d[0]}
    for t, (hands, failed, seconds, by) in data.items():
        print(f"{t}: {hands} hands, {sum(map(len, by.values()))} rivers, {failed} not worked out, {seconds / hands:.2f} s a hand")
    if noise:
        for w in range(A + 1, len(WAYS)):
            for what, of in (("enemy", enemy), ("we win", won)):
                cells = [figure(d[0], d[3], less(of(w), of(A))) for d in data.values()]
                print(f"  {WAYS[w]} less a, {what}: error {alike(cells)[1]:.2f} together, " + ", ".join(f"{e:.2f} at {t}" for t, (_, e) in zip(data, cells)))
        return
    for what, of in (("What the enemy who knows everything wins from us", enemy), ("What we win from who really sits there", won)):
        print(f"\n{what}, bb/100: today all of it, the others less today")
        print("way         | " + " | ".join(f"{t:>14s}" for t in data) + " | all alike")
        for w in range(len(WAYS)):
            cells = [figure(d[0], d[3], of(w) if w == 1 else less(of(w), of(1))) for d in data.values()]
            print(f"{WAYS[w]:11s} | " + " | ".join(f"{m:+7.2f} ± {e:4.2f}" for m, e in cells) + " | {:+7.2f} ± {:.2f}".format(*alike(cells)))
    print("\nBy the rule, less way a:")
    for w in range(A + 1, len(WAYS)):
        es = [figure(d[0], d[3], less(enemy(w), enemy(A))) for d in data.values()]
        ws = [figure(d[0], d[3], less(won(w), won(A))) for d in data.values()]
        words = answer(alike(es), alike(ws), ws) if len(data) == len(TABLES) else "not all tables are there"
        print(f"  {WAYS[w]}: E {{:+.2f}} ± {{:.2f}}, W {{:+.2f}} ± {{:.2f}} ({', '.join(f'{m:+.2f} ± {e:.2f}' for m, e in ws)}): {words}".format(*alike(es), *alike(ws)))


if __name__ == "__main__":
    main(sys.argv[1], "noise" in sys.argv[2:])
