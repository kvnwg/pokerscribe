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
K, REAL_BASE = X.K, X.right_base
FORMS = dict(x.split(None, 1) for x in open(os.path.join(ROOT, "docs/research/runs/council/alone/forms.txt"), encoding="utf-8").read().splitlines() if len(x.split(None, 1)) == 2 and not x.startswith("#"))
WORDS = {"A": "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02",
         "B": "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"}
HAD = {x: {"words": w, "off the list": sorted(X.B.off_the_list(w)), "said": "passes the tables and the attackers, BUT NOT TO BE ADOPTED YET", "weak": {"formula": [25.0, 1.7], "amateur": [6.0, 1.3], "learned": [15.0, 1.4]}}
       for x, w in WORDS.items()}
OWNER = {"holds": True, "said": "He wins 1."}


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path_factory):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W", "WORDS", "WORDS_B", "BRANCHES", "BRANCH", "MACHINE", "REMOTE", "EXAM", "ENGINE", "MADE_FROM"):
        monkeypatch.delenv(name, raising=False)
    # The older tests choose for the base "today", and hold on the day after our best bot is another one too.
    real, usual = X.right_base, our_best(tmp_path_factory.mktemp("play"), X.B.TODAY)
    monkeypatch.setattr(X, "right_base", lambda cfg, app=None, had=None: real(cfg, app or usual, had))


@pytest.fixture
def raw():
    """As before the choice, so that every test holds on the day after it too."""
    with open(os.path.join(AT, "settings.json"), encoding="utf-8") as f:
        now = {**json.load(f), "base": "today"}
    out = {k: v for k, v in X.chosen({**now, "words": now["words"] and None}).items() if k not in ("who sits", "off the list", "off the list B")}
    return {**out, "base": "today", "open": ["which of the two sit"], "words": None, "words B": None, "somebody who fakes weakness": None, X.WHO: {**out[X.WHO], "A": None, "B": None},
            "typed": {"about": out["typed"]["about"]}}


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


def forks(got):
    got["fcpa6"][1][0]["arms"][0]["forks"] += 1


def test_the_attackers_are_asked_in_full_only_if_he_meets_another_bot(cfg):
    def none(got):
        del got["fcpa6-full"], got["wide-t"]
    assert word(page(cfg, WIN, none)).startswith("passes") and "neither was asked again" in page(cfg, WIN, none)
    text = page(cfg, WIN, lambda got: (none(got), forks(got)))
    assert text.startswith("**No verdict.") and "fcpa6-full: 0 of 10" in text and "wide-t: 0 of 10" in text
    text = page(cfg, WIN, forks)
    assert word(text).startswith("passes") and "both attackers were played in full" in text
    text = page(cfg, {**WIN, "fcpa6-full": 9.0}, forks)
    assert word(text) == "don't adopt" and "- fcpa6: he wins +9.00 ± 0.00 more than from today's best, the limit is 5, error included" in text
    over_, fixed = (cfg[k]["wide-t"][0] for k in ("today's best over the bot without its thinking", "that bot over the fixed file"))
    text = page(cfg, {**WIN, "wide-t": 20 - over_ - fixed}, forks)
    assert word(text) == "don't adopt" and re.search(r"- wide-t: he wins \+20\.00 ± .* more than from the fixed file, the limit is 20", text)


def test_one_weak_one_is_shown_and_decides_nothing(cfg):
    def lost(got):
        del got["amateur-1-second"][1][3]
    text = page(cfg, {**WIN, 1: -50.0})
    assert word(text) == "passes: adopted on the owner's word, for tables where nobody else is ours" and re.search(r"\| one formula, four small \| 3,000 \| -50\.00", text)
    text = page(cfg, WIN, lost)
    assert word(text).startswith("passes") and "One amateur, four second: not played whole, so not read." in text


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
    for who, had, why in ((["A", "B"], failed, "B didn't pass the braver exam"), (["B"], {"A": HAD["A"]}, "didn't pass"), ([], HAD, "choose A"), (["C"], HAD, "choose A"), (["typed"], HAD, "there is none"), (["A", "A"], HAD, "choose A")):
        with pytest.raises(SystemExit, match=why):
            X.choose(raw, who, had)
    with pytest.raises(SystemExit, match="chosen already"):
        X.choose(two, ["A"], HAD)


def test_without_a_choice_no_counted_hand(raw, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    for do in (lambda: X.closed(raw), lambda: X.bots(raw), lambda: K.begin(raw, ["formula-1"], "nowhere"), lambda: X.start_text(raw, "c" * 40, ["a", "b"])):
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
    assert sum(p["kind"] == "mixed" for n, p in all_.items() if "again" not in p and "shown" not in p) == 48
    for name, p in all_.items():
        said = K.command(both, p, 0, 4, both["judging"], "forks", 2)
        said = dict(zip(said[1::2], said[2::2]))
        kind, seed, first = p["kind"], int(said["--seed"]), int(said["--first"])
        assert 1320961 <= seed <= 1321008 and int(said["--players"]) == 1316739 + p["test"] and said["--hands"] == ("20" if kind == "attack" else "300")
        assert said["--table"].startswith({"mixed": f"mixed:{p.get('weak')}:{p.get('of')}:", "strong": "strong:", "weak": p["table"], "attack": p["table"], "check": "mixed:" if p.get("weak") else "strong:"}[kind])
        assert len(said["--arms"].split(",")) == {"mixed": 3, "strong": 3, "weak": 3, "attack": 3, "check": 1}[kind] and ("--rivers" in said) == (kind in ("mixed", "strong", "weak"))
        assert all((new.count("&shared=off"), old.count("&shared=off"), new.replace("&shared=off", "") == old) == (1, 0, kind == "weak") for new, old in (x.removeprefix("apart:").split(" than ") for x in said["--arms"].split(",") if " than " in x)) and said["--pairs"] == ("20" if kind in ("mixed", "weak") else "100" if kind in ("check", "attack") else "300")
        if "again" not in p:        # no two parts play the same table number of one seed and one set of people
            for n in range(first, first + p["sessions"]):
                assert seen.setdefault((seed, n), name) == name
        # Fewer questions about our own hands only where a weak one sits, and nowhere else.
        assert said.get("--own-parts") == ("4" if p.get("weak") else "1326" if kind == "weak" else None) and (not p.get("weak") or said["--ways"] == "own")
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
    assert raw["limits"] == {k: theirs["limits"][k] for k in ("weak", "strong", "fcpa6", "wide-t")}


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
    assert sessions_of(cfg, [x for _, work in dealt for x in work]) == {name: list(range(p["sessions"])) for name, p in X.parts(cfg).items() if "if" not in p and "shown" not in p}
    hours = [h for h, _ in dealt]
    assert max(hours) - min(hours) < 0.4 and (n < 16 or max(hours) <= 5)
    pieces = [x for heap in X.heaps(cfg, n, True)[0].values() for x in heap]
    assert len(set(pieces)) == len(pieces) and max(K.hours_of(cfg, X.parts(cfg)[name]) * 60 * count / X.parts(cfg)[name]["sessions"] for name, _, count in pieces) <= 15


def test_one_start_text_for_all_machines(raw):
    names = [f"claude/m-{i}" for i in range(1, 19)]
    text = X.start_text(X.choose(raw, ["A"], HAD), "c" * 40, names)
    assert not re.search(r"\{[A-Z]+\}", text) and f"COMMIT={'c' * 40} MACHINE=NUMBER/18 BRANCHES=\"{' '.join(names)}\" bash docs/research/runs/exam/told/free.sh" in text
    for wrong in ([], ["a", "a"], ["main"], ["a b"]):
        with pytest.raises(SystemExit, match="every machine's own branch"):
            X.start_text(X.choose(raw, ["A"], HAD), "c" * 40, wrong)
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


# --- a bot that is typed in ----------------------------------------------------------------------------

NEW = {"words": WORDS["A"] + "&stranger={far}@{far cards}@never-all-in&shared=off", "parts": ["the braver council", "the third answer in its notes, with one file"], "off the list": sorted(HAD["A"]["off the list"] + ["stranger"]),
       "carries": {"far": {"at": "~/bots/far/strategy.bps", "sha256": "ab" * 32, "cards": "k200", "size": "0.4 GB"}}}
WHOLE = {**NEW, "words": None, "name": "both:hands=posterior@river:council:{FILE}&patch={MEND}&{COUNCIL}&" + NEW["words"] + "|over:{SEARCH}&unless=lost@patched:blueprint:{FILE}|{MEND}"}


def with_typed(raw, **who):
    return {**raw, "typed": {"about": "", **who}}


@pytest.fixture
def new(raw):
    return small(X.chosen(X.choose(with_typed(raw, C=NEW), ["C"], HAD)))


def test_a_typed_bot_sits_with_its_whole_name(raw, new, monkeypatch):
    monkeypatch.setenv("W", "/w")
    who, far = X.bots(new), os.path.expanduser("~/bots/far/strategy.bps") + "@/w/cards/k200"
    assert who["both"] == who["rival"].replace(X.B.TODAY, WORDS["A"] + f"&stranger={far}@never-all-in&shared=off") and who["word"] == who["more"] == f"apart:{who['both']} than {who['rival']}"
    other = X.choose(with_typed(raw, D=WHOLE), ["typed"])
    whole = X.bots(X.chosen(other))["both"]
    assert X.called(other) == "D" and whole.startswith("both:hands=posterior@river:council:/") and "&unless=lost@patched:" in whole and "{" not in whole and other["open"] == [] and X.closed(other).startswith("closed: D")
    parts = X.parts(new)
    assert "far" in K.needs(new, parts["formula-1"]) and "far" in K.needs(new, parts["fcpa6"]) and "far" not in K.needs(new, parts["check-bad"]) and new["files"]["far"]["sha256"] == "ab" * 32
    assert "| `far` | `~/bots/far/strategy.bps` | 0.4 GB |" in X.start_text(X.chosen(X.choose(with_typed(raw, C=NEW), ["C"])), "c" * 40, list("abc"))


def test_a_typed_bot_is_held_against_todays_best_at_five_weak_ones(new):
    text = page(new, {**WIN, "weak": 6.0})
    assert word(text).startswith("passes: adopted") and "- the third answer in its notes, with one file" in text and "Files that it carries: `far` (abababab...)" in text and "{far cards}" in text
    assert re.search(r"\| amateur \| 3,000 \| \+6\.00 ± 0\.\d+ \| \+6\.00 ± 0\.\d+ \| \+6\.00 ± 0\.\d+ \|", text) and "untold" not in text.split("## Among five weak ones")[1].split("##")[0]
    text = page(new, {**WIN, "learned": -3.0})
    assert word(text) == "don't adopt" and "five of learned: -3.00 ± 0." in text


ASKS = {**WHOLE, "name": "ask:on:" + WHOLE["name"].replace("|over:{SEARCH}", "|over:tiny=check&{SEARCH}"), "parts": WHOLE["parts"] + ["the one-blind question"]}


def test_a_typed_bot_that_asks_the_one_blind_question(raw):
    cfg = small(X.chosen(X.choose(with_typed(raw, C=WHOLE, D=ASKS), ["C", "D"], HAD)))
    who = X.bots(cfg)
    assert cfg["who sits"] == ["C", "D"] and who["both B"] == "ask:on:" + who["both"].replace("|over:", "|over:tiny=check&") and who["more B"] == f"apart:{who['both B']} than {who['rival']}"
    text = page(cfg, {**WIN, "weak": 0.0}, beside={**WIN, "weak": 0.0})
    assert "| **C** | **passes" in text and "| **D** | **passes" in text and "- the one-blind question" in text
    text = page(cfg, {**WIN, "weak": 0.0}, beside={**WIN, "weak": 3.0})     # what the question alone brings, on a line of its own
    assert re.search(r"What C wins more than D, from the same sessions; it decides nothing: at the mixed tables [+-]0\.\d+ ± [\d.]+, among five strong strangers [+-]0\.\d+ ± [\d.]+, among five weak ones -[23]\.\d+ ± [\d.]+ bb/100", text)
    for name in (ASKS["name"].replace("tiny=check&", ""), WHOLE["name"].replace("|over:{SEARCH}", "|over:tiny=check&{SEARCH}"), "asks:" + WHOLE["name"]):
        with pytest.raises(SystemExit, match="go together|begins with both:"):
            X.choose(with_typed(raw, D={**ASKS, "name": name}), ["D"])


UNTOLD = {**WHOLE, "told": False, "name": WHOLE["name"].replace("&shared=off", ""), "parts": ["the braver council, not told", "the last 40 blinds"]}


def test_a_typed_bot_that_isnt_told_passes_by_the_weak_tables_too(raw):
    """An ordinary bot beside a told one. Five weak ones are the second question of every exam before this one, so a clear win there is enough for it."""
    cfg = small(X.chosen(X.choose(with_typed(raw, C=WHOLE, D=UNTOLD), ["C", "D"], HAD)))
    cfg = {**cfg, "somebody who fakes weakness": {"C": OWNER, "D": OWNER}}        # its price and credit aren't today's best's, so it needs a line of its own
    assert "shared=" not in X.bots(cfg)["both B"] and [X.is_told(cfg, w) for w in X.sitting(cfg)] == [True, False]
    text = page(cfg, {"mixed": 0.0, "weak": 6.0}, beside={"mixed": 0.0, "weak": 6.0})
    of = {x: text.split(f"# The told exam of {x}: ")[1] for x in "CD"}
    told, untold = of["C"].split("# The told exam of D")[0], of["D"]
    assert text.startswith("# Two bots on the same cards") and "| **C** | **don't adopt** |" in text and "| **D** | **passes: it may be adopted on the owner's word** |" in text
    assert "- a clear win at five weak ones, the three kinds together (+" in untold and "at five weak ones, the three kinds" not in told and "What a cheat may take" in told and "What a cheat may take" not in untold
    assert "This bot isn't told that it sits alone" in untold and "The word is right only where" not in untold
    nothing = page(cfg, WIN, beside={"mixed": 0.0, "weak": 0.0})
    assert "| **D** | **don't adopt** |" in nothing and "- no clear win at five weak ones" in nothing
    lost = page(cfg, WIN, beside={"mixed": 0.0, "weak": 12.0, "learned": -3.0})      # a clear win in the mean pays for no kind that is over its limit
    assert "| **D** | **don't adopt** |" in lost and "five of learned: -3.00 ± 0." in lost


def test_an_untold_bot_with_another_shield_waits_for_the_owners_line(raw):
    """Untold isn't enough to sit anywhere: with another price, credit or count of who may share it, a cheat may take more than from today's best."""
    today = raw["bases"]["today"]["words"]
    same = {"told": False, "words": today + "&agree=on", "parts": ["another way to decide"]}
    other = {**same, "words": same["words"].replace("credit=7.5", "credit=600")}
    for one, waits in ((same, False), (other, True)):
        cfg = small(X.chosen(X.choose(with_typed(raw, D=one), ["D"], HAD)))
        cfg = {**cfg, "somebody who fakes weakness": None}
        assert X.other_shield(cfg, "typed:D") == (["credit"] if waits else [])
        text = page(cfg, WIN)
        assert ("NOT TO BE ADOPTED YET" in text) == waits and ("It doesn't guard itself as today's best does** (credit=)" in text) == waits
        assert ("so it may sit anywhere" in text) != waits
        if waits:
            assert "passes: it may be adopted on the owner's word" in page({**cfg, "somebody who fakes weakness": OWNER}, WIN).split("\n")[0]
    # The same for one that is guarded as today's best is, and plays its open hands in another way.
    for more, words in (("&ahead=12:2&trust=10:0.3", ["ahead", "trust"]), ("&plans=file", ["plans"])):
        bold = {**same, "words": same["words"] + more, "off the list": words}
        cfg = {**small(X.chosen(X.choose(with_typed(raw, D=bold), ["D"], HAD))), "somebody who fakes weakness": None}
        assert X.other_shield(cfg, "typed:D") == words and "NOT TO BE ADOPTED YET" in page(cfg, WIN)
        assert "It guards itself against a second bot of ours at the table as today's best does, **but it plays its open hands in another way**" in page(cfg, WIN)


def test_the_owners_line_about_one_bot_releases_no_other(raw):
    """A told and an untold bot that both plan ahead: what a cheat takes from the one says nothing about the other."""
    words = raw["bases"]["today"]["words"] + "&ahead=12:2&trust=10:0.3"
    of = lambda extra, **more: {"words": words + extra, "parts": ["plans ahead"], "off the list": ["ahead", "trust"], **more}
    cfg = small(X.chosen(X.choose(with_typed(raw, C=of("&shared=off"), D=of("", told=False)), ["C", "D"], HAD)))
    waits = lambda line: ["NOT TO BE ADOPTED YET" in row for row in page({**cfg, "somebody who fakes weakness": line}, WIN, beside=WIN).split("\n") if row.startswith(("| **C** |", "| **D** |"))]
    yes, no = {"holds": True, "said": "Enough."}, {"holds": False, "said": "Too much."}
    assert waits(None) == [True, True] and waits(yes) == [False, True] and waits(no) == [True, True]
    assert waits({"C": yes}) == [False, True] and waits({"D": yes}) == [True, False] and waits({"C": yes, "D": yes}) == [False, False] and waits({"C": no, "D": yes}) == [True, False]
    with pytest.raises(SystemExit, match="speaks of E, who doesn't sit here"):
        waits({"E": yes})


@pytest.mark.parametrize("change, says", [
    ({"told": True}, "shared=off, pays= and credit= have to stand"), ({"told": "no"}, "without quotes"), ({"name": WHOLE["name"]}, "shared= stands in its name"),
    ({"name": UNTOLD["name"].replace("|over:", "&door=0.02&upper=6:0.4|over:")}, "door, upper= stands in its name"),
    ({"name": UNTOLD["name"].replace("|over:", "&fits=10:0.3|over:")}, "fits= stands in its name")])
def test_whoever_isnt_told_says_so(raw, change, says):
    with pytest.raises(SystemExit, match=re.escape(says)):
        X.choose(with_typed(raw, D={**UNTOLD, **change}), ["D"])


def test_a_typed_bot_beside_the_braver_exams(raw):
    cfg = small(X.chosen(X.choose(with_typed(raw, C=NEW), ["C", "A"], HAD)))
    assert cfg["who sits"] == ["A", "C"] and cfg["words B"] == "typed:C"
    text = page(cfg, {**WIN, "weak": 0.0}, beside={**WIN, "weak": -9.0})
    assert "| **A** | **passes" in text and "| **C** | **don't adopt** |" in text and "What A wins more than C" in text and ", among five weak ones " not in text.split("What A wins more than C")[1].split("\n")[0]
    a = X.only(cfg, rows(cfg, WIN), "B")[0]
    assert X.called(a) == "C" and X.before(a)["amateur"].mean == 0.0


@pytest.mark.parametrize("table", ["big-tree", "small", "second", "bot"])
def test_who_carries_its_examiner_isnt_played(raw, table, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    for sha in [raw["files"][table]["sha256"], *raw["other forms"].get(table, [])]:
        cfg = with_typed(raw, C={**NEW, "carries": {"far": {**NEW["carries"]["far"], "sha256": sha}}})
        with pytest.raises(SystemExit, match=f"NOT PLAYED: C carries `far` .* that is `{table}`"):
            X.choose(cfg, ["C"])
        with pytest.raises(SystemExit, match="NOT PLAYED"):       # typed in behind choose's back
            X.chosen({**cfg, "open": [], "words": "typed:C"})
        with pytest.raises(SystemExit, match="NOT PLAYED"):
            X.closed({**cfg, "open": [], "words": "typed:C", "off the list": []})


@pytest.mark.parametrize("change, says", [
    ({"off the list": HAD["A"]["off the list"]}, "stranger: the words of its name that stand in NOT_IN_AN_EXAM"),
    ({"words": NEW["words"].replace("&shared=off", "")}, "once each"), ({"words": NEW["words"].replace("&credit=60", "")}, "once each"),
    ({"words": NEW["words"].replace("{far}", "~/bots/far.bps")}, "no path stands"), ({"words": NEW["words"].replace("{far}", "/bots/far")}, "no path stands"),
    ({"words": NEW["words"].replace("{far}", "{near}")}, "has to stand in"), ({"carries": {}}, "has to stand in"), ({"words": NEW["words"] + ",x=1"}, "no comma"), ({"parts": []}, "parts"),
    ({"name": WHOLE["name"]}, "either"), ({"words": None}, "either"), ({"carries": {"far": {**NEW["carries"]["far"], "sha256": "ab"}}}, "all 64 digits"),
    ({"carries": {"far": {**NEW["carries"]["far"], "cards": "k7"}}}, "nobody knows the card tables k7")])
def test_what_is_typed_wrong_is_refused(raw, change, says):
    with pytest.raises(SystemExit, match=re.escape(says)):
        X.choose(with_typed(raw, C={**NEW, **change}), ["C"])


# --- until nothing is missing ----------------------------------------------------------------------------

def nothing(cfg, i):
    return {"machine": i, "of": K.made_by(cfg), "playing": None, "died": [], "fcpa6 differs": False, "speed": {}, "done": []}


def night(cfg, n, minutes_of, dead=(), files=lambda i, name: True, differs=False):
    """A night by next_piece alone, each machine seeing all lists at once. ``minutes_of``: how long a piece takes. ``dead``: {machine: minute} from which on it says and does nothing more. Gives who played what, and when each was through."""
    lists, at, played, over = {i: nothing(cfg, i) for i in range(1, n + 1)}, {i: 0.0 for i in range(1, n + 1)}, [], {}
    own = dict.fromkeys(at, True)
    while at:
        i = min(at, key=at.get)
        now = at[i]
        for j, x in lists.items():
            if x["playing"] and x["playing"][3] + 60 * x["playing"][4] <= 60 * now + 1e-6 and not (j in dead and x["playing"][3] / 60 + x["playing"][4] > dead[j]):
                x["done"].append(x["playing"][:3])
                x["fcpa6 differs"] |= differs and x["playing"][0] == "fcpa6"
                x["playing"] = None
        if i in dead and now >= dead[i]:
            del at[i]
            continue
        p = X.next_piece(cfg, n, i, lists[i], {j: x for j, x in lists.items() if j != i}, 60 * now, lambda name: files(i, name), own[i])
        if p is None and own[i]:
            own[i] = False
        elif p is None:
            over[i] = at.pop(i)
        elif p == "wait":
            at[i] += 5
        else:
            played.append((i, p, now))
            lists[i]["playing"] = [*p, 60 * now, minutes_of(i, p)]
            at[i] += minutes_of(i, p)
    return played, over


def sessions_played(played):
    out = {}
    for _, (name, first, count), _ in played:
        out.setdefault(name, set()).update(range(first, first + count))
    return out


def test_the_machines_help_each_other_until_nothing_is_missing(raw):
    cfg = X.choose(raw, ["A"], HAD)
    all_, wanted = X.parts(cfg), {k: set(range(p["sessions"])) for k, p in X.parts(cfg).items() if "if" not in p}
    usual = lambda i, p: K.hours_of(cfg, all_[p[0]]) * 60 * p[2] / all_[p[0]]["sessions"]
    played, over = night(cfg, 6, usual)
    assert sessions_played(played) == wanted and max(over.values()) - min(over.values()) < 30
    # One kind of table takes four times as long as reckoned, and one machine half as fast as the others: still everybody is through at about the same time.
    slow = lambda i, p: usual(i, p) * (4 if "formula" in p[0] else 1) * (2 if i == 3 else 1)
    played, over = night(cfg, 6, slow)
    assert sessions_played(played) == wanted and max(over.values()) - min(over.values()) < 90 and len(played) < 1.03 * len({p for _, p, _ in played})
    # Two machines die, one of them in the middle of a piece: the others take everything over.
    played, over = night(cfg, 6, usual, dead={2: 100, 5: 0})
    assert set(over) == {1, 3, 4, 6} and sessions_played([x for x in played if x[0] not in (2, 5)] + [x for x in played if x[0] == 2 and x[2] + usual(2, x[1]) <= 100]) == wanted
    # Whoever lacks a file leaves its parts to the others.
    played, over = night(cfg, 6, usual, files=lambda i, name: "bot" not in K.needs(cfg, all_[name]) or i in (4, 5))
    assert sessions_played(played) == wanted and {i for i, p, _ in played if "bot" in K.needs(cfg, all_[p[0]])} <= {4, 5}


def test_the_full_attackers_are_dealt_out_only_if_he_meets_another_bot(raw):
    cfg = X.choose(raw, ["A"], HAD)
    all_ = X.parts(cfg)
    usual = lambda i, p: K.hours_of(cfg, all_[p[0]]) * 60 * p[2] / all_[p[0]]["sessions"]
    played, over = night(cfg, 18, usual, differs=True)
    assert len(sessions_played(played)["wide-t"]) == 400 and len(sessions_played(played)["fcpa6-full"]) == 1000 and max(over.values()) < 60 * 5
    assert next(p[0] for i, p, _ in played if i == 18) == "fcpa6" and "wide-t" not in sessions_played(night(cfg, 18, usual)[0])
    twice = {name: {i for i, p, _ in played if p[0] == name and p[1] < 8} for name in ("second-1", "again-second-1")}
    assert not twice["second-1"] & twice["again-second-1"]


def test_a_piece_that_dies_everywhere_ends(raw):
    cfg = X.choose(raw, ["A"], HAD)
    own = X.heaps(cfg, 2, False)[0]
    done = [list(p) for h in (*own.values(), X.heaps(cfg, 2, False)[2]) for p in h if p != own[1][0]]
    mine, theirs = {**nothing(cfg, 1), "done": done}, nothing(cfg, 2)
    ask = lambda died, others=(), own_only=False: X.next_piece(cfg, 2, 1, {**mine, "died": [list(own[1][0])] * died}, {2: {**theirs, "died": [list(own[1][0])] * len(others)}}, 0, own_only=own_only)
    assert ask(0) == ask(1) == ask(1, "xx") == own[1][0] and ask(2) is None and ask(2, own_only=True) is None
    claimed = {**theirs, "playing": [*own[1][0], 100]}
    assert X.next_piece(cfg, 2, 1, mine, {2: claimed}, 200) == "wait" and X.next_piece(cfg, 2, 1, mine, {2: claimed}, 100 + X.STALE) == own[1][0]


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_the_lists_come_from_the_branches(raw, tmp_path, monkeypatch):
    cfg = X.choose(raw, ["A"], HAD)
    monkeypatch.setenv("W", str(tmp_path / "w"))
    os.makedirs(tmp_path / "w")
    git = lambda *x: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *x], check=True, capture_output=True)
    git("init", "-q", "--bare", str(tmp_path / "there"))
    at = tmp_path / "here"
    os.makedirs(at / "docs/research/runs/exam/told/rows")
    git("init", "-q", str(at))
    for i, x in ((2, {**nothing(cfg, 2), "done": [["formula-1", 0, 8]]}), (3, {**nothing(cfg, 3), "of": {"settings": "others"}})):
        with open(at / f"docs/research/runs/exam/told/rows/machine-{i}.json", "w") as f:
            json.dump(x, f)
        git("-C", str(at), "add", "-A")
        git("-C", str(at), "commit", "-qm", "x")
        git("-C", str(at), "push", "-q", str(tmp_path / "there"), f"HEAD:refs/heads/m{i}")
    monkeypatch.setenv("REMOTE", str(tmp_path / "there"))
    seen = X.Others(cfg, 1, ["m1", "m2", "m3", "m4"]).look()      # m1 is its own, m3 played something else, m4 isn't there yet
    assert list(seen.lists) == [2] and seen.lists[2]["done"] == [["formula-1", 0, 8]]
    shutil.rmtree(tmp_path / "there")
    assert list(seen.look().lists) == [2]


# --- the base: which bot is today's best ----------------------------------------------------------------

LEAD = {"strangers": [-0.0527, 0.0504], "formula": [35.8893, 1.7404], "amateur": [7.6961, 0.8907], "learned": [21.611, 1.2701], "fcpa6": [0.0, 0.0], "wide-t": [0.0, 0.0]}
LESS = {"formula": [15.0, 1.7], "amateur": [0.5, 0.9], "learned": [14.0, 1.3]}
HAD_B = {"A": {**HAD["A"], "over": {"B": LESS}}, "B": {**HAD["B"], "lead": LEAD, "over": {"A": {k: [-m, e] for k, (m, e) in LESS.items()}}}}


def our_best(tmp_path, words):
    """app/play/bots.py as it is, or as it will be once our best bot is another one."""
    said = open(os.path.join(ROOT, "app/play/bots.py"), encoding="utf-8").read()
    (tmp_path / "bots.py").write_text(f'{said}\nCOUNCIL = "{K.settings()["council"]}&{words}"\n', encoding="utf-8")
    return str(tmp_path / "bots.py")


@pytest.fixture
def on_b(raw, tmp_path):
    """The settings with B as today's best, its frozen page, and a program that plays it."""
    (tmp_path / "FROZEN.md").write_text(f"`both:council:...&{WORDS['B']}|over:...`", encoding="utf-8")
    bases = {**raw["bases"], "B": {**raw["bases"]["B"], "page": str(tmp_path / "FROZEN.md")}}
    return {**raw, "base": "B", "bases": bases}, our_best(tmp_path, WORDS["B"])


def test_the_base_in_the_settings(raw):
    assert raw["bases"]["today"]["words"] == X.B.TODAY and raw["bases"]["B"]["words"] == WORDS["B"] and raw["bases"]["B"]["lead"] == LEAD and "lead" not in raw["bases"]["today"]
    page = open(os.path.join(AT, raw["bases"]["today"]["page"]), encoding="utf-8").read()
    assert X.B.TODAY in page
    known_ = X.B.known(raw, "today's best over the bot without its thinking")
    assert {k: (f.mean, f.se) for k, f in X.without_thinking({**raw, "base": "today"}).items()} == {k: (f.mean, f.se) for k, f in known_.items()}


@pytest.mark.parametrize("which", ["today", "B"])
def test_both_bases_from_the_choice_to_the_page(raw, on_b, tmp_path, which):
    settings, app = ({**raw, "base": "today"}, our_best(tmp_path, X.B.TODAY)) if which == "today" else on_b
    old = X.B.TODAY if which == "today" else WORDS["B"]
    cfg = small(X.chosen(X.choose(settings, ["A", "B"], HAD_B, app)))
    who = X.bots(cfg)
    assert who["rival"].count(old) == 1 and who["rival"].count("pays=") == 1 and "shared" not in who["rival"] and who["both"] == who["rival"].replace(old, WORDS["A"] + "&shared=off") and who["both B"] == who["rival"].replace(old, WORDS["B"] + "&shared=off")
    a, b = (X.only(cfg, rows(cfg, WIN), x)[0] for x in "AB")
    assert {k: f.mean for k, f in X.before(a).items()} == ({"formula": 25.0, "amateur": 6.0, "learned": 15.0} if which == "today" else {k: m for k, (m, _) in LESS.items()})
    assert X.before(b)["amateur"].mean == (6.0 if which == "today" else 0.0) and (which == "today" or X.before(b)["formula"].se == 0.0)
    text = page(cfg, WIN, beside=WIN)
    assert text.count("**passes: adopted") == 2 and f"instead of `{old}`" in text and ("Today's best is `B` of the braver exam, untold" in text) == (which == "B")
    # five weak ones get more hands against B, because nothing is known there beforehand that a loss could lean on
    big = X.parts(X.chosen(X.choose(settings, ["A"], HAD_B, app)))
    assert [big[f"{k}-1"]["sessions"] for k in ("formula", "amateur", "learned")] == ([50, 167, 50] if which == "today" else [334] * 3)


def test_the_sums_over_the_older_bots_have_the_bases_own_lead(on_b, monkeypatch):
    settings, app = on_b
    cfg = small(X.choose(settings, ["B"], HAD_B, app))
    thinks, fixed = (X.B.known(cfg, k) for k in ("today's best over the bot without its thinking", "that bot over the fixed file"))
    got = X.without_thinking(cfg)
    for k, (m, e) in LEAD.items():
        assert got[k].mean == pytest.approx(thinks[k].mean + m) and got[k].se == pytest.approx((thinks[k].se ** 2 + e ** 2) ** 0.5)
    # A bot that loses 60 there fails against all three, and each reason has its own sum.
    text = page(cfg, {**WIN, "formula": -60.0})
    said = {whom: float(re.search(rf"five of formula: (\S+) ± \S+ against {re.escape(whom)}", text)[1]) for whom in ("today's best", X.B.WITHOUT)}
    assert said["today's best"] == -60.0 and said[X.B.WITHOUT] == pytest.approx(-60 + LEAD["formula"][0] + thinks["formula"].mean, abs=0.011)
    assert not re.search(rf"five of formula: \S+ ± \S+ against {re.escape(X.B.FIXED)}", text) or -60 + LEAD["formula"][0] + thinks["formula"].mean + fixed["formula"].mean < 2
    # Does fcpa6 meet the very same bot? It is asked of the base: its arm is the last one of his row.
    rival = K.command(cfg, X.parts(cfg)["fcpa6"], 0, 1, cfg["judging"], "forks", 1)
    arms = rival[rival.index("--arms") + 1].split(",")
    assert WORDS["B"] in arms[-1] and "shared" not in arms[-1] and X.B.TODAY not in rival[rival.index("--arms") + 1]


def test_the_choice_refuses_a_base_that_isnt_our_best_bot(raw, on_b, tmp_path):
    settings, plays_b = on_b
    with pytest.raises(SystemExit, match="isn't our best bot.*COUNCIL"):
        X.choose({**raw, "base": "today"}, ["A"], HAD_B, plays_b)
    (tmp_path / "x").mkdir()
    with pytest.raises(SystemExit, match="isn't our best bot.*COUNCIL"):
        X.choose(settings, ["A"], HAD_B, our_best(tmp_path / "x", X.B.TODAY))
    no_page = {**settings, "bases": {**settings["bases"], "B": {**settings["bases"]["B"], "page": "nowhere.md"}}}
    (tmp_path / "other.md").write_text("another bot", encoding="utf-8")
    other = {**settings, "bases": {**settings["bases"], "B": {**settings["bases"]["B"], "page": str(tmp_path / "other.md")}}}
    moved = {**HAD_B, "B": {**HAD_B["B"], "lead": {**LEAD, "formula": [30.0, 1.7404]}}}
    failed = {**HAD_B, "B": {**HAD_B["B"], "said": "don't adopt"}}
    for cfg_, had, why in ((no_page, HAD_B, "frozen page isn't there"), (other, HAD_B, "doesn't have its council's words"), (settings, moved, "isn't the braver exam's at formula"), (settings, failed, "no such bot that passed"), ({**raw, "base": "C"}, HAD_B, "only these are known: today, B")):
        with pytest.raises(SystemExit, match=why):
            X.choose(cfg_, ["A"], had, plays_b)


def test_the_kits_base_is_our_best_bot():
    """Whoever changes our best bot before this exam has begun has to change its base too."""
    cfg = K.settings()
    if cfg["open"]:
        REAL_BASE(cfg, None, X.braver_exam())
        assert cfg["base"] == "B"


def test_the_noise_against_b_is_written_down_by_the_choice(raw, on_b):
    settings, app = on_b
    out = X.choose(with_typed(settings, C=NEW), ["C"], HAD_B, app)
    assert out["noise"]["weak direct formula"] == 3.0
    measured = {**out, "noise": {**out["noise"], "weak direct formula": 4.4}}        # and what measure writes stays
    # It moves no hands: those are the settings' own, and never fewer than the plan's 100,200.
    planned = -(-settings["bases"]["B"]["hands"]["weak direct formula"] // settings["session"])
    assert X.chosen(measured)["noise"]["weak direct formula"] == 4.4 and X.parts(X.chosen(measured))["formula-1"]["sessions"] == planned >= 334


def test_the_bases_lead_is_the_braver_exams_own(raw):
    """Out of its real rows, which have been read since 07:24 UTC on 30 December."""
    had = X.braver_exam()
    assert had["B"]["words"] == WORDS["B"] and all(had["B"]["lead"][k] == pytest.approx(raw["bases"]["B"]["lead"][k], abs=1e-4) for k in LEAD)
    assert had["A"]["over"]["B"]["formula"] == pytest.approx([15.09, 1.69], abs=0.006) and had["A"]["over"]["B"]["amateur"] == pytest.approx([0.56, 0.92], abs=0.006)
