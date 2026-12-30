"""The exam of `four-flopturn` read a second time, by a program that shares nothing with the kit's (../../FOUR.md). Standard library only, Python 3.11.

    python3 second.py FOLDER_WITH_FOURS_ROWS [FOLDER_WITH_FIVES_ROWS]

Its sums are ../FIVE/second.py's, which read `five`'s exam and came to the kit's figures. What is told anew here is only who sat where, and which rows say what: today's best is `five`, what thinking
adds to it comes from its own exam, and at the table with five of `five` from the rows "best-..." of this one.
Written on 28 December 2026 before a hand of that exam was played. It stops if a session is missing, or if two machines played one and it came out different.
"""
import importlib.util
import json
import os
import re
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("second_of_five", os.path.join(HERE, "..", "FIVE", "second.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

S.STRONG = ["five", *S.STRANGERS]
NEW, OLD, BEST = ["council", "both", "same", "cut"], ["council", "D", "same", "cut"], ["council", "D", "same"]
SESSIONS = {**{f"{t}-{k}": 500 for t in S.STRONG for k in (1, 2)}, **{f"{t}-{k}": n for t, n in (("formula", 667), ("amateur", 1334), ("learned", 667)) for k in (1, 2)},
            **{f"alone-{t}-{k}": 167 for t in S.STRONG for k in (1, 2)}, "fcpa6": 5000, "wide-t": 2000, "check-bad": 3334, "check-strong": 3334, "check-weak": 3334,
            **{f"best-five-{k}": 500 for k in (1, 2)}, **{f"best-alone-five-{k}": 167 for k in (1, 2)}}


def bad_rows(new, old, want=SESSIONS):
    """What is missing, what is odd, and whether the file under a second name reads exactly 0."""
    out = [f"{part}: {len(set(new.get(part, {})) & set(range(n)))} of {n}" for part, n in want.items() if set(new.get(part, {})) != set(range(n))]
    for whose, rows in (("", new), ("five's ", old)):
        for part, x in rows.items():
            if whose and part.startswith(("best-", "again-best-")):
                continue        # `big-tree`'s rows, which nobody asks here
            if odd := sum(a["odd"] for r in x.values() for a in r["arms"]):
                out.append(f"{whose}{part}: {odd} odd hands")
            if len(next(iter(x.values()))["arms"]) >= 3 and any(any(r["arms"][2]["ways"]) or r["arms"][2]["chips"] for r in x.values()):
                out.append(f"{whose}{part}: the file under a second name isn't 0")
    return out


def cells(new, old, raw):
    """Every table and test: the whole bot over today's best ("whole") and over `five` with the council ("bare"), and what guess and thinking add to the new file ("thinks", "chips")."""
    out = {}
    for kind, tables in (("strong", S.STRONG), ("weak", S.WEAK), ("alone", S.STRONG)):
        way, share = (1, 0.5) if kind == "weak" else (2, 0.0)
        for t in tables:
            for k in (1, 2):
                name = ("alone-" if kind == "alone" else "") + f"{t}-{k}"
                get = lambda who: lambda a: a(who)["ways"][way] - share * a("council")["ways"][way]
                first, here = rented(raw, kind, t, k, share), S.mean(name, S.of(new[name], NEW, get("both")))
                # Fresh rows on the same cards at the table with five of `five`; everywhere else the exam of `five`, on other cards.
                today = (lambda who: S.mean(name, S.of(new["best-" + name], BEST, get(who)))) if t == "five" else (lambda who: S.mean("five's " + name, S.of(old[name], OLD, get(who))))
                out["whole", name], out["bare", name] = first + here - today("D"), first + here - today("council")
                out["thinks", name] = S.mean(name, S.of(new[name], NEW, lambda a: a("both")["ways"][way] - a("council")["ways"][way]))
                out["chips", name] = S.mean(name, S.of(new[name], NEW, lambda a: a("both")["chips"] - a("council")["chips"]))
                out["gap", name] = out["thinks", name] - out["chips", name]
    return out


def rented(raw, kind, table, test, council):
    """The new file over `five` in the fifth rented exam. FIVE's program knows these two seats as `five` and `big-tree`, so they are called that for it, the old name first."""
    called = {"four-flopturn": "five", "four-flopturn-council": "five-council", "five": "big-tree", "five-council": "big-tree-council"}
    return S.rented({k: {**x, "names": [called.get(n, n) for n in x["names"]]} for k, x in raw.items()}, kind, table, test, council)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    old, twice, bad, heads = S.open_rows(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "..", "kit", "rows-FIVE"))
    print(f"five's rows: {sum(map(len, old.values()))} sessions, {twice} of them twice, {len(bad)} different; {dict(heads)}")
    new, twice, other, heads = S.open_rows(sys.argv[1])
    print(f"four's rows: {sum(map(len, new.values()))} sessions, {twice} of them twice, {len(other)} different; {dict(heads)}")
    wrong = bad + other + bad_rows(new, old)
    if wrong or len(heads) != 1:
        sys.exit("NOTHING IS READ: " + "; ".join(wrong[:40] or ["rows of more than one commit"]))
    with tarfile.open(os.path.join(S.EXAMS, "fifth", "results", "raw.tar.xz")) as t:
        raw = {os.path.basename(m.name): json.load(t.extractfile(m)) for m in t if re.search(r"(^|/)exam-(play|turned)-(file|council)-[12]-", m.name)}
    got = cells(new, old, raw)
    whole, bare, thinks = (S.pool(got, x) for x in ("whole", "bare", "thinks"))
    S.show("THE WHOLE BOT over today's best (`five`, the council, D's thinking)", whole)
    S.show("Over `five` with the council, which doesn't think", bare)
    S.show("What guess and thinking add to `four-flopturn`", thinks)
    S.show("The same by plain chips", S.pool(got, "chips"))
    S.show("Changed moves less plain chips, session by session", S.pool(got, "gap"))
    print()
    for name, most in (("fcpa6", 5), ("wide-t", 20)):
        f = S.attacker(new[name], ["both"], "both")
        print(f"Attacker {name}: wins {S.say(f)} more than from the same bot without its thinking, the limit is {most}, 2.06 errors included: {'holds' if f[0] + 2.06 * f[1] <= most else 'BROKEN'}")
    for name in ("check-bad", "check-strong", "check-weak"):
        moves, chips = (S.mean("", S.of(new[name], ["thinker"], g)) for g in (lambda a: a("thinker")["ways"][2 if name == "check-strong" else 1], lambda a: a("thinker")["chips"]))
        print(f"{name}: {S.say(moves.figure())} by changed moves, {S.say(chips.figure())} by plain chips, {S.say((moves - chips).figure())} apart")
    for what, p, beside in (("the whole bot over today's best", whole, [bare]), ("guess and thinking on `four-flopturn`", thinks, [])):
        wins, broken = S.limits(p, *beside)
        print(f"{what}: clear win at {' and '.join(wins) or 'nothing'}; limits broken: {'; '.join(broken) or 'none'}")
