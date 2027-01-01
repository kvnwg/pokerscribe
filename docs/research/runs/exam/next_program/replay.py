"""Old exams through the new program (README.md, "The proof"). Old rows only, no game, $0.

    python3.11 replay.py            # told and both bots of braver, three ways; says SAME or TURNED for every word
    python3.11 replay.py locked             # told and braver once more with the limits in looks: what the owner's yes would save. Old rows, for that decision alone
    python3 replay.py luck told|braver-A|braver-B TRIES    # the leads taken out and the sessions drawn again (needs numpy)
    python3.11 replay.py four ROWS-FIVE     # the exam of the whole new bot; ROWS-FIVE: kit/rows-FIVE out of commit 0d6220fc7 (README.md says how)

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
from tools.exam import bars as B       # noqa: E402
from tools.exam import looks as L      # noqa: E402
from tools.exam import sizing as S     # noqa: E402

KNEW = {
    # Leads: what planning ahead brought on the real file before the exam (council/rest/PLANNING_BUILD.md, the table on top); at the mixed tables "about 17" (told/PLAN.md, "Hands"); level among strangers.
    # Hours: told/PLAN.md, "What it costs", one bot typed in: mixed 133.9, strong 50.1, weak 161.4.
    "told": {"leads": {"mixed": 17.0, "formula": 47.5, "amateur": 43.4, "learned": 15.4, "strangers": 0.0}, "hours": 345.4},
    # Leads: the line of braver/PLAN.md that its chances are reckoned with, +25, +10, +25; level among strong files. Hours: its sizes, `sizes.py`: worked out below from its settings.
    # FOUR's lead is a sum with two pieces of older rows, whose errors no new hand makes smaller. The rule for the sizes says so and refuses, so only the looks are tried on it.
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
    B = program("braver_exam", "docs/research/runs/exam/braver/braver.py")      # noqa: N806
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


def packed(folder, names):
    """The rows of a kit's archives without the hands one by one, which are nearly all of their memory."""
    import glob
    import tarfile
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.from-*.tar.xz"))):
        name = os.path.basename(path).split(".from-")[0]
        if name not in names:
            continue
        with tarfile.open(path) as tar:
            for m in tar:
                if m.name.endswith(".jsonl") and not os.path.basename(m.name).startswith("._"):
                    for line in tar.extractfile(m):
                        r = json.loads(line)
                        r.pop("each", None)
                        out.setdefault(name, {})[r["number"]] = r
    return out


def four(rows_five):
    """The whole new bot of ../thinker/RESULTS_FOUR.md, two questions on the same hands: it against today's best, and its thinking by itself."""
    kit = "docs/research/runs/exam/thinker/kit"
    sys.path.insert(0, os.path.join(ROOT, kit))
    os.environ["EXAM"] = "FOUR"
    import kit as K
    import new_file as N
    cfg, was = (K.settings(os.path.join(ROOT, kit, f"settings-{x}.json")) for x in ("FOUR", "FIVE"))
    all_ = {n: p for n, p in K.parts(cfg).items() if p["kind"] in ("strong", "weak", "alone") and "again" not in p}
    old_parts = K.parts(was)
    got, before = packed(os.path.join(ROOT, kit, "rows-FOUR"), all_), packed(rows_five, all_)
    file_alone, both = N.rented(cfg)
    cfg = {**cfg, "known": {**cfg["known"], **N.over_fixed(cfg, file_alone, both)}}
    lead_of, known, lim = N.leads(cfg, both), K.known({**cfg}), cfg["limits"]
    tables = {n: p for n, p in all_.items() if not p.get("best")}
    share = lambda p: cfg["council's own part"]["rented"][p["kind"]]
    design = lambda: {"session": cfg["session"], "noise look": False, "futility": False, "hours": 0.0, "kinds": {}, "tables": {}, "wins": {}, "limits": []}
    whole, thinks, rows = design(), design(), {"whole": {}, "thinking": {}}
    piece = {"best": {}, "bare": {}}        # what stands beside this exam's own hands at each table: the file's lead, less what thinking adds to today's best
    for n, p in tables.items():
        w, bots, seconds = K.best_way(cfg, p), K.names_of(cfg, p), {k: r["seconds"] for k, r in got[n].items()}
        adds, first = N.sessions(got[n], bots, "both", "council", w, share(p)), lead_of[p["kind"], p["table"], p["test"]]
        council = N.sessions(got[n], bots, "council", "council", w, share(p))
        if "best-" + n in got:              # today's best sat on the same cards
            beside = got["best-" + n]
            assert sorted(beside) == sorted(adds), n
            best = N.sessions(beside, K.names_of(cfg, all_["best-" + n]), "both", "council", w, share(p))
            adds, at = {k: x - best[k] for k, x in adds.items()}, first
            seconds = {k: s + beside[k]["seconds"] for k, s in seconds.items()}
        else:
            x = L.of_sessions(list(N.sessions(before[n], K.names_of(was, old_parts[n]), "both", "council", w, share(p)).values()))
            at = K.Fig(first.mean - x.mean, math.hypot(first.se, x.se))
        piece["best"][n] = at
        rows["whole"][n] = [[adds[k], seconds[k], got[n][k]["hands"]] for k in sorted(adds)]
        plain = N.sessions(got[n], bots, "both", "council", w)
        rows["thinking"][n] = [[plain[k], seconds[k], got[n][k]["hands"]] for k in sorted(plain)]
        for d in (whole, thinks):
            kind = f"{p['kind']} {p['table']}"
            d["kinds"][kind] = {"noise": 1.0, "seconds": 1.0}       # the same in every table's looks, so neither says anything here
            d["tables"][n] = {"kind": kind, "win": p["sessions"], "once": p["sessions"]}
    del council
    beside = lambda names: [[sum(piece["best"][x].mean for x in names) / len(names), math.sqrt(sum(piece["best"][x].se ** 2 for x in names)) / len(names)]]
    of = lambda names, what="": [f"{what}{x}-{t}" for x in names for t in (1, 2)]
    for d, add in ((whole, beside), (thinks, lambda names: [])):
        for q in ("strong", "weak"):
            d["wins"][f"{q} tables"] = {str(t): [{"name": f"all {q} tables", "tables": even([f"{x}-{t}" for x in cfg[q]]), "known": add([f"{x}-{t}" for x in cfg[q]]), "errors": 2.5, "looks": True}] for t in (1, 2)}
        names = of(cfg["strangers"])
        d["wins"]["strong tables"]["both"] = [{"name": "the strangers alone", "tables": even(names), "known": add(names), "errors": K.STRANGER, "looks": False}]
        places = [(k, k, of([k]), "above", lim["weak"]) for k in cfg["weak"]] + [("strong", "all strong files", of(cfg["strong"]), "above", lim["strong"]), ("strangers", "the strangers", of(cfg["strangers"]), "above", lim["strong"])]
        places += [("alone", "one alone", of(cfg["strong"], "alone-"), "below", lim["alone"]), ("alone strangers", "one stranger alone", of(cfg["strangers"], "alone-"), "below", lim["alone"])]
        for k, words, names, side, line in places:
            d["limits"].append({"name": f"{words}, against today's best", "tables": even(names), "known": add(names), side: line, "errors": 1.96})
            if d is thinks:
                f = known[k]
                d["limits"].append({"name": f"{words}, against the fixed file", "tables": even(names), "known": [[f.mean, f.se]], side: line, "errors": 1.96})
    return whole, thinks, rows


def main_four(rows_five):
    """The page's own figures again, and its words by four looks: with the old sizes, without and with the futility stop."""
    whole, thinks, rows = four(rows_five)
    with open(os.path.join(ROOT, "docs/research/runs/exam/thinker/results/FOUR/reading.txt"), encoding="utf-8") as f:
        page = f.read()
    out = {}
    for name, d, r, passed in (("the whole bot against today's best", whole, rows["whole"], False), ("its thinking by itself", thinks, rows["thinking"], True)):
        figures = L.Rows({t: [x[0] for x in y] for t, y in r.items()})
        print(f"\n### FOUR, {name}\n\n| All hands | |\n| --- | ---: |")
        full = {}
        for q, tests in d["wins"].items():
            for t, (c,) in tests.items():
                full[q, t] = L.pooled(figures, c, figures.have)
                print(f"| {q}, {t}: {c['name']} | {full[q, t]} |")
                assert d is thinks and t != "both" or f"{full[q, t]}" in page, (q, t)       # the old page prints the thinking for both tests together only
        for futility in (False, True):
            new = {**d, "futility": futility}
            state = L.follow(new, figures)
            assert state.over(), (state.missing, state.round)
            turned = [k for k, f in full.items() if state.test(*k) != L.ON and (state.test(*k) == L.YES) != (f.z >= new["wins"][k[0]][k[1]][0]["errors"])]
            turned += [c["name"] for i, c in enumerate(d["limits"]) if state.held.get(i, (L.YES,))[0] != L.YES]     # the old page: no limit is broken
            n = out[name, futility] = played(state, figures)
            print(f"\n{'With' if futility else 'Without'} the futility stop: words that turned: {', '.join(map(str, turned)) or 'none'}; {'THE SAME' if (L.verdict(state)[0] == 'passes') == passed else 'TURNED'}; "
                  + "; ".join(f"{q} {t}: {state.test(q, t)}, round {state.said[q, t, 0][1]}" for q, t in full if (q, t, 0) in state.said))
    r = rows["whole"]
    of = lambda n: sum(sum(x[1] for x in r[t][:k]) for t, k in n.items()) / 3600
    print("\nThe new bot had to pass both questions, so once the first is settled no, everything can stop: " + ", ".join(f"{of(out[k]):.0f} core hours {'with' if k[1] else 'without'} the futility stop" for k in out if k[0].startswith("the whole")))
    for futility in (False, True):
        a, b = (out[k] for k in out if k[1] == futility)
        print(f"\n{'With' if futility else 'Without'} the futility stop, both questions on the same hands: {of({t: max(a.get(t, 0), b.get(t, 0)) for t in r}):.0f} of {of({t: len(x) for t, x in r.items()}):.0f} core hours")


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
    again = L.State(state.design, state.limits_in_looks)
    for j in range(1, state.round + 1):
        for t, n in again.to_play(j).items():
            out[t] = max(out.get(t, 0), n)
        L.look(again, rows, j)
    return out


def looked(design, rows):
    """An old exam with its limits in looks. Only here and in the draws, on rows whose verdict stands for good; an exam goes through ``L.follow``, which asks for the owner's yes."""
    state = L.State(design, True)
    for j in range(1, L.ROUNDS + 1):
        if not state.to_play(j):
            break
        L.look(state, rows, j)
        state.round = j
    return state


def one(name, made, enough=False, locked=False):
    """Three ways of reading one bot's rows, each word held against the old page's."""
    d, rows, words, old, passed, _ = made
    d = {**d, "one win is enough": enough}
    figures = L.Rows({t: [x[0] for x in r] for t, r in rows.items()})
    for (q, t), f in old.items():       # the new program's figures are the old reader's, to the last digit
        mine = L.pooled(figures, d["wins"][q][t][0], figures.have)
        assert math.isclose(mine.mean, f.mean, abs_tol=1e-9) and math.isclose(mine.se, f.se, abs_tol=1e-9), (q, t)
    of = lambda n: sum(sum(x[1] for x in rows[t][:k]) for t, k in n.items()) / 3600
    whole = of({t: len(r) for t, r in rows.items()})
    print(f"\n### {name}{', one win is enough' if enough else ''}{', the limits in looks' if locked else ''}\n\n| How it is read | Words that turned | Verdict | Core hours of {whole:.0f} | The rule asked for so many more than there are rows | When it was settled |\n| --- | --- | --- | ---: | ---: | --- |")
    out = {}
    for what, new, short in ways(d, rows):
        state = looked(new, figures) if locked else L.follow(new, figures)
        assert state.over(), (state.missing, state.round)
        turned = [f"{q}, test {t}" for q in new["wins"] for t in new["wins"][q] if state.test(q, t) != L.ON and (state.test(q, t) == L.YES) != words[q, t]]
        turned += [c["name"] for i, c in enumerate(new["limits"]) if (state.held[i][0] == L.YES) != words[c["name"]]]
        said, n = L.verdict(state)[0], played(state, figures)
        when = "; ".join(f"{q} {t}: {state.test(q, t)}" + (f", round {max(at)}" if (at := [j for (a, b, _), (_, j) in state.said.items() if (a, b) == (q, t)]) else "") for q in new["wins"] for t in new["wins"][q])
        out[what] = {"n": n, "design": new, "short": short, "turned": turned, "same": (said == "passes") == passed}
        print(f"| {what} | {', '.join(turned) or 'none'} | {said}: {'THE SAME' if out[what]['same'] else 'TURNED'} | {of(n):.0f} | {reckoned(n, short, new, rows):.0f} | {when} |")
    return out, whole


# --- no more luck than one look --------------------------------------------------------------------------------

def luck(made, tries, seed=20261231):
    """The leads taken out of every table and its sessions drawn again, with replacement: how often does a question pass that has nothing to find, and how often does a limit let a bot
    through that sits right on its line? The real program reads every draw, the look at the noise too. One look reads the same draws at the plan's sizes."""
    import numpy as np
    from tools import sequential
    dice, seen = np.random.default_rng(seed), {}

    def bars(times, alpha, points=B.POINTS):       # the bars from tools/sequential.py itself: the same to four figures (tests/test_looks.py), and quicker
        if (times, alpha) not in seen:
            seen[times, alpha] = tuple(sequential.spending_bars(np.array(times), alpha, points=points)) if len(times) > 1 else (B.turned(alpha),)
        return seen[times, alpha]
    L.B.spending = bars
    old, rows, *_ = made
    plan, _ = S.within(old, old["hours"])
    pool = {}
    for t, r in rows.items():
        x = np.array([[f, s, h] for f, s, h in r])
        x[:, 0] -= x[:, 0].mean()
        pool[t] = x

    class Drawn(L.Rows):
        """Sessions drawn as they are asked for."""

        def __init__(self):
            self.x, self.seen = {}, {}

        def upto(self, t, n):
            x = self.x.get(t)
            if x is None or len(x) < n:
                more = pool[t][dice.integers(0, len(pool[t]), max(n, 8) - (0 if x is None else len(x)))]
                self.x[t] = x = more if x is None else np.concatenate([x, more])
            return x[:n]

        def fig(self, t, n):
            if (t, n) not in self.seen:
                y = self.upto(t, n)[:, 0]
                self.seen[t, n] = L.Fig(float(y.mean()), float(y.std(ddof=1)) / math.sqrt(n) if n > 1 else math.inf)
            return self.seen[t, n]

        def have(self, t):
            return 10 ** 9

    def read(d, drawn, in_looks=False):
        """The words of every win condition and every limit, each to its end, whatever the others say."""
        wins, line = L.State({**d, "limits": []}), {**d, "wins": {}, "limits": [{**c, "above": sum(m for m, _ in c["known"])} for c in d["limits"]]}
        limits = L.State(line, in_looks)
        for j in range(1, L.ROUNDS + 1):
            L.look(wins, drawn, j)
            L.look(limits, drawn, j)
        return {k: w == L.YES for k, (w, _) in wins.said.items()}, {i: w == L.YES for i, (w, _) in limits.held.items()}

    first = {t: max(L.ends(x)[0], L.once_by(x, 1)) for t, x in plan["tables"].items()}
    count = {}

    def note(way, name, what):
        n = count.setdefault((way, name), [0, 0])
        n[0], n[1] = n[0] + what, n[1] + 1
    for _ in range(tries):
        drawn = Drawn()
        split, _ = S.noise_look({**plan, "noise look": True}, {t: drawn.upto(t, n).tolist() for t, n in first.items()})
        for q, tests in plan["wins"].items():
            for t, all_ in tests.items():
                for i, c in enumerate(all_):
                    size = (lambda x: old["tables"][x]["win"]) if c.get("looks") else (lambda x: old["tables"][x]["once"])
                    note("one look, old sizes", (q, t, i), L.pooled(drawn, c, size).z >= c["errors"])
        for way, d in (("four looks, new sizes", plan), ("with the look at the noise", split)):
            for in_looks in (False, True):
                won, held = read(d, drawn, in_looks)
                for k, w in won.items() if not in_looks else ():
                    note(way, k, w)
                for i, h in held.items():
                    note(way + (", limits in looks" if in_looks else ""), d["limits"][i]["name"], h)
    ways_ = ["one look, old sizes", "four looks, new sizes", "with the look at the noise"]
    print(f"{tries:,} draws. Every bar that was used: {len(seen)} sets.\n\n| Win question, with nothing to find | " + " | ".join(ways_) + " | More than one look |\n| --- | ---: | ---: | ---: | ---: |")
    for k in [k for w, k in count if w == ways_[0]]:
        p = [count[w, k][0] / count[w, k][1] for w in ways_]
        most = max(p[1:]) - p[0]
        print(f"| {k[0]}, test {k[1]} | " + " | ".join(f"{100 * x:.3f}% ± {100 * math.sqrt(x * (1 - x) / tries):.3f}" for x in p) + f" | {100 * most:+.3f} points: {'holds' if most <= 0.001 else 'TOO MUCH'} |")
    ways_ = [ways_[1], ways_[1] + ", limits in looks", ways_[2], ways_[2] + ", limits in looks"]
    print("\n| A bot right on the line of this limit gets through | " + " | ".join(ways_) + " |\n| --- | ---: | ---: | ---: | ---: |")
    for c in plan["limits"]:
        print(f"| {c['name']} | " + " | ".join(f"{100 * count[w, c['name']][0] / count[w, c['name']][1]:.2f}%" for w in ways_) + " |")


def main():
    if sys.argv[1:2] == ["luck"]:
        which, tries = sys.argv[2], int(sys.argv[3])
        return luck(told() if which == "told" else braver(which[-1]), tries)
    if sys.argv[1:2] == ["four"]:
        return main_four(sys.argv[2])
    locked = sys.argv[1:2] == ["locked"]
    made = told()
    out, _ = one("told", made, locked=locked)
    if not locked:
        print("\n" + out["with the look at the noise"]["design"]["page"])
    for enough in (False, True):
        both = {x: one(f"braver, bot {x}", m, enough, locked) for x, m in ((x, braver(x)) for x in "AB")}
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
