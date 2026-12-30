"""The exam after `five`'s (docs/research/runs/exam/thinker/kit/next_version.py, NEXT.md): the lead counted in one chair, whom the limits hold against, and the choice on the day."""
import copy
import json
import os
import random
import re
import sys

import pytest

import tools.exam.tests.test_thinker_kit as T

K = T.K
with pytest.MonkeyPatch.context() as patch:
    patch.setitem(sys.modules, "kit", K)
    F = T.program("new_file")
    patch.setitem(sys.modules, "new_file", F)
    N = T.program("next_version")
KNOWN = {**{k: [2.0, 0.2] for k in ("strong", "strangers")}, **{k: [15.0, 0.9] for k in ("formula", "amateur", "learned")}, "alone": [-2.0, 0.2], "alone strangers": [-2.0, 0.2], "wide-t": [-50.0, 4.0]}
APART = {"strong": [4.0, 0.2], "strangers": [3.5, 0.2], "formula": [0.0, 0.4], "amateur": [2.0, 0.4], "learned": [1.0, 0.4]}
CLEARED = {"hole finder": {"holds": True, "said": "He wins 1."}, "somebody who fools the notes": {"holds": True, "said": "Played."}}


@pytest.fixture
def raw(monkeypatch):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("EXAM", "NEXT")
    return {**K.settings(), **dict.fromkeys(K.BESIDE)}


@pytest.fixture
def cfg(raw):
    return K.chosen(N.chosen(raw, "five", "yes", "river", "no", KNOWN, APART))


def rows(cfg, better, spread=0.3, direct=(4.0, 4.0)):
    """As the kit's tests make them, with what those lack: the streets, and today's best's lead over its file, in one chair and by two counts (``direct``)."""
    cfg, got = T.rows(cfg, {"check-direct": 0.0, **better}, spread)
    rng = random.Random(3)
    for name, part in K.parts(cfg).items():
        bots = K.names_of(cfg, part)
        for r in got[name][1].values():
            if "more" in bots:
                m = r["arms"][bots.index("more")]
                if part["kind"] == "direct":
                    a, b = ((x + rng.gauss(0, spread)) * r["hands"] for x in direct)
                    m["ways"], r["arms"][bots.index("rival")]["ways"] = [0.0, a, a], [0.0, b + 100.0, b + 100.0]
                m["streets"] = [0.0, 0.0, 0.0, m["ways"][2]]
    return cfg, got


def page(cfg, better, change=None, **more):
    cfg, got = rows(cfg, better, **more)
    if change:
        change(got)
    return N.read(cfg, got, {})


def word(text):
    return re.search(r"^# The exam of the next version: (.+)$", text, re.M)[1]


GOOD = {"strong": 0.3, "weak": 0.2, "alone": -2.0}


def test_who_gets_through(cfg):
    ready = {**cfg, **CLEARED}
    assert word(page(ready, GOOD)) == "passes: adopted on the owner's word"
    assert "BUT NOT TO BE ADOPTED YET: nobody has looked for hidden holes in this bot, and the test against somebody who fools the council's notes isn't played" in word(page(cfg, GOOD))
    assert word(page(ready, {**GOOD, "strong": 0.0, "weak": 0.0})) == "don't adopt"
    # The weak tables alone are enough, and so are the strong ones.
    assert word(page(ready, {**GOOD, "strong": 0.0})).startswith("passes") and word(page(ready, {**GOOD, "weak": 0.0})).startswith("passes")
    # Not if the win comes from our own older file alone: the strangers have to say it too.
    text = page(ready, {**GOOD, "weak": 0.0, "small": 0.0, "second": 0.0, "bot": 0.0, "big-tree": 4.0})
    assert word(text) == "don't adopt" and "- no clear win over today's best" in text


@pytest.mark.parametrize("wrong, says", [
    ({"formula": -2.0}, "formula: -2.00 ± 0.03 against today's best, the limit is -2"),
    ({"alone": 0.8}, "one strong file among five of it: he wins +0.80 ± 0.00 more than from today's best, the limit is 0.75"),
    ({"fcpa6": 6.0}, "fcpa6: he wins +6.00 ± 0.05 more than from the plain file, the limit is 5"),
    ({"wide-t": 21.0}, "wide-t: he wins +21.00 ± 0.05 more than from the plain file, the limit is 20"),
])
def test_every_limit_refuses_by_itself(cfg, wrong, says):
    text = page({**cfg, **CLEARED}, {**GOOD, **wrong})
    assert word(text) == "don't adopt" and says in text


def test_the_limits_hold_against_the_bot_without_search_and_the_fixed_file_too(cfg):
    """Or the bots could get worse in small steps, each within its limit. Today's best stands 1.9 under the bot without search at `formula` here, and nobody lost anything today."""
    low = {**cfg, **CLEARED, "today's best over the bot without search": {**APART, "formula": [-1.5, 0.3]}}
    text = page(low, {**GOOD, "formula": 0.0})
    assert word(text) == "don't adopt" and f"against {N.WITHOUT}, the limit is -2" in text and "against today's best, the limit" not in text
    poor = {**cfg, **CLEARED, "known": {**cfg["known"], "strong": [-5.0, 0.2]}}
    assert "all strong files: -0.70 ± 0.28 against the fixed file, the limit is -0.75, error included" in page(poor, GOOD)
    # wide-T's own line over the fixed file.
    loud = {**cfg, **CLEARED, "known": {**cfg["known"], "wide-t": [15.0, 4.0]}}
    assert "wide-t: he wins +15.00 ± 4.00 more than from the fixed file, the limit is 20" in page(loud, GOOD)


def test_the_new_ruler_is_held_against_the_old_one(cfg):
    ready = {**cfg, **CLEARED}
    assert word(page(ready, GOOD, direct=(4.0, 3.0))) == "the exam says nothing"         # they say different things
    assert word(page(ready, GOOD, direct=(0.0, 0.0))) == "the exam says nothing"         # a lead that is there isn't seen
    assert word(page(ready, {**GOOD, "check-bad": 1.0})) == "the exam says nothing"      # the bot that is bad for certain gets through


def test_nothing_is_read_before_all_is_there_and_right(cfg):
    def lost(got):
        del got["small-2"][1][7]

    def other(got):
        next(iter(got["again-formula-1"][1].values()))["arms"][1]["ways"][1] += 0.001

    def odd(got):
        got["amateur-1"][1][3]["arms"][1]["odd"] = 1
    for change, says in ((lost, "small-2: 39 of 40 sessions are here"), (other, "formula-1: 1 of 40 sessions came out different on another machine"), (odd, "amateur-1: 1 times a bot said something else")):
        text = page(cfg, GOOD, change)
        assert text.startswith("**No verdict.") and says in text and "±" not in text
    text = page({**cfg, "open": ["mend"]}, GOOD)
    assert text.startswith("**No verdict.") and "not chosen yet: mend" in text


def test_the_page_says_what_the_parts_did_and_which_parts_there_are(cfg):
    text = page({**cfg, **CLEARED}, GOOD)
    assert "Today's best is `five` with the council and `D`'s thinking. The new version is the same with the council's guess of the others' hands on the last card, and the leaning search on the last card." in text
    row = next(x for x in text.splitlines() if x.startswith("| Strong files |"))
    assert row.split("|")[2:5] == [" +0.00 ± 0.00 "] * 3 and row.split("|")[5].startswith(" +0.30")
    assert "| **All strong files** | | +0.30" in text and "Try number 4 of a bot that thinks" in text


# --- the choice on the day -----------------------------------------------------------------------

D_ = "streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"


def arms(cfg, kind="strong"):
    part = next(p for p in K.parts(cfg).values() if p["kind"] == kind)
    words = K.command(cfg, part, 0, 1, cfg["judging"], "forks", 4)
    return dict(zip(K.names_of(cfg, part), words[words.index("--arms") + 1].split(",")))


def test_last_cards_are_worked_out_whole_wherever_two_bots_share_a_chair(cfg):
    for name, part in K.parts(cfg).items():
        words = K.command(cfg, part, 0, 1, cfg["judging"], "forks", 4)
        assert ("--rivers" in words) == ("more" in K.names_of(cfg, part)), name
        assert "--rivers" not in words or words[words.index("--rivers") + 1] == "whole"
    # The exams of before had no such word, so their rows can be played again as they were.
    before = json.load(open(os.path.join(K.HERE, "settings-FIVE.json")))
    assert "rivers" not in before


@pytest.mark.parametrize("leaning, search", [("no", D_ + "&known=0.01"), ("river", D_ + "&known=0.01&anchor=4&floor=0.0001"), ("every", D_ + "&anchor=4&floor=0.0001")])
@pytest.mark.parametrize("base", ["five", "big-tree"])
@pytest.mark.parametrize("guess", ["yes", "no"])
def test_every_choice_is_words_in_the_settings_alone(raw, base, guess, leaning, search):
    if (guess, leaning) == ("no", "no"):
        with pytest.raises(SystemExit, match="no part is left"):
            N.chosen(raw, base, guess, leaning, "no", KNOWN, APART)
        return
    cfg = K.chosen(N.chosen(raw, base, guess, leaning, "no", KNOWN, APART))
    both, file = arms(cfg), f"~/bots/{base}/strategy.bps"
    new, old = both["more"].removeprefix("more:").split(" than ")
    alone = arms(cfg, "alone")
    assert (new, old) == (alone["both"], alone["rival"])            # the same two bots in the other seating
    told = "hands=posterior@river:" if guess == "yes" else ""
    assert new == f"both:{told}{alone['council']}|over:{search}@blueprint:" + new.split("@blueprint:")[1]
    assert old == f"both:{alone['council']}|over:{D_}&known=0.01@blueprint:" + new.split("@blueprint:")[1]
    assert os.path.expanduser(file) in new and "patch" not in new and "," not in new
    assert cfg["searchers"]["N"]["hands"] == N.HANDS[leaning] and next(p for p in K.parts(cfg).values() if p["table"] == "amateur")["sessions"] * 300 >= 2 * N.HANDS[leaning]["weak"]
    assert cfg["open"] == [] and cfg["file"] == base and all(p["table"] != base for p in K.parts(cfg).values())      # five copies are called "same" in both cases
    # The attacker knows this very bot, and the check asks today's best against its file without search.
    assert arms(cfg, "attack") == {"both": new} and arms(cfg, "direct")["more"] == f"more:{old} than {alone['council']}"


def test_both_bots_have_the_mend_or_neither(raw):
    """Then the exam judges the other parts alone, and what the mend costs at the weak tables stands between today's best and the fixed file."""
    sha = "b" * 64
    cfg = N.chosen(raw, "five", "yes", "no", "both:" + sha, KNOWN, APART)
    two = N.names(cfg)
    assert all(x.count("big.patch?from=1.6") == 2 and "@patched:blueprint:" in x for x in two.values())
    assert two["the new version"].replace("hands=posterior@river:", "") == two["today's best"]
    assert cfg["patch"] == "everybody" and cfg["files"]["patch"]["sha256"] == sha and all(K.needs(cfg, x)[-1] == "patch" for x in K.parts(cfg).values() if x["kind"] != "check")
    for x, (mean, se) in N.OF_MEND.items():
        assert cfg["known"][x] == [round(KNOWN[x][0] + mean, 4), round((KNOWN[x][1] ** 2 + se ** 2) ** 0.5, 4)]
    assert cfg["known"]["strong"] == KNOWN["strong"]
    text = page({**cfg, **CLEARED}, GOOD)
    assert word(text) == "passes: adopted on the owner's word" and "its mend for very big raises and `D`'s thinking" in text and "more than from the file with its mend" in text
    for wrong in ({"base": "big-tree", "mend": "both:" + sha}, {"mend": "yes"}, {"mend": sha}, {"mend": "new:" + sha}, {"mend": "both:" + sha, "guess": "no"}, {"leaning": "flop"}, {"base": "r-plus"},
                  {"guess": "maybe"}, {"plain": "8"}, {"mend": "both:" + sha, "plain": "yes"}, {"mend": "both:" + sha, "plain": "0"}):
        with pytest.raises(SystemExit):
            N.chosen(raw, **{"base": "five", "guess": "yes", "leaning": "no", "mend": "no", **wrong}, known=KNOWN, apart=APART)


def test_the_plain_answers_are_the_new_versions_alone(raw):
    """Where the council is open it may start from the plain file under the mend (runs/preflop_search, part 9). Only the new version's council does, in every seat it sits in."""
    cfg = K.chosen(N.chosen(raw, "five", "no", "no", "both:" + "b" * 64, KNOWN, APART, plain="8"))
    new, old = arms(cfg)["more"].removeprefix("more:").split(" than ")
    assert new.replace("&patch-open=plain&patch-hands=8", "") == old and new.count("patch-open") == 1 and "&credit=7.5&patch-open=plain&patch-hands=8|over:" in new
    assert (new, old) == (arms(cfg, "alone")["both"], arms(cfg, "alone")["rival"]) and arms(cfg, "attack")["both"] == new
    assert all("patch-open" not in x for x in (arms(cfg)["cut"], arms(cfg)["council"], arms(cfg, "direct")["more"]))
    assert "with the plain file's answers to very big raises where the council is open." in page({**cfg, **CLEARED}, GOOD)


def test_the_parts_are_the_ones_that_sat_their_own_tests(raw):
    """Word for word the names of runs/anchored and runs/council_guess, wherever those pages lie beside this one."""
    runs = os.path.join(T.J.ROOT, "docs", "research", "runs")
    every = open(os.path.join(runs, "council_guess", "README.md"), encoding="utf-8").read()
    assert f"both:hands={N.GUESS}:COUNCIL|SEARCHER" in every
    path = os.path.join(runs, "anchored", "programs", "every.sh")
    if os.path.exists(path):
        text = open(path, encoding="utf-8").read()
        assert f"known=0.01{N.HEAT}@blueprint" in text and f"$STREETS{N.HEAT}@blueprint" in text and f'STREETS="{D_}"' in text


def test_the_settings_stay_a_line_for_every_key(raw, cfg, tmp_path):
    N.write(cfg, tmp_path / "x.json")
    text = (tmp_path / "x.json").read_text(encoding="utf-8")
    assert json.loads(text) == json.loads(json.dumps(cfg)) and len(text.splitlines()) == len(cfg) + 2
    assert all(re.search(f'^ "{k}": ', text, re.M) for k in cfg["later"])


def test_no_counted_hand_before_the_choice(raw, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    if raw["open"]:
        with pytest.raises(SystemExit, match="isn't closed: base, guess, leaning, mend, plain"):
            K.play(raw, ["formula-1"])


def test_no_two_parts_on_the_same_cards_and_all_in_the_managers_block(cfg):
    parts = [p for p in K.parts(cfg).values() if "again" not in p]
    seeds = [cfg["judging"]["deals"] + p["place"] for p in parts]
    assert len(set(seeds)) == len(seeds) and min(seeds) == 1_320_021 and max(seeds) == 1_320_049
    assert cfg["judging"]["players"] == [1_316_731, 1_316_732]


def test_how_far_todays_best_stood_comes_from_its_own_exam(raw):
    """D's page (RESULTS_D.md, "Over the bot that doesn't think"), and the rows themselves where they lie."""
    page_ = open(os.path.join(T.KIT, "..", "RESULTS_D.md"), encoding="utf-8").read()
    show = lambda k: str(K.Fig(*N.OF_D[k]))
    assert f"| All four | {show('strong')} |" in page_ and "| `formula`, `amateur`, `learned` | " + ", ".join(show(k) for k in ("formula", "amateur", "learned")) + " |" in page_
    if os.path.isdir(os.path.join(T.KIT, "rows-D")):
        assert N.distance("D") == N.OF_D
    page_ = open(os.path.join(T.KIT, "..", "results", "FIVE", "page.md"), encoding="utf-8").read()
    line = lambda name: next(x for x in page_.splitlines() if x.startswith(f"| {name} |")).split(" | ")[2]          # "Thinking adds, both"
    for name, k in (("**All strong files**", "strong"), ("**The strangers alone**", "strangers"), *((x, x) for x in ("formula", "amateur", "learned"))):
        assert line(name) == str(K.Fig(*N.OF_FIVE[k]))
    if os.path.isdir(os.path.join(T.KIT, "rows-FIVE")):
        assert N.distance("FIVE") == N.OF_FIVE
    known = N.over_the_fixed_file("big-tree")
    assert known["wide-t"] == [1.2, 4.19] and set(known) == set(KNOWN)
    with pytest.raises(SystemExit, match="the choice is made already"):
        N.chosen({**raw, "open": []}, "big-tree", "yes", "no", "no")


def test_todays_best_is_our_best_bot_to_the_letter(raw, monkeypatch):
    """../FROZEN_FIVE.md has its full name. With `five` and its mend chosen, that is who sits here as today's best, and the new version is the same with the council's guess."""
    page_ = open(os.path.join(T.KIT, "..", "FROZEN_FIVE.md"), encoding="utf-8").read()
    full, bare = [x for x in page_.splitlines() if x.startswith("both:council:FILE?")]
    sha = "53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b"
    assert sha in page_
    clean = lambda s: s.replace("~/bots/five/strategy.bps", "FILE").replace("~/thinker-exam/cards/k200", "DIR").replace("{W}/cards/k200", "DIR").replace("~/bots/five/big.patch", "MEND")
    for mend, name in ((f"both:{sha}", full), ("no", bare)):
        two = {k: clean(v) for k, v in N.names(N.chosen(copy.deepcopy(raw), "five", "yes", "no", mend, known=KNOWN)).items()}
        assert two["today's best"] == name
        assert two["the new version"] == name.replace("both:council:", "both:hands=posterior@river:council:", 1)
