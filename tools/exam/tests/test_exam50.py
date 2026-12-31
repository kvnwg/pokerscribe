"""The exam at 50 blinds (docs/research/runs/stack_sizes/exam_50/): our best bot with a second book on its shelf. Who sits with which stacks, what the engine gets, and that a made-up win, a made-up tie
and every broken limit are read rightly. What is ../../exam/told's and ../../exam/braver's own is tested in test_told.py and test_braver.py."""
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
    """Our best bot in app/play/bots.py is the one that sits here, told that nobody else at the table is ours; on the day after it is another one, close refuses until the settings name it."""
    ready = {**raw, "judging": {"deals": 1, "players": [2, 3]}}
    said = open(os.path.join(ROOT, "app/play/bots.py"), encoding="utf-8").read()
    here = os.path.join(K.work(), "bots.py")
    os.makedirs(K.work())
    alone = f'{raw["council"]}&{X.T.base_words(raw)}'

    def close(more):
        with open(here, "w", encoding="utf-8") as f:
            f.write(f"{said}\n{more}\n")
        return X.close(ready, here)["open"]
    assert close("") == [] and close(f'ALONE = "{alone}"') == []
    for more in (f'ALONE = "{alone.replace("ahead=12:2", "ahead=12:1")}"', f'ALONE = "{raw["council"]}&{raw["bases"]["B"]["words"]}"', 'GUESS = ""', 'REST = "unless=never"', 'SEARCH = "streets=river"', 'READ = "read=never-all-in"', 'MEND_FROM = "from=2"'):
        with pytest.raises(SystemExit, match="isn't our best bot"):
            close(more)
    # The bot that sits beside others of ours is another one. It sits at the tables with weak ones here, so it has to be the app's too.
    with pytest.raises(SystemExit, match='the base "B" isn\'t our best bot'):
        close('COUNCIL = "pays=0.06"')
    with pytest.raises(SystemExit, match="isn't our best bot"):
        X.close({**ready, "base": "B"})
    frozen = {**raw["bases"], "next": {**raw["bases"]["next"], "page": "../../exam/braver/FROZEN_BRAVER.md"}}
    with pytest.raises(SystemExit, match="doesn't have its whole name"):
        X.close({**ready, "bases": frozen})


def test_the_bot_in_both_chairs_is_the_one_that_the_app_builds(raw):
    """Not from its pieces, but as the app puts them together from a file, its tables and its mend."""
    sys.path.insert(0, ROOT)
    from app.play.bots import Strategy
    (at, cards), (mend, _) = K.place_of(raw, raw["file"]), K.place_of(raw, "patch")
    assert X.bots(raw)["rival"] == Strategy.of(f"{at}?tables={cards}&patch={mend}?from={raw['patch from']:g}").told


def test_nobody_sits_at_a_counted_table_with_our_own_book(cfg):
    files = {**cfg["files"], "mwi50": cfg["files"]["free50"]}
    with pytest.raises(SystemExit, match="our bot carries the file of somebody who sits at a counted table: mwi50"):
        X.still_open({**cfg, "files": files})


# --- the two bots -------------------------------------------------------------------------------------

@pytest.mark.parametrize("base", ["next", "B"])
def test_the_shelf_is_the_only_thing_that_changes_in_the_name(raw, base):
    raw = {**raw, "base": base}
    guess, rest = ("hands=posterior@river:", "&unless=lost") if base == "next" else ("", "")
    all_ = X.bots(raw)
    at = X.shelf_at("ours")
    old, new = all_["rival"], all_["both"]
    five, mend, thinking = all_["file"], K.place_of(raw, "patch")[0] + "?from=1.6", raw["searchers"]["D"]["search"] + rest
    assert old == f"both:{guess}council:{five.removeprefix('blueprint:')}&patch={mend}&{raw['council']}&{X.T.base_words(raw)}|over:{thinking}@patched:{five}|{mend}"
    assert new == f"both:{guess}council:shelf:{at}?{raw['council']}&{X.T.base_words(raw)}|over:{thinking}@shelf:{at}" and all_["more"] == f"apart:{new} than {old}"
    books = open(at, encoding="utf-8").read().splitlines()
    assert books[0] == f"patched:{five}|{mend}" and len(books) == 2
    assert books[1].startswith("blueprint:") and "free50" in books[1] and "|" not in books[1] and f"read={raw['read']}&map=1" in books[1]


def test_a_stranger_with_a_shelf_reads_like_every_other_stranger(raw):
    for name in raw["with a shelf"]:
        books = open(X.shelf(raw, name), encoding="utf-8").read().splitlines()
        assert len(books) == 2 and all(b.startswith("blueprint:") and f"read={raw['strangers read']}&map=1" in b and "|" not in b for b in books)
        assert not {K.place_of(raw, f)[0] for f in raw["shelves"]["ours"]} & {re.match(r"blueprint:([^?]+)", b)[1] for b in books}


def test_a_bot_that_the_engine_refuses_on_a_shelf_is_refused_here():
    with pytest.raises(SystemExit, match="has to be built first"):
        X.on_a_shelf("both:council:{FILE}&patch={MEND}&{COUNCIL}&second={X}|over:{SEARCH}@patched:blueprint:{FILE}|{MEND}")


def test_a_council_that_tells_the_thinking_what_the_others_hold_goes_on_a_shelf():
    name = "both:hands=posterior@river:council:{FILE}&patch={MEND}&{COUNCIL}&ahead=12:2&trust=10:0.15|over:{SEARCH}&unless=lost@patched:blueprint:{FILE}|{MEND}"
    assert X.on_a_shelf(name) == "both:hands=posterior@river:council:shelf:{LIST}?{COUNCIL}&ahead=12:2&trust=10:0.15|over:{SEARCH}&unless=lost@shelf:{LIST}"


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
    assert all(1 + (p["test"] == 2) == p["test"] for p in all_.values()) and len(all_) == 2 * (2 + 2 + 3 + 3 + 2 + 6) + 3 + 2 + 3 + 3 + len(cfg["again"])


def test_the_engine_gets_every_table(cfg):
    seeds = {"deals": 1000, "players": [7, 8]}
    said = {n: X.command(cfg, p, 5, 6, seeds, "forks", 4) for n, p in X.parts(cfg).items()}
    after = lambda n, k: said[n][said[n].index(k) + 1]
    assert after("odd50-1", "--table").startswith("strong:blueprint:") and after("odd50-1", "--stacks") == "50" and after("odd50-1", "--rivers") == "whole"
    assert after("odd50-1", "--arms").split(",")[1] == "same" and after("odd50-1", "--arms").startswith("apart:both:hands=posterior@river:council:shelf:")
    assert after("bot-2", "--table").startswith("strong:plcp:") and after("formula-2", "--table") == "formula" and (after("formula-1", "--players"), after("formula-2", "--players")) == ("7", "8")
    assert after("uneven-with-second-1", "--table") == "strong:shelf:" + X.shelf_at("with-second") and after("uneven-with-second-1", "--stacks") == cfg["uneven"]
    assert after("uneven-amateur-with-small-2", "--table") == "mixed:2:amateur:shelf:" + X.shelf_at("with-small")
    assert after("fcpa6", "--table") == "fcpa6" and after("fcpa6", "--arms").split(",")[0].startswith("both:hands=posterior@river:council:shelf:") and "--rivers" not in said["fcpa6"] and after("fcpa6", "--hands") == "20"
    assert after("same-75", "--stacks") == "75" and after("same-100-strong", "--stacks") == "100" and after("check-bad", "--arms").startswith("player:think:")
    # Where a bot plans, it is asked about the dealt hand alone at five weak ones. Everybody else is asked about every hand.
    asked = {n: int(after(n, "--own-parts")) if "--own-parts" in said[n] else 1 for n in said}
    assert {n for n in asked if asked[n] != 1} == {"told-formula", "told-amateur", "told-learned", "same-100-weak", "same-75"} and set(asked.values()) == {1, 1326}
    # Its cards: the exam's seed and the part's own place, and the sessions from where the part starts.
    assert after("mwi50-1", "--seed") == "1000" and after("odd50-1", "--first") == str(X.FAR + 5) and after("mwi50-2", "--seed") == "1010"


def test_who_of_ours_sits_where(cfg, raw):
    """At tables with weak ones the calm bot of 30 December in both chairs, everywhere else the one that is told it sits alone. Never one of each."""
    seeds, told = {"deals": 1000, "players": [7, 8]}, "ahead=12:2"
    for n, p in X.parts(cfg).items():
        arms = (lambda c: c[c.index("--arms") + 1])(X.command(cfg, p, 0, 1, seeds, "forks", 4))
        if p["kind"] == "check":
            assert "council" not in arms
            continue
        weak = (p["kind"] == "weak" or p.get("weak")) and p["by"] not in ("told", "the same")
        assert arms.count("council:") == 2 and arms.count(told) == (0 if weak else 2) and arms.count("hands=posterior@river:") == (0 if weak else 2), n
    # On the day both have to be the app's: the one alone and the one beside others.
    ready = {**raw, "judging": {"deals": 1, "players": [2, 3]}}
    with pytest.raises(SystemExit, match='the base "B" isn\'t our best bot'):
        X.close({**ready, "bases": {**raw["bases"], "B": {**raw["bases"]["B"], "words": "pays=0.06"}}})


def test_the_told_bot_refuses_only_when_it_is_far_behind(cfg):
    assert word(page(cfg, {**WIN, "told": 0.0})) == PASSES and word(page(cfg, {**WIN, "told-amateur": -9.0, "told-formula": 9.0, "told-learned": 5.0})) == PASSES
    text = page(cfg, {**WIN, "told": -5.0})
    assert word(text) == "don't adopt" and "- the bot that is told it sits alone, over all three weak kinds: -5.00" in text and "it decides only if it is two errors behind" in text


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

def test_the_start_script_is_the_told_exams_with_other_names(tmp_path):
    """It is made anew when the settings are closed, so whatever is mended in the told exam's script is mended here."""
    made = X.start_script()
    (tmp_path / "free.sh").write_text(made, encoding="utf-8")
    assert subprocess.run(["bash", "-n", str(tmp_path / "free.sh")]).returncode == 0
    assert f"\nJ={X.ME}\n" in made and "$HOME/exam-50" in made and "TOLD" not in made and "told.py" not in made.replace("exam/told/told.py", "")
    paths = re.search(r'KIT="([^"]+)"', made)[1].split()
    assert "docs/research/runs/exam/told/told.py" in paths and "$J/exam50.py" in paths
    for path in paths:
        if "$" not in path.replace("$J", ""):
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

@pytest.fixture
def look(monkeypatch):
    monkeypatch.delenv("TRY", raising=False)
    spec = importlib.util.spec_from_file_location("exam50_look", os.path.join(AT, "look.py"))
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    monkeypatch.setattr(made.X.K, "ready", lambda *_: None)
    made.played = []

    def engine(words, stdout, stderr):
        after = lambda k: words[words.index(k) + 1]
        made.played.append((after("--seed"), after("--players"), int(after("--first"))))
        for n in range(int(after("--first")), int(after("--first")) + int(after("--count"))):
            won = 300 * (made.lead + (1.0 if n % 2 else -1.0))
            stdout.write(json.dumps({"number": n, "hands": 300, "seconds": 1.0, "arms": [{"chips": won, "ways": [0, won, won], "odd": 0}, {"chips": 0, "ways": [0, 0, 0], "odd": 0}]}) + "\n")
        return type("Done", (), {"returncode": 0})
    made.lead, real = 1.0, subprocess.run
    monkeypatch.setattr(made.subprocess, "run", lambda words, **more: engine(words, **more) if "--arms" in words else real(words, **more))
    return made


def test_the_look_plays_cards_of_its_own_and_says_nothing_before_the_end(cfg, look, capsys):
    with pytest.raises(SystemExit, match="0 of 200 sessions are here. Nothing is read before"):
        look.read(cfg)
    for k in range(1, 6):
        with pytest.raises(SystemExit, match="Nothing is read before"):
            look.read(cfg)
        look.play(cfg, f"{k}/5")
    look.play(cfg)                     # a second start plays nothing again
    assert sorted(look.played) == [("1320798", "1316605", first) for first in range(0, 200, 8)] and look.SEEDS["deals"] != cfg["practice"]["deals"]
    capsys.readouterr()
    look.read(cfg)
    said = capsys.readouterr().out
    assert "60,000 hands: the shelf wins +1.00 ± 0.07 bb/100 more" in said and "THE EXAM STARTS" in said
    with open(look.at(40), "a", encoding="utf-8") as f:
        f.write(json.dumps({"number": 41, "hands": 300, "arms": [{"chips": 0, "ways": [0, 0, 0], "odd": 0}, {"chips": 1, "ways": [0, 0, 0], "odd": 0}]}) + "\n")
    with pytest.raises(SystemExit, match="something is wrong with the rows"):
        look.read(cfg)


@pytest.mark.parametrize("lead, starts", [(-0.15, False), (-0.13, True), (0.0, True)])
def test_two_errors_behind_in_the_look_and_the_exam_isnt_played(cfg, look, capsys, lead, starts):
    """An error is 0.071 here."""
    look.lead = lead
    look.play(cfg)
    capsys.readouterr()
    look.read(cfg)
    assert ("THE EXAM STARTS" if starts else "THE EXAM ISN'T PLAYED") in capsys.readouterr().out


def test_the_looks_shares_are_every_session_once(look):
    for n in (1, 5, 7, 16, 25):
        assert sorted(x for k in range(1, n + 1) for x in look.share(f"{k}/{n}")) == list(range(0, 200, 8))
    named = {x.format(*look.K.settings()["with a shelf"]) for x in look.X.LOOKS} - {"formula-1", "same-100-weak"}
    assert sorted(look.tables("1/2") + look.tables("2/2")) == sorted(named) and look.tables("1/1")[:2] == ["amateur-1", "learned-1"] and named <= set(look.X.parts(look.K.settings()))
    for wrong in ("0/5", "6/5", "1/26", "3"):
        with pytest.raises(SystemExit):
            look.share(wrong)


def test_the_looks_rows_come_from_the_branches_and_two_copies_must_agree(cfg, look, monkeypatch, tmp_path, capsys):
    git = lambda *a: subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@b", "-C", str(tmp_path / "repo"), *a], check=True, capture_output=True)
    os.makedirs(tmp_path / "repo" / look.ROWS)
    git("init", "-q")
    git("remote", "add", "origin", ".")
    look.play(cfg)
    home = look.folder()

    def branch(name, firsts, change=lambda text: text):
        packs = tmp_path / name
        packs.mkdir()
        for first in firsts:
            (packs / f"formula.{first}-8.jsonl").write_text(change(open(look.at(first), encoding="utf-8").read()), encoding="utf-8")
        (tmp_path / "repo" / look.ROWS / "measured-1-of-1.txt").write_text("| no rows |", encoding="utf-8")
        subprocess.run(["tar", "-cJf", str(tmp_path / "repo" / look.ROWS / f"{name}.tar.xz"), "-C", str(packs), *(f"./formula.{first}-8.jsonl" for first in firsts)], check=True)
        git("checkout", "-q", "--orphan", name)
        git("add", "-A")
        git("commit", "-qm", name)
        git("rm", "-rqf", ".")
        os.makedirs(tmp_path / "repo" / look.ROWS, exist_ok=True)
    branch("one", look.share("1/2"))
    branch("two", look.share("2/2"))
    branch("one-again", look.share("1/2"), lambda text: text.replace('"seconds": 1.0', '"seconds": 2.0'))
    branch("another", [8], lambda text: text.replace('"number": 9', '"number": 9, "more": 1'))
    monkeypatch.setattr(look.K, "ROOT", str(tmp_path / "repo"))
    monkeypatch.setenv("W", str(tmp_path / "fresh"))
    capsys.readouterr()
    look.collect(["one"])
    assert "104 of 200 sessions are here. Unread" in capsys.readouterr().out and look.folder() != home
    look.collect(["two", "one-again"])
    assert "200 of 200 sessions are here. Unread" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="another one than the one that is here"):
        look.collect(["another"])
