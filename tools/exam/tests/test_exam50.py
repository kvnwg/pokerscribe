"""The exam at 50 blinds (docs/research/runs/stack_sizes/exam_50/): our best bot with a second book on its shelf. Who sits with which stacks, what the engine gets, and that a made-up win, a made-up tie
and every broken limit are read rightly. What is ../../exam/told's and ../../exam/braver's own is tested in test_told.py and test_braver.py."""
import copy
import importlib.util
import json
import os
import random
import re

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
AT = os.path.join(ROOT, "docs/research/runs/stack_sizes/exam_50")


def program():
    spec = importlib.util.spec_from_file_location("exam50", os.path.join(AT, "exam50.py"))
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


X = program()
K = X.K


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "WORDS", "WORDS_B", "BRANCHES", "BRANCH", "MACHINE", "REMOTE", "EXAM", "ENGINE", "MADE_FROM"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("W", str(tmp_path / "w"))


@pytest.fixture
def raw():
    with open(os.path.join(AT, "settings.json"), encoding="utf-8") as f:
        said = json.load(f)
    return {**said, "open": ["close", "the seeds"], "judging": None}


@pytest.fixture
def cfg(raw):
    """As on the day, with ten sessions a part."""
    return {**raw, "open": [], "judging": {"deals": 1, "players": [2, 3]}, "sessions": {k: v if k == "about" else 10 for k, v in K.settings()["sessions"].items()}}


def rows(cfg, better, spread=0.3):
    """Rows of every part, counted as the engine counts them. ``better``: what the shelf wins more, in bb/100, by the part's name, its line of the rule, or its kind. The noise has the mean 0 in each part."""
    usual, got, rng = {"check-bad": -60.0, "check-uneven": 5.0, "check-strong": 1.0}, {}, random.Random(1)
    head = [{**K.made_by(cfg), "commit": "c" * 40, "files": {}}]
    for name, p in X.parts(cfg).items():
        if "again" in p:
            got[name] = (head, {n: {**copy.deepcopy(got[p["again"]][1][n]), "seconds": 9.0} for n in range(p["sessions"])})
            continue
        lead = next(({**usual, **better}[k] for k in (name, p["by"], p["kind"]) if k in {**usual, **better}), 0.0)
        noise = [rng.gauss(0, spread if p["kind"] != "attack" and p["by"] != "the same" else 0) for _ in range(p["sessions"])]
        noise = [x - sum(noise) / len(noise) for x in noise]

        def arm(x):
            won = p["hands"] * x
            return {"chips": won, "ways": [0.0, won, won], "forks": 3 if x else 0, "odd": 0, "thinking": 1.0, "pricing": 1.0}
        by = lambda n: {"more": lead + noise[n], "both": lead + 7, "rival": 7.0, "thinker": lead + noise[n], "same": 0.0}
        got[name] = (head, {n: {"number": n, "hands": p["hands"], "seconds": 1.0, "arms": [arm(by(n)[x]) for x in X.names_of(cfg, p)], "each": []} for n in range(p["sessions"])})
    return got


def page(cfg, better, change=None):
    got = rows(cfg, better)
    if change:
        change(got)
    return X.read(cfg, got)


def word(text):
    return re.search(r"^# The exam at 50 blinds: (.+)$", text, re.M)[1]


WIN, PASSES = {"knows 50": 3.0}, "passes: the 50-blind book may go on the shelf, on the owner's word"


# --- a win, a tie, a broken limit ---------------------------------------------------------------------

def test_a_made_up_win_passes(cfg):
    text = page(cfg, WIN)
    assert word(text) == PASSES and "- a clear win among strangers who practised with 50 blinds, in both tests" in text and "not one move differed." in text
    assert re.search(r"\| \*\*strangers who practised with 50 blinds\*\* \| 6,000 \| \+3\.00 ± 0\.0\d \| \+3\.00 ± 0\.0\d \| \*\*\+3\.00 ± 0\.0\d\*\* \|", text)
    text = page(cfg, {"formula": 1.0, "amateur": 4.0, "learned": 4.0})
    assert word(text) == PASSES and "- a clear win at the weak tables, in both tests" in text and re.search(r"\| \*\*five weak ones, all three kinds\*\* \| 9,000 \| \+3\.00 ", text)


def test_a_made_up_tie_isnt_adopted(cfg):
    assert word(page(cfg, {})) == "don't adopt" and "- no clear win: among strangers who practised with 50 blinds" in page(cfg, {})
    once = {name: 3.0 for name, p in X.parts(cfg).items() if p["by"] == "knows 50" and p["test"] == 1}
    assert word(page(cfg, once)) == "don't adopt" and "- no clear win: among" in page(cfg, once)
    # A win at the other lines is none: they are limits.
    assert word(page(cfg, {"knows 100": 5.0, "sixty": 5.0, "uneven strong": 5.0, "uneven mixed": 9.0})) == "don't adopt"


@pytest.mark.parametrize("wrong, says", [
    ({"knows 100": -0.8}, "strangers who practised with 100, everybody has 50: -0.80 ± 0.0"),
    ({"sixty": -0.8}, "strangers, everybody has 60: -0.80 ± 0.0"),
    ({"uneven strong": -0.8}, "strangers with a shelf of their own, every seat its own stack: -0.80 ± 0.0"),
    ({"uneven mixed": -2.1}, "two weak ones and three such strangers, every seat its own stack: -2.10 ± 0.0"),
    ({"formula": -2.1, "amateur": 9.0, "learned": 9.0}, "five of formula: -2.10 ± 0.0"),
    ({"fcpa6": 5.1}, "fcpa6: he wins +5.10 ± 0.00 more, the limit is 5"),
    ({"wide-t": 20.1}, "wide-t: he wins +20.10 ± 0.00 more, the limit is 20"),
])
def test_every_broken_limit_refuses_a_win(cfg, wrong, says):
    text = page(cfg, {**WIN, **wrong})
    assert word(text) == "don't adopt" and "- a clear win among strangers who practised with 50 blinds, in both tests" in text and "- " + says in text, text


@pytest.mark.parametrize("part", ["same-100-strong", "same-100-weak", "same-75"])
def test_one_move_that_changes_at_100_or_75_blinds_refuses(cfg, part):
    def one(got):
        got[part][1][3]["arms"][0]["forks"] = 1
    text = page(cfg, WIN, one)
    assert word(text) == "don't adopt" and f"plays another move than the bot without it ({part}): a fault of the program, not of the book" in text and "**moves differed.**" in text


def test_an_exam_that_is_wrong_itself_says_nothing(cfg):
    assert word(page(cfg, {**WIN, "check-bad": -1.0})) == "the exam says nothing"

    def apart(got):                               # the chips say something else than the ruler
        for r in got["check-uneven"][1].values():
            r["arms"][0]["chips"] += 5000
    text = page(cfg, WIN, apart)
    assert word(text) == "the exam says nothing" and "- check-uneven: the changed moves and the chips are" in text


@pytest.mark.parametrize("change, says", [
    (lambda got: got["odd50-1"][1].pop(4), "odd50-1: 9 of 10 sessions are here"),
    (lambda got: got.pop("wide-t"), "wide-t: 0 of 10 sessions are here"),
    (lambda got: got["mwi50-2"][1][0]["arms"][1].update(forks=1), "mwi50-2: the file under a second name didn't read exactly 0"),
    (lambda got: got["formula-1"][1][0]["arms"][0].update(odd=2), "formula-1: 2 times a bot said something else about its hand"),
    (lambda got: got["again-amateur-2"][1][1]["arms"][0].update(chips=1.0), "came out different on another machine"),
    (lambda got: got["same-75"][0][0].update(files={"free50": "0" * 64}), "free50: rows of 00000000, and only one file of its own may have played"),
])
def test_nothing_is_read_while_something_is_wrong_with_the_rows(cfg, change, says):
    text = page(cfg, WIN, change)
    assert text.startswith("**No verdict.") and says in text and "± " not in text


def test_nothing_is_read_or_played_before_it_is_closed(raw, cfg):
    assert "not closed yet: close, the seeds" in X.read({**cfg, "open": raw["open"]}, rows(cfg, WIN))
    with pytest.raises(SystemExit, match="isn't closed"):
        X.checked(raw)
    with pytest.raises(SystemExit, match="still open: the seeds"):
        X.checked({**raw, "open": []})
    with pytest.raises(SystemExit, match="still open: the seeds"):
        X.close(raw)
    X.checked(cfg)


def test_the_day_closes_only_on_our_best_bot(raw):
    """Our best bot in app/play/bots.py is the one that sits here; on the day after it is another one, close refuses until the settings name it."""
    ready = {**raw, "judging": {"deals": 1, "players": [2, 3]}}
    said = open(os.path.join(ROOT, "app/play/bots.py"), encoding="utf-8").read()
    here = os.path.join(K.work(), "bots.py")
    os.makedirs(K.work())
    for words, right in ((X.T.base_words(raw), True), ("pays=0.06&credit=7.5", False)):
        with open(here, "w", encoding="utf-8") as f:
            f.write(f'{said}\nCOUNCIL = "{raw["council"]}&{words}"\n')
        if right:
            assert X.close(ready, here)["open"] == []
        else:
            with pytest.raises(SystemExit, match="isn't our best bot"):
                X.close(ready, here)


def test_nobody_sits_at_a_counted_table_with_our_own_book(cfg):
    files = {**cfg["files"], "mwi50": cfg["files"]["free50"]}
    with pytest.raises(SystemExit, match="our bot carries the file of somebody who sits at a counted table: mwi50"):
        X.still_open({**cfg, "files": files})


# --- the two bots -------------------------------------------------------------------------------------

def test_the_shelf_is_the_only_thing_that_changes_in_the_name(raw):
    all_ = X.bots(raw)
    at = X.shelf_at("ours")
    old, new = all_["rival"], all_["both"]
    five, mend, thinking = all_["file"], K.place_of(raw, "patch")[0] + "?from=1.6", raw["searchers"]["D"]["search"]
    assert old == f"both:council:{five.removeprefix('blueprint:')}&patch={mend}&{raw['council']}&{X.T.base_words(raw)}|over:{thinking}@patched:{five}|{mend}"
    assert new == f"both:council:shelf:{at}?{raw['council']}&{X.T.base_words(raw)}|over:{thinking}@shelf:{at}" and all_["more"] == f"apart:{new} than {old}"
    books = open(at, encoding="utf-8").read().splitlines()
    assert books[0] == f"patched:{five}|{mend}" and len(books) == 2
    assert books[1].startswith("blueprint:") and "free50" in books[1] and "|" not in books[1] and f"read={raw['read']}&map=1" in books[1]


def test_a_stranger_with_a_shelf_reads_like_every_other_stranger(raw):
    for name in raw["with a shelf"]:
        books = open(X.shelf(raw, name), encoding="utf-8").read().splitlines()
        assert len(books) == 2 and all(b.startswith("blueprint:") and f"read={raw['strangers read']}&map=1" in b and "|" not in b for b in books)
        assert not {K.place_of(raw, f)[0] for f in raw["shelves"]["ours"]} & {re.match(r"blueprint:([^?]+)", b)[1] for b in books}


@pytest.mark.parametrize("name", ["both:hands=posterior@river|council:{FILE}&patch={MEND}&{COUNCIL}|over:{SEARCH}@patched:blueprint:{FILE}|{MEND}",
                                  "both:council:{FILE}&patch={MEND}&{COUNCIL}&second={X}|over:{SEARCH}@patched:blueprint:{FILE}|{MEND}"])
def test_a_bot_that_the_engine_refuses_on_a_shelf_is_refused_here(name):
    with pytest.raises(SystemExit, match="has to be built first"):
        X.on_a_shelf(name)


def test_a_bot_whose_name_nobody_knows_is_refused():
    with pytest.raises(SystemExit, match="0 times and not once"):
        X.on_a_shelf("council:{FILE}&{COUNCIL}")


# --- the tables ---------------------------------------------------------------------------------------

def test_no_two_parts_are_dealt_the_same_cards(monkeypatch):
    """A part is a number that is added to the seed, and sessions from a place of its own. Those of one place and one number would play the same cards."""
    cfg, seen = K.settings(), {}
    for p in X.parts(cfg).values():
        if "again" not in p:
            seen.setdefault(p["place"], []).append((p["from"], p["from"] + p["sessions"], p["name"]))
    for many in seen.values():
        many.sort()
        assert all(a[1] <= b[0] for a, b in zip(many, many[1:])), many


def test_who_sits_with_which_stacks(cfg):
    all_ = X.parts(cfg)
    of = lambda by: {(p["table"], p["stacks"], p.get("weak"), p.get("of")) for p in all_.values() if p["by"] == by and "again" not in p}
    drawn = cfg["uneven"]
    assert of("knows 50") == {("mwi50", "50", None, None), ("odd50", "50", None, None)} and of("knows 100") == {(t, "50", None, None) for t in ("small", "second", "bot")}
    assert of("sixty") == {("mwi50", "60", None, None), ("odd50", "60", None, None)} and of("uneven strong") == {(t, drawn, None, None) for t in cfg["with a shelf"]}
    assert of("uneven mixed") == {(t, drawn, 2, k) for t in cfg["with a shelf"] for k in cfg["weak"]}
    assert {(p["table"], p["stacks"]) for p in all_.values() if p["by"] in cfg["weak"]} == {(k, "50") for k in cfg["weak"]}
    assert of("the same") == {("second", "100", None, None), ("learned", "100", None, "learned"), ("formula", "75", None, "formula")}
    assert all(1 + (p["test"] == 2) == p["test"] for p in all_.values()) and len(all_) == 2 * (2 + 2 + 3 + 3 + 2 + 6) + 2 + 3 + 3 + len(cfg["again"])


def test_the_engine_gets_every_table(cfg):
    seeds = {"deals": 1000, "players": [7, 8]}
    said = {n: X.command(cfg, p, 5, 6, seeds, "forks", 4) for n, p in X.parts(cfg).items()}
    after = lambda n, k: said[n][said[n].index(k) + 1]
    assert after("odd50-1", "--table").startswith("strong:blueprint:") and after("odd50-1", "--stacks") == "50" and after("odd50-1", "--rivers") == "whole"
    assert after("odd50-1", "--arms").split(",")[1] == "same" and after("odd50-1", "--arms").startswith("apart:both:council:shelf:")
    assert after("bot-2", "--table").startswith("strong:plcp:") and after("formula-2", "--table") == "formula" and (after("formula-1", "--players"), after("formula-2", "--players")) == ("7", "8")
    assert after("uneven-with-second-1", "--table") == "strong:shelf:" + X.shelf_at("with-second") and after("uneven-with-second-1", "--stacks") == cfg["uneven"]
    assert after("uneven-amateur-with-small-2", "--table") == "mixed:2:amateur:shelf:" + X.shelf_at("with-small")
    assert after("fcpa6", "--table") == "fcpa6" and after("fcpa6", "--arms").split(",")[0].startswith("both:council:shelf:") and "--rivers" not in said["fcpa6"] and after("fcpa6", "--hands") == "20"
    assert after("same-75", "--stacks") == "75" and after("same-100-strong", "--stacks") == "100" and after("check-bad", "--arms").startswith("player:think:")
    # Its cards: the exam's seed and the part's own place, and the sessions from where the part starts.
    assert after("mwi50-1", "--seed") == "1000" and after("odd50-1", "--first") == str(X.FAR + 5) and after("mwi50-2", "--seed") == "1010"


def test_the_machines_play_everything_once_and_the_outside_bot_sits_on_few(cfg):
    real = {**K.settings()}
    for n in (4, 16):
        had, bot = {}, 0
        for _, work in X.machines(real, n):
            bot += any("bot" in X.needs(real, X.parts(real)[name]) for name, *_ in work)
            for name, share in work:
                first, last = (0, X.parts(real)[name]["sessions"] - 1) if share == "1/1" else map(int, share.split("-"))
                had.setdefault(name, []).extend(range(first, last + 1))
        assert {k: sorted(v) for k, v in had.items()} == {k: list(range(p["sessions"])) for k, p in X.parts(real).items()}
        assert bot <= max(2, n // 4)


def test_what_is_played_twice_is_played_by_two_machines(cfg):
    real = K.settings()
    for n in (8, 12, 16):
        work = [dict(w) for _, w in X.machines(real, n)]
        for name in real["again"]:
            i = next(i for i, w in enumerate(work) if "again-" + name in w)
            share = work[i].get(name)
            assert share is None or share != "1/1" and int(share.split("-")[0]) >= real["sessions"]["again"], (n, name)


def test_a_part_names_every_file_that_it_needs(cfg):
    all_ = X.parts(cfg)
    assert X.needs(cfg, all_["mwi50-1"]) == ["five", "free50", "patch", "mwi50"] and X.needs(cfg, all_["formula-1"]) == ["five", "free50", "patch"]
    assert X.needs(cfg, all_["uneven-amateur-with-small-1"]) == ["five", "free50", "patch", "odd50", "small"] and X.needs(cfg, all_["check-bad"]) == ["five", "mwi50"]


def test_the_sizes_come_out(capsys):
    X.sizes(K.settings())
    said = capsys.readouterr().out
    assert "| strangers who practised with 50 blinds | " in said and "| 16 | " in said and "**as I guess it**" in said


# --- the kit ------------------------------------------------------------------------------------------

def test_the_start_script_is_the_told_exams_with_other_names():
    """Whatever is mended in the told exam's start script has to be mended here too."""
    told, mine = (open(os.path.join(at, "free.sh"), encoding="utf-8").read() for at in (os.path.join(ROOT, "docs/research/runs/exam/told"), AT))
    for a, b in (("docs/research/runs/exam/told", X.ME), ("told.py", "exam50.py"), ("told-exam", "exam-50"), ("TOLD EXAM", "EXAM AT 50"), ("# The told exam on one", "# The exam at 50 blinds on one"), ("# It builds the engine,", "# ../../exam/told/free.sh with this folder's names. It builds the engine,"),
                 ('KIT="engine $J/exam50.py $J/settings.json $J/free.sh ', 'KIT="engine $J/exam50.py $J/settings.json $J/free.sh docs/research/runs/exam/told/told.py '), ('for old in "$HOME/braver-exam"', 'for old in "$HOME/told-exam" "$HOME/braver-exam"')):
        assert told.count(a) >= 1, a
        told = told.replace(a, b)
    assert mine == told
    for path in re.search(r'KIT="engine ([^"]+)"', mine)[1].split():
        assert os.path.exists(os.path.join(ROOT, path.replace("$J", X.ME))), path


def test_the_start_text_names_every_machine(cfg):
    text = X.start_text(cfg, "a" * 40, ["claude/one", "claude/two"])
    assert "exam at 50 blinds" in text and "exam_50/free.sh" in text and "a" * 40 in text and "claude/one claude/two" in text and "~/exam-50" in text and "told" not in text.replace("exam/told", "")
    assert not re.search(r"\{[A-Z_]+\}", text)
    with pytest.raises(SystemExit):
        X.start_text(cfg, "a" * 40, ["claude/one", "claude/one"])


def test_no_hidden_name_stands_in_the_kit():
    for name in ("exam50.py", "settings.json", "free.sh", "START.md"):
        text = open(os.path.join(AT, name), encoding="utf-8").read()
        assert "\u2014" not in text and not re.search(r"gs://|s3://|@gmail", text), name


# --- the free look before the exam --------------------------------------------------------------------

def test_the_look_plays_cards_of_its_own_and_says_nothing_before_the_end(cfg, monkeypatch, tmp_path, capsys):
    spec = importlib.util.spec_from_file_location("exam50_look", os.path.join(AT, "look.py"))
    look = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(look)
    monkeypatch.setattr(look.X.K, "ready", lambda *_: None)
    played = []

    def engine(words, stdout, stderr):
        after = lambda k: words[words.index(k) + 1]
        played.append((after("--seed"), after("--players"), int(after("--first"))))
        for n in range(int(after("--first")), int(after("--first")) + int(after("--count"))):
            won = 300 * (2.0 if n % 2 else 0.0)
            stdout.write(json.dumps({"number": n, "hands": 300, "seconds": 1.0, "arms": [{"chips": won, "ways": [0, won, won], "odd": 0}, {"chips": 0, "ways": [0, 0, 0], "odd": 0}]}) + "\n")
        return type("Done", (), {"returncode": 0})
    monkeypatch.setattr(look.subprocess, "run", engine)
    with pytest.raises(SystemExit, match="0 of 200 sessions are here. Nothing is read before"):
        look.read(cfg)
    look.play(cfg)
    look.play(cfg)                     # a second start plays nothing again
    assert played == [("1320798", "1316605", first) for first in range(0, 200, 20)] and look.SEEDS["deals"] != cfg["practice"]["deals"]
    capsys.readouterr()
    look.read(cfg)
    assert "60,000 hands: the shelf wins +1.00 ± 0.07 bb/100 more" in capsys.readouterr().out
    with open(look.at(40), "a", encoding="utf-8") as f:
        f.write(json.dumps({"number": 41, "hands": 300, "arms": [{"chips": 0, "ways": [0, 0, 0], "odd": 0}, {"chips": 1, "ways": [0, 0, 0], "odd": 0}]}) + "\n")
    with pytest.raises(SystemExit, match="something is wrong with the rows"):
        look.read(cfg)
