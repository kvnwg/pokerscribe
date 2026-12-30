"""python3 -I read_weak.py FOLDER BASE FILE...    what lab.sh judged: every FILE minus BASE on the same cards, bb/100, ± one standard error of the cards alone.
With a05, a10, a20, gr10 and td10 there it also reads the plan's rule (../README.md): the unrelated gain, the honest share, and which form is chosen.
read_weak.py second FOLDER BASE FORM... GR TD    the second pilot's rule (../PILOT2.md): the forms, and the two files without two kinds.
read_weak.py council FOLDER BASE FILE...    what is left of a FILE's gain when it and BASE both carry the same council (lab.sh council).
read_weak.py bold FOLDER BASE FILE...       the bolder files (../BOLDER.md), with gut and trap6; what isn't played yet is a dash, honest gains are bold. gut is left out unless GUT=1 is set (why: the page).
read_weak.py seen FOLDER                    how well trained the situations are that each file played from (lab.sh seen).
read_weak.py pack FOLDER GR|TD              one pair of the reading as JSON, from what pair.sh wrote; the council's part as soon as it is there.
read_weak.py reading LINES                  the reading, once, from LINES/pair-1.json to pair-4.json: the rule is in ../README.md."""
import array, csv, glob, json, math, os, sys

KINDS = ("formula", "amateur", "learned", "folk")
UNRELATED = {"learned": "gr10", "folk": "gr10", "formula": "td10", "amateur": "td10"}   # who never practised with that table's maker
TREMBLE = [(-0.38, 2.93), (-0.10, 5.19), (1.34, 9.95)]   # its best points, plain e = 0.005, 0.01, 0.02: loses alone among strangers, gains at the exam's three kinds (../../tremble/README.md, 10:58 UTC)

def mean(v): m = math.fsum(v) / len(v); return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}" if x else "not read"
def edge(o, x):
    """By deal: the file alone among five strangers, and a stranger alone among five of it. Each is read by itself."""
    alone, other = {}, {}
    for p in glob.glob(f"{o}/duel-{x}-*.f32"):
        a, start = array.array("f", open(p, "rb").read()), int(p.rsplit("-", 1)[1][:-4])
        for i in range(len(a) // 2): alone[start + i], other[start + i] = 100 * a[2 * i], 100 * a[2 * i + 1]
    assert alone, f"no duel of {x}"; return alone, other
def six(o, x, s="fcpa6"):
    p = f"{o}/{s}-{x}.csv"
    return {int(q["deal"]): float(q["a6"]) / 6 for q in ({k.lower(): v for k, v in l.items()} for l in csv.DictReader(open(p)))} if os.path.exists(p) else None
def minus(a, b): assert a.keys() == b.keys(), "not the same deals"; return mean([a[k] - b[k] for k in a])
def weak(o, base):
    """Each kind: every file's own result, how it enters pots, and its difference to the base."""
    r = {t: {"files": {}, "minus": {}} for t in KINDS}
    for t in KINDS:
        for p in sorted(glob.glob(f"{o}/weak-{t}.*.json")):
            d = json.loads(open(p).read().strip().splitlines()[-1]); assert not any(f["illegal_at_the_table"] for f in d["files"].values())
            for x, f in d["files"].items(): assert r[t]["files"].setdefault(x, f)["bb_per_100"] == f["bb_per_100"], "a file in two groups must get the same"
            for x, m in d["minus"].items():
                a, b = x.split(" minus ")
                if b == base: r[t]["minus"][a] = m
                elif a == base: r[t]["minus"][b] = [-m[0], m[1]]
    return r
def over(rows): return sum(x[0] for x in rows) / len(rows), sum(x[1] for x in rows) / len(rows)   # tables that share cards: errors added straight

def council(o, base, files):
    """With the council on both: the plain files' difference (many sessions) plus the difference of what the council wins on top of each (fewer, priced)."""
    top = {(t, x): {int(q["session"]): float(q["priced"]) for p in ps for q in csv.DictReader(open(p)) if q["arm"] != "plain"} for t in KINDS for x in [base] + files if (ps := glob.glob(f"{o}/council-{t}.{x}.*.csv"))}
    W = weak(o, f"{base}-time"); left = {}
    print(f"| Minus {base} | at | the plain files | the council wins on {base} | on the file | left with the council on both |\n| --- |" + " --- |" * 5)
    for x in files:
        for t in KINDS:
            if (t, x) not in top: continue
            a, b, plain = top[t, x], top[t, base], W[t]["minus"][f"{x}-time"]; assert a.keys() == b.keys(), "not the same sessions"
            left[t, x] = plain, {k: a[k] - b[k] for k in a}; m = mean(list(left[t, x][1].values()))
            print(f"| {x} | {t} | {show(plain)} | {show(mean(list(b.values())))} | {show(mean(list(a.values())))} | {show((plain[0] + m[0], math.hypot(plain[1], m[1])))} |")
    if any((t, w) not in left for t, w in UNRELATED.items()): return
    L = [left[t, w] for t, w in UNRELATED.items()]; plain = over([x[0] for x in L])
    more = mean([sum(x[1][k] for x in L) / 4 for k in L[0][1]])   # session by session, because the kinds share their cards
    m, e = plain[0] + more[0], math.hypot(plain[1], more[1])
    print(f"\nUnrelated gain, plain {show(plain)}; the council wins {show(more)} more on the file than on {base}; left with the council on both {show((m, e))}: " + ("NOT KNOWN YET, the error is above 1" if e > 1 else "DEAD for our best bot" if m < 1 or m < 2 * e else "ALIVE"))

MET = {"GR": ("learned", "folk"), "TD": ("formula", "amateur")}   # the tables whose makers the third file never met
def pack(o, kinds):
    base, form, full, left = "e0-price", "form-price", "form-full", "left-price"; E, W = {x: edge(o, x) for x in (base, form, full, left)}, weak(o, base)
    D = {"kinds of the third file": kinds, "base": {"alone": mean(list(E[base][0].values())), "other": mean(list(E[base][1].values())), **{t: W[t]["files"][base]["bb_per_100"] for t in KINDS}}}
    for x in (form, full, left): D[x] = {"alone": minus(E[x][0], E[base][0]), "other": minus(E[x][1], E[base][1]), **{t: W[t]["minus"][x] for t in KINDS}, "exam's three": over([W[t]["minus"][x] for t in KINDS[:3]])}
    for s in ("fcpa6", "off6"): a, b = six(o, form, s), six(o, base, s); D[form][s], D["base"][s] = minus(a, b), mean(list(b.values()))
    D["unrelated"] = over([W[t]["minus"][left] for t in MET[kinds]])
    c = [[{int(q["session"]): float(q["priced"]) for q in csv.DictReader(open(p)) if q["arm"] != "plain"} for x in (left, base) if os.path.exists(p := f"{o}/council-{t}.{x}.csv")] for t in MET[kinds]]
    if all(len(x) == 2 for x in c):
        assert all(a.keys() == b.keys() for a, b in c); more = mean([sum(a[k] - b[k] for a, b in c) / 2 for k in c[0][0]]); u = D["unrelated"]
        D["council"] = {"sessions a table": len(c[0][0]), "wins more on it": more, "left with it": [u[0] + more[0], math.hypot(u[1], more[1])]}
    print(json.dumps(D))
def together(rows):
    """Their mean, and the larger of two errors: how far the pairs lie apart (the luck of trainings and cards), and the cards alone."""
    n = len(rows); m = sum(x[0] for x in rows) / n; return m, max(math.sqrt(sum((x[0] - m) ** 2 for x in rows) / (n - 1) / n), math.sqrt(sum(x[1] ** 2 for x in rows)) / n)
def halves(a, b): x, y = together(a), together(b); return (x[0] + y[0]) / 2, math.hypot(x[1], y[1]) / 2
def reading(lines):
    P = [json.load(open(f"{lines}/pair-{n}.json")) for n in (1, 2, 3, 4)]; assert [p["kinds of the third file"] for p in P] == ["GR", "TD"] * 2; T = {}
    for k, name in (("form-price", "The form, equal price"), ("form-full", "The form, equal rounds (no rule)"), ("left-price", "The form without two kinds: G and R in 1 and 3, T and D in 2 and 4")):
        print(f"\n| {name}, minus the file without | Pair 1 | 2 | 3 | 4 | **Together** |\n| --- |" + " --- |" * 5)
        for q in ("alone", "other", "exam's three", *KINDS) + (("fcpa6", "off6") if k == "form-price" else ()):
            v = [p[k][q] for p in P]; T[k, q] = together(v); print(f"| {q} | " + " | ".join(f"{x[0]:+.2f}" for x in v) + f" | **{show(T[k, q])}** |")
    v = [p["unrelated"] for p in P]; U = halves(v[0::2], v[1::2]); print("\n**The unrelated gain** " + ", ".join(f"{x[0]:+.2f}" for x in v) + f", together {show(U)}\n")
    low, high = (lambda x, k=2.5: x[0] - k * x[1]), (lambda x, k=2.5: x[0] + k * x[1]); A = {q: T["form-price", q] for q in ("alone", "other", "exam's three", *KINDS, "fcpa6", "off6")}
    ok = {"1. the unrelated gain above 2.4, 2.5 errors included, and ahead at both tables in all four pairs": low(U) > 2.4 and all(p["left-price"][t][0] > 0 for p in P for t in MET[p["kinds of the third file"]]),
          "1. the form itself ahead at every kind of weak table, 2.5 errors included": all(low(A[t]) > 0 for t in KINDS),
          "2. alone among strangers above -0.4, 2.5 errors included": low(A["alone"]) > -0.4, "3. a stranger among five of it below +0.4, 2.5 errors included": high(A["other"]) < 0.4,
          "4. fcpa6 below +5, 2.06 errors included": high(A["fcpa6"], 2.06) < 5, "5. off6 below +5, 2.06 errors included": high(A["off6"], 2.06) < 5}
    [print(("HOLDS  " if v else "FAILS  ") + q) for q, v in ok.items()]; print("\n" + ("THE FORM PASSES" if all(ok.values()) else "THE FORM FAILS"))
    print("\nWithout weak seats, the four pairs: " + ", ".join(f"{s} wins {show(together([p['base'][s] for p in P]))}" for s in ("fcpa6", "off6")))
    C = [p["council"]["left with it"] for p in P if "council" in p]
    if len(C) == 4: print(f"With the council on both, of the unrelated gain is left: {show(halves(C[0::2], C[1::2]))}")

TREMBLE2 = TREMBLE + [(20.83, 18.52)]
def curve2(loss):
    for (a, b), (c, d) in zip(TREMBLE2, TREMBLE2[1:]):
        if loss <= c: return b + (d - b) * (max(loss, a) - a) / (c - a)
    return TREMBLE2[-1][1]
def second(o, base, *files):
    """Every figure of the second pilot, and its rules 1 and 2. The last two files are those without two kinds: G and R only, T and D only."""
    *forms, gr, td = files; W = weak(o, f"{base}-time"); E = {x: edge(o, x) for x in (base, *files)}; A = {(s, x): six(o, f"{x}-time", s) for s in ("fcpa6", "off6", "wide-t") for x in (base, *files)}; F = {}
    print(f"| Minus {base} | alone | a stranger among five | fcpa6 | off6 | LBR6-wide-T | formula | amateur | learned | folk | the four tables |\n| --- |" + " --- |" * 10)
    for x in files:
        attackers = {s: minus(A[s, x], A[s, base]) if A[s, x] and A[s, base] else None for s in ("fcpa6", "off6", "wide-t")}; kinds = {t: W[t]["minus"][f"{x}-time"] for t in KINDS}
        F[x] = {"alone": minus(E[x][0], E[base][0]), "other": minus(E[x][1], E[base][1]), **attackers, **kinds, "all": over(list(kinds.values()))}; print(f"| {x} | " + " | ".join(show(v) for v in F[x].values()) + " |")
    inside = {x: F[x]["alone"][0] >= -0.4 and F[x]["other"][0] <= 0.4 and all(F[x][s] and F[x][s][0] <= 4 for s in ("fcpa6", "off6")) for x in files}
    for x in files: print(f"{x}: " + ("inside the limits" if inside[x] else "OUTSIDE, or not all read") + "".join(f"; {s} within 1.3 of its limit: 200,000 deals" for s in ("fcpa6", "off6") if F[x][s] and abs(F[x][s][0] - 4) <= 1.3))
    left = [x for x in forms if inside[x]]; print("Rule 1 leaves " + (max(left, key=lambda x: F[x]["all"][0]) if left else "NONE"))
    read = [(F[gr], "learned"), (F[td], "formula"), (F[td], "amateur")]; gain, c = over([f[t] for f, t in read]), sum(curve2(-f["alone"][0]) for f, _ in read) / 3; needs = max(1.5 * c, c + 1)
    print(f"Unrelated gain {show(gain)}, the trembling hand for the same losses {c:+.2f}, needs {needs:+.2f}: rule 2 " + ("HOLDS" if gain[0] >= needs else "FAILS"))

HONEST = {"gr": ("learned", "folk", "gut"), "td": ("formula", "amateur", "gut")}   # by the file's first letters; the others practised with all four kinds
def bold(o, base, *files):
    """What the switch needs to know of each file: its price among strangers and to each attacker, and what it wins at the five weak tables. No rule."""
    T = KINDS + (("gut",) if os.environ.get("GUT") else ()); M, B = {t: {} for t in T}, {}
    for t in T:
        for p in glob.glob(f"{o}/weak-{t}.*.json"):
            d = json.loads(open(p).read().strip().splitlines()[-1]); n = f"{base}-time"
            if n not in d["files"]: continue
            assert not any(f["illegal_at_the_table"] for f in d["files"].values()) and B.setdefault(t, d["files"][n]["bb_per_100"]) == d["files"][n]["bb_per_100"], "the base must get the same every time"
            for x, m in d["minus"].items():
                a, b = x.split(" minus ")
                if n in (a, b): M[t][b if a == n else a] = m if b == n else [-m[0], m[1]]
    E, S = lambda x: edge(o, x) if os.path.exists(f"{o}/duel-{x}.done") else None, ("fcpa6", "off6", "trap6"); A = {(s, x): six(o, f"{x}-time", s) for s in S for x in (base, *files)}; e0 = E(base)
    print(f"| Minus {base} | alone | a stranger among five | fcpa6 | off6 | trap6 | " + " | ".join(T) + " | its price, without the bookings | it may play at most, of a strong stranger's hands |\n| --- |" + " --- |" * (7 + len(T))); s_ = lambda v: show(v) if v else "-"
    print(f"| {base} itself | " + " | ".join([show(mean(list(v.values()))) for v in e0] + [s_(mean(list(A[s, base].values())) if A[s, base] else None) for s in S] + [s_(B.get(t)) for t in T]) + " | | |")
    for x in files:
        e = E(x); own = [minus(e[i], e0[i]) if e else None for i in (0, 1)]; a = [minus(A[s, x], A[s, base]) if A[s, x] and A[s, base] else None for s in S]; row = [s_(v) for v in own + a]
        for t in T: v = s_(M[t].get(f"{x}-time")); row.append(f"**{v}**" if v != "-" and t in HONEST.get(x[:2], ("gut",)) else v)
        # big blinds a hand: what the worst of the three wins more, two errors on top, by 5 x 0.65; and the share of hands at which the loss in every hand comes to 0.4 bb/100
        row.append(f"{max(v[0] + 2 * v[1] for v in a) / 100 / 3.25:.3f}" if all(a) else "-"); loss = -own[0][0] if own[0] else None
        row.append("-" if loss is None else "all" if loss <= 0.4 else f"{40 // loss:.0f}%"); print(f"| {x} | " + " | ".join(row) + " |")

def seen(o):
    r = {}   # by file and table: decisions by street and by how well the situation was trained
    for p in sorted(glob.glob(f"{o}/seen-*.txt")):
        for l in open(p): d = json.loads(l); r[os.path.basename(d["marks"])[:-4].removesuffix("-time"), os.path.basename(p).split(".")[0][5:]] = d["seen"]
    print("| File | Table | Decisions | Never met | Met, no average | Under 8 visits | Under 64 | After the flop: no average | Under 8 |\n| --- | --- |" + " --- |" * 7)
    for (x, t), rows in sorted(r.items(), key=lambda q: (KINDS.index(q[0][1]), q[0][0])):
        a, late = [sum(c) for c in zip(*rows)], [sum(c) for c in zip(*rows[1:])]; n, m = sum(a), sum(late)
        print(f"| {x} | {t} | {n:,} | " + " | ".join(f"{100 * v / n:.2f}%" for v in a[:4]) + f" | {100 * sum(late[:2]) / m:.2f}% | {100 * late[2] / m:.2f}% |")

def main():
    if sys.argv[1] == "seen": return seen(sys.argv[2])
    if sys.argv[1] == "bold": return bold(*sys.argv[2:])
    if sys.argv[1] == "second": return second(*sys.argv[2:])
    if sys.argv[1] == "pack": return pack(*sys.argv[2:])
    if sys.argv[1] == "reading": return reading(sys.argv[2])
    if sys.argv[1] == "council": return council(sys.argv[2], sys.argv[3], sys.argv[4:])
    o, base, files = sys.argv[1], sys.argv[2], sys.argv[3:]
    E, S, W = {x: edge(o, x) for x in [base] + files}, {x: six(o, f"{x}-time") for x in [base] + files}, weak(o, f"{base}-time")
    F6 = {x: six(o, f"{x}-time", "off6") for x in [base] + files}
    own = lambda x, t: W[t]["files"][f"{x}-time"]["bb_per_100"]
    print(f"{base} itself: alone among strangers {show(mean(list(E[base][0].values())))}, a stranger among five of it {show(mean(list(E[base][1].values())))}, fcpa6 wins {show(mean(list(S[base].values())) if S[base] else None)}, off6 {show(mean(list(F6[base].values())) if F6[base] else None)}, " + ", ".join(f"{t} {show(own(base, t))}" for t in KINDS))
    print(f"\n| Minus {base} | Alone among strangers | A stranger among five of it (less is better) | fcpa6 wins more (less is better) | off6 wins more | The exam's three kinds | " + " | ".join(KINDS) + " |\n| --- |" + " --- |" * 9)
    F = {}
    for x in files:
        F[x] = {"alone": minus(E[x][0], E[base][0]), "other": minus(E[x][1], E[base][1]), "fcpa6": minus(S[x], S[base]) if S[x] else None, "off6": minus(F6[x], F6[base]) if F6[x] and F6[base] else None, **{t: W[t]["minus"][f"{x}-time"] for t in KINDS}}
        print(f"| {x} | {show(F[x]['alone'])} | {show(F[x]['other'])} | {show(F[x]['fcpa6'])} | {show(F[x]['off6'])} | {show(over([F[x][t] for t in KINDS[:3]]))} | " + " | ".join(show(F[x][t]) for t in KINDS) + " |")
    print("\n| First in, nobody before it: limps, raises (%) | under the gun | second | third | button | small blind |\n| --- |" + " --- |" * 5)
    for x in [base] + files: print(f"| {x} | " + " | ".join(f"{100 * s[1]:.0f}, {100 * s[2]:.0f}" for s in W["formula"]["files"][f"{x}-time"]["first_in_fold_limp_raise"]) + " |")
    if not {"a10", "gr10", "td10"} <= F.keys(): return
    U, U3 = over([F[w][t] for t, w in UNRELATED.items()]), over([F[UNRELATED[t]][t] for t in KINDS[:3]])
    A, A3 = over([F["a10"][t] for t in KINDS]), over([F["a10"][t] for t in KINDS[:3]])
    share, share3 = U[0] / A[0], U3[0] / A3[0]
    print(f"\nUnrelated gain at p = 0.1: {show(U)} (the exam's three kinds {show(U3)}). a10's own gain at the same tables {show(A)} ({show(A3)}). Honest share {share:.2f} ({share3:.2f})")
    def curve(loss):
        for (a, b), (c, d) in zip(TREMBLE, TREMBLE[1:]):
            if loss <= c: return b + (d - b) * (max(loss, a) - a) / (c - a)
        return TREMBLE[-1][1]
    left = []
    for x in [x for x in ("a05", "a10", "a20") if x in F]:
        f = F[x]; gain, gain3 = share * over([f[t] for t in KINDS])[0], share3 * over([f[t] for t in KINDS[:3]])[0]
        ok = [f["alone"][0] >= -0.4, f["other"][0] <= 0.4, f["fcpa6"] is not None and f["fcpa6"][0] <= 4]; c = curve(-f["alone"][0])
        print(f"{x}: unrelated gain {gain:+.2f}; alone {'holds' if ok[0] else 'FAILS'}, a stranger among five {'holds' if ok[1] else 'FAILS'}, fcpa6 {'not read' if f['fcpa6'] is None else 'holds' if ok[2] else 'FAILS'}. At the exam's three kinds {gain3:+.2f}, the trembling hand for the same loss {c:+.2f}: {'above' if gain3 >= 1.5 * c and gain3 >= c + 1 else 'NOT ABOVE'} the curve")
        if all(ok) and gain3 >= 1.5 * c and gain3 >= c + 1: left.append((gain, x))
    print("RULES 1 AND 2 LEAVE " + (max(left)[1] if left else "NONE"))
if __name__ == "__main__": main()
