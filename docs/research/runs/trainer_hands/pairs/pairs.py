"""The bigger tree's test on six machines: README.md has the rules, written before any machine started.
  pairs.py pack OUT M         one machine's figures as JSON, from what run.sh wrote so far
  pairs.py complete OUT       ends with 0 if every step is there
  pairs.py read LINES         the reading, once, from LINES/pair-1.json ... pair-6.json
mwi = the bigger tree, lean = today's. Every number is bb/100, ± one standard error."""
import csv, json, math, os, sys
from collections import defaultdict

TEN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247", "formula", "amateur", "learned"]
WEAK, OFF = TEN[7:], ["odd", "minraise", "raise"]
FILES = [f"train-{x}.jsonl" for x in ("stranger", "mwi", "lean")] + [f"free-{t}.json" for t in TEN + OFF] \
    + [f"among-{x}-{n}-{i}.json" for n in (2, 1) for x in ("lean", "mwi") for i in (0, 1)] + [f"fcpa6-{x}{e}" for x in ("mwi", "lean") for e in (".csv", ".lines.csv")]
POTS = ["all", "flops of 3 or more", "of them limped", "of them raised", "everything else"]
LEAST = 5       # pairs


def last(path):
    with open(path) as f:
        return json.loads([x for x in f if x.startswith("{")][-1])


def mean(v):
    m = sum(v) / len(v)
    return [m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))]


def edge(out, tree, part):
    """Half of (the file alone among five strangers, minus a stranger alone among five of the file)."""
    seats = [last(f"{out}/among-{tree}-{part}-{i}.json")["report"]["results"][i] for i in (0, 1)]
    assert all(s["seats"] == 1 and s["illegal_actions"] == 0 for s in seats)
    a, b = seats
    return [(a["bb_per_100"] - b["bb_per_100"]) / 2, math.hypot(a["se"], b["se"]) / 2]


def attacker(out):
    """What fcpa6 wins (A6, bb/100 of all its hands) from both files on the same deals, by the kind of pot."""
    rows, seats = {}, set()
    for x in ("mwi", "lean"):
        d = rows[x] = defaultdict(lambda: [0.0] * len(POTS))
        with open(f"{out}/fcpa6-{x}.lines.csv") as f:
            for r in csv.DictReader(f):
                r = {k.lower(): v for k, v in r.items()}
                line, v, t = r["line"], float(r["a6"]), d[int(r["deal"])]
                seats.add(r["replay"]); t[0] += v
                if int(r["players"]) >= 3 and line != "no-flop":
                    t[1] += v; t[2 if "limp" in line else 3] += v
                else:
                    t[4] += v
        with open(f"{out}/fcpa6-{x}.csv") as f:     # the program's own sums, as a check of the ones above
            own = {int(r["deal"]): float(r["a6"]) for r in csv.DictReader(f)}
        assert own.keys() == d.keys() and all(abs(own[k] - d[k][0]) < 0.51 for k in own)
    a, b = rows["mwi"], rows["lean"]; assert a.keys() == b.keys(); s = 1 / len(seats)     # 100 chips a big blind
    return {p: {"mwi": mean([a[k][i] * s for k in a]), "lean": mean([b[k][i] * s for k in a]), "gap": mean([(a[k][i] - b[k][i]) * s for k in a])}
            for i, p in enumerate(POTS)}


def pack(out, machine):
    have = {f for f in os.listdir(out) if os.path.getsize(os.path.join(out, f))}
    d = {"machine": int(machine), "missing": [f for f in FILES if f not in have], "train": {}, "free": {}, "among": {}, "tables": {}}
    for x in ("k60", "k60s"):
        if f"{x}.sha256" in have: d["tables"][x] = open(f"{out}/{x}.sha256").read().strip()
    for x in ("stranger", "mwi", "lean"):
        if f"train-{x}.jsonl" in have:
            r = [json.loads(l) for l in open(f"{out}/train-{x}.jsonl")]
            done = [q for q in r if "file" in q]; street = [q["regrets"]["streets"].values() for q in done]
            d["train"][x] = {"gb": max(q["gb"] for q in r if "gb" in q), "files": [
                {"seconds": q["seconds"], "rounds": q["rounds"], "visited": q["visited"], "highest": max(v["highest"] for v in s) / q["regrets"]["ceiling"],
                 "at_floor": max(v["at_floor"] for v in s)} for q, s in zip(done, street)]}
    for t in TEN + OFF:
        if f"free-{t}.json" in have:
            r = last(f"{out}/free-{t}.json")
            d["free"][t] = {"gap": r["minus"]["mwi minus lean"], "seed": r["seed"], "sessions": r["sessions"], "seconds": round(r["seconds"]), **{
                x: {k: v[k] for k in ("bb_per_100", "off_tree_share", "illegal_at_the_table", "first_in_fold_limp_raise")} for x, v in r["files"].items()}}
    for x in ("lean", "mwi"):
        for n in (1, 2):
            if {f"among-{x}-{n}-0.json", f"among-{x}-{n}-1.json"} <= have: d["among"][f"{x}-{n}"] = edge(out, x, n)
    if set(FILES[-4:]) <= have: d["fcpa6"] = attacker(out)
    return d


# ---- the reading

def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"


def over(pairs):
    """Several pairs' figures, [value, error of its cards] each: their mean, and the larger of the two errors: how far the pairs lie apart
    (the luck of the trainings and of the cards), and the cards alone."""
    m, apart = mean([p[0] for p in pairs])
    return [m, max(apart, math.sqrt(sum(p[1] ** 2 for p in pairs)) / len(pairs))]


def tables(p, names):
    """One pair's average over some tables. The three weak kinds of one machine share their cards, so their errors are added straight: the safe side."""
    e = {t: p["free"][t]["gap"][1] for t in names}
    return [sum(p["free"][t]["gap"][0] for t in names) / len(names), math.hypot(sum(e[t] for t in names if t in WEAK), *(e[t] for t in names if t not in WEAK)) / len(names)]


def gap(p, part):
    a, b = p["among"][f"mwi-{part}"], p["among"][f"lean-{part}"]
    return [a[0] - b[0], math.hypot(a[1], b[1])]        # as if they didn't share their cards: on the safe side


def same_test(pairs):
    """The machines may differ in their seeds and in how many rounds they made in the time, and in nothing else."""
    for p in pairs:
        s, m = 1317461 + 20 * (p["machine"] - 1), p["machine"]
        seeds = {**{t: s + 5 + i for i, t in enumerate(TEN[:7])}, **{t: 1316685 + m for t in WEAK}, **{t: s + 12 + i for i, t in enumerate(OFF)}}
        assert {t: p["free"][t]["seed"] for t in seeds} == seeds, f"machine {m}: other seeds than README.md's"
        assert {t: p["free"][t]["sessions"] for t in seeds} == {t: 1500 if t in OFF[1:] else 4000 for t in seeds}, f"machine {m}: other sizes"
        for x, whole, files in (("stranger", 900, 1), ("mwi", 2400, 2), ("lean", 2400, 2)):
            f = p["train"][x]["files"]
            assert len(f) == files and abs(f[-1]["seconds"] - whole) < 0.05 * whole, f"machine {m}: {x} wasn't trained for {whole} seconds"
    assert len({p["machine"] for p in pairs}) == len(pairs)
    # How many deals isn't in the lines, but half as many would make the error of the cards 1.4 times as large.
    for name, f in [(f"among strangers, {k}", lambda p, k=k: p["among"][k][1]) for k in pairs[0]["among"]] + [("fcpa6", lambda p: p["fcpa6"]["all"]["lean"][1])]:
        errors = [f(p) for p in pairs]
        assert max(errors) < 1.25 * min(errors), f"{name}: not the same number of deals on every machine? Errors {errors}"


def read(folder):
    pairs = [json.load(open(f"{folder}/pair-{m}.json")) for m in range(1, 7) if os.path.exists(f"{folder}/pair-{m}.json")]
    for p in pairs:
        if p["missing"]: print(f"machine {p['machine']} isn't complete: {', '.join(p['missing'])}")
    pairs = [p for p in pairs if not p["missing"]]
    if len(pairs) < LEAST:
        print(f"ANSWER: NOT COMPLETE. {len(pairs)} whole pairs, and it takes {LEAST}. Nothing is read."); return 1
    assert len({json.dumps(p["tables"], sort_keys=True) for p in pairs}) == 1, "the card tables differ"
    assert not any(p["free"][t][x]["illegal_at_the_table"] for p in pairs for t in TEN + OFF for x in ("lean", "mwi")), "an illegal move"
    same_test(pairs)
    print(f"{len(pairs)} pairs, each trained and played on a machine of its own. Bigger tree minus today's:\n")
    print("| | " + " | ".join(f"Pair {p['machine']}" for p in pairs) + " | Together |\n| --- |" + " --- |" * (len(pairs) + 1))
    def row(name, v): x = over(v); print(f"| {name} | " + " | ".join(f"{q[0]:+.2f}" for q in v) + f" | **{show(x)}** |"); return x
    ten = row("Ten weaker tables", [tables(p, TEN) for p in pairs]); weak = row("The exam's three weak kinds", [tables(p, WEAK) for p in pairs])
    one = {t: row(t, [p["free"][t]["gap"] for p in pairs]) for t in TEN + OFF}
    strong = row("Among strangers", [gap(p, 2) for p in pairs]); half = row("Among strangers, after half the time", [gap(p, 1) for p in pairs])
    f6 = {k: row(f"fcpa6 wins, {k}", [p["fcpa6"][k]["gap"] for p in pairs]) for k in POTS}
    row("Among strangers, second half minus first", [[gap(p, 2)[0] - gap(p, 1)[0], math.hypot(gap(p, 2)[1], gap(p, 1)[1])] for p in pairs])
    print("\n| | Today's tree | Bigger tree |\n| --- | --- | --- |")
    for name, f in (("Edge over the stranger", lambda p, x: p["among"][f"{x}-2"]), ("fcpa6 wins", lambda p, x: p["fcpa6"]["all"][x])):
        print(f"| {name} | " + " | ".join(show(over([f(p, x) for p in pairs])) for x in ("lean", "mwi")) + " |")
    off = {}
    for t in TEN + OFF:
        off[t] = [sum(p["free"][t][x]["off_tree_share"] for p in pairs) / len(pairs) for x in ("lean", "mwi")]
        print(f"| Off its tree at {t} | " + " | ".join(f"{v:.2%}" for v in off[t]) + " |")
    print("\nFirst into the pot at `formula`, fold/limp/raise, UTG HJ CO BTN SB:")
    for x in ("lean", "mwi"):
        print(f"  {x}: " + "; ".join("/".join(f"{sum(p['free']['formula'][x]['first_in_fold_limp_raise'][s][k] for p in pairs) / len(pairs):.0%}" for k in range(3)) for s in range(5)))
    print("\nTraining:")
    for p in pairs:
        print(f"  pair {p['machine']}: " + "; ".join(f"{x} {f['rounds'] / 1e6:.1f}M rounds, {f['visited'] / 1e6:.0f}M situations, {p['train'][x]['gb']} GB, highest number {f['highest']:.1%} of the top"
              for x in ("mwi", "lean") for f in [p["train"][x]["files"][-1]]))
    print("\nThe rules (README.md, part B):")
    bad = [t for t in TEN if one[t][0] < -3 * one[t][1]]
    stop = {
        "1. ahead by 2 errors over the ten tables and over the three weak kinds": ten[0] > 2 * ten[1] and weak[0] > 2 * weak[1],
        "2. among strangers its gap less 2 errors is above -0.75": strong[0] - 2 * strong[1] > -0.75,
        "3. fcpa6 doesn't win more by 2 errors": not f6["all"][0] > 2 * f6["all"][1],
        "4. not behind by 3 errors at any of the ten tables" + (f" ({', '.join(bad)})" if bad else ""): not bad}
    raised = [t for t in OFF if one[t][0] < -3 * one[t][1] and one[t][0] < -2]; far = [t for t in WEAK if off[t][1] > 0.05]
    for name, ok in stop.items(): print(f"  {name}: {'yes' if ok else 'NO'}")
    print(f"  5. behind by 3 errors and more than 2 at bets off the menu: {', '.join(raised) or 'none'}. Against the bots that always raise the pot: {show(one['raise'])} (the owner sees this one in any case)")
    print(f"  6. over 5% of its decisions off its tree at a weak kind: {', '.join(far) or 'none'}")
    answer = "PART B FAILS: no paid training of this tree" if not all(stop.values()) else \
        "PART B HOLDS" + (", and the owner sees these figures first: " + "; ".join([f"behind at {t}, {show(one[t])}" for t in raised] + [f"off its tree at {t}, {off[t][1]:.1%}" for t in far]) if raised or far else "")
    print(f"\nANSWER: {answer}. Part A, the older rules on #302's files, has to hold too.")
    return 0


if __name__ == "__main__":
    how = sys.argv[1]
    if how == "pack": print(json.dumps(pack(sys.argv[2], sys.argv[3])))
    elif how == "complete": sys.exit(bool(pack(sys.argv[2], 0)["missing"]))
    elif how == "read": sys.exit(read(sys.argv[2]))
    else: sys.exit(__doc__)
