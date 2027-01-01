"""The next exam's program (docs/research/runs/exam/next_program/README.md): four looks at the wins, one reading of the limits, the sizes, and the look at the noise. No exam's rows are read here."""
import ast
import copy
import io
import json
import math
import random
import re
import tokenize
from pathlib import Path

import pytest

from tools import sequential as Q
from tools.exam import bars as B
from tools.exam import looks as L
from tools.exam import sizing as S

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "docs/research/runs/exam/next_program"
PROGRAMS = [ROOT / "tools/exam/bars.py", ROOT / "tools/exam/looks.py", ROOT / "tools/exam/sizing.py", RUN / "replay.py"]
WIN = B.above(2.5)
LIMIT = B.above(1.96)


def even(*names):
    return {n: 1 / len(names) for n in names}


def design(**more):
    """Two tests of one win at two kinds of weak tables, a second win among strangers, a limit for each and an attacker."""
    weak = {t: [{"name": "all weak tables", "tables": even(f"a-{t}", f"b-{t}"), "errors": 2.5, "looks": True, "lead": 20}] for t in ("1", "2")}
    strong = {"1": [{"name": "the strangers", "tables": even("s-1"), "errors": 2.5, "looks": True, "lead": 2}]}
    d = {"session": 300, "noise look": False, "futility": False, "one win is enough": False, "hours": 500,
         "kinds": {"a": {"noise": 6.0, "seconds": 4.0}, "b": {"noise": 9.0, "seconds": 1.0}, "s": {"noise": 1.0, "seconds": 0.5}, "x": {"noise": 0.5, "seconds": 2.0}},
         "tables": {**{f"{k}-{t}": {"kind": k, "win": 48, "once": 24} for k in "ab" for t in (1, 2)}, "s-1": {"kind": "s", "win": 80, "once": 100}, "x": {"kind": "x", "once": 40, "fixed": True}},
         "wins": {"weak tables": weak, "strong tables": strong},
         "limits": [{"name": "five of a", "tables": even("a-1", "a-2"), "above": -2.0, "known": [], "errors": 1.96, "lead": 20},
                    {"name": "five of b", "tables": even("b-1", "b-2"), "above": -2.0, "known": [[1.0, 0.5]], "errors": 1.96, "lead": 20},
                    {"name": "the strangers' limit", "tables": even("s-1"), "above": -0.75, "known": [], "errors": 1.96, "lead": 2},
                    {"name": "the attacker", "tables": even("x"), "below": 5.0, "known": [], "errors": 1.645}]}
    return {**d, **more}


def rows(d, lead=0.0, seed=1, sessions=None, noise=1.0):
    """Every table's sessions, with this lead (one for all, or by table)."""
    dice, out = random.Random(seed), {}
    for t, x in d["tables"].items():
        n = max(x.get("win", 0), x.get("once", 0)) if sessions is None else sessions
        off = noise * 100 * d["kinds"][x["kind"]]["noise"] / math.sqrt(d["session"])
        at = lead.get(t, 0.0) if isinstance(lead, dict) else lead
        out[t] = [dice.gauss(at, off) for _ in range(n)]
    return out


# --- the bars ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("times", [(0.25, 0.5, 0.75, 1.0), (0.11, 0.42, 0.7, 1.0), (0.5, 1.0), (0.05, 0.08, 0.95, 1.0)])
@pytest.mark.parametrize("alpha", [WIN, LIMIT])
def test_the_bars_are_the_other_programs(times, alpha):
    for mine, theirs in zip(B.spending(times, alpha), Q.spending_bars(list(times), alpha), strict=True):
        assert mine == pytest.approx(theirs, abs=1e-4 if theirs < 6 else 0.01)       # beyond 6 errors nobody gets


def test_the_rules_own_bars():
    quarters = (0.25, 0.5, 0.75, 1.0)
    assert [round(b, 2) for b in B.spending(quarters, WIN)] == [5.35, 3.70, 2.96, 2.53]
    assert [round(b, 3) for b in B.spending(quarters, LIMIT)] == [4.333, 2.963, 2.359, 2.014]
    assert B.spending((1.0,), WIN) == pytest.approx((2.5,), abs=1e-9)
    for wrong in ((0.5, 0.5, 1.0), (0.0, 1.0), (0.5, 0.9), ()):
        with pytest.raises(ValueError):
            B.spending(wrong, WIN)


@pytest.mark.parametrize("look,z,floors", [(0, 6.0, None), (1, 3.9, None), (2, 3.1, (None, 0.0, 0.0, None)), (3, 2.7, None)])
def test_the_lead_without_the_flattery_is_the_other_programs(look, z, floors):
    times = (0.25, 0.5, 0.75, 1.0)
    bars = B.spending(times, WIN)
    theirs = Q.median_unbiased(list(times), list(bars), look, z, None if floors is None else [-math.inf if f is None else f for f in floors])
    mine = B.corrected(times, bars, look, z, floors)
    assert mine == pytest.approx(theirs, abs=0.002)
    assert mine < z / math.sqrt(times[look]) + 1e-6        # an early stop flatters


# --- what a look says ---------------------------------------------------------------------------------------------

def test_a_look_says_words_and_never_a_figure():
    """Two exams whose leads are far apart, and whose words are the same: the pages are the same to the letter."""
    d = design()
    pages = [L.words(L.follow(d, L.Rows(rows(d, lead={**dict.fromkeys(d["tables"], at), "s-1": 0.0}, seed=seed)), until=1)) for at, seed in ((60, 1), (95, 2))]
    assert pages[0] == pages[1]
    assert "| weak tables | 1 | **settled yes** |" in pages[0] and "| strong tables | 1 | **go on** |" in pages[0]
    assert not re.search(r"±|\d\.\d|bb|error", pages[0])
    assert set(re.findall(r"\*\*(settled yes|settled no|go on)\*\*", pages[0])) <= {L.YES, L.NO, L.ON}
    with pytest.raises(SystemExit, match="isn't over"):
        L.last_page(L.follow(d, L.Rows(rows(d)), until=1), L.Rows(rows(d)))


def test_a_look_waits_until_every_table_has_its_round():
    d = design()
    x = rows(d, lead=60)
    first = {t: n[:max(L.ends(d["tables"][t])[0] if d["tables"][t].get("win") else 0, L.once_by(d["tables"][t], 1))] for t, n in x.items()}
    first["b-2"] = first["b-2"][:-3]
    state = L.follow(d, L.Rows(first))
    assert (state.round, state.missing, state.said) == (0, {"b-2": 3}, {})
    page = L.words(state)
    assert "Round 1 isn't whole yet. Sessions missing: b-2 3." in page and "settled" not in page
    first["b-2"] = x["b-2"][:12]
    assert L.follow(d, L.Rows(first)).round == 1


def test_a_round_has_every_table_alike():
    for most in (4, 7, 24, 40, 101):
        ends = L.ends({"win": most})
        assert len(ends) == 4 and ends[-1] == most and ends == sorted(ends) and abs(ends[0] - most / 4) < 1
    assert L.ends({"win": 40, "first": 6}) == [6, 17, 29, 40]
    assert L.ends({"win": 3, "first": 6}) == [6, 6, 6, 6]       # what has been played stays
    assert [L.once_by({"once": 24}, j) for j in (1, 2, 3, 4)] == [6, 12, 18, 24]


def test_the_same_rows_say_the_same_and_hands_played_ahead_change_nothing():
    d = design()
    whole = rows(d, lead=9, seed=5)
    for j in (1, 2, 3):
        until = L.follow(d, L.Rows(whole), until=j)
        cut = {t: x[:max(L.ends(d["tables"][t])[j - 1] if d["tables"][t].get("win") else 0, L.once_by(d["tables"][t], j))] for t, x in whole.items()}
        short, late = L.follow(d, L.Rows(cut)), L.follow(d, L.Rows(whole))
        assert short.said == until.said and short.held == until.held
        assert {k: v for k, v in late.said.items() if v[1] <= j} == until.said


def test_each_test_has_its_own_looks_and_a_win_needs_both():
    d = design()
    x = rows(d, lead={"a-1": 90, "b-1": 90, "a-2": 0, "b-2": 0}, seed=3)
    state = L.follow(d, L.Rows(x), until=1)
    assert state.test("weak tables", "1") == L.YES and state.test("weak tables", "2") == L.ON and state.question("weak tables") == L.ON
    assert "a-1" in state.to_play(2) and state.to_play(2)["a-1"] == L.once_by(d["tables"]["a-1"], 2) and state.to_play(2)["a-2"] == L.ends(d["tables"]["a-2"])[1]
    state = L.follow(d, L.Rows(x))
    assert state.test("weak tables", "2") == L.NO and state.question("weak tables") == L.NO and state.over()


def test_an_early_win_leaves_the_limits_their_hands():
    d = design()
    d["wins"].pop("strong tables")
    state = L.follow(d, L.Rows(rows(d, lead=80, seed=2)), until=1)
    assert state.question("weak tables") == L.YES and not state.over()
    assert state.to_play(4) == {**{f"{k}-{t}": 24 for k in "ab" for t in (1, 2)}, "s-1": 100, "x": 40}
    x = rows(d, lead=80, seed=2)
    x = {t: r[:d["tables"][t]["once"]] for t, r in x.items()}
    x["x"] = [0.1 * (i % 3) for i in range(40)]
    end = L.follow(d, L.Rows(x))
    assert end.over() and L.verdict(end) == ("passes", ["weak tables"], [])


def test_the_limits_are_read_once_at_the_end_of_their_hands():
    """A bot that loses everything still hears about its limits only then."""
    d = design()
    x = rows(d, lead={"a-1": -900, "a-2": -900, "b-1": 50, "b-2": 50, "s-1": 9}, seed=2)
    x["x"] = [0.0, 1.0] * 20
    for j in (1, 2, 3):
        state = L.follow(d, L.Rows(x), until=j)
        assert state.held == {} and "not read yet" in L.words(state) and "REFUSES" not in L.words(state)
    end = L.follow(d, L.Rows(x))
    assert end.refused() == ["five of a"] and L.verdict(end)[0] == "don't adopt" and "| five of a | **REFUSES** |" in L.words(end)


def test_a_limit_counts_the_error_and_what_is_known():
    d = design()
    d["tables"] = {"s-1": d["tables"]["s-1"]}
    d["wins"] = {"strong tables": d["wins"]["strong tables"]}
    c = {"name": "l", "tables": even("s-1"), "above": -0.75, "known": [[0.5, 0.3]], "errors": 1.96}
    x = {"s-1": [1.0, -1.0] * 50}
    f = L.pooled(L.Rows(x), c, lambda t: 100)
    assert f.mean == pytest.approx(0.5) and f.se == pytest.approx(math.hypot(L.of_sessions(x["s-1"]).se, 0.3))
    for line, word in ((f.mean - 1.96 * f.se - 0.001, L.YES), (f.mean - 1.96 * f.se + 0.001, L.NO)):
        assert L.follow({**d, "limits": [{**c, "above": line}]}, L.Rows(x)).held[0][0] == word
        assert L.follow({**d, "limits": [{k: v for k, v in c.items() if k != "above"} | {"below": f.mean + (f.mean - line)}]}, L.Rows(x)).held[0][0] == word


def test_only_two_and_a_half_errors_may_be_read_in_looks():
    d = design()
    d["wins"]["strong tables"]["1"][0]["errors"] = 2.0
    with pytest.raises(SystemExit, match="only what asks for 2.5 errors"):
        L.follow(d, L.Rows(rows(d)))
    d["wins"]["strong tables"]["1"][0]["looks"] = False
    x = rows(d, lead=80, seed=4)
    assert L.follow(d, L.Rows(x), until=3).test("strong tables", "1") == L.ON
    assert L.follow(d, L.Rows(x)).said["strong tables", "1", 0] == (L.YES, 4)


def test_the_plans_two_options():
    d = design()
    x = rows(d, lead={"s-1": -3, "a-1": 90, "b-1": 90, "a-2": 90, "b-2": 90}, seed=6)
    plain, futile, enough = (L.follow({**d, **o}, L.Rows(x), until=2) for o in ({}, {"futility": True}, {"one win is enough": True}))
    assert plain.test("strong tables", "1") == L.ON and "s-1" in plain.to_play(3)
    assert futile.said["strong tables", "1", 0] == (L.NO, 2)
    assert L.follow({**d, "futility": True}, L.Rows(x), until=1).test("strong tables", "1") == L.ON       # never at the first look
    assert enough.test("strong tables", "1") == L.ON and enough.to_play(3)["s-1"] == L.once_by(d["tables"]["s-1"], 3)       # only its limit still asks


def test_the_futility_stop_asks_whether_the_bot_is_behind_at_looks_two_and_three():
    d = design(futility=True)
    d["tables"]["s-1"]["win"] = 100
    for at, words in ((-0.4, [L.ON, L.NO, L.NO]), (0.4, [L.ON, L.ON, L.ON])):        # behind or ahead by a little, the same at every look
        x = {**rows(d), "s-1": [at + 5.0, at - 5.0] * 50}
        x["s-1"][:25] = [at + 5.0, at - 5.0] * 12 + [at]
        x["s-1"][74:76] = [at, at]
        assert [L.follow(d, L.Rows(x), until=j).test("strong tables", "1") for j in (1, 2, 3)] == words
        assert L.follow(d, L.Rows(x)).test("strong tables", "1") == L.NO


def test_an_early_look_on_a_handful_of_sessions_isnt_held():
    d = design()
    d["tables"]["s-1"]["win"] = 40
    assert [j for j, _ in L.looks_of(d, d["wins"]["strong tables"]["1"][0])] == [3, 4]
    d["tables"]["s-1"]["win"] = 100
    assert [j for j, _ in L.looks_of(d, d["wins"]["strong tables"]["1"][0])] == [1, 2, 3, 4]


def test_a_plan_that_cant_be_read_is_refused():
    for change, words in ((lambda d: d["wins"]["weak tables"]["1"][0]["tables"].update({"a-1": 0.4}), "aren't 1"), (lambda d: d["tables"].pop("a-1"), "no table a-1"),
                          (lambda d: d["tables"]["s-1"].pop("once"), "no sessions"), (lambda d: d["tables"].update({"y": {"kind": "a", "once": 1}}), "no question asks"),
                          (lambda d: d["limits"][0].update(looks=True), "a limit is read once"), (lambda d: d.update({"noise look": True}), "comes first")):
        d = design()
        change(d)
        with pytest.raises(SystemExit, match=words):
            L.follow(d, L.Rows(rows(design())))


# --- the limits in looks: built, and locked -----------------------------------------------------------------------

YES = "Asked in the chat.\n\nTHE OWNER'S YES, 5 January 2027, 10:00 UTC: the exam's limits may be read in four looks.\n"


def test_the_limits_in_looks_need_the_owners_yes(tmp_path):
    d, no = design(), tmp_path / "no.md"
    x = L.Rows(rows(d, lead=80, seed=2))
    no.write_text("The manager thinks that the limits may be read in four looks. THE OWNER'S YES, 5 January 2027: asked.\n", encoding="utf-8")
    for path in (no, tmp_path / "nothing.md", RUN / "README.md"):
        with pytest.raises(SystemExit, match="The limits are read once"):
            L.follow(d, x, yes=str(path))
    good = tmp_path / "yes.md"
    good.write_text(YES, encoding="utf-8")
    state = L.follow(d, x, yes=str(good), until=2)
    assert state.held[0][0] == L.YES and L.words(state, str(good)).startswith("THE LIMITS ARE READ IN LOOKS, by the owner's yes of 5 January 2027, 10:00 UTC")
    assert L.follow(d, x, until=3).held == {}


def test_an_attacker_is_read_once_even_then(tmp_path):
    good = tmp_path / "yes.md"
    good.write_text(YES, encoding="utf-8")
    d = design()
    x = rows(d, lead=80, seed=2)
    x["x"] = [-500.0 + i % 2 for i in range(40)]        # he loses as clearly as can be
    assert 3 not in L.follow(d, L.Rows(x), yes=str(good), until=3).held
    assert L.follow(d, L.Rows(x), yes=str(good)).held[3] == (L.YES, 4)


def test_no_plan_here_reads_its_limits_in_looks():
    """Until the owner has said so. Then this list gets that one plan's name."""
    mine = {p.resolve() for p in PROGRAMS} | {Path(__file__).resolve()}
    named = [str(p.relative_to(ROOT)) for folder in ("docs/research/runs/exam", "docs/research/runs/two_players", "tools/exam") for p in (ROOT / folder).rglob("*")
             if p.suffix in (".json", ".sh", ".py") and p.resolve() not in mine and p.stat().st_size < 2_000_000 and "limits-in-looks" in p.read_text(encoding="utf-8", errors="ignore")]
    assert named == []


# --- the sizes ---------------------------------------------------------------------------------------------------

def test_a_limit_holds_with_99_in_100_at_half_of_the_lead():
    d = design()
    for c in d["limits"][:3]:
        own, known = S.error_of_limit(d, c), math.sqrt(sum(e * e for _, e in c["known"]))
        gap = c["lead"] / 2 + sum(m for m, _ in c["known"]) - c["above"]
        assert 1 - B.above((gap - 1.96 * math.hypot(own, known)) / own) == pytest.approx(0.99, abs=1e-6)
    with pytest.raises(SystemExit, match="can't hold"):
        S.error_of_limit(d, {**d["limits"][0], "known": [[-13.0, 0.1]]})


def test_a_win_passes_with_90_in_100_at_half_of_the_lead():
    d = design()
    new = S.sized(d)
    for tests in d["wins"].values():
        every = 1.0
        for c, in tests.values():
            var = sum((w * 100 * d["kinds"][new["tables"][t]["kind"]]["noise"]) ** 2 / (new["tables"][t]["win"] / S.GROWTH * 300) for t, w in c["tables"].items())
            every *= 1 - B.above(c["lead"] / 2 / math.sqrt(var) - 2.5)
        assert every >= 0.8999
    known = {"name": "w", "tables": even("a-1"), "errors": 2.5, "lead": 20.0, "known": [[0.0, 2.0]]}
    assert math.hypot(S.error_of_win(d, known, 0.9), 2.0) == pytest.approx(10 / (2.5 + 1.2816), abs=1e-3)
    with pytest.raises(SystemExit, match="can't be shown"):
        S.error_of_win(d, {**known, "known": [[0.0, 9.0]]}, 0.9)


def test_the_chances_come_out_on_made_up_exams():
    d = S.sized(design())
    good, no, half = S.chance(d, S.leads(d, 0.5), tries=400)
    assert good >= 0.93 and no <= 0.05        # two win questions, and three limits of 99 in 100
    nothing = S.chance(d, lambda t: 0.0, tries=400)
    assert nothing[0] <= 0.01
    full = S.chance(d, S.leads(d, 1.0), tries=400)
    assert full[0] >= 0.99 and full[2] <= half <= sum(S.hours(d).values()) + 1e-6       # who really leads needs fewer hours


def test_the_hours_are_split_where_they_buy_most():
    """No other split of the same hours gives a smaller error."""
    d = design()
    c = d["wins"]["weak tables"]["1"][0]
    n = S.split(d, c, 3.0)
    seconds = {t: d["kinds"][t[0]]["seconds"] for t in n}
    error = lambda m: math.sqrt(sum((w * 100 * d["kinds"][t[0]]["noise"]) ** 2 / (m[t] * 300) for t, w in c["tables"].items()))
    assert error(n) == pytest.approx(3.0)
    for f in (0.8, 1.25):
        other = {"a-1": n["a-1"] * f, "b-1": n["b-1"] + n["a-1"] * (1 - f) * seconds["a-1"] / seconds["b-1"]}
        assert error(other) > 3.0


def test_the_sizes_keep_to_the_hours_and_to_what_the_plan_gave_itself():
    d = design()
    d["wins"]["strong tables"]["both"] = [{"name": "alone", "tables": even("s-1"), "errors": 2.0}]
    count = lambda x: sum(S.hours(x, lambda t: not t.get("fixed")).values())
    free, one = S.within(d)
    tight, wider = S.within(d, 0.9 * count(free))
    assert set(one.values()) == {1.0} and S.factors(one) == "" and 0.8 * count(free) < count(tight) <= 0.9 * count(free)
    assert set(wider) == {"limits", "weak tables", "strong tables"} and "The hours aren't enough for the whole rule." in S.factors(wider)
    for new in (free, tight):
        assert new["tables"]["x"] == d["tables"]["x"] and new["tables"]["s-1"]["once"] >= 100      # nobody knows its lead, so its hands are the plan's
    with pytest.raises(SystemExit, match="aren't enough"):
        S.within(d, 1)


def test_the_limits_and_the_cheapest_win_come_first():
    """One win is enough. So short hours are taken from the dear question, and the cheap one keeps its chance."""
    d = design()
    d["wins"]["strong tables"]["1"][0]["lead"] = 1.0        # its hands cost far more than the weak tables'
    d["limits"][2]["lead"] = 3.0
    count = lambda x: sum(S.hours(x, lambda t: not t.get("fixed")).values())
    free = S.sized(d)
    little, said = S.within(d, count(free) - 5)
    assert said["limits"] == said["weak tables"] == 1.0 < said["strong tables"]
    for t in ("a-1", "a-2", "b-1", "b-2"):
        assert little["tables"][t] == free["tables"][t]
    assert little["tables"]["s-1"]["once"] == free["tables"]["s-1"]["once"] and little["tables"]["s-1"]["win"] < free["tables"]["s-1"]["win"]
    nothing = count({**d, "tables": {t: {**x, "win": x["once"]} if t == "s-1" else x for t, x in free["tables"].items()}})
    least, said = S.within(d, nothing + 1e-6)
    assert said["limits"] == said["weak tables"] == 1.0 < said["strong tables"]
    assert least["tables"]["s-1"]["win"] == least["tables"]["s-1"]["once"]       # a limit pays for them
    short, said = S.within(d, 0.9 * nothing)
    assert said["limits"] == said["weak tables"] > 1.0 and said["strong tables"] is None and count(short) <= 0.9 * nothing
    assert "strong tables: only the hands that are there anyway" in S.factors(said)


def test_a_tables_true_lead_is_its_own_conditions():
    d = design()
    d["limits"][0]["lead"], d["limits"][1]["lead"] = 30, 10     # the win's lead, 20, is their mean
    lead = S.leads(d, 0.5)
    assert [lead(t) for t in ("a-1", "a-2", "b-1", "b-2", "s-1", "x")] == [15, 15, 5, 5, 1, 0]
    example = json.loads((RUN / "example.json").read_text(encoding="utf-8"))
    L.checked(example)
    lead = S.leads(example, 1.0)
    assert [lead(f"{k}-1") for k in ("formula", "amateur", "learned", "small", "think")] == [21, 4, 11, 1, 1]


def test_hands_without_a_lead_stay_the_plans():
    """The strangers alone, at 2 errors: nobody says what they are expected to win, so no rule may take their hands away. (On braver's rows the look at the noise did, 31 December 2026.)"""
    d = design(**{"noise look": True})
    d["wins"]["weak tables"]["both"] = [{"name": "five of a alone", "tables": even("a-1", "a-2"), "errors": 2.0}]
    for t in ("a-1", "a-2"):
        d["tables"][t]["once"] = 200
    calm, _ = S.noise_look(d, timed(rows(d, seed=9, noise=0.01)))
    for new in (S.sized(d), S.within(d, 180)[0], calm):
        assert new["tables"]["a-1"]["once"] == new["tables"]["a-2"]["once"] == 200 and new["tables"]["b-1"]["once"] < 200


# --- a candidate that is exactly as good as the base ------------------------------------------------------------------

def fair(hours=500.0, **more):
    """The design with a fourth kind of limit, "not two errors behind", and the manager's two numbers (1 January 2027)."""
    d = design(**more)
    d["limits"].append({"name": "not two errors behind", "tables": even("s-1"), "above": 0.0, "errors": -2.0, "lead": 2})
    return {**d, "level": {"each": 0.15, "together": 0.25, "hours": hours}}


def test_a_limits_chance_to_refuse_an_equal_is_what_made_up_exams_show():
    """The formula against the program that reads the exam: every limit by itself, and any of them together, which is never more than what is said."""
    d = fair()
    attacker = next(c for c in d["limits"] if "below" in c)
    d["limits"].append({**attacker, "name": "the attacker, by way of what is known", "below": attacker["below"] - 6, "known": [[-8.0, 2.2], [2.0, 1.73]]})
    some, any_ = S.refusals(d)
    dice, tries, counted, one = random.Random(4), 4000, dict.fromkeys((n for n, _, _ in some), 0), 0
    for _ in range(tries):
        state = L.State(d)
        rows_ = S.Made(d, lambda t: 0.0, dice)
        for j in range(1, L.ROUNDS + 1):
            L.look(state, rows_, j)
        one += bool(state.refused())
        for name in state.refused():
            counted[name] += 1
    for name, _, p in some:
        assert abs(counted[name] / tries - p) < 3 * math.sqrt(p * (1 - p) / tries) + 0.002, name
    assert dict((n, p) for n, _, p in some)["not two errors behind"] == pytest.approx(B.above(2)) and one / tries < any_ + 0.01


def test_no_limit_refuses_an_equal_too_often():
    before, d = S.refusals(fair()), fair(5000)
    assert max(p for _, _, p in before[0]) > 0.5 and before[1] > 0.9                  # as the plan gave the hands
    new, page, words = S.closing(d)
    some, any_ = S.refusals(new)
    assert max(p for _, _, p in some) <= 0.15 and any_ <= 0.25 + 1e-9 and words.startswith(f"a candidate exactly as good as the base is refused {any_:.0%} of the time at most")
    assert page.count("| A candidate exactly as good as the base is refused |") == 1 and all(f"| {name} |" in page for name, _, _ in some)
    L.checked(new)


def test_an_attacker_gets_the_hands_that_he_needs_and_never_fewer_than_the_plans():
    loud, quiet = fair(5000), fair(5000)
    loud["kinds"]["x"]["noise"], quiet["kinds"]["x"]["noise"] = 4.0, 0.01
    more, _, _ = S.closing(loud)
    assert more["tables"]["x"]["once"] > 40 and dict((n, p) for n, _, p in S.refusals(more)[0])["the attacker"] <= 0.15
    assert S.closing(quiet)[0]["tables"]["x"]["once"] == 40


def test_the_hours_for_an_equal_are_the_fewest():
    """No other way to share out the chances to refuse him costs less: a little more here and a little less there never pays."""
    d = S.level(fair(5000))
    free = [c for c in d["limits"] if "level error" in c]
    price = lambda errors: sum(S.sessions_hours(d, t, n) for c, e in zip(free, errors) for t, n in S.split(d, c, e).items())
    all_ = lambda errors: 1 - math.prod(1 - S.refuses(c, e) for c, e in zip(free, errors))
    mine = [c["level error"] for c in free]
    for i in range(len(free)):
        for k in range(len(free)):
            if i != k:
                other = list(mine)
                other[i] *= 1.1
                lo, hi = 0.5 * mine[k], mine[k]
                for _ in range(40):
                    other[k] = (lo + hi) / 2
                    lo, hi = (other[k], hi) if all_(other) < all_(mine) else (lo, other[k])
                other[k] = lo
                assert all_(other) > all_(mine) + 1e-6 or price(other) > 0.99 * price(mine), (i, k)


def test_who_costs_most_may_refuse_him_most():
    """Every limit the same chance would be simple and dear."""
    d = fair(50_000)
    d["kinds"]["a"]["seconds"] *= 50
    d = S.level(d)
    free = {c["name"]: c for c in d["limits"] if "level error" in c}
    chances = {n: S.refuses(c, c["level error"]) for n, c in free.items()}
    assert max(chances, key=chances.get) == "five of a" and chances["five of a"] > 1.5 * max(p for n, p in chances.items() if n != "five of a")


def test_it_doesnt_close_without_the_hours_and_says_who_needs_them(monkeypatch):
    closed = S.hours(S.closing(fair(5000))[0])
    need = sum(closed.values())
    assert S.closing(fair(need + 1))[0]
    assert S.closing(fair(need - 0.5 * closed["x"]))[0] is None          # the attacker's hours are hours too
    new, page, words = S.closing(fair(0.5 * need))
    assert new is None and re.search(r"that takes \d+ core hours; [\d.]+ are allowed\. Most of them: five of a [\d,]+ hands \(\d+ core hours\)$", words) and all(x in page for x in ("five of a ", "five of b ", "the strangers' limit ", "the attacker "))
    never = fair()
    never["limits"][0]["known"] = [[-2.5, 0.1]]
    assert S.closing(never)[0] is None and "five of a: a candidate that is exactly as good as the base is refused, however many hands" in S.closing(never)[2]
    many = fair()
    many["limits"] += [{**many["limits"][-1], "name": f"another {i}"} for i in range(14)]           # fifteen times 2.3%
    assert S.closing(many)[0] is None and "more than 25% of the time, however many hands" in S.closing(many)[2]
    monkeypatch.setattr(S, "level", lambda d: json.loads(json.dumps(d)))             # whoever made the sizes: they are held against the rule once more
    new, page, words = S.closing(fair(5000))
    assert new is None and "at most 15% by one limit and 25% by any is the rule" in page and "| **any of them,** at most |" in page and "core hours" not in words


def test_what_an_equal_asks_for_outlives_the_look_at_the_noise():
    """It was louder than the practice said: the hours grow for him, up to the line, and for nobody else; and a design without the two numbers is sized as before."""
    d = S.closing(fair(5000, **{"noise look": True}))[0]
    for factor in (1.0, 1.3, 0.7):
        new, page = S.noise_look(d, timed(rows(d, seed=5, noise=factor)))
        some, any_ = S.refusals(new)
        assert any_ < 0.26 and "| **any of them,** at most |" in page
        assert all(k["plain"] <= k["noise"] and k["plain"] >= S.LEAST * d["kinds"][n]["noise"] for n, k in new["kinds"].items() if "plain" in k) and "plain" in new["kinds"]["a"]
    calm = S.noise_look(d, timed(rows(d, seed=5, noise=0.01)))[0]
    assert calm["kinds"]["a"]["plain"] == S.LEAST * d["kinds"]["a"]["noise"]              # a round may have seen no huge pot
    half = {**d, "kinds": {n: {**k, "plain": 0.5 * k["noise"]} for n, k in d["kinds"].items()}}         # he is judged by the noise as it is, the wins by one error more
    for (t, _, n, _), (t2, _, n2, _) in zip(S.wishes(d, False)["level"], S.wishes(half, False)["level"]):
        assert t == t2 and n2 == pytest.approx(n / 4)
    few, page = S.noise_look({**d, "level": {**d["level"], "hours": 0.9 * sum(S.hours(d).values())}}, timed(rows(d, seed=5, noise=1.5)))
    assert "a level candidate: every wanted error is 1." in page and sum(S.hours(few, lambda x: not x.get("fixed")).values()) <= 0.9 * sum(S.hours(d).values()) + 1
    plain = design(**{"noise look": True})
    assert "level" not in S.noise_look(plain, timed(rows(plain, seed=5)))[1] and S.within(plain, 200) == S.within({k: v for k, v in plain.items() if k != "level"}, 200)


# --- the look at the noise ----------------------------------------------------------------------------------------

def timed(x, seconds=2.0):
    return {t: [[f, 300 * seconds, 300] for f in r] for t, r in x.items()}


def test_the_look_at_the_noise_knows_nothing_of_who_is_ahead():
    d = design(**{"noise look": True})
    x = rows(d, lead=0, seed=8)
    first, page = S.noise_look(d, timed(x))
    second, again = S.noise_look(d, timed({t: [f + 137.0 for f in r] for t, r in x.items()}))
    strip = lambda y: json.dumps({t: {k: v for k, v in z.items()} for t, z in y["tables"].items()}, sort_keys=True)
    assert page == again and strip(first) == strip(second)
    assert "mean" not in page and "bb" not in page
    assert first["split"]["of"] == L.stamp(d)


def test_the_look_at_the_noise_changes_the_hours_and_never_what_was_played():
    d = S.sized(design(**{"noise look": True}))
    loud, _ = S.noise_look(d, timed(rows(d, seed=9, noise=2.0)))
    calm, _ = S.noise_look(d, timed(rows(d, seed=9, noise=0.01)))
    for t, x in d["tables"].items():
        if x.get("fixed"):
            assert loud["tables"][t] == calm["tables"][t] == x
            continue
        assert calm["tables"][t]["first"] == L.ends(x)[0] and calm["tables"][t]["first once"] == L.once_by(x, 1)
        assert calm["tables"][t]["win"] >= L.ends(x)[0] and calm["tables"][t]["once"] >= L.once_by(x, 1)
        assert L.ends(calm["tables"][t])[0] == L.ends(loud["tables"][t])[0] == L.ends(x)[0]
        assert loud["tables"][t]["win"] > calm["tables"][t]["win"]
    for k in "abs":       # what rare huge pots hold may not have been seen yet
        assert calm["kinds"][k]["noise"] == pytest.approx(S.LEAST * d["kinds"][k]["noise"])
        assert loud["kinds"][k]["seconds"] == pytest.approx(2.0)
    count = lambda x: sum(S.hours(x, lambda t: not t.get("fixed")).values())
    less, page = S.noise_look({**d, "hours": 0.8 * count(loud)}, timed(rows(d, seed=9, noise=2.0)))
    assert count(less) <= 0.8 * count(loud) and "every wanted error is" in page and less["split"]["errors wider by"]["limits"] > 1


def test_the_look_at_the_noise_comes_once_and_only_after_a_whole_round():
    d = design(**{"noise look": True})
    x = timed(rows(d, seed=8))
    with pytest.raises(SystemExit, match="comes first"):
        L.follow(d, L.Rows(rows(d)))
    with pytest.raises(SystemExit, match="round 1 isn't whole yet: b-1 1"):
        S.noise_look(d, {**x, "b-1": x["b-1"][:11]})
    new, _ = S.noise_look(d, {**x, "x": []})        # the attacker's hands don't change, so nobody waits for them
    with pytest.raises(SystemExit, match="split already"):
        S.noise_look(new, x)
    L.follow(new, L.Rows(rows(new)))


def test_the_program_from_its_plan_to_its_last_page(tmp_path, capsys, monkeypatch):
    at = lambda name: str(tmp_path / name)
    write = lambda name, x: (tmp_path / name).write_text(json.dumps(x), encoding="utf-8")
    write("plan.json", design(**{"noise look": True}))
    run = lambda *a: (monkeypatch.setattr("sys.argv", ["sizing.py", *a]), S.main(), capsys.readouterr().out)[-1]
    out = run("sizes", at("plan.json"), at("sized.json"))
    assert "Chance of a pass" in out and "| s-1 |" in out
    sized = json.loads((tmp_path / "sized.json").read_text(encoding="utf-8"))
    x = rows(sized, lead={"a-1": 60, "a-2": 60, "b-1": 60, "b-2": 60, "s-1": 0.5, "x": -100}, seed=11, sessions=1500)
    write("timed.json", timed(x))
    write("nothing.json", {})
    L.main(["look", at("sized.json"), at("nothing.json")])
    out = capsys.readouterr().out
    first = dict(re.findall(r"([\w-]+) (\d+)[,.]", out.splitlines()[0].split(": ")[1]))
    assert first == {t: str(max(L.ends(y)[0], L.once_by(y, 1))) for t, y in sized["tables"].items()} and "Sessions missing: a-1" in out
    L.main(["look", at("sized.json"), at("timed.json")])
    assert "They are all there" in capsys.readouterr().out
    assert "It knows nothing of who is ahead" in run("noise", at("sized.json"), at("timed.json"), at("split.json"))
    L.main(["look", at("split.json"), at("timed.json")])
    assert "THE EXAM IS OVER" in capsys.readouterr().out
    L.main(["last", at("split.json"), at("timed.json")])
    page = capsys.readouterr().out
    assert page.startswith("**The rule says: passes.**") and "| the attacker | holds |" in page and "Without the flattery" in page
    line = next(x for x in page.splitlines() if x.startswith("| weak tables | 1 |"))
    then, bare = (float(re.match(r"[+-][\d.]+", c.strip())[0]) for c in line.split("|")[6:8])
    assert "| settled yes | 1 |" in line and 40 < bare <= then < 80


# --- the kit's machines -------------------------------------------------------------------------------------------

def test_python_3_11_can_read_the_programs():
    """The free machines have 3.11. What only later versions read: the same quotes, a backslash or a remark inside an f-string's braces."""
    for path in PROGRAMS:
        text = path.read_text(encoding="utf-8")
        ast.parse(text, feature_version=(3, 11))
        assert "\u2014" not in text
        if not hasattr(tokenize, "FSTRING_START"):      # this is 3.11 itself
            continue
        quotes = []
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.FSTRING_START:
                mark = tok.string.lstrip("rRfFbBuU")
                assert not any(mark[0] == q[0] and len(q) <= len(mark) for q in quotes), f"{path.name}, line {tok.start[0]}: the same quotes inside an f-string"
                quotes.append(mark)
            elif tok.type == tokenize.FSTRING_END:
                quotes.pop()
            elif quotes and tok.type == tokenize.STRING:
                mark = tok.string.lstrip("rRfFbBuU")[0]
                assert not any(mark == q[0] and len(q) == 1 for q in quotes), f"{path.name}, line {tok.start[0]}: the same quotes inside an f-string"
                assert "\\" not in tok.string, f"{path.name}, line {tok.start[0]}: a backslash inside an f-string's braces"
            elif quotes:
                assert tok.type != tokenize.COMMENT, f"{path.name}, line {tok.start[0]}"


def test_the_design_isnt_changed_by_who_reads_it():
    d = design()
    before = copy.deepcopy(d)
    S.sized(d), S.within(d, 90), L.follow(d, L.Rows(rows(d))), S.noise_look({**d, "noise look": True}, timed(rows(d)))
    assert d == before
