"""Reads the rows of BRAKE.md by its rule: brake_read.py DIR [noise]. `noise` prints only errors and seconds, never a mean, so that the size can be checked before the end.

brake_read.py DIR inside [noise] does the same for INSIDE.md. brake_read.py DIR both DIR2 holds the ways of INSIDE.md (DIR2) against those of BRAKE.md (DIR) on the same rivers.
brake_read.py DIR thinks [noise] reads THINKING_STRANGER.md: one table, each way that leans less today's.
brake_read.py DIR more DIR2 [noise] reads MORE_LEAN.md: its rows (DIR) beside those of INSIDE.md (DIR2) on the same rivers."""
import glob, json, math, os, sys

TABLES = ["outside", "second", "small"]
WAYS = ["plain file", "today", "today, told", "a", "b", "c", "d"]      # as brake.sh names them: the first three are `truth attack`'s own
INSIDE = WAYS[:4] + ["g", "h", "i"]
MORE = WAYS[:3] + ["j", "k", "l"]
SHARES = {"j": 0.65, "k": 0.75, "l": 0.9}
A = 3
AGAINST = {"i": 1}      # way i doesn't lean: it is held against today's, all others against way a


def load(folder, table, ways=WAYS):
    """All rivers of one table, one list for each hand, and the number of hands."""
    hands, failed, seconds, seen, by = 0, 0, 0.0, set(), {}
    for f in sorted(glob.glob(os.path.join(folder, table + "-*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            assert r["number"] not in seen, (table, r["number"], "twice")
            seen.add(r["number"])
            hands, failed, seconds = hands + r["hands"], failed + r["failed"], seconds + r["seconds"]
            for x in r["rivers"]:
                assert len(x["values"]) == len(x["attack"]) == len(ways), (f, len(x["values"]))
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


def main(folder, noise=False, ways=WAYS):
    data = {t: load(folder, t, ways) for t in TABLES}
    data = {t: d for t, d in data.items() if d[0]}
    for t, (hands, failed, seconds, by) in data.items():
        print(f"{t}: {hands} hands, {sum(map(len, by.values()))} rivers, {failed} not worked out, {seconds / hands:.2f} s a hand")
    if noise:
        for w in range(A + 1, len(ways)):
            a = AGAINST.get(ways[w], A)
            for what, of in (("enemy", enemy), ("we win", won)):
                cells = [figure(d[0], d[3], less(of(w), of(a))) for d in data.values()]
                print(f"  {ways[w]} less {ways[a]}, {what}: error {alike(cells)[1]:.2f} together, " + ", ".join(f"{e:.2f} at {t}" for t, (_, e) in zip(data, cells)))
        return
    for what, of in (("What the enemy who knows everything wins from us", enemy), ("What we win from who really sits there", won)):
        print(f"\n{what}, bb/100: today all of it, the others less today")
        print("way         | " + " | ".join(f"{t:>14s}" for t in data) + " | all alike")
        for w in range(len(ways)):
            cells = [figure(d[0], d[3], of(w) if w == 1 else less(of(w), of(1))) for d in data.values()]
            print(f"{ways[w]:11s} | " + " | ".join(f"{m:+7.2f} ± {e:4.2f}" for m, e in cells) + " | {:+7.2f} ± {:.2f}".format(*alike(cells)))
    print("\nBy the rule:")
    for w in range(A + 1, len(ways)):
        a = AGAINST.get(ways[w], A)
        es = [figure(d[0], d[3], less(enemy(w), enemy(a))) for d in data.values()]
        ws = [figure(d[0], d[3], less(won(w), won(a))) for d in data.values()]
        words = answer(alike(es), alike(ws), ws) if len(data) == len(TABLES) else "not all tables are there"
        print(f"  {ways[w]} less {ways[a]}: E {{:+.2f}} ± {{:.2f}}, W {{:+.2f}} ± {{:.2f}} ({', '.join(f'{m:+.2f} ± {e:.2f}' for m, e in ws)}): {words}".format(*alike(es), *alike(ws)))


def both(folder, second):
    """Each way of INSIDE.md less each of BRAKE.md, each of them less way a of its own run, on the rivers that both runs have."""
    data = {t: (load(folder, t), load(second, t, INSIDE)) for t in TABLES}
    for w in (4, 5):
        for b in range(A + 1, len(WAYS)):
            cells = {enemy: [], won: []}
            for (hands, _, _, x), (also, _, _, y) in data.values():
                assert hands == also and x.keys() == y.keys(), "not the same rivers"
                pairs = {k: [(p, q) for p, q in zip(x[k], y[k])] for k in x}
                for of, list_ in cells.items():
                    list_.append(figure(hands, pairs, lambda r: of(w)(r[1]) - of(A)(r[1]) - of(b)(r[0]) + of(A)(r[0])))
            print(f"  {INSIDE[w]} less {WAYS[b]}: E {{:+.2f}} ± {{:.2f}}, W {{:+.2f}} ± {{:.2f}}".format(*alike(cells[enemy]), *alike(cells[won])))


def thinks(folder, noise):
    """The rule of THINKING_STRANGER.md: way a less today's at the table that thinks."""
    hands, failed, seconds, by = load(folder, "thinks", INSIDE)
    print(f"thinks: {hands} hands, {sum(map(len, by.values()))} rivers, {failed} not worked out, {seconds / hands:.2f} s a hand")
    for w in (A, 4, 5, 6):
        (W, e), (E, f) = figure(hands, by, less(won(w), won(1))), figure(hands, by, less(enemy(w), enemy(1)))
        print(f"  {INSIDE[w]} less today: " + (f"errors {e:.2f} and {f:.2f}" if noise else f"we win {W:+.2f} ± {e:.2f}, the enemy who knows everything {E:+.2f} ± {f:.2f}"))
        if w == A and not noise:
            print("  By the rule: " + ("YES, leaning beats a strong player who thinks" if W > 2 * e else "NO: only against bots that don't think") + ("" if hands == 20_000 else f", but {hands} hands aren't the plan's 20,000"))


def go_on(E, W, each):
    """The rule of MORE_LEAN.md for one share: E less today's, W less the form it would take the place of."""
    if W[0] <= 2.5 * W[1] or any(w + 2 * e < 0 for w, e in each):
        return "NO: it doesn't win more"
    if E[0] + 2 * E[1] <= 0:
        return "YES"
    return "the owner's: it wins more, and who knows everything wins more than today" if E[0] - 2 * E[1] > 0 else "NOT SURE: whether who knows everything wins more than today"


def more(folder, second, noise):
    """Each share of MORE_LEAN.md: what the enemy wins less today's (its own run), what we win less ways a and g of INSIDE.md, river by river."""
    data = {t: (load(folder, t, MORE), load(second, t, INSIDE)) for t in TABLES}
    for t, ((hands, failed, seconds, x), (also, _, _, y)) in data.items():
        assert hands == also and x.keys() == y.keys(), (t, "not the same rivers")
        assert all(p["values"][1] == q["values"][1] for k in x for p, q in zip(x[k], y[k])), (t, "today's thinking came out otherwise")
        print(f"{t}: {hands} hands, {sum(map(len, x.values()))} rivers, {failed} not worked out, {seconds / hands:.2f} s a hand")
    for w in range(3, len(MORE)):
        es = [figure(d[0][0], d[0][3], less(enemy(w), enemy(1))) for d in data.values()]
        E = alike(es)
        print(f"lean {SHARES[MORE[w]]}: " + (f"error of E {E[1]:.2f}" if noise else "E less today {:+.2f} ± {:.2f}".format(*E) + f" ({', '.join(f'{m:+.2f} ± {e:.2f}' for m, e in es)})"))
        for a in ("a", "g"):
            ws = [figure(x[0], {k: list(zip(x[3][k], y[3][k])) for k in x[3]}, lambda r: won(w)(r[0]) - won(INSIDE.index(a))(r[1])) for x, y in data.values()]
            W = alike(ws)
            print(f"  W less {a}: " + (f"error {W[1]:.2f}" if noise else "{:+.2f} ± {:.2f}".format(*W) + f" ({', '.join(f'{m:+.2f} ± {e:.2f}' for m, e in ws)}): {go_on(E, W, ws)}"))


if __name__ == "__main__":
    if "more" in sys.argv[2:]:
        more(sys.argv[1], sys.argv[3], "noise" in sys.argv[2:])
    elif "thinks" in sys.argv[2:]:
        thinks(sys.argv[1], "noise" in sys.argv[2:])
    elif "both" in sys.argv[2:]:
        both(sys.argv[1], sys.argv[3])
    else:
        main(sys.argv[1], "noise" in sys.argv[2:], INSIDE if "inside" in sys.argv[2:] else WAYS)
