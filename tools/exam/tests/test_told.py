"""The told exam (docs/research/runs/exam/told/): the braver council, told that nobody else at the table is one of ours. Who sits, what the engine gets, and that a made-up win, a made-up tie and every
broken limit are read rightly. What is ../braver's own is tested in test_braver.py."""
import copy
import importlib.util
import json
import os
import random
import re
import shutil
import subprocess

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
AT = os.path.join(ROOT, "docs/research/runs/exam/told")


def program(name):
    spec = importlib.util.spec_from_file_location("told_" + name, os.path.join(AT, name + ".py"))
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


X = program("told")
K = X.K
FORMS = dict(x.split(None, 1) for x in open(os.path.join(ROOT, "docs/research/runs/council/alone/forms.txt"), encoding="utf-8").read().splitlines() if len(x.split(None, 1)) == 2 and not x.startswith("#"))
WORDS = {"A": "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02",
         "B": "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"}
HAD = {x: {"words": w, "off the list": sorted(X.B.off_the_list(w)), "said": "passes the tables and the attackers, BUT NOT TO BE ADOPTED YET", "weak": {"formula": [25.0, 1.7], "amateur": [6.0, 1.3], "learned": [15.0, 1.4]}}
       for x, w in WORDS.items()}
OWNER = {"holds": True, "said": "He wins 1."}


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W", "WORDS", "WORDS_B", "EXAM", "ENGINE", "MADE_FROM"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def raw():
    """As before the choice, so that every test holds on the day after it too."""
    out = {k: v for k, v in K.settings().items() if k not in ("who sits", "off the list", "off the list B")}
    return {**out, "open": ["which of the two sit"], "words": None, "words B": None, "somebody who fakes weakness": None, X.WHO: {**out[X.WHO], "A": None, "B": None}}


def small(cfg):
    return {**cfg, "sessions": dict.fromkeys([k for k in cfg["sessions"] if k != "about"], 10), "somebody who fakes weakness": OWNER}


@pytest.fixture
def cfg(raw):
    """As on the day after: A sits alone, the owner's line is there, and ten sessions a part."""
    return small(X.choose(raw, ["A"], HAD))


@pytest.fixture
def both(raw):
    return small(X.choose(raw, ["A", "B"], HAD))


def rows(cfg, better, beside=None, spread=0.3):
    """Rows of every part, counted as the engine counts them. ``better``: what the told bot wins more, in bb/100, by the part's name, its table, its weak kind, how many are weak (as a number), or its kind.
    ``beside``: the same of a second bot. The noise is made to have the mean 0 in each part."""
    usual, got, rng, clock = {"mixed": 0.0, "strong": 0.0, "weak": 0.0, "attack": 0.0, "check-bad": -60.0, "check-mixed": 5.0, "check-strong": 1.0}, {}, random.Random(1), random.Random(2)
    head = [{**K.made_by(cfg), "commit": "c" * 40, "files": {}}]
    for name, p in X.parts(cfg).items():
        if "again" in p:
            got[name] = (head, {n: {**copy.deepcopy(got[p["again"]][1][n]), "seconds": 9.0} for n in range(p["sessions"])})
            continue
        keys = [name, *((f"mixed {p['of']}", f"mixed {p['table']}", p["weak"]) if p["kind"] == "mixed" else ()), *((p["table"],) if p["kind"] != "mixed" else ()), p["kind"]]
        lead = lambda said: next({**usual, **said}[k] for k in keys if k in {**usual, **said})
        noise = [rng.gauss(0, spread if p["kind"] != "attack" else 0) for _ in range(p["sessions"])]
        noise, out = [x - sum(noise) / len(noise) for x in noise], {}

        def arm(x):
            won = p["hands"] * x
            return {"chips": won, "ways": [0.0, won, won], "forks": 3 if x else 0, "odd": 0, "thinking": clock.random(), "pricing": clock.random()}
        for n in range(p["sessions"]):
            a, b = lead(better) + noise[n], lead(beside or {}) + noise[n]
            by = {"more": a, "more B": b, "both": a + 7, "both B": b + 7, "rival": 7.0, "thinker": a, "same": 0.0}
            out[n] = {"number": n, "hands": p["hands"], "seconds": 1.0, "arms": [arm(by[x]) for x in X.names_of(cfg, p)], "each": []}
        got[name] = (head, out)
    return got


def page(cfg, better, change=None, beside=None):
    got = rows(cfg, better, beside)
    if change:
        change(got)
    return X.read(cfg, got)


def word(text):
    return re.search(r"^# The told exam of .: (.+)$", text, re.M)[1]


WIN = {"mixed": 5.0}


# --- a win, a tie, a broken limit --------------------------------------------------------------------

def test_a_made_up_win_passes(cfg):
    text = page(cfg, WIN)
    assert word(text) == "passes: adopted on the owner's word, for tables where nobody else is ours" and "- a clear win at the mixed tables, in both tests" in text
    assert re.search(r"\| \*\*All of them\*\* \| \+5\.00 ± 0\.0\d \| \+5\.00 ± 0\.0\d \| \*\*\+5\.00 ± 0\.0\d\*\* \|", text) and f"words are `{WORDS['A']}&shared=off` instead of `pays=0.06&credit=7.5`" in text
    assert re.search(r"\| amateur \| 3,000 \| [+-]0\.00 ± 0\.0\d \| \+6\.00 ± 1\.30 \| \+6\.00 ± 1\.30 \|", text) and "one bot to him, to the last digit" in text


def test_a_made_up_tie_isnt_adopted(cfg):
    assert word(page(cfg, {})) == "don't adopt" and "- no clear win at the mixed tables" in page(cfg, {})
    once = {name: 5.0 for name, p in X.parts(cfg).items() if p["kind"] == "mixed" and p["test"] == 1}
    assert word(page(cfg, once)) == "don't adopt" and "- no clear win at the mixed tables" in page(cfg, once)
    # A win somewhere else is none: neither among strangers nor at five weak ones.
    assert word(page(cfg, {"strong": 3.0, "weak": 9.0})) == "don't adopt"


@pytest.mark.parametrize("wrong, says", [
    ({"strong": -0.8}, "five strong strangers: -0.80 ± 0.0"),
    ({"small": -2.4}, "five strong strangers: -0.80 ± 0.0"),
    ({"learned": -14.5}, "five of learned: +0.50 ± 1.40 against today's best, the limit is -2, error included"),
])
def test_every_broken_limit_refuses_a_win(cfg, wrong, says):
    text = page(cfg, {**WIN, **wrong})
    assert word(text) == "don't adopt" and "- a clear win at the mixed tables, in both tests" in text and "- " + says in text, text


@pytest.mark.parametrize("wrong, says", [({3: -1.0, 2: 12.0}, "with 3 weak ones (-1.00 ± 0.0"), ({"mixed amateur": -1.0}, "beside amateur (-1.00 ± 0.0")])
def test_who_is_behind_at_one_kind_of_mixed_table_has_it_in_the_headline(cfg, wrong, says):
    """A big win beside one kind mustn't hide a loss beside another one. It refuses nothing, since the order doesn't say so: the owner sees it."""
    said = word(page(cfg, {**({} if 2 in wrong else WIN), **wrong}))
    assert said.startswith("passes: adopted") and "CLEARLY BEHIND AT MIXED TABLES " + says in said and "BEHIND" not in word(page(cfg, WIN))


def test_the_limits_hold_against_the_older_bots_and_with_what_it_won_untold(cfg):
    over_, fixed = "today's best over the bot without its thinking", "that bot over the fixed file"
    text = page({**cfg, over_: {**cfg[over_], "strangers": [-1.0, 0.1]}}, WIN)
    assert word(text) == "don't adopt" and re.search(rf"five strong strangers: -1\.00 ± 0\.1\d against {X.B.WITHOUT}, the limit is -0\.75", text)
    text = page({**cfg, fixed: {**cfg[fixed], "strangers": [-6.0, 0.1]}}, WIN)
    assert word(text) == "don't adopt" and f"against {X.B.FIXED}, the limit is -0.75" in text
    text = page({**cfg, X.WHO: {**cfg[X.WHO], "A": {**cfg[X.WHO]["A"], "amateur": [0.0, 1.3]}}}, WIN)
    assert word(text) == "don't adopt" and "five of amateur: +0.00 ± 1.30 against today's best, the limit is -2, error included" in text


def test_a_sick_exam_says_nothing(cfg):
    assert word(page(cfg, {**WIN, "check-bad": 1.0})) == "the exam says nothing"
    for part, says in (("formula-2-second-1", "at the mixed tables the ruler and the plain chips"), ("bot-2", "among five strong strangers the ruler and the plain chips"), ("check-mixed", "check-mixed: the changed moves and the chips")):
        def chips(got):
            for r in got[part][1].values():
                r["arms"][0]["chips"] += 900 * r["hands"]
        text = page(cfg, WIN, chips)
        assert word(text) == "the exam says nothing" and says in text


def test_the_attacker_must_meet_one_and_the_same_bot(cfg):
    def forks(got):
        got["fcpa6"][1][0]["arms"][0]["forks"] += 1
    text = page(cfg, WIN, forks)
    assert word(text) == "don't adopt" and "fcpa6 tells the told bot from today's best" in text


def test_nothing_is_read_before_all_is_there_and_right(cfg):
    def lost(got):
        del got["learned-3-bot-2"][1][3]

    def again(got):
        got["again-second-1"][1][5]["arms"][0]["chips"] += 1.0

    def head(got):
        got["small-1"] = ([{**got["small-1"][0][0], "engine": "another"}], got["small-1"][1])

    def same(got):
        got["bot-2"][1][0]["arms"][-1]["forks"] = 2

    def odd(got):
        got["formula-1"][1][0]["arms"][0]["odd"] = 1

    def file(got):
        got["small-1"] = ([{**got["small-1"][0][0], "files": {"small": "0" * 64}}], got["small-1"][1])
    for change, says in ((lost, "learned-3-bot-2: 9 of 10 sessions are here"), (again, "second-1: 1 of 10 sessions came out different on another machine"), (head, "different settings or engines"),
                         (same, "the file under a second name didn't read exactly 0"), (odd, "1 times a bot said something else"), (file, "small: rows of 00000000")):
        text = page(cfg, WIN, change)
        assert text.startswith("**No verdict.") and says in text and "±" not in text, text
    assert "not chosen yet: which of the two sit" in page({**cfg, "open": ["which of the two sit"]}, WIN)


def test_a_pass_waits_for_the_owners_line(cfg):
    for x, says in ((None, "isn't in the settings"), ({"holds": False, "said": "He wins 40."}, "takes too much")):
        assert word(page({**cfg, "somebody who fakes weakness": x}, WIN)).startswith("passes the tables, BUT NOT TO BE ADOPTED YET") and says in word(page({**cfg, "somebody who fakes weakness": x}, WIN))
    assert K.made_by(cfg) == K.made_by({**cfg, "somebody who fakes weakness": None})        # his line may come in after the first hand


# --- one bot or two --------------------------------------------------------------------------------

def bare(text):
    return [x for x in text.splitlines() if x.strip("- ") and not x.startswith(("Try number", "The reader", "**The reader"))]


def test_two_bots_are_read_each_as_if_it_sat_there_alone(raw, cfg, both):
    a, b = {**WIN, "small": 0.5}, {**WIN, "learned": -15.0}
    text = page(both, a, beside=b)
    top, one, two = re.split(r"^---$", text, flags=re.M)
    assert "| **A** | **passes: adopted on the owner's word, for tables where nobody else is ours** |" in top and "| **B** | **don't adopt** |" in top
    assert bare(one) == bare(page(cfg, a)) and bare(two) == bare(page(small(X.choose(raw, ["B"], HAD)), b))
    assert "at the mixed tables +0.00 ± 0.00, among five strong strangers +0.17 ± 0.00" in top


def test_one_failed_look_silences_both(both):
    def chips(got):
        for r in got["bot-2"][1].values():
            r["arms"][1]["chips"] += 900 * r["hands"]
    text = page(both, WIN, chips, beside=WIN)
    assert text.count("**the exam says nothing**") == 2 and "bot B: among five strong strangers" in text


def test_only_who_passed_sits(raw):
    a = X.choose(raw, ["B"], HAD)
    assert a["words"] == WORDS["B"] + "&shared=off" and a["words B"] is None and a["who sits"] == ["B"] and a["open"] == [] and X.called(a) == "B" and X.before(a)["amateur"].mean == 6.0
    two = X.choose(raw, ["B", "A"], HAD)
    assert two["who sits"] == ["A", "B"] and two["words"].startswith(WORDS["A"]) and two["words B"].startswith(WORDS["B"]) and X.closed(two).startswith("closed: A and B")
    failed = {**HAD, "B": {**HAD["B"], "said": "don't adopt"}}
    assert X.choose(raw, ["A"], failed)["who sits"] == ["A"]
    for who, had, why in ((["A", "B"], failed, "B didn't pass the braver exam"), (["B"], {"A": HAD["A"]}, "didn't pass"), ([], HAD, "choose A"), (["C"], HAD, "choose A"), (["A", "A"], HAD, "choose A")):
        with pytest.raises(SystemExit, match=why):
            X.choose(raw, who, had)
    with pytest.raises(SystemExit, match="chosen already"):
        X.choose(two, ["A"], HAD)


def test_without_a_choice_no_counted_hand(raw, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    for do in (lambda: X.closed(raw), lambda: X.bots(raw), lambda: K.begin(raw, ["formula-1"], "nowhere"), lambda: X.start_text(raw, 18, "c" * 40)):
        with pytest.raises(SystemExit):
            do()


# --- who sits where ----------------------------------------------------------------------------------

def test_the_words_are_the_two_forms_and_the_word(raw):
    assert raw["candidates"] == {x: w + "&shared=off" for x, w in WORDS.items()} and (raw["practice words"], raw["practice words B"]) == tuple(raw["candidates"].values())
    for name, w in (("lent-rise-0.02", WORDS["A"]), ("trim-rise-0.02", WORDS["B"])):
        assert any(w in x for x in FORMS.values()) or w in open(os.path.join(ROOT, "docs/research/runs/council/alone/forms.txt"), encoding="utf-8").read(), name


def test_the_bots_differ_in_the_councils_words_alone(both, monkeypatch):
    monkeypatch.setenv("W", "/w")
    who, theirs = X.bots(both), program("told").B.bots
    assert who["rival"].count(X.B.TODAY) == 1 and who["both"] == who["rival"].replace(X.B.TODAY, WORDS["A"] + "&shared=off") and who["both B"] == who["rival"].replace(X.B.TODAY, WORDS["B"] + "&shared=off")
    assert who["more"] == f"apart:{who['both']} than {who['rival']}" and who["word B"] == f"apart:{who['both B']} than {who['both B'].replace('&shared=off', '')}" and "shared" not in who["rival"] and theirs


def test_the_parts_and_what_the_engine_gets(raw, both):
    all_, seen = X.parts(raw), {}
    assert sum(p["kind"] == "mixed" for n, p in all_.items() if "again" not in p) == 48
    for name, p in all_.items():
        said = K.command(both, p, 0, 4, both["judging"], "forks", 2)
        said = dict(zip(said[1::2], said[2::2]))
        kind, seed, first = p["kind"], int(said["--seed"]), int(said["--first"])
        assert 1320961 <= seed <= 1321008 and int(said["--players"]) == 1316739 + p["test"] and said["--hands"] == ("20" if kind == "attack" else "300")
        assert said["--table"].startswith({"mixed": f"mixed:{p.get('weak')}:{p.get('of')}:", "strong": "strong:", "weak": p["table"], "attack": "fcpa6", "check": "mixed:" if p.get("weak") else "strong:"}[kind])
        assert len(said["--arms"].split(",")) == {"mixed": 3, "strong": 3, "weak": 3, "attack": 3, "check": 1}[kind] and ("--rivers" in said) == (kind in ("mixed", "strong", "weak"))
        assert all((new.count("&shared=off"), old.count("&shared=off"), new.replace("&shared=off", "") == old) == (1, 0, kind == "weak") for new, old in (x.removeprefix("apart:").split(" than ") for x in said["--arms"].split(",") if " than " in x)) and said["--pairs"] == ("20" if kind in ("mixed", "weak") else "100" if kind in ("check", "attack") else "300")
        if "again" not in p:        # no two parts play the same table number of one seed and one set of people
            for n in range(first, first + p["sessions"]):
                assert seen.setdefault((seed, n), name) == name
    weak = lambda n: K.command(both, all_[n], 0, 4, both["judging"], "forks", 2)
    assert weak("formula-1")[weak("formula-1").index("--whole-from") + 1] == "10" and weak("amateur-2-bot-1")[weak("amateur-2-bot-1").index("--whole-from") + 1] == "5"


def test_the_seeds_are_booked_and_the_people_fresh(raw):
    seeds = json.load(open(os.path.join(ROOT, "docs/research/seeds.json"), encoding="utf-8"))
    said = json.dumps(seeds)
    assert "told-exam" in said and "1320961" in said and raw["judging"]["players"] == [1316740, 1316741]
    for f in ("braver/settings.json", *("thinker/kit/" + s for s in os.listdir(os.path.join(AT, "../thinker/kit")) if s.startswith("settings"))):
        assert not any(str(x) in open(os.path.join(AT, "..", f), encoding="utf-8").read() for x in raw["judging"]["players"])
    assert raw["practice"]["deals"] == 1321009 and raw["practice"]["players"] == [1316601, 1316602]


def test_todays_best_is_the_braver_exams(raw):
    theirs = json.load(open(os.path.join(AT, "../braver/settings.json"), encoding="utf-8"))
    for k in ("council", "file", "files", "cards", "patch", "patch from", "candidate", "searchers", "read", "strangers read", "whole_from", "today's best over the bot without its thinking", "that bot over the fixed file", "session", "attack session"):
        bare_ = lambda x: {i: v for i, v in x.items() if i != "about"} if isinstance(x, dict) else x
        assert bare_(raw[k]) == bare_(theirs[k]), k
    assert raw["limits"] == {k: theirs["limits"][k] for k in ("weak", "strong")}


def sessions_of(cfg, work):
    seen, all_ = {}, X.parts(cfg)
    for name, share in work:
        a, b = (0, all_[name]["sessions"] - 1) if share == "1/1" else map(int, share.split("-"))
        seen.setdefault(name, []).extend(range(a, b + 1))
    return {name: sorted(x) for name, x in seen.items()}


@pytest.mark.parametrize("who", [["A"], ["A", "B"]])
@pytest.mark.parametrize("n", [1, 16, 17, 18, 20])
def test_free_machines_play_every_session_once(raw, n, who):
    cfg = X.choose(raw, who, HAD)
    dealt = X.machines(cfg, n)
    assert sessions_of(cfg, [x for _, work in dealt for x in work]) == {name: list(range(p["sessions"])) for name, p in X.parts(cfg).items()}
    hours = [h for h, _ in dealt]
    assert max(hours) - min(hours) < 0.4 and (n < 16 or max(hours) <= 5)
    for i in range(1, n + 1) if n > 1 else ():
        assert sessions_of(cfg, X.B.second(cfg, i, n)) == sessions_of(cfg, dealt[i if i < n else n - 2][1])


def test_one_start_text_for_all_machines(raw):
    text = X.start_text(X.choose(raw, ["A"], HAD), 18, "c" * 40)
    assert not re.search(r"\{[A-Z]+\}", text) and f"COMMIT={'c' * 40} MACHINE=NUMBER/18 BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/exam/told/free.sh" in text
    assert "exam/braver/free.sh" not in text and "~/told-exam" in text and "   - 18 of 18 (" in text and "\u2014" not in text


def test_rows_come_back_under_their_own_numbers(raw, monkeypatch):
    p = X.parts(raw)["amateur-3-second-1"]
    monkeypatch.setattr(X, "K_load", lambda: {"amateur-3-second-1": (["head"], {p["from"] + 4: {"number": p["from"] + 4}})})
    assert p["from"] == 600_000 and list(X.load(raw)["amateur-3-second-1"][1]) == [4]


@pytest.mark.skipif(shutil.which("bash") is None, reason="free.sh runs on Linux machines")
def test_the_machines_script_is_this_exams_own():
    text = open(os.path.join(AT, "free.sh"), encoding="utf-8").read()
    assert subprocess.run(["bash", "-n", os.path.join(AT, "free.sh")]).returncode == 0
    assert "docs/research/runs/exam/told" in text and "TOLD EXAM" in text and "BRAVER EXAM" not in text and "exam/braver/rows" not in text


def test_the_made_up_figures_of_the_plan_go_through_the_same_rule(raw):
    S = program("sizes")
    S.TRIES = 200
    cfg = X.choose(raw, ["A"], HAD)
    se = S.errors_of(cfg)
    assert int(S.chance(cfg, se, dict.fromkeys(cfg["weak"], 5.0))[0][:-1]) >= 75 and int(S.chance(cfg, se, {})[0][:-1]) <= 1


def test_who_sits_is_read_out_of_the_braver_exams_own_rows(raw, monkeypatch):
    """The step of the day: its own program reads its own rows, for two candidates or one, and nothing is chosen before all of them are there."""
    from tools.exam.tests import test_braver as T
    U = X.program("braver_for_a_test")
    theirs = {**U.K.settings(os.path.join(AT, "../braver/settings.json")), "open": [], "words": WORDS["A"], "off the list": HAD["A"]["off the list"], "words B": WORDS["B"], "off the list B": HAD["B"]["off the list"]}
    theirs["sessions"] = {k: 40 for k in theirs["sessions"] if k != "about"}
    theirs, got = T.rows(theirs, {"weak": 9.0}, beside={"weak": 9.0, "learned": -3.0})
    monkeypatch.setattr(X, "program", lambda name: U)
    monkeypatch.setattr(U.K, "settings", lambda path=None: theirs)
    monkeypatch.setattr(U.K, "load", lambda: got)
    had = X.braver_exam()
    assert had["A"]["said"].startswith("passes") and had["B"]["said"] == "don't adopt" and had["A"]["words"] == WORDS["A"] and had["A"]["weak"]["amateur"][0] == 9.0 and had["B"]["weak"]["learned"][0] == -3.0
    out = X.choose(raw, ["A"], had)
    assert out["who sits"] == ["A"] and out["words"] == WORDS["A"] + "&shared=off" and X.before(out)["amateur"].mean == 9.0
    with pytest.raises(SystemExit, match="B didn't pass"):
        X.choose(raw, ["A", "B"], had)
    got["learned-2"][1].pop(3)
    with pytest.raises(SystemExit, match="can't be read yet"):
        X.braver_exam()
