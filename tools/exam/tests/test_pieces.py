"""The pieces' exam (docs/research/runs/exam/pieces/): our best bot with every piece that has passed, against itself without. Where each word of the one line goes, who sits where, what the engine gets, what
closes it, and that a made-up win, a made-up tie and every broken limit are read rightly. What is ../../exam/told's and ../../exam/braver's own is tested in test_told.py and test_braver.py."""
import copy
import importlib.util
import json
import os
import random
import re
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
AT = os.path.join(ROOT, "docs/research/runs/exam/pieces")


def program():
    spec = importlib.util.spec_from_file_location("pieces_exam", os.path.join(AT, "pieces.py"))
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


X = program()
K = X.K
LINE = "adviser=four-flopturn many=1000/2000 more-turn=b0.25+b0.33+b0.75 more-river=b0.25+b0.33+b0.75 gear=unsure/3/50/blind-river=0.05&step=4"


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "WORDS", "WORDS_B", "BRANCHES", "BRANCH", "MACHINE", "REMOTE", "EXAM", "ENGINE", "MADE_FROM", "BIN", "T"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("W", str(tmp_path / "w"))


@pytest.fixture
def raw():
    with open(os.path.join(AT, "settings.json"), encoding="utf-8") as f:
        said = json.load(f)
    said.pop("tried", None)
    return {**said, "open": ["the pieces", "the seeds", "close"], "pieces": LINE, "judging": None}


@pytest.fixture
def cfg(raw):
    """As on the day, with ten sessions a part."""
    return {**raw, "open": [], "judging": {"deals": 1, "players": [2, 3]}, "sessions": {k: v if k == "about" else 10 for k, v in raw["sessions"].items()}}


def on(cfg, line):
    """The same day with another line of words, ten sessions a part."""
    cfg = X.chosen({**cfg, "pieces": line})
    return {**cfg, "by case": {}, "sessions": {k: v if k == "about" else 10 for k, v in cfg["sessions"].items()}}


def rows(cfg, better, spread=0.3):
    """Rows of every part, counted as the engine counts them. ``better``: what the pieces win more, in bb/100, by the part's name, its table, its line of the rule, or its kind. The noise has the mean 0."""
    usual, got, rng = {"check-bad": -60.0, "check-mixed": 5.0, "check-strong": 1.0, "fcpa6": -1.0, "wide-t": -1.0, "check-ruler": -30.0, "check-ruler-chips": -30.0, "dice": 0.0}, {}, random.Random(1)
    head = [{**K.made_by(cfg), "commit": "c" * 40, "files": {}}]
    for name, p in X.parts(cfg).items():
        if "again" in p:
            got[name] = (head, {n: {**copy.deepcopy(got[p["again"]][1][n]), "seconds": 9.0} for n in range(p["sessions"])})
            continue
        lead = next(({**usual, **better}[k] for k in (name, *([p["by"]] if p["by"] == "dice" else []), p["table"] if p["kind"] not in ("check", "dice", "ruler", "ruler chips") else name, p["by"], p["kind"]) if k in {**usual, **better}), 0.0)
        noise = [rng.gauss(0, spread if p["kind"] != "attack" else 0) for _ in range(p["sessions"])]
        noise = [x - sum(noise) / len(noise) for x in noise]

        def arm(x):
            won = p["hands"] * x
            return {"chips": won, "ways": [0.0, won, won], "forks": 3 if x else 0, "odd": 0, "thinking": 1.0, "pricing": 1.0}
        by = lambda n: {"more": lead + noise[n], "both": lead + 7, "rival": 7.0, "bare": lead + 6, "thinker": lead + noise[n], "same": 0.0, "file or council": lead + noise[n], "other dice": lead + noise[n]}
        got[name] = (head, {n: {"number": n, "hands": p["hands"], "seconds": 1.0, "arms": [arm(by(n)[x]) for x in X.names_of(cfg, p)], "each": []} for n in range(p["sessions"])})
    return got


def page(cfg, better, change=None):
    got = rows(cfg, better)
    if change:
        change(got)
    return X.read(cfg, got)


def word(text):
    return re.search(r"^# The pieces' exam: (.+)$", text, re.M)[1]


WIN, PASSES = {"strong": 2.0}, "passes: the bot with the pieces may become our best bot, on the owner's word"


# --- the words ----------------------------------------------------------------------------------------

def test_every_word_goes_to_its_place_and_nothing_else_moves(raw):
    old, new = X.bots(raw)["rival"], X.bots(raw)["both"]
    second, cards = K.place_of(raw, "four-flopturn")
    assert new.startswith("both:gear=unsure/3/50/blind-river=0.05&step=4:hands=posterior@river:council:")
    assert f"&unless=lost&adviser={second}?tables={cards}&many=1000/2000&more-turn=b0.25+b0.33+b0.75&more-river=b0.25+b0.33+b0.75@patched:" in new
    for x in ("gear=unsure/3/50/blind-river=0.05&step=4:", f"&adviser={second}?tables={cards}", "&many=1000/2000", "&more-turn=b0.25+b0.33+b0.75", "&more-river=b0.25+b0.33+b0.75"):
        assert new.count(x) == 1
        new = new.replace(x, "")
    assert new == old
    with_d = X.bots({**raw, "pieces": "doubles=small"})
    assert with_d["both"].replace("&doubles=small|over:", "|over:") == with_d["rival"] == old and with_d["more"].startswith("apart:both:")
    assert X.bots(raw)["more"] == f"more:{X.bots(raw)['both']} than {old}"
    # For the enemy who holds both files: the same bot, and only the second file is gone.
    assert X.bots(raw)["bare"] == X.bots(raw)["both"].replace(f"&adviser={second}?tables={cards}", "")


@pytest.mark.parametrize("line, says", [
    ("", "nobody has said yet"), ("blind=0.05", "no piece that this exam knows"), ("many", "no piece that this exam knows"), ("many=1/2 many=1/2", "stands twice"), ("adviser=~/x.bps", "a sign that would end"),
    ("adviser=/x.bps", "a sign that would end"), ("many=1000/2000&blind=0", "a sign that would end"), ("gear=unsure/3/50/blind=0:hands=x", "a sign that would end"), ("adviser=nobody", "no file of this name"),
    ("adviser-least=0.01", "and no adviser="), ("adviser=five", "two files that are one"), ("adviser=second", "NOT PLAYED: our bot would carry the file of somebody who sits at a counted table: second"),
])
def test_a_wrong_line_is_refused(raw, line, says):
    with pytest.raises(SystemExit, match=re.escape(says)):
        X.right_pieces({**raw, "pieces": line})


def test_another_form_of_a_strangers_file_is_refused_too(raw):
    files = {**raw["files"], "four-flopturn": {**raw["files"]["four-flopturn"], "sha256": raw["other forms"]["second"][0]}}
    with pytest.raises(SystemExit, match="NOT PLAYED"):
        X.right_pieces({**raw, "files": files})


def test_an_engine_that_doesnt_know_a_word_is_refused(raw, monkeypatch, tmp_path):
    monkeypatch.setattr(K, "ROOT", str(tmp_path))
    with pytest.raises(SystemExit, match="the engine of this commit doesn't know many=: the pieces' engine has to come first"):
        X.right_pieces({**raw, "pieces": "many=1000/2000"})
    at = tmp_path / "engine/crates/search/src"
    at.mkdir(parents=True)
    (at / "over.rs").write_text('"many" => many = Some(value),')
    X.right_pieces({**raw, "pieces": "many=1000/2000"})


# --- the day --------------------------------------------------------------------------------------------

def test_the_two_bots_are_those_of_the_app(raw):
    sys.path.insert(0, ROOT)
    from app.play.bots import Strategy
    X.right_base(raw)
    (at, cards), (mend, _) = K.place_of(raw, raw["file"]), K.place_of(raw, "patch")
    app = Strategy.of(f"{at}?tables={cards}&patch={mend}?from={raw['patch from']:g}")
    assert X.bots(raw)["rival"] == app.told
    assert X.bots(raw, "B")["rival"] == app.both


@pytest.mark.parametrize("more, who", [('SEARCH = "streets=river"', "next"), ('GUESS = ""', "next"), ('ALONE = "pays=1"', "next"), ('COUNCIL = "pays=1"', "B"), ('READ = "read=never-all-in"', "next"), ('MEND_FROM = "from=2"', "next")])
def test_on_another_best_bot_it_refuses(raw, tmp_path, more, who):
    with open(os.path.join(ROOT, "app/play/bots.py"), encoding="utf-8") as f:
        (tmp_path / "bots.py").write_text(f.read() + "\n" + more + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match=f"^{who} isn't the bot that the app plays"):
        X.right_base(raw, str(tmp_path / "bots.py"))


def test_it_closes_only_when_everything_is_known_and_tried(raw, monkeypatch):
    monkeypatch.setattr(X, "right_pieces", lambda cfg: None)       # the engine of main has no pieces yet
    monkeypatch.setattr(K, "made_by", lambda cfg: {"settings": "s", "engine": "e" * 40})
    full = {**raw, "judging": {"deals": 1, "players": [2, 3]}, "seconds": {X.key_of(raw, p): 1.0 for p in X.parts(raw).values()}}
    for wrong, says in (({"pieces": " "}, "still open: the pieces"), ({"judging": None}, "still open: the seeds"), ({"seconds": {}}, "the seconds of chips"), ({"open": ["somebody's word"]}, "still open: somebody's word"), ({}, "haven't been tried on this engine")):
        with pytest.raises(SystemExit, match=says):
            X.close({**full, **wrong})
    done = {**full, "tried": X.tried(full)}
    assert X.close(done)["open"] == []
    assert X.close({**done, "tried": {**done["tried"], "not tried": [], "stand-in": "big-tree"}})["open"] == []
    with pytest.raises(SystemExit, match="want of a file not at bot-1"):
        X.close({**done, "tried": {**done["tried"], "not tried": ["bot-1"]}})
    with pytest.raises(SystemExit, match="haven't been tried"):
        X.close({**done, "pieces": "many=1000/2000"})
    with pytest.raises(SystemExit, match="isn't closed"):
        X.checked(done)
    X.checked(X.close(done))


# --- the tables ---------------------------------------------------------------------------------------

def test_no_two_parts_are_dealt_the_same_cards():
    given = K.settings()
    for case in ("A", "C", "b"):
        its_own_cards(X.chosen({**given, "pieces": " ".join(given["lines"][case])}))


def its_own_cards(cfg):
    seen = {}
    for p in X.parts(cfg).values():
        if "again" not in p and not p.get("plain"):         # the plain chips are of another part's own evenings, on purpose
            seen.setdefault(p["place"], []).append((p["from"], p["from"] + p["sessions"], p["name"]))
    assert max(seen) < 29           # 29 is the clock's
    for many in seen.values():
        many.sort()
        assert all(a[1] <= b[0] for a, b in zip(many, many[1:])), many


def test_who_of_ours_sits_where_and_what_the_engine_gets(cfg):
    said = {n: X.command(cfg, p, 5, 6, {"deals": 1000, "players": [7, 8]}, "forks", 4) for n, p in X.parts(cfg).items()}
    after = lambda n, k: said[n][said[n].index(k) + 1]
    for n, p in X.parts(cfg).items():
        arms = after(n, "--arms")
        if p["kind"] == "check":
            assert "council" not in arms
            continue
        many, next_ = 3 if p["kind"] == "attack" else 2, p["kind"] in ("strong", "attack", "shown")
        assert arms.count("council:") == many and arms.count("shared=off") == many * next_ and arms.count("rise=0.02") == many * (not next_), n
        assert arms.count("gear=") == many - 1, n
    assert after("small-1", "--table").startswith("strong:blueprint:") and after("bot-2", "--table").startswith("strong:plcp:") and after("formula-2", "--table") == "formula"
    think = after("think-1", "--table")
    assert think.startswith("minds:over:streets=flop+turn+river&") and think.endswith("?from=1.6") and not any(w in think for w in ("adviser", "many=", "more-", "council", "gear"))
    assert (after("formula-1", "--players"), after("formula-2", "--players")) == ("7", "8") and after("amateur-2-small-1", "--table").startswith("mixed:2:amateur:blueprint:")
    assert after("second-1", "--seed") == "1001" and after("second-2", "--seed") == "1011" and after("fcpa6", "--hands") == "20"
    assert {(p["of"], p["weak"]) for p in X.parts(cfg).values() if p["by"] == "mixed"} == {(k, n) for k in cfg["weak"] for n in (2, 3)}
    # Shown: by the prices on new deals, a bot that is next in both chairs and its council without the plan playing on.
    assert after("next-formula", "--deals") == str(cfg["deals of a price"]) and after("next-formula", "--price-on").startswith("council:")


def test_the_machines_play_everything_once(cfg):
    cfg = {**cfg, "sessions": K.settings()["sessions"], "seconds": {X.key_of(cfg, p): 1.0 for p in X.parts(cfg).values()}}
    got = {}
    for _, work in X.machines(cfg, 17):
        for name, share in work:
            for first, count in K.in_pieces(cfg, X.parts(cfg)[name], 4, share):
                for i in range(first, first + count):
                    got[name, i] = got.get((name, i), 0) + 1
    want = {(n, i) for n, p in X.parts(cfg).items() if "shown" not in p for i in range(p["sessions"])}
    assert set(got) == want and set(got.values()) == {1}


def test_a_part_names_every_file_that_it_needs(cfg):
    all_ = X.parts(cfg)
    assert X.needs(cfg, all_["bot-1"]) == ["five", "bot", "patch", "four-flopturn"] and X.needs(cfg, all_["think-1"]) == ["five", "patch", "four-flopturn"] and X.needs(cfg, all_["check-bad"]) == ["five", "small"]
    assert "four-flopturn" not in X.needs({**cfg, "pieces": "many=1000/2000"}, all_["bot-1"]) and X.names_of({**cfg, "pieces": "many=1000/2000"}, all_["fcpa6"]) == ["both", "rival"]


# --- the page ------------------------------------------------------------------------------------------

def test_a_made_up_win_passes(cfg, monkeypatch, tmp_path):
    monkeypatch.setattr(X, "HERE", str(tmp_path))      # the played exam's own clocks lie in rows/
    text = page(cfg, WIN)
    assert word(text) == PASSES and "- a clear win among strong players, in both tests" in text
    assert re.search(r"\| \*\*Strong players, four tables\*\* \| 12,000 \| \+2\.00 ± 0\.0\d \| \+2\.00 ± 0\.0\d \| \*\*\+2\.00 ± 0\.0\d\*\* \|", text)
    assert "from our bot with the new thinking he wins +1.00 ± 0.00 more than from the same bot without it" in text and "No machine's clock is here." in text
    text = page(cfg, {"formula": 3.0, "amateur": 3.0, "learned": 3.0})
    assert word(text) == PASSES and "- a clear win at the weak tables, in both tests" in text


def test_a_made_up_tie_isnt_adopted(cfg):
    assert word(page(cfg, {})) == "don't adopt" and "- no clear win: among strong players" in page(cfg, {})
    assert word(page(cfg, {n: 3.0 for n, p in X.parts(cfg).items() if p["by"] == "strong" and p["test"] == 1})) == "don't adopt"
    assert word(page(cfg, {"mixed": 9.0, "shown": 9.0})) == "don't adopt"


@pytest.mark.parametrize("wrong, says", [
    ({"small": -1.0}, "`small`: -1.00 ± 0.0"), ({"think": -0.2}, "five of ours, thinking: -0.20 ± 0.0"), ({"formula": -2.1}, "five of formula: -2.10 ± 0.0"), ({"learned": -1.95}, "five of learned: -1.95 ± 0.0"),
    ({"fcpa6": 5.1}, "fcpa6: he wins +5.10 ± 0.00 more than from today's best, the limit is 5"), ({"wide-t": 900.0}, "wide-t: he wins"),
])
def test_every_broken_limit_refuses_a_win(cfg, wrong, says):
    text = page(cfg, {**WIN, "small": 9.0, "second": 9.0, **wrong})
    assert word(text) == "don't adopt" and "- a clear win among strong players, in both tests" in text and "- " + says in text, text


def test_a_loss_at_the_mixed_tables_stands_in_the_headline_and_refuses_nothing(cfg):
    behind = {n: -3.0 for n, p in X.parts(cfg).items() if p["by"] == "mixed"}
    assert word(page(cfg, {**WIN, **behind})).startswith(PASSES + ". CLEARLY BEHIND AT MIXED TABLES: -3.00 ± ")
    assert word(page(cfg, behind)).startswith("don't adopt. CLEARLY BEHIND AT MIXED TABLES")


def test_a_win_that_comes_from_our_own_five_alone_is_no_clear_win(cfg):
    assert "- no clear win: among strong players +2.00" in page(cfg, {"think": 8.0}) and word(page(cfg, {"think": 8.0})) == "don't adopt"
    assert "- the three strangers alone: -1.00 ± 0.0" in page(cfg, {"small": -2.0, "second": -1.0, "bot": 0.0, "think": 20.0})


def test_what_is_only_shown_refuses_nothing(cfg):
    assert word(page(cfg, {**WIN, **{f"next-{k}": -50.0 for k in cfg["weak"]}})) == PASSES
    text = page(cfg, WIN, lambda got: got.pop("next-formula"))
    assert word(text) == PASSES and "Shown, and it decides nothing" not in text


def test_an_exam_that_is_wrong_itself_says_nothing(cfg):
    assert word(page(cfg, {**WIN, "check-bad": -1.0})) == "the exam says nothing"

    def apart(got):
        for n in ("small-1", "small-2", "bot-1", "bot-2"):
            for r in got[n][1].values():
                r["arms"][0]["chips"] += 5000
    text = page(cfg, WIN, apart)
    assert word(text) == "the exam says nothing" and "- the strong tables: the ruler and the plain chips are" in text


@pytest.mark.parametrize("change, says", [
    (lambda got: got["think-1"][1].pop(4), "think-1: 9 of 10 sessions are here"),
    (lambda got: got.pop("wide-t"), "wide-t: 0 of 10 sessions are here"),
    (lambda got: got["formula-2"][1][0]["arms"][1].update(forks=1), "formula-2: the file under a second name didn't read exactly 0"),
    (lambda got: got["formula-1"][1][0]["arms"][0].update(odd=2), "formula-1: 2 times a bot said something else about its hand"),
    (lambda got: got["again-second-1"][1][1]["arms"][0].update(chips=1.0), "came out different on another machine"),
    (lambda got: got["small-1"][0][0].update(files={"small": "0" * 64}), "small: rows of 00000000, and only one file of its own may have played"),
])
def test_nothing_is_read_while_something_is_wrong_with_the_rows(cfg, change, says):
    text = page(cfg, WIN, change)
    assert text.startswith("**No verdict.") and says in text and "± " not in text


def test_nothing_is_read_or_played_before_it_is_closed(raw, cfg):
    assert "not closed yet: the pieces, the seeds, close" in X.read({**cfg, "open": raw["open"]}, rows(cfg, WIN))
    with pytest.raises(SystemExit, match="isn't closed"):
        X.checked(raw)


# --- the three cases --------------------------------------------------------------------------------------

A, BOTH = "deals=2 margin=0.7", "deals=2 adviser=four-flopturn adviser-and=near adviser-form=least adviser-when=shut"
LEAN = "deals=2 margin=0.7 fits=10:0.15 lean=0.5 lean-on=near lean-on=elder lean-streets=river"
WEAK = {"formula": 4.0, "amateur": 4.0, "learned": 4.0}


def test_the_line_says_which_case_it_is(raw):
    case = lambda line: X.case_of({**raw, "pieces": line})
    assert [case(x) for x in (A, "deals=2", BOTH, LINE, "adviser=near", "doubles=small", "")] == ["a", "a", "both", "b", "b", "b", "b"]
    cfg = {**raw, "by case": {"a": {"sessions": {"mixed": 7}, "noise": {"mixed": 1.5}}, "b": {}}}
    a, b = X.chosen({**cfg, "pieces": A}), X.chosen({**cfg, "pieces": LINE})
    assert (a["sessions"]["mixed"], a["noise"]["mixed"], a["seconds"]) == (7, 1.5, raw["seconds"]) and b["sessions"] == raw["sessions"] and X.chosen(a) == a


def test_several_files_are_asked_and_each_word_comes_out_again(raw):
    cfg = {**raw, "pieces": BOTH}
    new, old = X.bots(cfg)["both"], X.bots(cfg)["rival"]
    said = {n: "{}?tables={}".format(*K.place_of(raw, n)) for n in ("four-flopturn", "near")}
    assert "&shared=off&deals=2|over:" in new and f"&adviser={said['four-flopturn']}&adviser-and={said['near']}&adviser-form=least&adviser-when=shut@patched:" in new
    assert X.advisers(cfg) == ["four-flopturn", "near"] and set(X.advisers(cfg)) <= set(X.needs(cfg, X.parts(X.chosen(cfg))["small-1"]))
    for line in (BOTH + " adviser-and=elder", LEAN):
        name, words = raw["bots"]["next"]["name"], X.words_in(line)
        assert X.without(X.with_pieces(name, words), words) == name != X.with_pieces(name, words)
    assert X.bots(cfg)["bare"] == old.replace("&shared=off|", "&shared=off&deals=2|")
    for line in ("adviser=near adviser-and=near", "adviser=near adviser-and=elder adviser-and=elder", "adviser-and=near"):
        with pytest.raises(SystemExit, match="asked twice|stands twice|no adviser="):
            X.right_pieces({**raw, "pieces": line})


def test_leaning_on_files_and_a_tighter_door(raw):
    cfg = {**raw, "pieces": LEAN}
    new, old = X.bots(cfg)["both"], X.bots(cfg)["rival"]
    assert "&fits=10:0.15&shout=1&" in new and "fits=10:0.2" not in new and "&fits=10:0.2&" in old and "&fits=10:0.2&" in X.bots(cfg)["on"] and X.case_of(cfg) == "both"
    assert new.count("&lean-on=") == 2 and "&lean=0.5&lean-on=" in new and "&lean-streets=river@patched:" in new and X.advisers(cfg) == ["near", "elder"]
    assert X.bots(cfg)["bare"] == old.replace("fits=10:0.2", "fits=10:0.15").replace("&shared=off|", "&shared=off&deals=2&margin=0.7|")
    assert X.case_of({**raw, "pieces": "fits=10:0.1"}) == "a"
    # Leaning on our own file alone: nobody's file is needed, and there is no enemy who holds two.
    alone = {**raw, "pieces": "deals=2 margin=0.7 lean=0.75 lean-streets=river lean-when=shut"}
    assert X.advisers(alone) == [] and "&lean=0.75&lean-streets=river&lean-when=shut@patched:" in X.bots(alone)["both"] and X.names_of(alone, X.parts(X.chosen(alone))["fcpa6"]) == ["both", "rival"]
    for line, says in (("lean-on=near", "no lean="), ("lean-streets=river", "no lean="), ("lean=0.5 lean-on=near lean-on=near", "stands twice"), ("fits=0.1", "a sign"), ("fits=10:0.1&x=1", "a sign")):
        with pytest.raises(SystemExit, match=says):
            X.right_pieces({**raw, "pieces": line})


def test_a_line_that_opens_other_files_is_cut_into_longer_pieces(raw):
    words = "deals=2 margin=0.7 lean=0.5 {}lean-streets=turn+river lean-when=shut"
    own, four = (X.chosen({**raw, "pieces": words.format(x)}) for x in ("", "lean-on=near lean-on=elder "))
    for cfg, longer in ((own, False), (four, True)):
        p = X.parts(cfg)["amateur-1"]
        cut = X.T.in_pieces(cfg, p, 4)
        assert X.K.in_pieces(cfg, p, 4) == cut and sum(n for _, n in cut) == p["sessions"] and [i for i, _ in cut] == [sum(n for _, n in cut[:k]) for k in range(len(cut))]
        size = cut[0][1]
        assert size % 4 == 0 and (size >= 8 if longer else size == 4), cut
        assert X.T.in_pieces(cfg, X.parts(cfg)["check-dice-amateur"], 4)[0][1] == 4


THREE = ("deals=2 margin=0.7 lean=0.5 lean-on=near lean-on=elder lean-on=other lean-on=coarse lean-streets=turn+river lean-when=shut", "deals=2 margin=0.7", "lean=0.5 lean-streets=turn+river lean-when=shut")


def settings_as_closed():
    with open(os.path.join(AT, "settings.json"), encoding="utf-8") as f:
        said = json.load(f)
    return [X.chosen({**said, "pieces": words}) for words in dict.fromkeys((said["pieces"] or THREE[0], *THREE))]


def test_nobody_opens_the_books_of_a_counted_weak_table():
    # The guard in open_book.rs refuses it on judging seeds, so such a part can't be played at all.
    assert {X.case_of(c) for c in settings_as_closed()} == {"both", "a", "b"}
    for c in settings_as_closed():
        weak = [p for p in X.parts(c).values() if p.get("weak") or p["table"] in c["weak"] or p.get("of")]
        assert {"check-bad", "check-mixed", "formula-1", "amateur-2-small-1"} <= {p["name"] for p in weak}
        for p in weak:
            said = X.command(c, p, 0, 4, c["judging"], "forks", 4)
            assert "all" not in said[said.index("--ways") + 1].split(",") and X.best_way(c, p) == X.K.WAYS.index("own"), p["name"]


def test_the_mend_changes_the_two_checks_with_weak_ones_and_nothing_else(monkeypatch):
    # The rule as it stood in the closed kit, 5f581d948.
    closed = lambda c, p: c["ways"][{"check": "strong"}.get(p["kind"], "weak" if p.get("priced") else p["kind"])]
    for c in settings_as_closed():
        now = {n: (X.command(c, p, 0, 4, c["judging"], "forks", 4), X.best_way(c, p)) for n, p in X.parts(c).items()}
        with monkeypatch.context() as m:
            m.setattr(X, "ways", closed)
            was = {n: (X.command(c, p, 0, 4, c["judging"], "forks", 4), X.best_way(c, p)) for n, p in X.parts(c).items()}
        assert {n for n in now if now[n] != was[n]} == set(X.MENDED) == {"check-bad", "check-mixed"}
        for n in X.MENDED:
            assert [(a, b) for a, b in zip(was[n][0], now[n][0]) if a != b] == [("own,all", "own")]


def test_only_the_two_mended_checks_may_come_from_the_mended_commit(cfg, monkeypatch):
    other = "the rows were made with different settings or engines"

    def by(commit, *names):
        def change(got):
            for n in names:
                got[n] = ([{**h, "commit": commit} for h in got[n][0]], got[n][1])
        return change
    monkeypatch.setattr(X, "mended_commit", lambda: "d" * 40)
    assert word(page(cfg, WIN, by("d" * 40, *X.MENDED))) == PASSES and word(page(cfg, WIN)) == PASSES
    assert other in page(cfg, WIN, by("e" * 40, "check-bad")) and other in page(cfg, WIN, by("d" * 40, "small-1")) and other in page(cfg, WIN, by("d" * 40, "check-strong"))
    monkeypatch.setattr(X, "mended_commit", lambda: None)
    assert other in page(cfg, WIN, by("d" * 40, "check-bad"))


def test_the_start_text_names_the_files_that_somebody_needs(raw, monkeypatch):
    monkeypatch.setattr(X.B, "checked", lambda cfg: cfg)        # whether these words were tried is another test's question
    alone = X.start_text(X.chosen({**raw, "open": [], "pieces": "deals=2 margin=0.7 fits=10:0.1 lean=0.5 lean-streets=turn+river lean-when=shut"}), "c" * 40, [f"claude/m{i}" for i in range(17)])
    assert "| `five` |" in alone and "| `bot` |" in alone and "`near`" not in alone and "17 of 17" in alone and "{" not in alone.split("git fetch")[1].split("\n")[0]
    with_files = X.start_text(X.chosen({**raw, "open": [], "pieces": "lean=0.5 lean-on=near lean-streets=river lean-when=shut"}), "c" * 40, ["claude/a", "claude/b"])
    assert "| `near` | `~/bots/near/strategy.bps` | 0.23 GB |" in with_files and "`elder`" not in with_files


def test_where_the_council_changes_next_sits_at_the_weak_tables_too_and_new_deals_price_it(cfg):
    for line in (A, BOTH):
        day = on(cfg, line)
        all_ = X.parts(day)
        said = {n: X.command(day, p, 0, 6, {"deals": 1000, "players": [7, 8]}, "forks", 4) for n, p in all_.items()}
        after = lambda n, k: said[n][said[n].index(k) + 1]
        for n in ("formula-1", "amateur-2", "learned-2-second-1", "chips-formula"):
            new, old = after(n, "--arms").removeprefix("more:").split(" than ")
            assert old == X.bots(day)["rival"] and new == X.bots(day)["both"] and "ahead=12:2" in old and "deals=2" in new and "deals=2" not in old
            assert after(n, "--price-on") == X.bots(day)["on"] and "--rivers" not in said[n]
        assert not any(w in X.bots(day)["on"] for w in ("ahead=", "trust=", "deals=", "adviser", "over:")) and "&shout=1&shared=off" in X.bots(day)["on"]
        assert (after("formula-1", "--deals"), after("chips-formula", "--deals")) == (str(day["deals of a price"]), "0")
        # The plain chips are of the first test's own evenings: the same cards and the same people.
        assert all(after("chips-formula", k) == after("formula-1", k) for k in ("--seed", "--players", "--first", "--hands")) and all(after("check-ruler-chips", k) == after("check-ruler", k) for k in ("--seed", "--players", "--first", "--arms"))
        assert after("check-ruler", "--arms") == f"more:file:{X.bots(day)['file']} than {X.bots(day)['on']}"
        assert after("check-dice-learned", "--arms").count("salt=2") == 1 and "next-formula" not in all_
        assert "--price-on" not in said["small-1"] and "--price-on" not in said["fcpa6"]


def test_a_council_that_wins_at_the_weak_tables_passes(cfg):
    for line in (A, BOTH):
        text = page(on(cfg, line), WEAK)
        assert word(text) == PASSES and "- a clear win at the weak tables, in both tests" in text, text
        assert "**In plain chips,** each bot by itself through the first evenings of test 1, 9,000 hands: the pieces win **+4.00 ± 0.0" in text and "the best bot of 30 December in both chairs" not in text
        assert word(page(on(cfg, line), {**WEAK, "amateur": -2.5, "formula": 9.0})) == "don't adopt"
        assert word(page(on(cfg, line), {})) == "don't adopt"


@pytest.mark.parametrize("wrong, says", [
    ({"check-ruler": -1.0, "check-ruler-chips": -1.0}, "the plain file wasn't refused in the council's place"), ({"check-ruler-chips": 0.0}, "check-ruler-chips: the prices and the plain chips of the same evenings are"),
    ({"chips-learned": 0.0}, "chips-learned: the prices and the plain chips of the same evenings are"), ({"dice": 1.5}, "the same bot with other dice isn't level with itself"),
])
def test_a_ruler_that_is_wrong_says_nothing(cfg, wrong, says):
    text = page(on(cfg, A), {**WEAK, **wrong})
    assert word(text) == "the exam says nothing" and says in text


def test_the_sizes_come_out_for_every_case(capsys):
    given = K.settings()
    for line, case in (("A", "both"), ("B", "both"), ("C", "a"), ("b", "b")):
        cfg = X.chosen({**given, "pieces": " ".join(given["lines"][line])})
        assert X.case_of(cfg) == case
        monkey = {X.key_of(cfg, p) for p in X.parts(cfg).values()}
        X.sizes({**cfg, "by case": {}, "noise": {k: 1.0 for k in monkey}, "seconds": {k: 0.01 for k in monkey}})
        said = capsys.readouterr().out
        assert ("the same evenings in plain chips" in said) == (case != "b") and ("shown: `next`" in said) == (case == "b") and "| nothing anywhere | 0% |" in said


# --- the kit ------------------------------------------------------------------------------------------

def test_the_start_script_is_the_told_exams_with_other_names(tmp_path):
    made = X.start_script()
    (tmp_path / "free.sh").write_text(made, encoding="utf-8")
    assert subprocess.run(["bash", "-n", str(tmp_path / "free.sh")]).returncode == 0
    assert f"\nJ={X.ME}\n" in made and "$HOME/pieces-exam" in made and "TOLD" not in made and "told.py" not in made.replace("exam/told/told.py", "") and "--example whole_clock" in made
    for path in re.search(r'KIT="([^"]+)"', made)[1].split():
        if "$" not in path.replace("$J", ""):
            assert path.endswith(("settings$X.json",)) or os.path.exists(os.path.join(ROOT, path.replace("$J", X.ME))), path


def test_the_clock_stops_nothing_and_stands_in_the_machines_list(cfg, monkeypatch, tmp_path):
    os.makedirs(K.work())
    monkeypatch.setattr(X, "_my_list", lambda cfg, i: {"machine": i})
    X.clock(cfg, 1, 17)             # no file and no program here
    assert X.my_list(cfg, 1) == {"machine": 1}
    with open(os.path.join(K.work(), "clock.txt"), "w") as f:
        f.write("BOT 1: seconds")
    assert X.my_list(cfg, 1) == {"machine": 1, "clock": "BOT 1: seconds"}


def test_the_line_about_the_gears_is_no_session(cfg, monkeypatch):
    os.makedirs(K.rows_at())
    at = os.path.join(K.rows_at(), "small-1.0-2.jsonl")

    def engine(*_):
        with open(at, "w") as f:
            f.write('{"number":0}\n{"number":1}\n{"gears":[9,4]}\n')
    monkeypatch.setattr(X, "_a_piece", engine)
    X.a_piece(cfg, X.parts(cfg)["small-1"], 0, 2, "", 1)
    assert open(at).read() == '{"number":0}\n{"number":1}\n'


def test_the_sizes_come_out(capsys):
    cfg = K.settings()
    monkey = {X.key_of(cfg, p) for p in X.parts(cfg).values()}
    X.sizes({**cfg, "noise": {k: 3.0 for k in monkey}, "seconds": {k: 0.01 for k in monkey}})
    said = capsys.readouterr().out
    assert "| **strong players, four tables** |" in said and "| nothing anywhere | 0% |" in said


def test_no_hidden_name_stands_in_the_kit():
    for name in ("pieces.py", "settings.json", "START.md"):
        with open(os.path.join(AT, name), encoding="utf-8") as f:
            said = f.read()
        assert "\u2014" not in said and not re.search(r"claude-(opus|sonnet|fable|haiku)", said)
