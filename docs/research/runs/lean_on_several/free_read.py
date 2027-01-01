"""Reads the rows of FREE.md once, when every block is there: python3 -B -I free_read.py STRONG BRAKE THINKER WEAK [noise]

STRONG: the rows of SET=free. BRAKE: those of BRAKE.md, on the same rivers. THINKER: SET=thinker at the table `thinks`. WEAK: SET=weak at the three weak kinds. A folder that is `-` isn't
read, and then there is no answer. `noise` prints errors and counts alone, never a mean. bb/100; W is what we win, E what the enemy who knows everything wins from us."""
import importlib.util
import json
import math
import os
import sys

SPEC = importlib.util.spec_from_file_location("brake_read", os.path.join(os.path.dirname(os.path.abspath(__file__)), "brake_read.py"))
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)

OWN = R.WAYS[:3]                                        # the plain file, today's thinking, today's told: the program's own
FREE = OWN + ["0.65", "0.85", "0.75 inside"]
THINKER = OWN + ["a", "0.5", "0.65", "0.75"]            # a: tonight's form, half the trust with the brake laid over the plan
WEAK = OWN + ["a", "0.5", "0.75", "0.75 inside"]
BRAKE = {"a": 3, "0.5": 4, "0.75": 6}                   # where those ways stand in BRAKE.md's rows
SHARES = ["0.5", "0.65", "0.75", "0.85"]                # without the brake, from little trust to much
KINDS = ["formula", "amateur", "learned"]
HANDS = {"thinks": 40_000, **dict.fromkeys(R.TABLES + KINDS, 20_000)}


def cell(f, noise):
    return f"± {f[1]:.2f}" if noise else f"{f[0]:+.2f} ± {f[1]:.2f}"


def strong(folder, brake, noise):
    """At the three strong tables: way -> what is won and what the enemy wins, as functions of a river of both runs; and the rivers."""
    data = {}
    for t in R.TABLES:
        (hands, failed, _, x), (also, _, _, y) = R.load(folder, t, FREE), R.load(brake, t)
        assert hands == also == HANDS[t] and x.keys() == y.keys(), (t, hands, also, "not the same rivers, or not all")
        assert all(p["values"][0] == q["values"][0] for k in x for p, q in zip(x[k], y[k])), (t, "the plain file came out otherwise")
        data[t] = hands, {k: list(zip(x[k], y[k])) for k in x}
        print(f"{t}: {hands} hands, {sum(map(len, x.values()))} rivers, {failed} not worked out")
    at = {**{w: (0, FREE.index(w)) for w in FREE[3:]}, **{w: (1, i) for w, i in BRAKE.items()}, "today": (0, 1)}

    def less(of, one, other):
        """Every way less today's thinking of its own run: lines that no way of a run gets to in 0.2% of cases are played on by the file there, and which those are hangs on the ways beside."""
        (i, a), (j, b) = at[one], at[other]
        each = [R.figure(hands, rivers, lambda r: (of(a)(r[i]) - of(1)(r[i])) - (of(b)(r[j]) - of(1)(r[j]))) for hands, rivers in data.values()]
        return R.alike(each), each
    for what, of in (("W", R.won), ("E", R.enemy)):
        m, e = R.alike([R.figure(hands, rivers, lambda r: of(1)(r[0]) - of(1)(r[1])) for hands, rivers in data.values()])
        print(f"today's thinking, {what}: the two runs are {abs(m):.4f} ± {e:.4f} apart")
        assert abs(m) < 0.05, "the two runs can't be held side by side"
    print("\n| way | W less today | " + " | ".join(R.TABLES) + " | E less today |\n| --- |" + " ---: |" * 5)
    for w in ["a", *SHARES, "0.75 inside"]:
        W, each = less(R.won, w, "today")
        print(f"| {w} | {cell(W, noise)} | " + " | ".join(cell(x, noise) for x in each) + f" | {cell(less(R.enemy, w, 'today')[0], noise)} |")
    return less


def thinker(folder, noise):
    hands, failed, _, by = R.load(folder, "thinks", THINKER)
    assert hands == HANDS["thinks"], f"{hands} hands at the stranger who thinks, {HANDS['thinks']} are asked for"
    print(f"\nthe stranger who thinks: {hands} hands, {sum(map(len, by.values()))} rivers, {failed} not worked out")

    def less(of, one, other):
        a, b = THINKER.index(one), THINKER.index(other)
        return R.figure(hands, by, lambda r: of(a)(r) - of(b)(r))
    for w in THINKER[3:]:
        print(f"  {w} less today: W {cell(less(R.won, w, 'today'), noise)}, E {cell(less(R.enemy, w, 'today'), noise)}")
    return less


def weak(folder, noise):
    """At the weak kinds the error goes by tables of players, not by hands."""
    tables = {}
    for kind in KINDS:
        sums, hands = {}, 0
        for f in sorted(os.listdir(folder)):
            if not (f.startswith(kind + "-") and f.endswith(".jsonl")):
                continue
            for r in map(json.loads, open(os.path.join(folder, f))):
                assert r["number"] not in sums, (kind, r["number"], "twice")
                hands += r["hands"]
                assert all(len(x["values"]) == len(WEAK) for x in r["rivers"]), f
                sums[r["number"]] = r["hands"], [sum(x["values"][w] for x in r["rivers"]) / 100 for w in range(len(WEAK))]
        assert hands == HANDS[kind], f"{hands} hands at {kind}, {HANDS[kind]} are asked for"
        tables[kind] = sums

    def less(one, other):
        a, b, each = WEAK.index(one), WEAK.index(other), []
        for sums in tables.values():
            xs = [100 * (v[a] - v[b]) / n for n, v in sums.values()]
            m = sum(xs) / len(xs)
            each.append((m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs))))
        return R.alike(each), each
    print("\nthe weak kinds, without the council: W less tonight's form | all alike | " + " | ".join(KINDS))
    for w in ["today", *WEAK[4:]]:
        W, each = less(w, "a")
        print(f"  {w}: {cell(W, noise)} | " + " | ".join(cell(x, noise) for x in each))
    return less


def climb(won, enemy, thinks, over_today):
    """The share without the brake that goes on, and the words. won[s]: W of this share less the one under it (all alike, each table); enemy[s]: E less today; thinks[s]: W less the one under
    it at the stranger who thinks; over_today[s]: W less today's thinking there."""
    share, said = SHARES[0], []
    for s in SHARES[1:]:
        (W, e), each = won[s]
        why = [x for x, bad in (
            ("it doesn't win more by 2.5 errors", W <= 2.5 * e), ("behind at a strong table", any(w + 2 * f < 0 for w, f in each)),
            ("who knows everything may win more than today", enemy[s][0] + 2 * enemy[s][1] > 0),
            ("the stranger who thinks gives less than for the smaller share", s in thinks and thinks[s][0] + 2 * thinks[s][1] < 0),
            ("the stranger who thinks gives no more than for today's thinking", s in over_today and over_today[s][0] <= 2 * over_today[s][1])) if bad]
        said.append(f"{share} to {s}: " + ("YES" if not why else "NO, " + "; ".join(why)))
        if why:
            break
        share = s
    return share, said


def main(free, brake, think, kinds, *rest):
    noise = "noise" in rest
    less = strong(free, brake, noise) if free != "-" else None
    there = thinker(think, noise) if think != "-" else None
    among = weak(kinds, noise) if kinds != "-" else None
    if noise or not (less and there and among):
        return
    under = dict(zip(SHARES[1:], SHARES))
    print("\nBy the rule:")
    W = there(R.won, "a", "today")
    print(f"  THINKING_STRANGER.md: leaning {'beats' if W[0] > 2 * W[1] else 'DOES NOT BEAT'} a strong player who thinks ({cell(W, False)})")
    share, said = climb({s: less(R.won, s, under[s]) for s in under}, {s: less(R.enemy, s, "today")[0] for s in under},
                        {s: there(R.won, s, under[s]) for s in under if s in THINKER}, {s: there(R.won, s, "today") for s in under if s in THINKER})
    print("  " + "\n  ".join(said) + f"\n  {share} WITHOUT THE BRAKE GOES ON")
    (w, e), each = less(R.won, "0.75 inside", "0.75")
    E = less(R.enemy, "0.75 inside", "0.75")[0]
    print(f"  the brake inside in place of none, at 0.75: W {cell((w, e), False)} ({', '.join(cell(x, False) for x in each)}), E {cell(E, False)}: {'IT IS BETTER' if w > 2.5 * e else 'no better'}")
    for s in [x for x in ("0.5", "0.75", "0.75 inside")]:
        (w, e), _ = among(s, "a")
        print(f"  {s} at the weak kinds without the council: {'HARMLESS' if w - 2 * e > -0.5 else 'NOT SHOWN HARMLESS: whole evenings with the council there before an exam'} ({cell((w, e), False)})")


if __name__ == "__main__":
    main(*sys.argv[1:])
