"""The reader of README.md, written before the training.  python3 -I read.py RESULTS_DIR PARTS
bb/100. A file's edge over the strangers is the mean of four matches: it alone among five of A or of B, and minus what one
of A or B wins among five of it. Files are compared part by part on the same deals; the error comes from the parts' spread."""
import json, math, os, sys

ROUNDS = {1: 1.5, 2: 3.0, 3: 6.0, 4: 15.0}


def last(path):
    with open(path) as f:
        return [json.loads(x) for x in f if x.startswith("{")]


def mean(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def edges(d, run, n, parts, seats=("one", "five"), who="AB"):
    out = []
    for k in range(parts):
        got = []
        for x in who:
            for s in seats:
                r = last(f"{d}/m-{run}-{n}-{x}-{s}-{k}.json")[-1]["report"]["results"][1]
                assert r["illegal_actions"] == 0, (run, n, x, s, k)
                got.append(r["bb_per_100"] if s == "one" else -r["bb_per_100"])
        out.append(sum(got) / len(got))
    return out


def show(v):
    return f"{v[0]:+.2f} +- {v[1]:.2f}"


def word(gain, se):
    if gain >= 0.4 and gain >= 2.5 * se:
        return "STILL PAYS"
    if gain + 1.96 * se < 0.4:
        return "DOESN'T PAY ENOUGH (the whole 95% range is under 0.4)"
    return "NOT SHOWN (0.4 is inside the 95% range, or z is under 2.5)"


def main(d, parts):
    e = {n: edges(d, "main", n, parts) for n in ROUNDS}
    print("Edge over the strangers, all four matches")
    for n, v in e.items():
        print(f"  {ROUNDS[n]:4} rounds a situation: {show(mean(v))}")
    diff = lambda a, b, **k: mean([x - y for x, y in zip(edges(d, "main", a, parts, **k), edges(d, "main", b, parts, **k))])
    print("Neighbours, and the gain a doubling")
    for a, b in ((2, 1), (3, 2), (4, 3)):
        g, s = diff(a, b); t = math.log2(ROUNDS[a] / ROUNDS[b])
        print(f"  {ROUNDS[b]} to {ROUNDS[a]}: {show((g, s))}; a doubling {show((g / t, s / t))}")
    g, s = diff(4, 2)
    print(f"THE ANSWER, 3 to 15 rounds: {show((g, s))}, z {g / s:+.1f}, a doubling {show((g / math.log2(5), s / math.log2(5)))}: {word(g, s)}")
    for name, k in (("stranger A (today's tree)", {"who": "A"}), ("stranger B (limps)", {"who": "B"}), ("alone among five strangers", {"seats": ("one",)}), ("one stranger among five", {"seats": ("five",)})):
        print(f"  the same, {name}: {show(diff(4, 2, **k))}")
    if os.path.exists(f"{d}/m-second-2-B-five-{parts - 1}.json"):
        print("The second training (reported only): the luck of a training")
        for n in (1, 2):
            v = edges(d, "second", n, parts)
            print(f"  {ROUNDS[n]} rounds: {show(mean(v))}, minus the first training's {show(mean([x - y for x, y in zip(v, e[n])]))}")
    weak = {}
    for a, b in ((2, 1), (3, 2), (4, 3), (4, 2)):
        p = f"{d}/weak-{a}-{b}.jsonl"
        if os.path.exists(p):
            weak[a, b] = [(r["table"], *r["first_minus_second"]) for r in last(p)]
    for k in ("types-small", "types-big", "doubles-small", "doubles-big"):
        p = f"{d}/{k}.jsonl"
        if os.path.exists(p):    # files 4, 3, 2, 1; two files' errors put together, which is at most too large
            w = dict(zip((4, 3, 2, 1), (r["wins"] for r in last(p))))
            for a, b in weak:
                weak[a, b].append((k, w[a][0] - w[b][0], math.hypot(w[a][1], w[b][1])))
    for (a, b), v in weak.items():
        m, s = sum(x[1] for x in v) / len(v), math.sqrt(sum(x[2] ** 2 for x in v)) / len(v)
        print(f"Weaker tables (reported only), {ROUNDS[b]} to {ROUNDS[a]} rounds: {show((m, s))} over {len(v)}: " + ", ".join(f"{t} {show((x, y))}" for t, x, y in v))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
