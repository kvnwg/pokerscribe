"""The council on both files of the six pairs: COUNCIL.md has the rule, written before a hand was played.
  council.py pack W M SESSIONS MANY    one machine's sessions as JSON, from what council.sh wrote so far under W
  council.py complete FILE             ends with 0 if that JSON has everything
  council.py read LINES                the reading, once, from LINES/pair-M.json and LINES/council-M.json, M = 1 to 6
  council.py gate ODDS [ODDS ...]      the check before: how often five copies of a file open the gate, from what `warm --weak file --odds` wrote
mwi = the bigger tree, lean = today's. Every number is bb/100, ± one standard error."""
import csv, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pairs as P

KINDS, FILES, PART, SESSIONS, MANY = ("formula", "amateur", "learned"), ("lean", "mwi"), 50, 200, 20000


def rows(path):
    """By arm (`plain`, or the council's options): its rows by session."""
    arms = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            assert arms.setdefault(r["arm"], {}).setdefault(int(r["session"]), r) is r, f"{path}: a session twice"
    return arms


def pack(w, machine, sessions, many):
    o, sessions, many = f"{w}/council", int(sessions), int(many)
    text = lambda f: open(f"{o}/{f}").read().strip() if os.path.exists(f"{o}/{f}") else None
    d = {"machine": int(machine), "sessions": sessions, "many": many, "options": text("options.txt"), "program": text("program.sha256"), "missing": [], "wrong": [], "seeds": [], "kinds": {}}
    d["tables"] = open(f"{w}/out/k60.sha256").read().strip()
    seeds, gaps = set(), {}
    for t in KINDS:
        plain, on, whole = {}, {}, True
        for x in FILES:
            names = [f"council-{x}-{t}-{i}" for i in range(0, sessions, PART)]
            gone = [n for n in [f"plain-{x}-{t}"] + names if not os.path.exists(f"{o}/{n}.csv")]
            d["missing"] += gone; whole = whole and not gone
            if gone: continue
            all_plain, beside, council = rows(f"{o}/plain-{x}-{t}.csv")["plain"], {}, {}
            for n in names:
                arms = rows(f"{o}/{n}.csv"); assert set(arms) == {"plain", d["options"]}, f"{n}: other arms"
                beside.update(arms["plain"]); council.update(arms[d["options"]])
            seeds |= {(int(r["tables"]), int(r["seed"]), int(r["hands"])) for p in (all_plain, beside, council) for r in p.values()}
            if sorted(all_plain) != list(range(many)) or sorted(beside) != list(range(sessions)) or sorted(council) != list(range(sessions)):
                d["wrong"].append(f"{x} at {t}: not all sessions")
                whole = False; continue
            # The plain file beside the council has to play the very hands it plays in the long run, and that run has to be the pair's own.
            if any(beside[s]["played"] != all_plain[s]["played"] for s in beside): d["wrong"].append(f"{x} at {t}: the plain file plays other hands beside the council")
            plain[x] = [float(all_plain[s]["played"]) for s in range(many)]
            own = P.last(f"{w}/out/free-{t}.json"); n = own["sessions"]
            if n > many or abs(own["files"][x]["bb_per_100"][0] - sum(plain[x][:n]) / n) > 1e-3: d["wrong"].append(f"{x} at {t}: not the hands of the pair's own test")
            if any(int(r["illegal"]) for p in (all_plain, council) for r in p.values()): d["wrong"].append(f"{x} at {t}: an illegal move")
            on[x] = {"priced": [float(council[s]["priced"]) for s in range(sessions)], "chips": [round(float(council[s]["played"]) - plain[x][s], 4) for s in range(sessions)],
                     "changed": sum(int(r["changed"]) for r in council.values()) / sum(int(r["moves"]) for r in council.values())}
        if whole:
            gaps[t] = [a - b for a, b in zip(plain["mwi"], plain["lean"])]
            d["kinds"][t] = {"first": [round(x, 4) for x in gaps[t][:sessions]], "gap": P.mean(gaps[t]), "own": sum(gaps[t][:n]) / n, "plain": {x: P.mean(plain[x]) for x in FILES}, "council": on}
    if len(gaps) == len(KINDS): d["gap"] = P.mean(average([gaps[t] for t in KINDS]))     # the three share their cards: averaged session by session
    d["seeds"] = sorted(seeds)
    return d


# ---- the reading

def average(series): return [sum(v) / len(v) for v in zip(*series)]


def two_steps(added, first, gap, many):
    """What the council adds to the bigger tree's file more than to today's (`added`, by session), plus how the two plain files lie apart on many sessions
    (`gap`, with its error), whose first ones are the same (`first`). As the exam reads it (tools/exam/read.py, `in_two`): the error counts what the two steps share."""
    n, (a, ea), (g, eg) = len(added), P.mean(added), gap
    inner = sum(first) / n
    shared = 2 * sum((x - a) * (y - inner) for x, y in zip(added, first)) / (n - 1)
    return [a + g, math.sqrt(max(0.0, ea ** 2 + eg ** 2 + shared / many))]


def one_pair(c, kinds, what="priced"):
    """One machine, some kinds together. The kinds share their cards, so they are averaged session by session first."""
    get = lambda x: average([c["kinds"][t]["council"][x][what] for t in kinds])
    lean, mwi, first = get("lean"), get("mwi"), average([c["kinds"][t]["first"] for t in kinds])
    more, gap = [a - b for a, b in zip(mwi, lean)], c["gap"] if len(kinds) == len(KINDS) else c["kinds"][kinds[0]]["gap"]
    return {"council": two_steps(more, first, gap, c["many"]), "plain": gap, "more": P.mean(more), "lean": P.mean(lean), "mwi": P.mean(mwi)}


def same_test(pairs, councils):
    for p, c in zip(pairs, councils):
        m = c["machine"]
        assert p["machine"] == m and not p["missing"] and not c["missing"] and not c["wrong"], f"machine {m}: {p['missing'] + c['missing'] + c['wrong']}"
        assert [list(s) for s in c["seeds"]] == [[1316685 + m, 1316685 + m, 300]], f"machine {m}: other seeds than COUNCIL.md's: {c['seeds']}"
        assert c["tables"] == p["tables"]["k60"], f"machine {m}: other card tables than its pair's"
        for t in KINDS:
            assert abs(c["kinds"][t]["own"] - p["free"][t]["gap"][0]) < 2e-3, f"machine {m}: not the pair's own hands at {t}"
    for k in ("sessions", "many", "options", "program", "tables"):
        assert len({c[k] for c in councils}) == 1, f"the machines differ in {k}: {[c[k] for c in councils]}"
    assert (councils[0]["sessions"], councils[0]["many"]) == (SESSIONS, MANY), "other sizes"


def read(folder):
    load = lambda name: [json.load(open(f"{folder}/{name}-{m}.json")) for m in range(1, 7) if os.path.exists(f"{folder}/{name}-{m}.json")]
    pairs, councils = load("pair"), load("council")
    ready = {p["machine"] for p in pairs if not p["missing"]} & {c["machine"] for c in councils if not c["missing"]}
    if len(ready) < 6:
        print(f"ANSWER: NOT COMPLETE. {len(ready)} of 6 machines have everything ({sorted(ready)}). Nothing is read."); return 1
    same_test(pairs, councils); P.same_test(pairs)
    print(f"{councils[0]['sessions']} sessions of 300 hands a kind with the council, {councils[0]['many']} without, on each of six machines. Bigger tree minus today's:\n")
    print("| | " + " | ".join(f"Pair {c['machine']}" for c in councils) + " | Together |\n| --- |" + " --- |" * 7)
    def row(name, v): x = P.over(v); print(f"| {name} | " + " | ".join(f"{q[0]:+.2f}" for q in v) + f" | **{P.show(x)}** |"); return x
    all3 = [one_pair(c, KINDS) for c in councils]
    under = row("**Under the council, the three weak kinds**", [x["council"] for x in all3])
    for t in KINDS: row(f"Under the council, {t}", [one_pair(c, [t])["council"] for c in councils])
    plain = row("Without the council, the three weak kinds", [x["plain"] for x in all3])
    row("What the council adds to the bigger tree more than to today's", [x["more"] for x in all3])
    row("Under the council, by the chips instead of the pricing", [one_pair(c, KINDS, "chips")["council"] for c in councils])
    strong = [P.gap(p, 2) for p in pairs]; row("Among strangers, without the council (the pairs' own)", strong)
    row("Half weak kinds under the council, half strangers", [[(x["council"][0] + s[0]) / 2, math.hypot(x["council"][1], s[1]) / 2] for x, s in zip(all3, strong)])
    print("\n| The council adds, priced | To today's tree | To the bigger tree |\n| --- | --- | --- |")
    for name, kinds in [("the three together", KINDS)] + [(t, [t]) for t in KINDS]:
        each = [one_pair(c, kinds) for c in councils]
        print(f"| {name} | " + " | ".join(P.show(P.over([x[f] for x in each])) for f in FILES) + " |")
    print("| moves changed | " + " | ".join(f"{sum(c['kinds'][t]['council'][f]['changed'] for c in councils for t in KINDS) / 18:.1%}" for f in FILES) + " |")
    ok = under[0] > 2 * under[1]
    if plain[0] > 2 * plain[1]: print(f"\nOf the bigger tree's lead without the council, {under[0] / plain[0]:.0%} is left under it.")
    print(f"\nANSWER: {'THE BIGGER TREE COUNTS AS USEFUL UNDER THE COUNCIL' if ok else 'NOT SHOWN TO BE USEFUL UNDER THE COUNCIL: the paid training is not proposed as it is'}. "
          f"{P.show(under)}, and it takes more than 2 errors ({2 * under[1]:.2f}).")
    return 0


def gate(paths):
    """Six players who all play one file (five of them with the council on top): after so many hands, how many of the others does a council take for unlike the file?"""
    after = (10, 25, 50, 100, 150, 200, 300)
    print("| Gate open after hands | " + " | ".join(map(str, after)) + " | Ever | and paid for, ever |\n| --- |" + " --- |" * (len(after) + 2))
    for path in paths:
        seen, ever, paid = {h: [0, 0] for h in after}, {}, {}
        for line in open(path):
            session, hands, me, about, odds, account = line.split()
            open_, who = float(odds) >= math.log(19), (session, me, about)
            ever[who] = ever.get(who, False) or open_
            paid[who] = paid.get(who, False) or open_ and float(account) >= 0.06
            if int(hands) in seen: seen[int(hands)][0] += open_; seen[int(hands)][1] += 1
        print(f"| {os.path.basename(path)} ({len(ever)} players looked at) | " + " | ".join(f"{a / max(b, 1):.1%}" for a, b in seen.values())
              + f" | {sum(ever.values()) / len(ever):.1%} | {sum(paid.values()) / len(paid):.1%} |")


if __name__ == "__main__":
    how = sys.argv[1] if len(sys.argv) > 1 else ""
    if how == "pack": print(json.dumps(pack(*sys.argv[2:6])))
    elif how == "complete": d = json.load(open(sys.argv[2])); sys.exit(bool(d["missing"] or d["wrong"]))
    elif how == "read": sys.exit(read(sys.argv[2]))
    elif how == "gate": gate(sys.argv[2:])
    else: sys.exit(__doc__)
