"""python3 -I read_tremble.py FOLDER BASE FILE...              what judge.sh measured in one folder: every FILE minus BASE on the same cards, bb/100, ± one standard error of the cards alone
python3 -I read_tremble.py pack FOLDER BASE TIME ROUNDS     one pair of the reading as JSON, from what pair.sh wrote; the council's part as soon as it is there
python3 -I read_tremble.py reading LINES                    the reading, once, from LINES/pair-1.json to pair-4.json: the rule is in ../README.md"""
import array, csv, glob, json, math, os, sys

def mean(v): m = math.fsum(v) / len(v); return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"
def edge(o, x):
    """A deal: the file alone among five strangers, and a stranger alone among five of it. Never only half of their difference: a file that learned another game had +46 there and lost 19 alone."""
    d, s = {}, {}
    for p in glob.glob(f"{o}/duel-{x}-*.f32"):
        a, start = array.array("f", open(p, "rb").read()), int(p.rsplit("-", 1)[1][:-4])
        for i in range(len(a) // 2): d[start + i], s[start + i] = 100 * a[2 * i], 100 * a[2 * i + 1]
    assert d, f"no duel of {x}"; return d, s
def six(o, x, s="fcpa6"):
    if not os.path.exists(f"{o}/{s}-{x}.csv"): return None   # not every file met the attacker
    return {int(q["deal"]): float(q["a6"]) / 6 for q in ({k.lower(): v for k, v in l.items()} for l in csv.DictReader(open(f"{o}/{s}-{x}.csv")))}
def minus(a, b): assert a.keys() == b.keys(), "not the same deals"; return mean([a[k] - b[k] for k in a])
KINDS = ("formula", "amateur", "learned")
def weak(o):
    r = {}
    for t in KINDS:
        r[t] = {"files": {}, "minus": {}}
        for p in sorted(glob.glob(f"{o}/weak-{t}.*.json")):
            d = json.loads(open(p).read().strip().splitlines()[-1]); assert not any(f["illegal_at_the_table"] for f in d["files"].values())
            for x, f in d["files"].items(): assert r[t]["files"].setdefault(x, f)["bb_per_100"] == f["bb_per_100"], "a file in two groups must get the same"
            r[t]["minus"].update(d["minus"])
    return r
def against(w, t, a, b): m = w[t]["minus"]; return m[f"{a} minus {b}"] if f"{a} minus {b}" in m else [-m[f"{b} minus {a}"][0], m[f"{b} minus {a}"][1]]
def three(w, a, b): x = [against(w, t, a, b) for t in KINDS]; return sum(y[0] for y in x) / 3, sum(y[1] for y in x) / 3   # the kinds share their cards: errors added straight
def shares(o):
    """Of the decisions a file played: the share on situations its training never touched, touched without an average, and with under 8 visits; at the weak tables and against fcpa6."""
    r = {}   # the base sits in every group on the same cards: its shares stay the same
    for l in open(f"{o}/seen.txt"):
        if "\"seen\"" not in l: continue
        d = json.loads(l); x = os.path.basename(d["marks"])[:-4]; k = d["at"].split("-")[0]   # weak, fcpa6 or off6
        if k != "weak" and d["at"] != f"{k}-{x}.txt": continue
        s = r.setdefault((x, k), [0] * 8); [s.__setitem__(i, s[i] + row[i]) for row in d["seen"] for i in range(8)]
    return r

def council(o, a, b):
    """At each weak kind: what the council adds to file `a` more than to file `b`, priced, over the sessions both played. The council's row and the plain file's come from the same run."""
    r = {}
    for t in KINDS:
        got = {}
        for x in (a, b):
            if not os.path.exists(f"{o}/council-{t}-{x}.csv"): return None
            arms = {}
            for l in csv.DictReader(open(f"{o}/council-{t}-{x}.csv")): assert not int(l["illegal"]); arms.setdefault(l["arm"], {})[int(l["session"])] = l
            (on,) = [k for k in arms if k != "plain"]; got[x] = {s: float(l["priced"]) for s, l in arms[on].items()}
        assert got[a].keys() == got[b].keys(); r[t] = {"adds to it": mean(list(got[a].values())), "adds without": mean(list(got[b].values())), "more": [got[a][s] - got[b][s] for s in sorted(got[a])]}
    return r
def pack(o, base, time, rounds):
    E, W, H = {x: edge(o, x) for x in (base, time, rounds)}, weak(o), shares(o); D = {"base": {"alone": mean(list(E[base][0].values())), "other": mean(list(E[base][1].values())), "weak": {t: W[t]["files"][base]["bb_per_100"] for t in KINDS}}, "files": [base, time, rounds]}
    for k, x in (("time", time), ("rounds", rounds)):
        D[k] = {"alone": minus(E[x][0], E[base][0]), "other": minus(E[x][1], E[base][1]), "weak": three(W, x, base), **{t: against(W, t, x, base) for t in KINDS}}
    for s in ("fcpa6", "off6"):
        a, b = six(o, time, s), six(o, base, s); D["time"][s] = minus(a, b); D["base"][s] = mean(list(b.values())); D["time"][s + " wins"] = mean(list(a.values()))
    D["shares"] = {f"{x} {k}": [v / sum(H[x, k]) for v in H[x, k][:3]] for x in (base, time) for k in ("weak", "fcpa6", "off6") if (x, k) in H}
    c = council(o, time, base)
    if c:
        more = [sum(v) / 3 for v in zip(*(c[t]["more"] for t in KINDS))]; m = mean(more); g = D["time"]["weak"]
        D["council"] = {"sessions": len(more), "adds more": m, "gap with it": [g[0] + m[0], math.hypot(g[1], m[1])], **{t: [c[t]["adds to it"], c[t]["adds without"], mean(c[t]["more"])] for t in KINDS}}
    print(json.dumps(D))
def together(rows):
    """Four pairs: their mean, and the larger of two errors: how far the pairs lie apart (the luck of the trainings and of the cards), and the cards alone."""
    n = len(rows); m = sum(x[0] for x in rows) / n; return m, max(math.sqrt(sum((x[0] - m) ** 2 for x in rows) / (n - 1) / n), math.sqrt(sum(x[1] ** 2 for x in rows)) / n)
def reading(lines):
    P = [json.load(open(f"{lines}/pair-{n}.json")) for n in (1, 2, 3, 4)]; ok = {}
    for k, name in (("time", "Equal time"), ("rounds", "Equal rounds")):
        print(f"\n| {name}, minus the file without | Pair 1 | 2 | 3 | 4 | **Together** |\n| --- |" + " --- |" * 5); T = {}
        for q in ("weak", *KINDS, "alone", "other") + (("fcpa6", "off6") if k == "time" else ()):
            v = [p[k][q] for p in P]; T[q] = together(v); print(f"| {q} | " + " | ".join(f"{x[0]:+.2f}" for x in v) + f" | **{show(T[q])}** |")
        low, high = (lambda x: x[0] - 2.5 * x[1]), (lambda x: x[0] + 2.5 * x[1])
        ok[f"1. weak kinds clearly ahead, by 0.7, in all four pairs ({k})"] = low(T["weak"]) > 0 and T["weak"][0] >= 0.7 and all(p[k]["weak"][0] > 0 for p in P)
        ok[f"1. no weak kind behind by 2 ({k})"] = all(low(T[t]) > -2 for t in KINDS)
        ok[f"2. alone among strangers above -0.4 ({k})"] = low(T["alone"]) > -0.4
        ok[f"3. a stranger among five of it below +0.4 ({k})"] = high(T["other"]) < 0.4
        if k == "time": ok["4. fcpa6 below +5, 2.06 errors included (time)"] = T["fcpa6"][0] + 2.06 * T["fcpa6"][1] < 5
    print(); [print(("HOLDS  " if v else "FAILS  ") + q) for q, v in ok.items()]; print("\n" + ("THE FORM PASSES" if all(ok.values()) else "THE FORM FAILS"))
    print("\nWithout a trembling hand, the four pairs: " + ", ".join(f"{s} wins {show(together([p['base'][s] for p in P]))}" for s in ("fcpa6", "off6")))
    C = [p["council"] for p in P if "council" in p]
    if C: print(f"With the council on both, {len(C)} pairs: gap {show(together([c['gap with it'] for c in C]) if len(C) > 1 else C[0]['gap with it'])}; the council adds {show(together([c['adds more'] for c in C]) if len(C) > 1 else C[0]['adds more'])} more to it")

def main():
    o, base, files = sys.argv[1], sys.argv[2], sys.argv[3:]; E, S, W, H = {x: edge(o, x) for x in [base] + files}, {x: six(o, x) for x in [base] + files}, weak(o), shares(o)
    F = {x: six(o, x, "off6") for x in [base] + files}
    print(f"{base}: alone among strangers {show(mean(list(E[base][0].values())))}, a stranger among five of it {show(mean(list(E[base][1].values())))}, fcpa6 wins {show(mean(list(S[base].values())))}, off6 {show(mean(list(F[base].values()))) if F[base] else "not read"}, weak kinds " + ", ".join(f"{t} {show(W[t]['files'][base]['bb_per_100'])}" for t in KINDS))
    print("\n| Minus " + base + " | Alone among strangers | A stranger among five of it (less is better) | Three weak kinds | formula | amateur | learned | fcpa6 wins more | off6 wins more |\n| --- |" + " --- |" * 8)
    for x in files: print(f"| {x} | {show(minus(E[x][0], E[base][0]))} | {show(minus(E[x][1], E[base][1]))} | {show(three(W, x, base))} | " + " | ".join(show(against(W, t, x, base)) for t in KINDS) + f" | {show(minus(S[x], S[base])) if S[x] else 'not read'} | {show(minus(F[x], F[base])) if F[x] and F[base] else 'not read'} |")
    print("\n| Share of the decisions played | weak tables: never touched | no average | under 8 visits | against fcpa6: never touched | no average | under 8 visits |\n| --- |" + " --- |" * 6)
    for x in [base] + files:
        row = []
        for k in ("weak", "fcpa6"):
            s = H.get((x, k)); row += [f"{100 * s[i] / sum(s):.3f}%" for i in (0, 1, 2)] if s else ["?"] * 3
        print(f"| {x} | " + " | ".join(row) + " |")
if __name__ == "__main__": {"pack": lambda: pack(*sys.argv[2:]), "reading": lambda: reading(sys.argv[2])}.get(sys.argv[1], main)()
