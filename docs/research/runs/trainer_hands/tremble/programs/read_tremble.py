"""What judge.sh measured in one folder. python3 -I read_tremble.py FOLDER BASE FILE... : every FILE minus BASE on the same cards, bb/100, ± one standard error of the cards alone."""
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
def six(o, x):
    if not os.path.exists(f"{o}/fcpa6-{x}.csv"): return None   # not every file met the attacker
    return {int(q["deal"]): float(q["a6"]) / 6 for q in ({k.lower(): v for k, v in l.items()} for l in csv.DictReader(open(f"{o}/fcpa6-{x}.csv")))}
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
        d = json.loads(l); x = os.path.basename(d["marks"])[:-4]; k = "fcpa6" if d["at"].startswith("fcpa6") else "weak"
        if k == "fcpa6" and d["at"] != f"fcpa6-{x}.txt": continue
        s = r.setdefault((x, k), [0] * 8); [s.__setitem__(i, s[i] + row[i]) for row in d["seen"] for i in range(8)]
    return r

def main():
    o, base, files = sys.argv[1], sys.argv[2], sys.argv[3:]; E, S, W, H = {x: edge(o, x) for x in [base] + files}, {x: six(o, x) for x in [base] + files}, weak(o), shares(o)
    print(f"{base}: alone among strangers {show(mean(list(E[base][0].values())))}, a stranger among five of it {show(mean(list(E[base][1].values())))}, fcpa6 wins {show(mean(list(S[base].values())))}, weak kinds " + ", ".join(f"{t} {show(W[t]['files'][base]['bb_per_100'])}" for t in KINDS))
    print("\n| Minus " + base + " | Alone among strangers | A stranger among five of it (less is better) | Three weak kinds | formula | amateur | learned | fcpa6 wins more |\n| --- |" + " --- |" * 7)
    for x in files: print(f"| {x} | {show(minus(E[x][0], E[base][0]))} | {show(minus(E[x][1], E[base][1]))} | {show(three(W, x, base))} | " + " | ".join(show(against(W, t, x, base)) for t in KINDS) + f" | {show(minus(S[x], S[base])) if S[x] else 'not read'} |")
    print("\n| Share of the decisions played | weak tables: never touched | no average | under 8 visits | against fcpa6: never touched | no average | under 8 visits |\n| --- |" + " --- |" * 6)
    for x in [base] + files:
        row = []
        for k in ("weak", "fcpa6"):
            s = H.get((x, k)); row += [f"{100 * s[i] / sum(s):.3f}%" for i in (0, 1, 2)] if s else ["?"] * 3
        print(f"| {x} | " + " | ".join(row) + " |")
if __name__ == "__main__": main()
