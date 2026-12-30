"""The exam of the braver council (docs/research/runs/exam/braver/): who sits, whose words are taken, and that a made-up win, a made-up tie and a made-up broken limit are read rightly."""
import copy
import importlib.util
import json
import os
import random
import re
import shutil

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
AT = os.path.join(ROOT, "docs/research/runs/exam/braver")
V2 = "pays=0.19&credit=5&agree=off&bluffs=agree"


def program(name):
    spec = importlib.util.spec_from_file_location("braver_" + name, os.path.join(AT, name + ".py"))
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


B = program("braver")
K = B.K

SAFER = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&calls=off&bluffs=off&pull=1:1:0.03"


@pytest.fixture
def raw(monkeypatch):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W", "WORDS", "WORDS_B", "EXAM", "ENGINE", "MADE_FROM"):
        monkeypatch.delenv(name, raising=False)
    # As before the choice, so that every test holds on the day after it too.
    return {**K.settings(), "open": ["words"], "words": None, "off the list": [], "words B": None, "off the list B": []}


@pytest.fixture
def cfg(raw):
    """As on the day after: the words are chosen, the other test is read, and forty sessions a part."""
    n = {**{k: 40 for k in raw["sessions"] if k != "about"}}
    return {**raw, "words": V2, "words B": None, "open": [], "sessions": n, "somebody who fakes weakness": {"holds": True, "said": "He wins 1."}}


def rows(cfg, better, spread=0.3, beside=None):
    """Rows of every part. ``better``: what the new bot wins more than today's best at a table, a part or a kind of table, in bb/100; of the attackers and of one strong file alone what THEY win more.
    The noise is made to have the mean 0 in each part. ``beside``: the same of a second candidate."""
    cfg = {**cfg, "sessions": dict.fromkeys([*cfg["weak"], "strong", "alone", *cfg["sessions"]], 40)}
    usual, got, rng = {"weak": 0.0, "strong": 0.0, "alone": 0.0, "attack": 0.0, "beside": 0.0, "long": 0.0, "check-bad": -60.0, "check-strong": 3.0, "check-weak": 8.0, "check-direct": 4.0, "two counts": 0.0}, {}, random.Random(1)
    head = [{**K.made_by(cfg), "commit": "c" * 40, "files": {}}]
    for name, part in K.parts(cfg).items():
        if "again" in part:
            got[name] = (head, {k: {**copy.deepcopy(got[part["again"]][1][k]), "seconds": 9.0} for k in range(part["sessions"])})
            continue
        lead_of = lambda better: next({**usual, **better}[k] for k in (name, name[:-2], part["table"] if part["kind"] == "weak" else name, part["kind"]) if k in {**usual, **better})
        x, y = lead_of(better), lead_of(beside or {})
        noise = [rng.gauss(0, 0.0 if part["kind"] in ("attack", "long") else spread) for _ in range(40)]
        noise, out = [n - sum(noise) / 40 for n in noise], {}
        for k in range(40):
            def arm(value):
                won = part["hands"] * value
                return {"chips": won, "ways": [0.0, won, won], "forks": 3, "odd": 0, "thinking": rng.random(), "pricing": rng.random(), "streets": [0.0, 0.0, 0.0, won]}
            zero = {**arm(0.0), "ways": [0, 0, 0], "chips": 0, "forks": 0}
            lead = x + noise[k]
            by = {"more B": {**arm(y + noise[k]), "forks": 6}, "both B": arm(y + noise[k] + 7), "more": arm(lead), "thinker": arm(lead), "same": zero, "both": arm(lead + 7), "rival": arm(7.0), "council": arm(3.0)}
            if part["kind"] == "direct":
                by["rival"] = arm(3.0 + lead + {**usual, **better}["two counts"])
            out[k] = {"number": k, "hands": part["hands"], "seconds": 1.0, "file": 0.0, "arms": [json.loads(json.dumps(by[b])) for b in K.names_of(cfg, part)], "each": []}       # the exam's rows leave the single hands out (--each no)
        got[name] = (head, out)
    return cfg, got


def page(cfg, better, change=None, **more):
    cfg, got = rows(cfg, better, **more)
    if change:
        change(got)
    return B.read(cfg, got)


def word(text):
    return re.search(r"^# The exam of the braver council: (.+)$", text, re.M)[1]


WIN = {"weak": 4.0}


# --- a win, a tie, a broken limit ------------------------------------------------------------------

def test_a_made_up_win_passes(cfg):
    text = page(cfg, WIN)
    assert word(text) == "passes: adopted on the owner's word" and "- a clear win against weaker players, in both tests" in text
    assert re.search(r"\| formula \| 12,000 \| 1\.0; 1\.0 (\| \+4\.00 ± 0\.0\d ){4}\| \+4\.56 ± 0\.35 \|", text)      # and over the bot without its thinking 0.56 ± 0.35 more
    assert f"its council's words are `{V2}` instead of `pays=0.06&credit=7.5`" in text
    # Among strong files alone too, if the strangers say it as well.
    assert word(page(cfg, {"strong": 0.4})).startswith("passes") and word(page(cfg, {"big-tree": 1.6})) == "don't adopt"


def test_a_made_up_tie_isnt_adopted(cfg):
    text = page(cfg, {})
    assert word(text) == "don't adopt" and "- no clear win over today's best" in text and "limit" not in text.split("Why this verdict:")[1].split("**Somebody")[0]
    # A win in one test alone is none.
    one = page(cfg, {f"{t}-1": 5.0 for t in cfg["weak"]})
    assert word(one) == "don't adopt" and "- no clear win over today's best" in one


@pytest.mark.parametrize("wrong, says", [
    ({"amateur": -2.0}, "amateur: -2.00 ± 0.03 against today's best, the limit is -2, error included"),
    ({"strong": -0.8}, "all strong files: -0.80 ± 0.02 against today's best, the limit is -0.75, error included"),
    ({"small": -0.8, "second": -0.8, "bot": -0.8, "big-tree": 2.0}, "the strangers alone: -0.80 ± 0.02 against today's best"),
    ({"alone": 0.8}, "one strong file among five of it: he wins +0.80 ± 0.02 more than from today's best, the limit is 0.75, error included"),
    ({"alone-small": 2.4}, "one stranger among five of it: he wins +0.80 ± 0.02 more than from today's best"),
])
def test_every_broken_limit_refuses_a_win(cfg, wrong, says):
    text = page(cfg, {**WIN, **wrong})
    assert word(text) == "don't adopt" and says in text, text


def test_the_limits_hold_against_the_bot_without_thinking_and_the_fixed_file_too(cfg):
    over, fixed = "today's best over the bot without its thinking", "that bot over the fixed file"
    text = page({**cfg, over: {**cfg[over], "formula": [-6.5, 0.1]}}, WIN)
    assert word(text) == "don't adopt" and f"formula: -2.50 ± 0.10 against {B.WITHOUT}, the limit is -2" in text and "against today's best, the limit" not in text
    text = page({**cfg, fixed: {**cfg[fixed], "strong": [-6.0, 0.1]}}, WIN)
    assert word(text) == "don't adopt" and f"all strong files: -2.09 ± 0.14 against {B.FIXED}" in text
    # The attackers' limits are held against what is known of today's best, with what they win more from the new bot on top.
    text = page({**cfg, over: {**cfg[over], "fcpa6": [4.0, 1.0]}}, WIN)
    assert word(text) == "don't adopt" and f"fcpa6: he wins +4.00 ± 1.00 more than from {B.WITHOUT}, the limit is 5, error included" in text
    text = page({**cfg, fixed: {**cfg[fixed], "wide-t": [40.0, 3.0]}}, WIN)
    assert word(text) == "don't adopt" and f"wide-t: he wins +15.79 ± 3.85 more than from {B.FIXED}, the limit is 20" in text


# --- two candidates on the same cards ----------------------------------------------------------------

def alone_too(text):
    """A candidate's page without the lines that may differ: its words, its place among the tries."""
    return [x for x in text.splitlines() if not x.startswith(("# ", "Today's best is", "Try number")) and x.strip("- ")]


def test_two_candidates_are_read_each_as_if_it_sat_there_alone(cfg):
    both = {**cfg, "words B": SAFER}
    a, b = {**WIN, "amateur": 9.0}, {**WIN, "learned": -3.0, "small": -0.2, "alone-bot": 0.3, "fcpa6": 1.0}
    text = page(both, a, beside=b)
    parts_ = re.split(r"^---$", text, flags=re.M)
    assert len(parts_) == 3 and f"| **A** | `{V2}` | **passes: adopted on the owner's word** |" in parts_[0] and f"| **B** | `{SAFER}` | **don't adopt** |" in parts_[0]
    # Line for line what the reader says of each when nobody sits beside it, the errors too.
    assert alone_too(parts_[1]) == alone_too(page(cfg, a))
    one = page({**cfg, "words": SAFER}, b).replace("| 1.0; 1.0 |", "| 2.0; 2.0 |")
    assert alone_too(parts_[2]) == alone_too(one) and "- learned: -3.00 ± 0.03 against today's best, the limit is -2, error included" in parts_[2]
    assert f"its council's words are `{SAFER}`" in parts_[2] and "the first of the two candidates on these very cards" in parts_[2] and "the first of the two" not in parts_[1]
    assert "| amateur | +5.00 ± 0.00 |" in parts_[0] and "| learned | +7.00 ± 0.00 |" in parts_[0]
    # What B breaks isn't held against A, nor the other way round.
    said = page(both, b, beside=a)
    assert "| **don't adopt** |" in said.splitlines()[4] and "passes" in said.splitlines()[5]


@pytest.mark.parametrize("arm, first", [(0, "A"), (1, "B")])
def test_one_failed_look_at_the_exam_silences_both(cfg, arm, first):
    """The ruler is held against each candidate's own plain chips. It is one ruler on one set of cards: if it is wrong for one, the other doesn't pass by it either (the outside check, finding 3)."""
    def off(got):
        for t in (1, 2):
            for r in got[f"learned-{t}"][1].values():
                r["arms"][arm]["chips"] += 60 * r["hands"]
    text = page({**cfg, "words B": SAFER}, WIN, off, beside=WIN)
    assert text.count("| **the exam says nothing** |") == 2 and "passes: adopted" not in text
    parts_ = re.split(r"^---$", text, flags=re.M)
    own, other = (parts_[1], parts_[2]) if first == "A" else (parts_[2], parts_[1])
    assert f"- candidate {first}: at the weak tables the ruler and the plain chips" in other and "- at the weak tables the ruler and the plain chips" in own and "- candidate" not in own
    assert page({**cfg, "words B": SAFER}, WIN, beside=WIN).count("| **passes: adopted on the owner's word** |") == 2


def test_with_two_candidates_nothing_is_read_before_all_is_there(cfg):
    both = {**cfg, "words B": SAFER}
    text = page(both, WIN, lambda got: got["alone-bot-2"][1].pop(3), beside=WIN)
    assert "No verdict" in text and "alone-bot-2: 39 of 40 sessions are here" in text and "passes" not in text
    # Rows of an exam with one candidate aren't rows of this one.
    _, got = rows(cfg, WIN)
    assert "No verdict" in B.read({**cfg, "words B": None, "words": SAFER}, got)


def test_what_the_engine_gets_with_two_candidates(cfg, raw):
    both = {**cfg, "words B": SAFER}
    for name, p in B.parts(raw).items():
        arms = lambda c: (lambda said: said[said.index("--arms") + 1])(K.command(c, p, 0, 4, cfg["judging"], "forks", 2)).split(",")
        one, now = arms(cfg), arms(both)
        if p["kind"] in ("check", "direct"):
            assert now == one and B.hours_of(both, p) == B.hours_of(cfg, p)
        else:
            assert now == [one[0], one[0].replace(V2, SAFER), *one[1:]] and now[1] != now[0]
            assert B.hours_of(both, p) == B.hours_of(cfg, p) * (1.5 if "rival" in B.names_of(cfg, p) else 2)
    for n in (16, 17, 18):
        dealt = B.machines({**raw, "words": V2, "words B": SAFER, "open": []}, n)
        assert sessions_of(raw, [x for _, work in dealt for x in work]) == {name: list(range(p["sessions"])) for name, p in B.parts(raw).items()} and max(h for h, _ in dealt) < 8


def test_two_candidates_are_chosen_with_their_own_names(raw):
    off = sorted(B.off_the_list(SAFER))
    out = B.choose(raw, V2, (), SAFER, off)
    assert (out["words"], out["off the list"], out["words B"], out["off the list B"], out["open"]) == (V2, [], SAFER, off, [])
    B.checked(out)
    with pytest.raises(SystemExit, match="don't fit into this job's cap"):
        B.closed(out)
    with pytest.raises(SystemExit, match="with the same words"):
        B.choose(raw, SAFER, off, SAFER, off)
    with pytest.raises(SystemExit, match="^pull: these words"):
        B.choose(raw, V2, (), SAFER, [x for x in off if x != "pull"])
    with pytest.raises(SystemExit, match="not the words that were taken off"):
        B.checked({**out, "off the list B": []})


# --- the exam's look at itself ---------------------------------------------------------------------

def test_a_sick_exam_says_nothing(cfg):
    assert word(page(cfg, {**WIN, "check-bad": 1.0})) == "the exam says nothing"            # who is bad for certain gets through
    assert word(page(cfg, {**WIN, "check-direct": 0.0})) == "the exam says nothing"         # a lead that is there isn't seen
    assert word(page(cfg, {**WIN, "two counts": 1.0})) == "the exam says nothing"           # the ruler and two counts say different things

    def chips(got):
        for t in (1, 2):
            for r in got[f"learned-{t}"][1].values():
                r["arms"][0]["chips"] += 600.0
    text = page(cfg, WIN, chips)
    assert word(text) == "the exam says nothing" and "at the weak tables the ruler and the plain chips of the two bots' own sessions are" in text


def test_the_long_look_at_fcpa6_decides_nothing(cfg):
    """Sessions of 300 hands, beside the exam: his figure stands on the page, however bad, and a page without it is whole."""
    text = page(cfg, {**WIN, "fcpa6-long": 50.0})
    assert word(text).startswith("passes") and "he wins +50.00 ± 0.00 more from the new bot than from today's best. In" in text
    text = page(cfg, WIN, lambda got: got.pop("fcpa6-long"))
    assert word(text).startswith("passes") and "not played whole, so not read" in text


@pytest.mark.parametrize("who, more, passes", [("fcpa6", 1.0, True), ("fcpa6", 5.5, False), ("wide-t", 1.0, True), ("wide-t", 110.0, False)])
def test_an_attacker_who_tells_the_two_bots_apart_is_read_by_his_limit(cfg, who, more, passes):
    """A council whose credit is large may open while an attacker sits there, so the two bots needn't be one bot to him any more. What counts is what he wins more, error included."""
    def forks(got):
        for r in got[who][1].values():
            r["arms"][0]["forks"] += 1
    text = page(cfg, {**WIN, who: more}, forks)
    assert (word(text) != "don't adopt") == passes and (f"{who}: he wins" in text) == (not passes) and "says nothing" not in word(text), text
    row = next(x for x in text.splitlines() if x.startswith(f"| {who} ("))
    assert f"+{more:.2f}" in row and "the two bots are one to him" not in row
    assert "the two bots are one to him" in next(x for x in page(cfg, WIN).splitlines() if x.startswith(f"| {who} ("))


def test_nothing_is_read_before_all_is_there_and_right(cfg):
    def lost(got):
        del got["learned-2"][1][3]

    def other(got):
        got["again-formula-1"][1][5]["arms"][0]["chips"] += 1.0

    def head(got):
        got["small-1"] = ([{**got["small-1"][0][0], "engine": "another"}], got["small-1"][1])

    def same(got):
        got["bot-2"][1][0]["arms"][1]["forks"] = 2

    def odd(got):
        got["formula-1"][1][0]["arms"][0]["odd"] = 1

    def file(got):
        got["small-1"] = ([{**got["small-1"][0][0], "files": {"small": "0" * 64}}], got["small-1"][1])

    for change, says in ((lost, "learned-2: 39 of 40 sessions are here"), (other, "formula-1: 1 of 40 sessions came out different on another machine"), (head, "different settings or engines"),
                         (same, "the file under a second name didn't read exactly 0"), (odd, "1 times a bot said something else about its hand than it played"), (file, "small: rows of 00000000")):
        text = page(cfg, WIN, change)
        assert text.startswith("**No verdict.") and says in text and "±" not in text, text
    assert "not chosen yet: words" in page({**cfg, "open": ["words"]}, WIN)
    # What decides nothing isn't waited for.
    text = page(cfg, WIN, lambda got: got.pop("tiny"))
    assert word(text).startswith("passes") and "not played whole, so not read" in text


def test_who_fakes_weakness_is_the_owners_to_judge(cfg):
    for x, says in ((None, "isn't read"), ({"holds": False, "said": "He wins 40."}, "wins too much")):
        text = page({**cfg, "somebody who fakes weakness": x}, WIN)
        assert word(text).startswith("passes the tables and the attackers, BUT NOT TO BE ADOPTED YET") and says in word(text)
    assert word(page({**cfg, "somebody who fakes weakness": None}, {})) == "don't adopt"
    assert K.made_by(cfg) == K.made_by({**cfg, "somebody who fakes weakness": None})        # his line may come in after the first hand


# --- the words ---------------------------------------------------------------------------------------

def test_without_words_no_counted_hand(raw, tmp_path, monkeypatch):
    real = K.settings()
    assert real["open"] == ["words"] and real["words"] is None and real["words B"] is None or not real["open"] and B.checked(real) is None
    with pytest.raises(SystemExit, match="aren't set yet"):
        B.bots(raw)
    monkeypatch.setenv("W", str(tmp_path))
    with pytest.raises(SystemExit, match="isn't closed"):
        B.closed(raw)
    with pytest.raises(SystemExit, match="aren't set yet"):
        K.begin(raw, ["formula-1"], "nowhere")
    monkeypatch.setenv("PRACTICE", "1")
    assert raw["practice words"] in B.bots(raw)["both"]
    monkeypatch.setenv("WORDS", "pays=0.3&credit=9")
    assert "&pays=0.3&credit=9|over:" in B.bots(raw)["both"]


def test_which_words_are_taken(raw):
    out = B.choose(raw, V2)
    assert out["words"] == V2 and out["open"] == [] and {k: v for k, v in out.items() if k not in ("words", "open")} == {k: v for k, v in raw.items() if k not in ("words", "open")} and out["off the list"] == []
    with pytest.raises(SystemExit, match="set already"):
        B.choose(out, V2)
    for words, why in (("pays=0.19", "safe against nobody"), ("pays=0.19&credit=5&hedge=0.5", "hedge"), ("pays=0.19&pays=0.2&credit=5", "pays"), ("pays=0.06&credit=7.5", "today's words"),
                       ("pays=0.19&credit=5,same", "word=value"), ("pays=0.19&credit=5|over:x", "word=value"), ("", "word=value"), ("pays=0.06&credit=7.5&bold=0.19:1:agreed than x", "word=value")):
        with pytest.raises(SystemExit, match=why):
            B.choose(raw, words)


def test_a_word_comes_off_the_list_by_its_name_and_for_this_exam_alone(raw):
    """`copies`, `pull`, `counts` and `bold` stand in NOT_IN_AN_EXAM (tools/exam/make_config.py). `choose` takes exactly those of them that the chosen words hold, each named; the list stays as it is for
    every other exam (PLAN.md, "On the day")."""
    from tools.exam import make_config
    assert B.kept_out() == set(make_config.NOT_IN_AN_EXAM) and {"copies", "pull", "counts"} <= B.kept_out()
    new = "pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03"
    for named, wrong in (((), "copies, counts, pull"), (("copies", "pull"), "counts"), (("copies", "counts", "pull", "bold"), "bold"), (("copies", "counts", "pull", "agree"), "agree")):
        with pytest.raises(SystemExit, match=f"^{wrong}: these words stand in NOT_IN_AN_EXAM .*: copies counts pull. .*choose WORDS copies counts pull$"):
            B.choose(raw, new, named)
    out = B.choose(raw, new, ("pull", "copies", "counts"))
    assert out["words"] == new and out["off the list"] == ["copies", "counts", "pull"] and B.closed(out).startswith(f"closed: `{new}`")
    # Without pull= its name may not come along, and words that no list holds need no name.
    less = new.replace("&pull=1:1:0.03", "")
    with pytest.raises(SystemExit, match="^pull: these words"):
        B.choose(raw, less, ("pull", "copies", "counts"))
    assert B.choose(raw, less, ("copies", "counts"))["words"] == less and B.choose(raw, V2)["off the list"] == []
    # Settings changed by hand: a word that nobody took off the list, and a name too many.
    for hand in ({"words": new.replace("copies=2", "copies=2&bold=0.19:1:agreed")}, {"off the list": ["copies", "counts"]}, {"off the list": ["bold", "copies", "counts", "pull"]}):
        with pytest.raises(SystemExit, match="not the words that were taken off NOT_IN_AN_EXAM"):
            B.closed({**out, **hand})


@pytest.mark.parametrize("words", [SAFER, SAFER.replace("calls=off&bluffs=off", "bluffs=agree"), SAFER.replace("&lent=1", ""), SAFER.replace("&lent=1", "").replace("calls=off&bluffs=off", "bluffs=agree"),
                                   SAFER.replace("pays=0.19&credit=60", "pays=0.12&credit=30") + "&sure=0.99", SAFER.replace("&pull=1:1:0.03", ""),
                                   SAFER + "&rise=0.02", SAFER + "&sizes=agree&rise=0.02", SAFER.replace("calls=off", "calls=agree") + "&sizes=agree&rise=0.03"])
def test_every_choice_that_is_likely_can_be_made(raw, words):
    """Each word that stands on the list by its name, the others without: `calls`, `bluffs` and `agree` stand on none. The engine that this checkout holds knows every one of them."""
    need = B.off_the_list(words)
    assert need == {x.split("=")[0] for x in words.split("&")} & B.kept_out() and {"copies", "counts"} <= need and not need & {"calls", "bluffs", "agree", "pays", "credit"}
    out = B.choose(raw, words, sorted(need))
    assert B.closed(out).startswith("closed") and words in B.bots(out)["both"] and words not in B.bots(out)["rival"]
    for one in need:
        with pytest.raises(SystemExit, match=f"^{one}: these words"):
            B.choose(raw, words, sorted(need - {one}))
    from tools.exam import make_config
    assert {x.split("=")[0] for x in words.split("&")} - {"pays", "credit"} <= set(make_config.engine_words())


def test_the_launch_asks_for_the_engine_that_was_tried(cfg, monkeypatch):
    monkeypatch.setenv("ENGINE", K.git("rev-parse", "HEAD:engine"))
    assert B.closed(cfg) == f"closed: `{V2}`, judging seeds from 1320481"
    monkeypatch.setenv("ENGINE", "0" * 40)
    with pytest.raises(SystemExit, match="try the job once more"):
        B.closed(cfg)


# --- who sits where -----------------------------------------------------------------------------------

def test_todays_best_is_the_frozen_one_word_for_word(cfg, monkeypatch):
    monkeypatch.setenv("W", "/w")
    text = open(os.path.join(AT, "../thinker/FROZEN_FIVE.md"), encoding="utf-8").read()
    name = next(x for x in re.findall(r"both:council:\S+", text) if "|over:" in x).strip("`")
    at, mend = os.path.expanduser("~/bots/five/strategy.bps"), os.path.expanduser("~/bots/five/big.patch")
    name = name.replace("FILE", at).replace("TABLES", "/w/cards/k200").replace("DIR", "/w/cards/k200").replace("MEND", mend).replace("PATCH", mend)
    who = B.bots(cfg)
    assert who["rival"] == name
    assert who["both"] == name.replace("pays=0.06&credit=7.5", V2) and who["more"] == f"apart:{who['both']} than {name}"
    f = cfg["files"]
    assert f["five"]["sha256"] in text and f["patch"]["sha256"] in text


def test_the_parts_and_what_the_engine_gets(cfg, raw):
    all_ = K.parts(raw)
    assert len({p["place"] for p in all_.values()}) <= 40 and max(p["place"] for p in all_.values()) < 40       # 1,320,481 to 1,320,520
    for name, p in all_.items():
        said = K.command(cfg, p, 0, 4, cfg["judging"], "forks", 2)
        said = dict(zip(said[1::2], said[2::2]))
        assert int(said["--seed"]) == 1320481 + p["place"] and int(said["--players"]) == (1317857 if name == "tiny" else 1316737 + p["test"])
        looks = {k: str(v) for k, v in raw["whole_from"].items()}
        assert said.get("--whole-from") == (None if p["kind"] == "check" else looks.get(p["table"], looks["elsewhere"]))        # each weak table looks as often as the plan says
        assert said["--pairs"] == {"weak": "50", "check": "100", "attack": "100", "long": "100"}.get(p["kind"], "300")     # how often a move that differs is played on
        assert ("--rivers" in said) == (p["kind"] in ("weak", "strong", "direct")) and said["--hands"] == ("20" if p["kind"] == "attack" else "300")
    lone = K.command(cfg, all_["alone-small-1"], 0, 4, cfg["judging"], "forks", 2)
    assert "apart:" not in " ".join(lone) and any(x.startswith("lone:blueprint:") for x in lone)
    # Nobody plays the folk's sealed people, and no other exam has judged on this one's.
    seeds = json.load(open(os.path.join(ROOT, "docs/research/seeds.json"), encoding="utf-8"))
    assert "1320481" in json.dumps(seeds) and not set(range(1317861, 1317881)) & {cfg["judging"]["people"], cfg["practice"]["people"], *cfg["judging"]["players"], *cfg["practice"]["players"]}
    assert set(cfg["judging"]["players"]).isdisjoint(cfg["practice"]["players"]) and not any(str(x) in open(f, encoding="utf-8").read() for x in cfg["judging"]["players"] for f in
                                                                                         [os.path.join(AT, "../thinker/kit", s) for s in os.listdir(os.path.join(AT, "../thinker/kit")) if s.startswith("settings")])


def sessions_of(raw, work):
    seen, all_ = {}, B.parts(raw)
    for name, share in work:
        a, b = (0, all_[name]["sessions"] - 1) if share == "1/1" else map(int, share.split("-"))
        seen.setdefault(name, []).extend(range(a, b + 1))
    return {name: sorted(x) for name, x in seen.items()}


@pytest.mark.parametrize("n", [1, 2, 7, 16, 17, 18, 20, 33])
def test_free_machines_play_every_session_once(raw, n):
    """Dealt out so that all end together. A row that no machine plays would leave the page silent for ever, so none may be missing."""
    stamp = K.made_by(raw)
    dealt, all_ = B.machines(raw, n), B.parts(raw)
    assert sessions_of(raw, [x for _, work in dealt for x in work]) == {name: list(range(p["sessions"])) for name, p in all_.items()}
    hours = [h for h, _ in dealt]
    assert max(hours) - min(hours) < 0.4 and (n < 16 or max(hours) < 4)
    # The dealing alone reckons with slower cores. The settings that the rows are stamped with stay the same.
    assert K.made_by(raw) == stamp
    # Each machine's second share is one neighbour's whole share, backwards.
    if n > 1:
        for i in range(1, n + 1):
            work = B.second(raw, i, n)
            assert sessions_of(raw, work) == sessions_of(raw, dealt[i if i < n else n - 2][1]) and work[0][0] == dealt[i if i < n else n - 2][1][-1][0]


@pytest.mark.parametrize("n", [16, 17, 18, 20])
@pytest.mark.parametrize("b", [None, SAFER])
def test_two_machines_alone_need_the_outside_bot(raw, n, b):
    dealt = B.machines({**raw, "words": V2, "words B": b, "open": []}, n)
    assert [i for i, (_, work) in enumerate(dealt, 1) if "bot" in B.files_for(raw, work)] == [1, 2]
    assert max(h for h, _ in dealt) - min(h for h, _ in dealt) < 0.4


def test_few_machines_need_a_file_that_few_have(raw):
    need = [B.files_for(raw, work) for _, work in B.machines(raw, 18)]
    assert all({"five", "patch"} <= set(x) for x in need)
    assert [sum(f in x for x in need) for f in ("bot", "second", "small", "big-tree")] == [2, 3, 3, 4]
    assert sum(set(x) == {"five", "patch"} for x in need) == 9          # a machine that never had a stranger plays one of these


@pytest.mark.parametrize("n", [16, 17, 18, 20])
def test_one_start_text_for_all_machines(raw, n):
    with pytest.raises(SystemExit, match="isn't closed: "):
        B.start_text(raw, n, "c" * 40)
    chosen = {**raw, "words": V2, "open": []}
    text = B.start_text(chosen, n, "c" * 40)
    assert not re.search(r"\{[A-Z]+\}", text) and f"COMMIT={'c' * 40} MACHINE=NUMBER/{n} BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/exam/braver/free.sh" in text
    assert all(f["sha256"] in text for f in raw["files"].values()) and f"   - {n} of {n} (" in text and "\u2014" not in text


def test_a_second_form_of_a_file_is_refused_at_the_start(raw, tmp_path, monkeypatch, capsys):
    """The bigger stranger has two forms with the same numbers. If one machine sat the big one and another the small one, the reader would refuse the whole night. So one form stands in the settings,
    no other counts as right, and a machine is told so before its first hand."""
    assert raw["files"]["second"]["sha256"].startswith("1bfd3fde") and [f["sha256"][:8] for f in raw["files"].values()] == ["8853ca44", "05a2ae68", "ae30338d", "1bfd3fde", "53f720e7", "5f436fba"]
    assert not any(B.K.small_forms(x) for x in raw["files"])
    monkeypatch.setenv("W", str(tmp_path / "w"))
    files = {}
    for x, f in raw["files"].items():
        at = tmp_path / x
        at.write_bytes(x.encode())
        files[x] = {**f, "at": str(at), "sha256": K.sha256(str(at))}
    cfg = {**raw, "words": V2, "open": [], "files": files}
    for i in range(1, 19):
        B.right_files(cfg, i, 18)
    (tmp_path / "second").write_bytes(b"the big form")
    for i in range(1, 19):
        if "second" not in B.files_for(cfg, B.machines(cfg, 18)[i - 1][1]) + B.files_for(cfg, B.second(cfg, i, 18)):
            B.right_files(cfg, i, 18)
            continue
        with pytest.raises(SystemExit, match="another form of it"):
            B.right_files(cfg, i, 18)
        assert i <= 4
    with pytest.raises(K.Waits, match="another file"):      # and if it came later: no hand either
        K.ready(cfg, "second", "nowhere")
    (tmp_path / "second").unlink()
    capsys.readouterr()
    B.right_files(cfg, 3, 18)
    assert "second isn't at" in capsys.readouterr().out


def test_a_machine_number_from_one_to_n(raw, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    for i in (0, 19, -1):
        with pytest.raises(SystemExit, match="numbered 1 to 18"):
            B.right_files(raw, i, 18)
    monkeypatch.setenv("FETCH", "0.9")
    with pytest.raises(SystemExit, match="no FETCH= here"):
        B.start_text({**raw, "words": V2, "open": []}, 18, "c" * 40)


def test_a_crash_ends_nothing_but_its_own_piece(cfg, tmp_path, monkeypatch, capsys):
    """The outside check, finding 4: a program that died ended the machine's night, and no reason stood there. Now it is named, the others go on, and it is tried once more at the end."""
    monkeypatch.setenv("W", str(tmp_path))
    monkeypatch.setattr(B, "HERE", str(tmp_path / "here"))
    all_, order = B.parts(cfg), []
    os.makedirs(K.rows_at())

    def begin(_, which, bins):
        if which == ["bot-1"]:
            raise K.Waits("the file isn't here")
        with open(os.path.join(K.rows_at(), which[0] + ".json"), "w") as f:
            f.write("{}")
        return [all_[which[0]]]

    def command(_, part, first, count, seeds, program, threads):
        order.append((part["name"], first))
        dies = {("small-1", 4): "kill -9 $$", ("second-1", 0): "[ -e %s ] || { touch %s; echo no room >&2; exit 7; }" % ((tmp_path / "once",) * 2)}.get((part["name"], first), "true")
        return ["bash", "-c", f"{dies}; echo '{{}}'"]
    monkeypatch.setattr(K, "begin", begin)
    monkeypatch.setattr(B, "command", command)
    monkeypatch.setattr(K, "in_pieces", lambda cfg, part, threads, share: [(0, 4), (4, 4), (8, 4)] if share == "1/1" else [(int(share.split("-")[0]), 4)])
    left, died = B.play_all(cfg, [("second-1", "1/1"), ("bot-1", "1/1"), ("small-1", "1/1"), ("learned-1", "1/1")])
    assert (left, died) == (["bot-1"], ["small-1 4-7"])
    assert order == [(p, i) for p in ("second-1", "small-1", "learned-1") for i in (0, 4, 8)] + [("second-1", 0), ("small-1", 4)]
    said = capsys.readouterr().out
    assert "CRASHED: second-1, sessions 0 to 3, exit status 7. no room" in said and said.count("small-1, sessions 4 to 7, killed by signal 9 (too little memory?)") == 2 and "bot-1 WAITS" in said
    got = sorted(x for x in os.listdir(K.rows_at()) if x.endswith(".jsonl"))
    assert got == sorted([f"{p}.{i}-4.jsonl" for p in ("second-1", "small-1", "learned-1") for i in (0, 4, 8) if (p, i) != ("small-1", 4)])
    # Packed whole, and nothing half beside them. An archive is named after its first session, so the piece that came late made another one; reading takes the same rows twice.
    assert sorted(os.listdir(tmp_path / "here/rows")) == ["learned-1.from-0.tar.xz", "second-1.from-0.tar.xz", "second-1.from-4.tar.xz", "small-1.from-0.tar.xz"]


@pytest.mark.skipif(shutil.which("flock") is None, reason="free.sh runs on Linux machines")
@pytest.mark.parametrize("how, code", [("well", 0), ("late", 0), ("never", 0), ("moved", 0), ("well", 3), ("well", 4), ("well", 1)])
def test_pushed_is_said_only_when_the_branch_holds_the_rows(tmp_path, how, code):
    """The outside check, finding 2: a refused push at the very end was announced as done, and the rows would have gone with the container."""
    import subprocess
    J = "docs/research/runs/exam/braver"
    env = {**{k: v for k, v in os.environ.items() if k not in ("PRACTICE", "W", "BIN")}, **{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
    git = lambda at, *x: subprocess.run(["git", "-C", str(at), *x], check=True, capture_output=True, text=True, env=env).stdout.strip()
    there, here, bin_ = tmp_path / "there.git", tmp_path / "here", tmp_path / "bin"
    subprocess.run(["git", "init", "-q", "--bare", str(there)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(here)], check=True)
    (here / J).mkdir(parents=True)
    shutil.copy(os.path.join(ROOT, J, "free.sh"), here / J)
    git(here, "add", "-A")
    git(here, "commit", "-q", "-m", "exam")
    commit = git(here, "rev-parse", "HEAD")
    git(here, "remote", "add", "origin", str(there))
    git(here, "push", "-q", "origin", "main:refs/heads/mine")
    if how == "moved":      # the machine's keeper pushed something from another checkout
        subprocess.run(["git", "clone", "-q", "-b", "mine", str(there), str(tmp_path / "other")], check=True)
        git(tmp_path / "other", "commit", "-q", "--allow-empty", "-m", "A FILE IS MISSING")
        git(tmp_path / "other", "push", "-q")
    elif how != "well":
        (there / "hooks/pre-receive").write_text(f"#!/bin/bash\necho x >> {tmp_path}/tries\n[ $(wc -l < {tmp_path}/tries) -gt {7 if how == 'late' else 10 ** 6} ]\n")
        (there / "hooks/pre-receive").chmod(0o755)
    bin_.mkdir()        # stands in for braver.py: the rows of one part, and how it ended
    (bin_ / "python3").write_text(f"""#!/bin/bash
case $2 in
pack) mkdir -p {J}/rows-practice; echo "$(cat $W/played)" > {J}/rows-practice/bot-1.from-0.tar.xz ;;
machine) echo one > $W/played; echo "small-1 4-7" > $W/crashed.txt; exit {code} ;;
second) echo two > $W/played ;;
esac
""")
    (bin_ / "python3").chmod(0o755)
    w = tmp_path / "w"
    subprocess.run(["bash", f"{J}/free.sh", "run"], cwd=here, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100,
                   env={**env, "PATH": f"{bin_}:{env['PATH']}", "COMMIT": commit, "MACHINE": "3/18", "BRANCH": "mine", "W": str(w), "PRACTICE": "1", "BIN": "x", "AGAIN": "0", "TRIES": "3", "EVERY": "100"})
    steps, subjects = (w / "steps.txt").read_text(), git(there, "log", "--format=%s", "mine").splitlines()
    N = "BRAVER EXAM, PRACTICE, MACHINE 3 OF 18: "
    if how == "never":
        assert "AND PUSHED" not in steps and steps.count("NOT PUSHED for an hour") == 2 and subjects == ["exam"]
        return
    held = git(there, "show", f"mine:{J}/rows-practice/bot-1.from-0.tar.xz")
    if code in (1, 4):
        assert held == "one" and subjects[0] == N + ("DONE BUT FOR WHAT WAITS, see what free.sh look says" if code == 4 else "STOPPED, see what free.sh look says") and "AND PUSHED" not in steps
        return
    assert held == "two" and subjects[0] == N + "ITS SECOND SHARE IS THERE TOO" and "BOTH SHARES ARE DONE AND PUSHED" in steps
    assert N + ("ALL ITS ROWS ARE THERE" if code == 0 else "A PART CRASHED, small-1 4-7") in subjects and ("ITS SHARE IS DONE AND PUSHED" in steps) == (code == 0)
    assert ("A FILE IS MISSING" in subjects) == (how == "moved") and ("didn't go through" in steps) == (how == "late")


def test_a_reader_changed_after_the_rows_says_so(tmp_path, monkeypatch):
    """The rule stands in braver.py and kit.py. A repair after the rows are in may be needed, but the page has to say it (the outside check, finding 5)."""
    import subprocess
    git = lambda *x: subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.com", *x], check=True, capture_output=True, text=True).stdout.strip()
    git("init", "-q")
    for name in ("braver.py", "kit.py"):
        (tmp_path / name).write_text("a\n")
    git("add", "-A")
    git("commit", "-q", "-m", "x")
    monkeypatch.setattr(K, "ROOT", str(tmp_path))
    monkeypatch.setattr(K, "__file__", str(tmp_path / "kit.py"))
    monkeypatch.setattr(B, "HERE", str(tmp_path))
    got = {"bot-1": ([{"commit": git("rev-parse", "HEAD")}], {})}
    assert B.reader_changed(got) == "The reader is the one of that commit, to the letter."
    (tmp_path / "kit.py").write_text("b\n")
    assert "**The reader was changed after the rows were played:** `kit.py`." in B.reader_changed(got)
    assert "couldn't be held against" in B.reader_changed({"bot-1": ([{"commit": "c" * 40}], {})})


@pytest.mark.parametrize("branch, kept", [("older", False), ("rows", True), ("rows-of-another-exam", False), ("new", False)])
def test_a_machines_own_branch_joins_the_exams_commit(tmp_path, branch, kept):
    """20 of 21 machines' branches clash with the exam's commit (the manager's try, 30 December 2026). Such a branch is joined as history alone; one that holds the commit brings its rows along."""
    import subprocess
    J = "docs/research/runs/exam/braver"
    env = {**{k: v for k, v in os.environ.items() if k not in ("PRACTICE", "W")}, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
    git = lambda at, *x: subprocess.run(["git", "-C", str(at), *x], check=True, capture_output=True, text=True, env=env).stdout.strip()
    there, here, away = tmp_path / "there.git", tmp_path / "here", tmp_path / "away"
    subprocess.run(["git", "init", "-q", "--bare", str(there)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(here)], check=True)

    def write(name, text):
        (here / name).parent.mkdir(parents=True, exist_ok=True)
        (here / name).write_text(text)
        git(here, "add", "-A")
        git(here, "commit", "-q", "-m", name)
        return git(here, "rev-parse", "HEAD")
    write("page.md", "first")
    git(here, "checkout", "-q", "-b", "older")
    write("page.md", "the machine's")
    git(here, "checkout", "-q", "main")
    before = write(f"{J}/free.sh", open(os.path.join(ROOT, J, "free.sh"), encoding="utf-8").read())
    git(here, "checkout", "-q", "-b", "rows-of-another-exam")
    write(f"{J}/rows/bot-1.from-0.tar.xz", "old rows")
    git(here, "checkout", "-q", "main")
    commit = write("page.md", "the exam's")
    git(here, "checkout", "-q", "-b", "rows")
    write(f"{J}/rows/bot-1.from-0.tar.xz", "rows")
    git(here, "remote", "add", "origin", str(there))
    git(here, "push", "-q", "origin", "main", "older", "rows", "rows-of-another-exam")
    assert before != commit
    subprocess.run(["git", "clone", "-q", str(there), str(away), "-b", "main"], check=True)
    if branch != "new":
        git(away, "checkout", "-q", branch)       # a container starts on its own branch
    git(away, "checkout", "-q", "--detach", commit)       # so does the start line
    said = subprocess.run(["bash", f"{J}/free.sh", "join"], cwd=away, capture_output=True, text=True, env={**env, "COMMIT": commit, "MACHINE": "3/18", "BRANCH": branch, "W": str(tmp_path / "w")})
    assert said.returncode == 0, said.stdout + said.stderr
    git(away, "merge-base", "--is-ancestor", commit, "HEAD")
    if branch != "new":
        git(away, "merge-base", "--is-ancestor", f"origin/{branch}", "HEAD")
    changed = git(away, "diff", "--name-only", commit, "HEAD")
    assert changed == (f"{J}/rows/bot-1.from-0.tar.xz" if kept else "")
    git(away, "push", "-q", "origin", f"HEAD:refs/heads/{branch}")       # without force


def test_the_rows_of_all_branches_come_together(raw, tmp_path, monkeypatch, capsys):
    """Two machines' branches and one without rows: one archive a part, and what is missing by name."""
    import io
    import subprocess
    import tarfile
    git = lambda at, *x: subprocess.run(["git", "-C", str(at), "-c", "user.name=t", "-c", "user.email=t@example.com", *x], check=True, capture_output=True)
    there, here = tmp_path / "there", tmp_path / "here"
    there.mkdir()
    git(there, "init", "-q", "-b", "main")
    git(there, "commit", "-q", "--allow-empty", "-m", "x")
    rows_, name = there / "docs/exam/rows", "learned-1"
    for branch, first in (("one", 0), ("two", 2), ("empty", None)):
        git(there, "checkout", "-q", "-b", branch, "main")
        if first is None:
            continue
        rows_.mkdir(parents=True)
        with tarfile.open(rows_ / f"{name}.from-{first}.tar.xz", "w:xz") as tar:
            for member, text in ((f"{name}.json", json.dumps({**K.made_by(raw), "commit": "c" * 40})), (f"{name}.{first}-2.jsonl", "".join(json.dumps({"number": first + i, "arms": []}) + "\n" for i in range(2)))):
                info = tarfile.TarInfo(member)
                info.size = len(text)
                tar.addfile(info, io.BytesIO(text.encode()))
        git(there, "add", "docs")
        git(there, "commit", "-q", "-m", "rows")
    git(there, "checkout", "-q", "main")
    git(tmp_path, "clone", "-q", str(there), str(here))
    monkeypatch.setattr(K, "ROOT", str(here))
    monkeypatch.setattr(B, "HERE", str(here / "docs/exam"))
    (here / "docs/exam/rows").mkdir(parents=True)
    (here / "docs/exam/rows/old-1.from-0.tar.xz").write_bytes(b"of an earlier look")
    B.collect(raw, ["one", "two", "empty"])
    said = capsys.readouterr().out
    assert "one: 1 archives" in said and "empty: 0 archives, NO ROWS YET" in said and f'PART="{name}" SHARE=4-149' in said and 'PART="amateur-1" SHARE=0-399' in said
    assert os.listdir(here / "docs/exam/rows") == [f"{name}.from-0.tar.xz"]
    monkeypatch.setattr(K, "HERE", str(here / "docs/exam"))
    assert sorted(K.load()[name][1]) == [0, 1, 2, 3]


def test_the_made_up_figures_of_the_plan_go_through_the_same_rule(raw):
    S = program("sizes")
    cfg = {**raw, "words": V2, "open": []}
    if not cfg.get("noise"):
        pytest.fail("the noise that the sizes stand on isn't in settings.json")
    S.TRIES = 200
    se = S.errors_of(cfg)
    assert float(S.chance(cfg, se, dict.fromkeys(cfg["weak"], 6.0))[0].rstrip("%")) >= 90
    assert int(S.chance(cfg, se, {})[0][:-1]) <= 2
