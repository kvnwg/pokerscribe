"""Old exams through the new program (README.md, "The proof"). Old rows only, no game, $0.

    python3.11 replay.py            # told and both bots of braver, three ways; says SAME or TURNED for every word
    python3 replay.py luck TRIES    # the leads taken out and the sessions drawn again (needs numpy)

What a plan knew before its first hand stands in KNEW, with the page and line it comes from. Nothing there was taken from the rows."""
import copy
import importlib.util
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, ROOT)
from tools.exam import looks as L      # noqa: E402
from tools.exam import sizing as S     # noqa: E402

KNEW = {
    # Leads: what planning ahead brought on the real file before the exam (council/rest/PLANNING_BUILD.md, the table on top); at the mixed tables "about 17" (told/PLAN.md, "Hands"); level among strangers.
    # Hours: told/PLAN.md, "What it costs", one bot typed in: mixed 133.9, strong 50.1, weak 161.4.
    "told": {"leads": {"mixed": 17.0, "formula": 47.5, "amateur": 43.4, "learned": 15.4, "strangers": 0.0}, "hours": 345.4},
    # Leads: the line of braver/PLAN.md that its chances are reckoned with, +25, +10, +25; level among strong files. Hours: its sizes, `sizes.py`: worked out below from its settings.
    "braver": {"leads": {"weak": 20.0, "formula": 25.0, "amateur": 10.0, "learned": 25.0, "strangers": 0.0}, "hours": None},
}


def program(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def three(name, figs, lead, tables, above, more):
    """A limit against today's best, the bot without its thinking and the fixed file: the same hands, and what is known between the three."""
    return [{"name": f"{name}, against {whom}", "tables": tables, "above": above, "known": [[f.mean, f.se] for f in known if f.mean or f.se], "errors": 1.96, "lead": lead} for whom, known in more]


def even(names):
    return {n: 1 / len(names) for n in names}


def told():
    """(design with the old sizes, rows, the old words, all core hours of the exam)."""
    T = program("told_exam", "docs/research/runs/exam/told/told.py")
    K, cfg = T.K, T.K.settings()
    all_, got, knew = T.parts(cfg), T.load(cfg), KNEW["told"]
    figs, wrong = T.measured(cfg, got, all_)
    assert not wrong, wrong
    said, _ = T.judged(cfg, figs)
    d = {"session": cfg["session"], "noise look": False, "futility": False, "hours": knew["hours"], "kinds": {}, "tables": {}, "wins": {}, "limits": []}
    rows = {}
    for n, p in all_.items():
        if p["kind"] not in ("mixed", "weak", "strong") or {"again", "shown"} & set(p):
            continue
        kind = T.key_of(cfg, p)
        seconds = cfg["seconds"][kind]
        d["kinds"][kind] = {"noise": cfg["noise"][kind], "seconds": seconds[0] if isinstance(seconds, list) else seconds}
        d["tables"][n] = {"kind": kind, "win" if p["kind"] == "mixed" else "once": p["sessions"]}
        w, r = T.best_way(cfg, p), got[n][1]
        rows[n] = [[r[i]["arms"][0]["ways"][w] / r[i]["hands"], r[i]["seconds"], r[i]["hands"]] for i in sorted(r)]
    mixed = lambda t: [n for n, p in all_.items() if n in d["tables"] and p["kind"] == "mixed" and p["test"] == t]
    d["wins"]["mixed tables"] = {str(t): [{"name": "the 24 mixed tables", "tables": even(mixed(t)), "errors": 2.5, "looks": True, "lead": knew["leads"]["mixed"]}] for t in (1, 2)}
    thinking, file, before = T.without_thinking(cfg), T.B.known(cfg, "that bot over the fixed file"), T.before(cfg)
    against = lambda x, first: [("today's best", first), ("the bot without its thinking", [*first, thinking[x]]), ("the fixed file", [*first, thinking[x], file[x]])]
    for k in cfg["weak"]:
        d["limits"] += three(f"five of {k}", figs, knew["leads"][k], even([f"{k}-1", f"{k}-2"]), cfg["limits"]["weak"], against(k, [before[k]]))
    d["limits"] += three("the strangers", figs, 0.0, even([f"{t}-{x}" for t in cfg["strangers"] for x in (1, 2)]), cfg["limits"]["strong"], against("strangers", []))
    old = {("mixed tables", str(t)): T.over(cfg, figs, tests=(t,)) for t in (1, 2)}
    old_words = {k: f.z >= K.CLEAR for k, f in old.items()}
    for c in d["limits"]:
        old_words[c["name"]] = pooled_old(figs, K, c).low > c["above"]
    spent = sum(r["seconds"] for _, rs in got.values() for r in rs.values()) / 3600
    return d, rows, old_words, old, said == "passes", spent


def pooled_old(figs, K, c):
    """The same line by the old reader's own figures."""
    f = K.average([figs[t] for t in c["tables"]])
    return sum((K.Fig(*x) for x in c["known"]), f)


def braver(which):
    B = program("braver_exam", "docs/research/runs/exam/braver/braver.py")
    K, cfg = B.K, B.K.settings()
    all_, got, knew = B.parts(cfg), K.load(), KNEW["braver"]
    one, mine = B.only(cfg, got, which)
    figs, wrong = B.measured(one, mine, B.parts(one))
    assert not wrong, wrong
    said, why, out, _ = B.judged(one, figs)
    d = {"session": cfg["session"], "noise look": False, "futility": False, "hours": 0.0, "kinds": {}, "tables": {}, "wins": {}, "limits": []}
    rows = {}
    for n, p in all_.items():
        if p["kind"] not in ("weak", "strong") or "again" in p:
            continue
        kind = p["table"] if p["kind"] == "weak" else "strong"
        # Two bots on the same cards: the seconds of both, as its own `hours_of` reckons. A free machine's core is slower than the rented one they were measured on.
        d["kinds"][kind] = {"noise": cfg["noise"][kind], "seconds": 2 * cfg["seconds"][kind] * cfg["free machine"]["slower"]}
        d["tables"][n] = {"kind": kind, "win": p["sessions"], "once": p["sessions"]}
        w, r = K.best_way(cfg, p), mine[n][1]
        rows[n] = [[r[i]["arms"][0]["ways"][w] / r[i]["hands"], r[i]["seconds"], r[i]["hands"]] for i in sorted(r)]
    d["hours"] = sum(S.hours(d).values())
    lead = {"weak": knew["leads"]["weak"], "strong": None}
    for q in ("weak", "strong"):
        d["wins"][f"{q} tables"] = {str(t): [{"name": f"all {q} tables", "tables": even([f"{x}-{t}" for x in cfg[q]]), "errors": 2.5, "looks": True, "lead": lead[q]}] for t in (1, 2)}
    d["wins"]["strong tables"]["both"] = [{"name": "the strangers alone", "tables": even([f"{x}-{t}" for x in cfg["strangers"] for t in (1, 2)]), "errors": 2.0, "looks": False, "lead": None}]
    over, fixed = B.known(cfg, "today's best over the bot without its thinking"), B.known(cfg, "that bot over the fixed file")
    against = lambda x: [("today's best", []), ("the bot without its thinking", [over[x]]), ("the fixed file", [over[x], fixed[x]])]
    for k in cfg["weak"]:
        d["limits"] += three(f"five of {k}", figs, knew["leads"][k], even([f"{k}-1", f"{k}-2"]), cfg["limits"]["weak"], against(k))
    for x, words in (("strong", "all strong files"), ("strangers", "the strangers")):
        d["limits"] += three(words, figs, 0.0, even([f"{t}-{n}" for t in cfg[x] for n in (1, 2)]), cfg["limits"]["strong"], against(x))
    old = {(f"{q} tables", str(t)): out[f"{q}-{t}"] for q in ("weak", "strong") for t in (1, 2)}
    old_words = {k: f.z >= K.CLEAR for k, f in old.items()}
    old_words["strong tables", "both"] = out["strangers"].z >= K.STRANGER
    for c in d["limits"]:
        old_words[c["name"]] = pooled_old(figs, K, c).low > c["above"]
    spent = sum(r["seconds"] for _, rs in got.values() for r in rs.values()) / 3600
    return d, rows, old_words, old, said.startswith("passes"), spent


# --- the three ways ------------------------------------------------------------------------------------------

def capped(d, rows):
    """There are no more rows than were played. Where the rule asks for more, what is there has to do."""
    short = {}
    for t, x in d["tables"].items():
        for k in ("win", "once"):
            if x.get(k, 0) > len(rows[t]):
                short[t] = max(short.get(t, 0), x[k])
                x[k] = len(rows[t])
    return d, short


def ways(d, rows):
    """(what, design, the sizes that the rows couldn't give) for the looks alone, with new sizes, and with the look at the noise."""
    yield ("the looks alone, old sizes", d, {})
    new, _ = S.within(d, d["hours"])
    new, short = capped(new, rows)
    yield ("with the new sizes", new, short)
    split, page = S.noise_look({**copy.deepcopy(new), "noise look": True}, rows)
    split, more = capped(split, rows)
    short = {**short, **more}
    split["page"] = page
    yield ("with the look at the noise", split, short)


def reckoned(n, short, d, rows):
    """Core hours of what the rule asked for beyond the rows that there are, at the rows' own seconds. Only where the exam really went to the end of them."""
    out = 0.0
    for t, want in short.items():
        if n.get(t, 0) >= len(rows[t]):
            out += (want - len(rows[t])) * sum(x[1] for x in rows[t]) / len(rows[t]) / 3600
    return out


def played(state, rows):
    """Sessions of each table until it could stop."""
    out = {}
    again = L.State(state.design)
    for j in range(1, state.round + 1):
        for t, n in again.to_play(j).items():
            out[t] = max(out.get(t, 0), n)
        L.look(again, rows, j)
    return out


def one(name, made, enough=False):
    """Three ways of reading one bot's rows, each word held against the old page's."""
    d, rows, words, old, passed, _ = made
    d = {**d, "one win is enough": enough}
    figures = L.Rows({t: [x[0] for x in r] for t, r in rows.items()})
    for (q, t), f in old.items():       # the new program's figures are the old reader's, to the last digit
        mine = L.pooled(figures, d["wins"][q][t][0], figures.have)
        assert math.isclose(mine.mean, f.mean, abs_tol=1e-9) and math.isclose(mine.se, f.se, abs_tol=1e-9), (q, t)
    of = lambda n: sum(sum(x[1] for x in rows[t][:k]) for t, k in n.items()) / 3600
    whole = of({t: len(r) for t, r in rows.items()})
    print(f"\n### {name}{', one win is enough' if enough else ''}\n\n| How it is read | Words that turned | Verdict | Core hours of {whole:.0f} | The rule asked for so many more than there are rows | When it was settled |\n| --- | --- | --- | ---: | ---: | --- |")
    out = {}
    for what, new, short in ways(d, rows):
        state = L.follow(new, figures)
        assert state.over(), (state.missing, state.round)
        turned = [f"{q}, test {t}" for q in new["wins"] for t in new["wins"][q] if state.test(q, t) != L.ON and (state.test(q, t) == L.YES) != words[q, t]]
        turned += [c["name"] for i, c in enumerate(new["limits"]) if (state.held[i][0] == L.YES) != words[c["name"]]]
        said, n = L.verdict(state)[0], played(state, figures)
        when = "; ".join(f"{q} {t}: {state.test(q, t)}" + (f", round {max(at)}" if (at := [j for (a, b, _), (_, j) in state.said.items() if (a, b) == (q, t)]) else "") for q in new["wins"] for t in new["wins"][q])
        out[what] = {"n": n, "design": new, "short": short, "turned": turned, "same": (said == "passes") == passed}
        print(f"| {what} | {', '.join(turned) or 'none'} | {said}: {'THE SAME' if out[what]['same'] else 'TURNED'} | {of(n):.0f} | {reckoned(n, short, new, rows):.0f} | {when} |")
    return out, whole


def main():
    made = told()
    out, _ = one("told", made)
    print("\n" + out["with the look at the noise"]["design"]["page"])
    for enough in (False, True):
        both = {x: one(f"braver, bot {x}", m, enough) for x, m in ((x, braver(x)) for x in "AB")}
        rows = braver("A")[1]
        print("\nBoth bots sat in one run, so a table stops only when neither needs it:")
        for what in both["A"][0]:
            n, short = {}, {}
            for x in "AB":
                for into, key in ((n, "n"), (short, "short")):
                    for t, k in both[x][0][what][key].items():
                        into[t] = max(into.get(t, 0), k)
            h = sum(sum(x[1] for x in rows[t][:k]) for t, k in n.items()) / 3600
            print(f"- {what}: {h:.0f} of {both['A'][1]:.0f} core hours, and {reckoned(n, short, None, rows):.0f} that the rows don't have")


if __name__ == "__main__":
    main()
