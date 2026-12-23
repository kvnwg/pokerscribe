"""Step 4.2, the reader. PLAN.md has the rule; it was written before the first run.
    python3 -I read.py one RESULTS_DIR LAST FIRST      one machine's numbers, as one JSON line
    python3 -I read.py pool summary.json [...]          all machines together, and the choice
Every number is bb/100. A difference is "tree minus other tree", (value, standard error)."""
import glob, json, math, os, sys

PAIRS = [("MW", "S"), ("MWI", "S"), ("MWI", "MW")]
BLIND = {"fcpa6": 10.0, "wide-t": 20.0}  # the exam's limits for what an attacker may win more


def lines(path):
    with open(path) as f:
        return [json.loads(x) for x in f if x.strip().startswith("{")]


def one(d, last, first):
    out = {"strangers": {}, "early": {}, "relatives": {}, "weak": {}, "attack": {}, "seat": {}}
    def seat(t, x, w):
        p = os.path.join(d, f"m-{t}-among-{x}-{w}.json")
        if not os.path.exists(p): return None
        r = lines(p)[-1]["report"]["results"][1]
        assert r["illegal_actions"] == 0, p
        return r["bb_per_100"], r["se"]
    for x in ("Sb", "Mb"):
        for w, key in ((last, "strangers"), (first, "early")):
            v = {t: seat(t, x, w) for t in ("S", "MW", "MWI")}
            if key == "strangers": out["seat"][x] = v
            for a, b in PAIRS:
                if v[a] and v[b]: out[key][f"{a}-{b} {x}"] = (v[a][0] - v[b][0], math.hypot(v[a][1], v[b][1]))
    for t in ("MW", "MWI"):
        a, b = seat(t, "S", last), seat("S", t, last)
        if a and b: out["relatives"][f"{t}-S"] = ((a[0] - b[0]) / 2, math.hypot(a[1], b[1]) / 2)
    for a, b in PAIRS:
        for r in lines(os.path.join(d, f"weak-{a}-{b}.jsonl")) if os.path.exists(os.path.join(d, f"weak-{a}-{b}.jsonl")) else []:
            out["weak"][f"{a}-{b} {r['table']}"] = tuple(r["first_minus_second"])
    for k in ("types", "doubles"):
        for s in ("small", "big"):
            p = os.path.join(d, f"{k}-{s}.jsonl")
            if not os.path.exists(p): continue
            r = {x["file"].split("/")[-1].split("-")[0]: x for x in lines(p)}
            for a in ("MW", "MWI"): out["weak"][f"{a}-S {k}-{s}"] = tuple(r[a]["more than the last"])
            # both against S on the same hands: the error of the difference is at most the two errors put together
            x, y = r["MWI"]["more than the last"], r["MW"]["more than the last"]
            out["weak"][f"MWI-MW {k}-{s}"] = (x[0] - y[0], math.hypot(x[1], y[1]))
    for a, b in PAIRS:
        for s in BLIND:
            p = os.path.join(d, f"{s}-{a}-{b}.pair.json")
            if os.path.exists(p):
                r = lines(p)[-1]; c = "a6" if "a6" in r else "actual"
                out["attack"][f"{a}-{b} {s}"] = tuple(float(v) for v in r[c]["A minus B"])
    return out


def pool(rows):
    """Mean over the machines. Its error is the larger of two: the cards' (from each run's own error) and the trainings'
    (from how far the machines lie apart), so a lucky training can't pass for a better tree."""
    n = len(rows); m = sum(x for x, _ in rows) / n
    cards = math.sqrt(sum(s * s for _, s in rows)) / n
    spread = math.sqrt(sum((x - m) ** 2 for x, _ in rows) / (n - 1) / n) if n > 1 else 0.0
    return m, max(cards, spread), n


def show(x): return f"{x[0]:+7.2f} +- {x[1]:.2f}"


def main_pool(paths):
    ms = [json.load(open(p)) for p in paths]
    def keys(part): return sorted({k for m in ms for k in m[part]})
    def get(part, k): return [tuple(m[part][k]) for m in ms if k in m[part]]
    print(f"{len(ms)} machines (one training of each tree on each)")
    p = {}
    for part, title in (("strangers", "One seat among five strangers"), ("early", "The same, early files"), ("relatives", "Among relatives (half the difference of the two seatings): shown, never decides"),
                        ("weak", "Weaker tables"), ("attack", "What an attacker wins (below zero is better)")):
        print(f"\n{title}")
        for k in keys(part):
            v = pool(get(part, k)); p[part, k] = v
            print(f"  {k:28s} {show(v)}   n {v[2]}   each: " + "  ".join(f"{x:+.2f}" for x, _ in get(part, k)))
    def mean_of(part, a, b, names):
        # the average over kinds, worked out on each machine first, then over the machines
        rows = []
        for m in ms:
            got = [m[part].get(f"{a}-{b} {x}") for x in names]
            if all(got): rows.append((sum(g[0] for g in got) / len(got), math.sqrt(sum(g[1] ** 2 for g in got)) / len(got)))
        return pool(rows) if rows else None
    tables = [k.split(" ", 1)[1] for k in keys("weak") if k.startswith("MW-S ")]
    print("\nAverages, and the rule")
    res = {}
    for a, b in PAIRS:
        s, w = mean_of("strangers", a, b, ("Sb", "Mb")), mean_of("weak", a, b, tables)
        res[a, b] = (s, w)
        print(f"  {a} minus {b}: strangers {show(s) if s else 'missing'}, weaker tables {show(w) if w else 'missing'}")
    ok = {}
    for t in ("MW", "MWI"):
        s, w = res[t, "S"]; why = []
        if not s or not w or any(("attack", f"{t}-S {a}") not in p for a in BLIND): print(f"  {t}: results missing, no choice"); return
        if s[0] - 1.96 * s[1] <= -0.75: why.append("may be more than 0.75 behind among strangers")
        why += [f"clearly behind at {k}" for k in tables if p["weak", f"{t}-S {k}"][0] / p["weak", f"{t}-S {k}"][1] <= -3]
        for a, lim in BLIND.items():
            v = p["attack", f"{t}-S {a}"]
            if v[0] + 1.96 * v[1] >= lim: why.append(f"{a} may win {lim:.0f} more")
        ahead = [n for n, v in (("strangers", s), ("weaker tables", w)) if v[0] >= 2 * v[1]]
        ok[t] = not why and bool(ahead)
        print(f"  {t}: ahead of today's tree at {ahead or 'nothing'}; {'fails: ' + '; '.join(why) if why else 'fails nothing'}")
    if ok["MW"] and ok["MWI"]:
        s, w = res["MWI", "MW"]
        c = "MW" if s[0] <= -2 * s[1] else "MWI" if s[0] >= 2 * s[1] else "MW" if w[0] <= -2 * w[1] else "MWI"
        print(f"  Choice: {c} (both qualify; between them strangers decide first, then weaker tables, then the smaller tree)")
    elif ok["MW"] or ok["MWI"]: print(f"  Choice: {'MW' if ok['MW'] else 'MWI'} (the only one that qualifies)")
    else: print("  Choice: today's tree. No bigger training is bought")


if __name__ == "__main__":
    if sys.argv[1] == "one": print(json.dumps(one(*sys.argv[2:5])))
    else: main_pool(sys.argv[2:])
