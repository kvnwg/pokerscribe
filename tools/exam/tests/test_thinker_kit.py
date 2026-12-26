"""The kit for a bot that thinks (docs/research/runs/exam/thinker/kit/kit.py): its rule on made-up rows."""
import copy
import importlib.util
import json
import os
import random
import sys

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R

KIT = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "thinker", "kit")


def program(name):
    spec = importlib.util.spec_from_file_location("thinker_" + name, os.path.join(KIT, name + ".py"))
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


K = program("kit")
with pytest.MonkeyPatch.context() as patch:
    patch.setitem(sys.modules, "kit", K)
    A = program("attackers")


@pytest.fixture
def cfg(monkeypatch):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W", "EXAM"):
        monkeypatch.delenv(name, raising=False)
    return {**K.settings(), **dict.fromkeys(K.BESIDE)}        # What others found beside the exam is put in by the tests that ask about it.


def rows(cfg, better, spread=1.2, sessions=40):
    """Rows of every part. ``better``: what search adds at a table (``strong``, ``weak``, a table's or a part's name), in bb/100. The noise is made to be small
    beside the rule, and its mean is exactly 0."""
    cfg = copy.deepcopy(cfg)
    cfg["sessions"] = dict.fromkeys(cfg["sessions"], sessions)
    got, rng, own = {}, random.Random(1), random.Random(2)
    usual = {"rival": 0.0, "still": 0.0, "second more": 0.0, "cut": 0.5, "beside": 25.0, "strong": 0.0, "weak": 0.0, "alone": 0.0, "fcpa6": 0.0, "wide-t": 0.0, "check-bad": -9.0, "check-strong": 3.0, "check-weak": 8.0}
    for name, part in K.parts(cfg).items():
        if "again" in part:
            got[name] = ([K.made_by(cfg)], {k: {**copy.deepcopy(got[part["again"]][1][k]), "seconds": 9.0} for k in range(part["sessions"])})
            continue
        kind = "weak" if part["table"] in cfg["weak"] else part["kind"]
        x = next({**usual, **better}[k] for k in (name, name[:-2], *([part["table"]] if part["kind"] in ("strong", "weak") else []), kind) if k in {**usual, **better})
        noise = [rng.gauss(0, spread) for _ in range(sessions)]
        noise = [n - sum(noise) / sessions for n in noise]
        out = {}
        for k in range(sessions):
            def arm(value, loud=0.0):
                won = part["hands"] * (value + noise[k])
                return {"chips": won + loud, "ways": [0.0, won, won], "odd": 0, "forks": 3, "thinking": 1.0}
            zero = {"chips": 0, "ways": [0, 0, 0], "odd": 0, "forks": 0, "thinking": 0}
            loud = part["hands"] * 5.0 * (-1) ** k
            council = {**zero, "chips": 100.0, "ways": [0, 100.0, 100.0], "forks": 1}
            both = arm(x, loud)
            both = {**both, "chips": both["chips"] + 100.0, "ways": [w + 100.0 for w in both["ways"]]}
            cut = arm({**usual, **better}.get("cut " + kind, usual["cut"]) * (-1 if kind == "alone" else 1))
            cut = {**cut, "ways": [w + 100.0 for w in cut["ways"]]}
            rival = arm({**usual, **better}["rival"] * (-1 if kind == "alone" else 1))
            rival = {**rival, "ways": [w + 100.0 for w in rival["ways"]]} if part["kind"] != "attack" else arm(0.0)
            # ``still``: what the candidate wins without its thinking. ``second more``: what the second candidate wins more than the first, at the weak tables.
            still = arm({**usual, **better}["still"] * (-1 if kind == "alone" else 1))
            apart = own.gauss(0, spread) * part["hands"]        # or a tenth of a chip would be a clear win over it
            still = {**still, "ways": [w + 100.0 + apart for w in still["ways"]]}
            more = ({**usual, **better}["second more"] + own.gauss(0, 0.3)) * part["hands"] if kind in ("weak", "beside") else 0.0
            by_name = {"council": council, "both": both, "same": zero, "cut": cut, "rival": rival, "still": still, "second": {**both, "ways": [w + more for w in both["ways"]]}}
            arms = [by_name.get(name, arm(x, loud)) for name in K.names_of(cfg, part)] if part["kind"] not in ("attack", "check") else [arm(x, loud)] + [rival] * (len(K.names_of(cfg, part)) - 1)
            out[k] = {"number": k, "hands": part["hands"], "seconds": 1.0, "file": -9.0 * part["hands"], "arms": arms, "each": [[] for _ in arms]}
        got[name] = ([K.made_by(cfg)], out)
    return cfg, got


def said(cfg, better, **more):
    cfg, got = rows(cfg, better, **more)
    figs, wrong, _ = K.measured(cfg, got, K.parts(cfg))
    assert not wrong
    return K.verdict(cfg, figs)


def test_the_rule_is_the_exams(cfg):
    assert (K.CLEAR, K.STRANGER, K.Z95, K.ATTACK) == (R.WIN, R.STRANGER, R.Z95, R.LOOKS[-1][1])
    file, lim = R.KINDS["file"], cfg["limits"]
    assert (lim["weak"], lim["strong"], lim["alone"]) == (file["weak"], file["strong"], -file["strong"])
    # fcpa6: half of the exam's limit over the fixed file, but over today's best (the owner's line 5 in PLAN.md).
    assert (lim["fcpa6"], lim["wide-t"]) == (R.LIMITS["fcpa6"] / 2, R.LIMITS["wide-t"])
    assert tuple(cfg["weak"]) == R.WEAK and len(cfg["full strangers"]) >= R.FULL_STRANGERS
    with open(MC.TODAYS_COUNCIL, encoding="utf-8") as f:
        assert cfg["council"] == json.load(f)["options"]
    assert cfg["cards"]["k200"]["sha256"] == MC.K200
    with open(MC.SECOND, encoding="utf-8") as f:
        second = json.load(f)
    assert cfg["cards"]["k200-second"]["sha256"] == second["cards"]
    assert MC.kept()["stranger"]["cards"] == cfg["cards"]["k10"]["sha256"] and MC.kept()["stranger"]["sha256"] == cfg["files"]["small"]["sha256"]


def test_who_passes(cfg):
    assert said(cfg, {})[0] == "don't adopt"
    assert said(cfg, {"strong": 2.0})[0].startswith("passes")
    assert said(cfg, {"weak": 2.0})[0].startswith("passes")
    assert said(cfg, {"strong": -2.0, "weak": 5.0})[0] == "don't adopt"
    one_kind = said(cfg, {"strong": 2.0, "learned": -3.0})
    assert one_kind[0] == "don't adopt" and any(w.startswith("learned") for w in one_kind[1])
    # Clear in one test only, and clear among copies of the file only.
    assert said(cfg, {"strong": 2.0, **{f"{t}-2": 0.1 for t in cfg["strong"]}})[0] == "don't adopt"
    assert said(cfg, {"copies": 9.0, **{t: -0.1 for t in cfg["strangers"]}})[0] == "don't adopt"


def test_the_other_seating_and_the_attackers_can_only_refuse(cfg):
    assert said(cfg, {"strong": 2.0, "alone": 1.5})[0] == "don't adopt"
    assert said(cfg, {"alone": -5.0, "fcpa6": -5.0, "wide-t": -9.0})[0] == "don't adopt"
    for a, much in (("fcpa6", 5.1), ("wide-t", 15.0)):
        verdict = said(cfg, {"strong": 2.0, a: much})
        assert verdict[0] == "don't adopt" and any(w.startswith(a) for w in verdict[1])


def test_it_says_nothing_if_its_own_check_fails(cfg):
    assert said(cfg, {"strong": 2.0, "check-bad": 0.5})[0] == "the exam says nothing"
    cfg, got = rows(cfg, {"strong": 2.0})
    for r in got["check-weak"][1].values():
        r["arms"][0]["chips"] += 40.0 * r["hands"]
    figs, wrong, _ = K.measured(cfg, got, K.parts(cfg))
    assert not wrong and K.verdict(cfg, figs)[0] == "the exam says nothing"


def test_nothing_is_read_before_all_is_there_and_right(cfg):
    cfg, whole = rows(cfg, {"strong": 2.0})
    assert "passes" in K.page(cfg, whole)

    def broken(change):
        got = copy.deepcopy(whole)
        change(got)
        return K.page(cfg, got)

    for change, word in ((lambda g: g.pop("bot-2"), "0 of 40"), (lambda g: g["bot-2"][1].pop(7), "39 of 40"),
                         (lambda g: g["bot-2"][1][7]["arms"][1].update(odd=1), "something else"),
                         (lambda g: g["bot-2"][1][7]["arms"][2].update(chips=0.01), "second name"),
                         (lambda g: g["bot-2"][0][0].update(engine="another"), "different settings or engines")):
        text = broken(change)
        assert "No verdict" in text and word in text and "±" not in text


def test_the_first_lines_say_whether_anybody_looked_for_holes(cfg):
    whole, got = rows(cfg, {"strong": 2.0})
    text = K.page(whole, got).split("\n")
    assert text[2].startswith("**Nobody has looked for hidden holes in this bot.**") and "won clearly against strong players and weaker players" in text[2]
    whole, got = rows(cfg, {"strong": 2.0, "cut weak": -4.0})
    text = K.page(whole, got).split("\n")
    assert "can't play against a bot that thinks" in text[2] and "refused it" in text[2] and text[4].startswith("- formula: -4.00")
    assert "passes" in text[0], "what becomes of `cut` says something about the exam, not about the bot"


def test_the_first_lines_say_what_the_attackers_made_of_the_file_with_holes(cfg):
    whole, _ = rows(cfg, {"strong": 2.0})

    def first(**asked):
        whole["cut and the attackers"] = {a.replace("_", "-"): f for a, f in asked.items()} or None
        return K.page(whole, rows(whole, {"strong": 2.0})[1]).split("\n")

    assert "Not both attackers have been asked" in first()[2] and "Not both attackers have been asked" in first(wide_t=[1.0, 4.0])[2]
    text = first(fcpa6=[0.5, 2.0], wide_t=[2.0, 4.0])
    assert text[2].startswith("**Nobody has looked") and "let it pass too (fcpa6 wins +0.50 ± 2.00 more than from today's best, wide-t wins +2.00 ± 4.00 more than from the fixed file)." in text[2]
    # What was found on 26 December.
    text = first(fcpa6=K.settings()["cut and the attackers"]["fcpa6"], wide_t=K.settings()["cut and the attackers"]["wide-t"])
    assert "no table refused it, but fcpa6 did" in text[2] and text[4].startswith("- fcpa6: he wins +4.68 ± 0.77 more from it than from today's best, the limit is 5")
    # Over his limit only because the figure is rough: he has found nothing.
    assert first(fcpa6=[1.3, 2.4], wide_t=[2.0, 4.0])[2].startswith("**Nobody has looked")
    text = first(fcpa6=[0.5, 2.0], wide_t=[12.5, 4.0])
    assert "no table refused it, but wide-t did" in text[2] and text[4].startswith("- wide-t: he wins +12.50 ± 4.00 more from it") and not text[5].startswith("- fcpa6")


def test_what_comes_in_later_stands_on_the_page_and_mixes_no_rows(cfg):
    whole, got = rows(cfg, {"strong": 2.0})
    text = K.page(whole, got)
    assert "Not played yet: somebody who knows this bot and fools the council's notes" in text
    whole.update({"somebody who fools the notes": {"holds": True, "said": "he wins nothing."}, "hole finder": {"holds": True, "said": "he wins 20 less than from its file."}})
    later = K.page(whole, got).split("\n")
    assert later[0].endswith("passes: adopted on the owner's word") and "Not played yet" not in later[4] and "he wins nothing." in later[4]
    assert later[2].startswith("**A perfect opponent has looked for hidden holes in this bot, and by his limit there is none:** he wins 20 less than from its file. The tables of this exam don't see such holes")
    assert "Nobody has looked" not in "\n".join(later)


def test_the_first_line_says_what_still_stands_against_a_bot_that_passes(cfg):
    """The tables and the attackers alone don't adopt anybody: the test against somebody who fools the notes, and a hole that a perfect opponent found, stand in the same line."""
    whole, got = rows(cfg, {"strong": 2.0})
    first = lambda **found: K.page({**whole, **{k.replace("_", " "): v for k, v in found.items()}}, got).split("\n")[0]
    fine, bad = {"holds": True, "said": "fine."}, {"holds": False, "said": "bad."}
    assert "NOT TO BE ADOPTED YET" in first() and "isn't played" in first(), "nobody has tried to fool it"
    assert first(somebody_who_fools_the_notes=fine).endswith("passes: adopted on the owner's word")
    assert "NOT TO BE ADOPTED YET: the test against somebody who fools the council's notes isn't passed" in first(somebody_who_fools_the_notes=bad)
    assert "NOT TO BE ADOPTED YET: the hole finder doesn't clear it" in first(somebody_who_fools_the_notes=fine, hole_finder=bad)
    assert "his limit does NOT clear it:** bad." in K.page({**whole, "hole finder": bad}, got)
    with pytest.raises(SystemExit, match="true or false"):
        first(hole_finder="it found something")
    refused, got = rows(cfg, {})
    assert "don't adopt" in K.page({**refused, "hole finder": bad}, got).split("\n")[0]


def test_a_stranger_counts_only_if_it_sat(cfg):
    for lists in (("strong", "strangers", "full strangers"), ("strong", "strangers")):
        fewer = copy.deepcopy(cfg)
        for x in lists:
            fewer[x] = [name for name in fewer[x] if name not in ("small", "second")]
        assert said(fewer, {"strong": 2.0})[0] == "ready to adopt, strangers missing"


def test_people_who_bet_the_least_stand_beside_the_exam(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    text = {much: K.page(*rows(cfg, {"strong": 2.0, "beside": much})) for much in (25.0, -25.0)}
    line = next(x for x in text[25.0].split("\n") if x.startswith("**People who bet the least"))
    assert "This bot wins +16.33 ± " in line and "today's best -8.67 ± 0.00, the plain file -9.00 ± 0.00" in line and "wins **+25.00 ± " in line
    assert text[25.0].split("\n")[0] == text[-25.0].split("\n")[0], "it decides nothing"
    whole, got = rows(cfg, {"strong": 2.0})
    got["tiny"][1].pop(3)
    assert "passes" in K.page(whole, got) and "not played whole, so not read" in K.page(whole, got), "and nothing waits for it"
    said = K.command(cfg, K.parts(cfg)["tiny"], 0, 4, {"deals": 1000, "players": [1, 2], "people": 3}, "forks", 4)
    of = lambda key: said[said.index(key) + 1]
    assert (of("--table"), of("--players"), of("--ways")) == ("folk:tiny", "3", "own")


def test_the_exam_judges_the_thinking_alone(cfg, tmp_path, monkeypatch):
    """The candidate and today's best have the same file, reading and council. A mend of its own could carry bad thinking through, so the kit refuses it."""
    monkeypatch.setenv("W", str(tmp_path))
    seeds, all_ = {"deals": 1000, "players": [1, 2], "people": 3}, K.parts(cfg)
    of = lambda cfg, name, key: (lambda c: c[c.index(key) + 1])(K.command(cfg, all_[name], 0, 4, seeds, "forks", 4))
    whole, got = rows(cfg, {"strong": 2.0})
    assert list(K.words(cfg)) == ["full", "D", "D2", "C", "C-open"]
    for word in K.words(cfg):
        cfg["candidate"] = word
        for name, part in all_.items():
            arms = dict(zip(K.names_of(cfg, part), of(cfg, name, "--arms").split(",")))
            if "both" in arms:
                council, searcher = arms["both"].removeprefix("both:").split("|")
                assert council.startswith("rest=open:") == (word == "C-open") == ("rest" in cfg["searchers"][word]) and "rest=" not in arms.get("council", "")
                council = council.removeprefix("rest=open:")
                assert council == arms.get("council", council) and searcher == f"over:{cfg['searchers'][word]['search']}@{of(cfg, name, '--plain')}"
                assert council.startswith(of(cfg, name, "--plain").replace("blueprint:", "council:", 1) + "&") and council.endswith(cfg["council"])
                assert ("known=0.01" in searcher, "only=raises" in searcher, "streets=river&" in searcher) == (word != "full", word == "D2", word in ("C", "C-open"))
    for own in ({"searcher": "streets=river", "read": cfg["read"] + "+tiny-bets"}, "D&read=never-all-in", "E", None):
        for x in (cfg, whole):
            x["candidate"] = own
        for ask in (lambda: of(cfg, "copies-1", "--arms"), lambda: K.play({**cfg, "judging": seeds}, ["copies-1"]), lambda: K.page(whole, got)):
            with pytest.raises(SystemExit, match="judges the thinking alone"):
                ask()
    for own in ({"search": "streets=river@blueprint:other?read=nearest"}, {"search": "streets=river", "rest": "now"}):
        cfg["candidate"], cfg["searchers"]["own"] = "own", own
        with pytest.raises(SystemExit, match="judges the thinking alone"):
            of(cfg, "copies-1", "--arms")


def test_one_switch_changes_the_reading_of_both_bots_and_of_nobody_else(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    seeds, all_, plain = {"deals": 1000, "players": [1, 2], "people": 3}, K.parts(cfg), cfg["known"]["read"]
    cfg["read"] = plain
    of = lambda name, key: (lambda c: c[c.index(key) + 1])(K.command(cfg, all_[name], 0, 4, seeds, "forks", 4))
    before = {name: (of(name, "--plain"), of(name, "--arms"), of(name, "--table")) for name in all_}
    whole, got = rows(cfg, {"strong": 2.0})
    assert "read the others' bets" not in K.page(whole, got)
    cfg["read"] = plain + "+tiny-bets"
    for name, (file, arms, table) in before.items():
        mended = lambda x: x.replace(f"read={plain}", f"read={cfg['read']}")
        assert (of(name, "--plain"), of(name, "--arms")) == (mended(file), mended(arms)) and mended(file) != file
        assert of(name, "--table") == table, "the strangers stay as they were"
    whole, got = rows(cfg, {"strong": 2.0})
    assert f"Both bots read the others' bets by `{cfg['read']}`" in K.page(whole, got) and f"was played with `{plain}`" in K.page(whole, got)


def test_every_try_is_named(cfg):
    whole, got = rows(cfg, {"strong": 2.0})
    assert "This bot's first try." in K.page(whole, got)
    whole["tries before"] = ["26 December, refused by amateur"]
    got = {name: ([K.made_by(whole)], x) for name, (_, x) in got.items()}
    assert "This bot's try number 2. Before it: 26 December, refused by amateur." in K.page(whole, got)


def test_what_is_played_twice_comes_out_the_same(cfg):
    whole, got = rows(cfg, {"strong": 2.0})
    assert "again-formula-1" in got and "passes" in K.page(whole, got), "other times are no difference"
    got["again-formula-1"][1][3]["arms"][1]["ways"][1] += 0.01
    text = K.page(whole, got)
    assert "No verdict" in text and "formula-1: 1 of" in text and "different on another machine" in text


def test_fcpa6_plays_the_same_first_round_in_both_halves(cfg, tmp_path, monkeypatch):
    """The plain file's, unless the settings name another file. His limit then stands against the plain file, never against a figure of another first round."""
    monkeypatch.setenv("W", str(tmp_path))
    seeds, all_ = {"deals": 1000, "players": [1, 2], "people": 3}, K.parts(cfg)
    his = lambda: {name for name, p in all_.items() if "--his" in K.command(cfg, p, 0, 4, seeds, "forks", 4)}
    assert cfg["his"] is None and his() == set() and K.needs(cfg, all_["fcpa6"]) == [cfg["file"]]
    assert "fcpa6" not in cfg["known"] and (K.whom(cfg, "fcpa6"), K.whom(cfg, "wide-t")) == ("today's best", "the fixed file")
    cfg["his"] = "small"
    assert his() == {"fcpa6"} and "small" in K.needs(cfg, all_["fcpa6"])


def test_a_practice_tells_its_noise_and_never_its_figure(cfg, monkeypatch, capsys):
    monkeypatch.setenv("PRACTICE", "1")
    monkeypatch.setenv("SMALL", "40")
    whole, got = rows(cfg, {"strong": 2.0, "weak": 7.77})
    part = K.parts(whole)["formula-1"]
    mine = list(got["formula-1"][1].values())
    noise = K.of_sessions(mine, lambda r: r["arms"][1]["ways"][1] - r["arms"][0]["ways"][1]).se * (40 * part["hands"]) ** 0.5 / 100
    assert K.spread(whole, part, mine) == f"  spread {noise:.2f}" and noise > 0.1
    assert K.spread(whole, K.parts(whole)["fcpa6"], list(got["fcpa6"][1].values())) == ""
    monkeypatch.setattr(K, "load", lambda: got)
    K.times(whole)
    said = capsys.readouterr().out
    assert f"spread {noise:.2f}" in said and "7.77" not in said
    monkeypatch.delenv("PRACTICE")
    K.times(whole)
    assert "spread" not in capsys.readouterr().out


def test_no_short_exam(cfg):
    """In short runs luck passes more often than the bell curve says (the review: once in 3,400 at 2,500 hands a table)."""
    for word, mine in K.words(cfg).items():
        parts = [p for p in K.parts(K.chosen(cfg, word)).values() if p["kind"] in ("strong", "weak", "alone") and "again" not in p]
        assert mine["hands"] >= 50_000 and len(parts) == 22
        assert all(p["sessions"] * p["hands"] >= mine["hands"] * (2 if p["table"] == "amateur" else 1) for p in parts)


def test_a_counted_hand_is_played_by_the_named_commits_own_programs(cfg, tmp_path, monkeypatch):
    """No program from somewhere else and no edited engine; the page says from which commit all was played, and rows of two commits are not read together."""
    monkeypatch.setenv("W", str(tmp_path))
    seeds = {"deals": 1000, "players": [1, 2], "people": 3}
    clean = {**K.made_by(cfg), "engine": "abc"}
    monkeypatch.setattr(K, "made_by", lambda cfg: dict(clean))
    monkeypatch.setattr(K, "ready", lambda *x: sys.exit("it would begin"))
    with pytest.raises(SystemExit, match="it would begin"):
        K.play({**cfg, "judging": seeds}, ["formula-1"])
    monkeypatch.setenv("BIN", "/elsewhere")
    with pytest.raises(SystemExit, match="named in README.md"):
        K.play({**cfg, "judging": seeds}, ["formula-1"])
    monkeypatch.delenv("BIN")
    clean["engine"] = "abc+"
    with pytest.raises(SystemExit, match="named in README.md"):
        K.play({**cfg, "judging": seeds}, ["formula-1"])
    whole, got = rows(cfg, {"strong": 2.0})
    for heads, _ in got.values():
        heads[0]["commit"] = "c0ffee"
    assert "Played from commit c0ffee on every machine" in K.page(whole, got) and "passes" in K.page(whole, got)
    got["bot-2"][0][0]["commit"] = "another"
    assert K.page(whole, got).startswith("**No verdict. Nothing is read until this is right:**") and "different settings or engines" in K.page(whole, got)


def test_the_second_exam_is_closed_as_agreed():
    """What stands in settings-D.json is what the manager named, and its seeds are its own."""
    d = K.settings(os.path.join(os.path.dirname(K.__file__), "settings-D.json"))
    assert (d["candidate"], d["rival"], d["second"], d["patch"]) == ("D", "C", "raises=average", None)
    assert d["judging"] == {"deals": 1319791, "players": [1316727, 1316728], "people": 1317857} and max(p["place"] for p in K.parts(d).values()) < 30
    hands = {n: p["sessions"] * p["hands"] for n, p in K.parts(d).items()}
    assert [hands[n] for n in ("copies-1", "formula-2", "amateur-1", "alone-bot-2", "fcpa6", "wide-t")] == [75000, 100200, 200400, 50100, 100000, 80000]
    assert set(d["later"]) == {"against", "tries before", "second's own test"}


def test_a_late_machine_is_dealt_less_and_everything_is_still_played_once(two, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    for n in (15, 16, 17):
        plain = K.machines(two, n)
        monkeypatch.setenv("LATE", f"{n}=0.5 {n - 1}=1")
        monkeypatch.setenv("FETCH", "0")
        out = K.machines(two, n)
        monkeypatch.delenv("LATE")
        monkeypatch.delenv("FETCH")
        seen = {}
        for _, jobs in out:
            for name, share in jobs:
                part = K.parts(two)[name]["sessions"]
                a, b = (0, part - 1) if share == "1/1" else map(int, share.split("-"))
                seen.setdefault(name, []).extend(range(a, b + 1))
        assert {k: sorted(v) for k, v in seen.items()} == {k: list(range(p["sessions"])) for k, p in K.parts(two).items()}
        ends = [h for h, _ in out]
        assert max(ends) - min(ends) < 0.2 and max(ends) < max(h for h, _ in plain) + 0.1, "all end together, and hardly later"
        assert K.begins(n, 0) == [K.SETUP] * n
    for wrong in ("18=0.5", "0=1", "3=-1"):
        monkeypatch.setenv("LATE", wrong)
        with pytest.raises(SystemExit, match="LATE"):
            K.machines(two, 17)


def test_the_commit_stays_the_one_a_machine_began_with(tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    now = K.git("rev-parse", "HEAD")
    assert K.commit() == now
    (tmp_path / "commit").write_text(K.git("rev-parse", "HEAD~40") + "\n")
    assert K.commit() == now, "another engine or kit: it begins anew, and what was begun is refused"


def test_card_tables_can_be_made_before_the_file_comes(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    asked = []
    monkeypatch.setattr(K.subprocess, "run", lambda c, **_: asked.append(c))
    monkeypatch.setattr(K, "sha256", lambda path: cfg["cards"]["k200-second"]["sha256"][os.path.basename(path)])
    os.makedirs(tmp_path / "cards" / "k200-second")
    K.make_cards(cfg, "second", "bins")
    assert len(asked) == 1 and asked[0][-2:] == ["--threads", "4"] and "1317261" in asked[0] and os.path.exists(tmp_path / "cards" / "k200-second" / "right")


def test_no_judging_without_seeds_and_no_two_parts_on_the_same_cards(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    with pytest.raises(SystemExit, match="no judging seeds yet"):
        K.play({**cfg, "judging": None}, ["formula-1"])
    with open(os.path.join(J.ROOT, "docs", "research", "seeds.json"), encoding="utf-8") as f:
        text = f.read()
    # The block is registered, unless this branch is older than the register.
    assert cfg["judging"] == {"deals": 1319621, "players": [1316725, 1316726], "people": 1317857} and max(p["place"] for p in K.parts(cfg).values()) < 30
    assert "exam-thinker-judging" not in text or "1319621" in text
    all_ = K.parts(cfg)
    seeds = {"deals": 1000, "players": [1, 2], "people": 3}
    commands = [K.command(cfg, p, 0, 4, seeds, "forks", 4) for p in all_.values()]
    of = lambda c, key: c[c.index(key) + 1]
    assert len({of(c, "--seed") for c in commands}) == len(all_) - len(cfg["again"]), "only what is played twice sits on the same cards"
    # On judging seeds nobody looks into the weak players' books.
    for name, c in zip(all_, commands):
        if of(c, "--table") in cfg["weak"]:
            assert of(c, "--ways") == "own"
            assert of(c, "--players") == ("2" if name.endswith("-2") else "1")


def test_shares_and_pieces_cover_everything_once():
    for n in (1, 7, 334):
        for of in (1, 2, 3):
            got = [i for k in range(1, of + 1) for first, count in K.pieces(n, 12, f"{k}/{of}") for i in range(first, first + count)]
            assert got == list(range(n))


def test_the_machines_play_every_session_once(cfg):
    for n, left_out in ((1, ()), (3, ("attackers",)), (10, ()), (11, ()), (10, ("small", "second")), (25, ("bot",))):
        dealt = K.machines(cfg, n, left_out)
        want = [name for name, p in K.parts(cfg).items() if not set(K.needs(cfg, p)) & set(left_out) and not ("attackers" in left_out and p["kind"] == "attack")]
        got = {}
        for _, jobs in dealt:
            for name, share in jobs:
                got.setdefault(name, []).extend(i for first, count in K.pieces(K.parts(cfg)[name]["sessions"], 16, share) for i in range(first, first + count))
        assert sorted(got) == sorted(want)
        assert all(sorted(x) == list(range(K.parts(cfg)[name]["sessions"])) for name, x in got.items())
        for name in cfg["again"] if n > 1 else []:
            of = lambda x: {i for i, (_, jobs) in enumerate(dealt) for part, share in jobs if part == x and (share == "1/1" or int(share.split("-")[0]) < cfg["sessions"]["again"])}
            assert not of(name) & of("again-" + name), "on another machine"
        assert all("tiny" not in [name for name, _ in jobs[:-1]] for _, jobs in dealt), "what decides nothing comes last"
        assert len(dealt) == n and max(h for h, _ in dealt) < min(h for h, _ in dealt) + 0.5


def test_a_file_may_come_in_its_small_form_and_no_other(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    at = tmp_path / "strategy.bps"
    cfg["files"]["small"].update(at=str(at), cards="none")
    form = K.hashlib.sha256(b"the small form").hexdigest()
    # What stands in the kit: the smaller stranger sits in his full file, the bigger one's small form came on 26 December, 20:01 UTC, before any row of his parts.
    assert K.small_forms("small") == [] and K.small_forms("second") == ["1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64"]
    fixed = K.made_by(cfg)
    at.write_bytes(b"the small form")
    with pytest.raises(K.Waits, match="another file"):
        K.ready(cfg, "small", "")
    monkeypatch.setattr(K, "small_forms", lambda name: [form] if name == "small" else [])
    assert K.ready(cfg, "small", "") == form and K.made_by(cfg) == fixed, "it isn't one of the settings that the first hand fixes"
    at.write_bytes(b"something else")
    with pytest.raises(K.Waits, match="another file"):
        K.ready(cfg, "small", "")
    # Every row says which file it was played with. Two forms of one file are never read together, nor one that nobody named.
    whole, got = rows(cfg, {"strong": 2.0})
    his = [n for n, p in K.parts(whole).items() if p["table"] == "small"]
    for n in his:
        got[n][0][0]["files"] = {"big-tree": cfg["files"]["big-tree"]["sha256"], "small": form}
    text = K.page(whole, got)
    assert "passes" in text and f"`small` ({form[:8]}...) sat in the small form" in text
    got[his[0]][0][0]["files"]["small"] = cfg["files"]["small"]["sha256"]
    assert "only one file of its own may have played" in K.page(whole, got)
    for n in his:
        got[n][0][0]["files"]["small"] = "f" * 64
    assert "only one file of its own may have played" in K.page(whole, got)
    for n in his:
        got[n][0][0]["files"]["small"] = cfg["files"]["small"]["sha256"]
    assert "passes" in K.page(whole, got) and "small form" not in K.page(whole, got)


def test_the_first_page_can_say_no_and_never_yes(cfg):
    """Before our own two strangers have played: written down in the kit's README before the first judging hand."""
    def pages(better, spread=1.2, change=None):
        whole, got = rows(cfg, better, spread=spread)
        change and change(got)
        few = {n: x for n, x in got.items() if K.parts(whole)[n]["table"] not in K.OURS}
        assert K.page(whole, few).startswith("**No verdict"), "the verdict waits for every row"
        assert "have played" in K.page(whole, got, True).split("\n")[0], "with every row there is only the last page"
        text = K.page(whole, few, True)
        assert "small" not in text.split("bb/100 that search adds")[-1] and "second (" not in text
        return text, K.page(whole, got)
    first = lambda *x, **y: (lambda t: (t.split("\n")[0], t.split("\n")[4]))(pages(*x, **y)[0])
    late = {"small": 2.0, "second": 2.0}
    for better, spread, word in (({"strong": 2.0}, 1.2, "ready to adopt, strangers missing"), ({}, 1.2, "still open"), ({"strong": 2.0, "amateur": -5.0}, 1.2, "failed for good"),
                                 ({"strong": 2.0, "wide-t": 30.0}, 1.2, "failed for good"), ({"strong": 2.0, "fcpa6": 9.0}, 1.2, "failed for good"),
                                 ({"copies": -4.0, "bot": -4.0, **late}, 1.2, "failed for good"), ({"alone": 4.0, "strong": 2.0}, 1.2, "failed for good"),
                                 ({"copies": -0.7, "bot": -0.7, **late}, 1.2, "still open")):
        top, said = first(better, spread)
        assert top == "# NOT THE LAST WORD: our own two strangers haven't played" and f"): {word}" in said, (better, said)
        assert "passes" not in said and "adopted on" not in said
    # What fails for good by a line that has all its rows is refused by the last page too.
    for better in ({"strong": 2.0, "amateur": -5.0}, {"strong": 2.0, "wide-t": 30.0}, {"strong": 2.0, "fcpa6": 9.0}):
        assert "): don't adopt" in pages(better)[1]
    # And one that is ready without them may still fall with them.
    text, last = pages({"copies": 2.0, "bot": 2.0, "small": -9.0, "second": -9.0})
    assert "): ready to adopt, strangers missing" in text and "): don't adopt" in last
    sick = pages({"strong": 2.0}, change=lambda got: [r["arms"][0].update(chips=9e6) for r in got["check-weak"][1].values()])[0]
    assert "): the exam says nothing" in sick


@pytest.fixture
def two(cfg, monkeypatch):
    """The settings of the exam with a rival, D's, with both switches off, and what came in after the first hand as it was before."""
    monkeypatch.setenv("EXAM", "D")
    return {**K.settings(), **dict.fromkeys(K.BESIDE), "patch": None, "second": None, "against": None, "tries before": [], "second's own test": None}


def test_with_a_rival_both_sit_on_the_same_cards(two, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    seeds = {"deals": 1000, "players": [1, 2], "people": 3}
    assert (two["candidate"], two["rival"], K.settings()["against"], two["judging"]["deals"]) == ("D", "C", "council", 1319791)
    for name, part in K.parts(two).items():
        c = K.command(two, part, 0, 4, seeds, "forks", 4)
        arms = dict(zip(K.names_of(two, part), c[c.index("--arms") + 1].split(",")))
        if part["kind"] == "check":
            assert list(arms) == ["thinker"]
            continue
        assert list(arms) == (["both", "rival"] if part["kind"] == "attack" else ["council", "both", "rival", "same"] + ["cut"] * (part["kind"] != "beside"))
        assert "flop+turn+river" in arms["both"] and "streets=river&" in arms["rival"] and arms["both"].split("|")[0] == arms["rival"].split("|")[0]
        assert arms["both"].split("|")[0] == "both:" + arms.get("council", arms["both"].split("|")[0][5:])
    # Its rows and its settings are its own, and whom it is held against may be written down later.
    assert (K.of_exam("rows"), K.of_exam("settings")) == ("rows-D", "settings-D")
    before = K.made_by(two)
    assert K.made_by({**two, "against": "C", "tries before": ["C"]}) == before != K.made_by({**two, "rival": "D"})


def test_with_a_rival_the_bot_is_held_against_todays_best(two):
    """The win has to be over today's best, whichever of the two that is; the limits hold against the bot without search too, and against the fixed file through it."""
    whole, got = rows(two, {"strong": 2.0, "rival": 1.9})
    with pytest.raises(SystemExit, match="whichever is today's best"):
        K.page(whole, got)
    page = lambda better, against, **x: (lambda c, g: K.page({**c, "against": against}, g))(*rows(two, better, **x))
    line = lambda text: next(x for x in text.split("\n") if x.startswith("# The exam"))
    # 2 better than the bot without search. The rival is 1.9 better too: then it is no clear win over the rival.
    noisy = {"spread": 1.2}
    assert "passes" in line(page({"strong": 2.0, "rival": 0.0}, "council", **noisy)) and "passes" in line(page({"strong": 2.0, "rival": 0.0}, "C", **noisy))
    text = page({"strong": 2.0, "rival": 2.0}, "council", **noisy)
    assert "passes" in line(text) and "Today's best is the bot without search" in text and "wins more than `C`, both tests together. It decides nothing" in text
    text = page({"strong": 2.0, "rival": 2.0}, "C", **noisy)
    assert "): don't adopt" in line(text) and "no clear win" in text and "Today's best is `C`" in text and "wins more than the bot without search" in text
    # Better than the rival and worse than the bot without search: the limits don't creep.
    text = page({"strong": -1.0, "rival": -4.0}, "C", **noisy)
    assert "): don't adopt" in line(text) and "all strong files: -1.00" in text and "against the same bot without search, the limit is -0.75" in text
    text = page({"strong": 2.0, "amateur": -2.5, "rival": -4.0}, "C", **noisy)
    assert "): don't adopt" in line(text) and "amateur: -2.5" in text and "against the same bot without search, the limit is -2" in text
    # The first page, before our own two strangers have played, knows the rival too.
    whole, got = rows(two, {"strong": 2.0, "rival": 0.0})
    few = {n: x for n, x in got.items() if K.parts(whole)[n]["table"] not in K.OURS}
    assert "): ready to adopt, strangers missing" in line(K.page({**whole, "against": "C"}, few, True))


def test_the_patch_sits_in_the_candidate_and_in_nobody_else_until_todays_best_has_it(two, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    seeds, part = {"deals": 1000, "players": [1, 2], "people": 3}, K.parts(two)["formula-1"]
    arms = lambda c, p=part: dict(zip(K.names_of(c, p), (lambda x: x[x.index("--arms") + 1].split(","))(K.command(c, p, 0, 4, seeds, "forks", 4))))
    off = arms(two)
    assert not any("&patch=" in x or "patched:" in x for x in off.values()) and "patch" not in K.needs(two, part)
    on = arms({**two, "patch": "candidate"})
    assert list(on) == ["council", "both", "still", "rival", "same", "cut"] and {k for k in on if "&patch=" in on[k]} == {"both", "still"}
    assert all(on[k] == off[k] for k in ("council", "rival", "same", "cut"))
    # In the council's file and in the one that the search takes the others' hands from: one patch, one line above which it answers.
    one = os.path.expanduser(two["files"]["patch"]["at"]) + "?from=1.6"
    council, searcher = on["both"][len("both:"):].split("|", 1)
    assert f"&patch={one}&kinds=" in council and searcher.split("@")[1].startswith("patched:blueprint:") and searcher.endswith("|" + one)
    assert on["still"] == council and searcher.split("@")[0] == off["both"].split("|")[1].split("@")[0]
    everybody = arms({**two, "patch": "everybody"})
    assert list(everybody) == list(off) and {k for k in everybody if "&patch=" in everybody[k]} == {"council", "both", "rival", "cut"}
    assert "patch" in K.needs({**two, "patch": "candidate"}, part) and "patch" not in K.needs({**two, "patch": "candidate"}, K.parts(two)["check-weak"])
    assert list(arms({**two, "patch": "candidate"}, K.parts(two)["wide-t"])) == ["both", "rival"]
    assert list(arms({**two, "patch": "everybody"}, K.parts(two)["fcpa6"])) == ["both", "rival", "council"]
    with pytest.raises(SystemExit, match='"patch" in the settings'):
        arms({**two, "patch": "yes"})
    # The plain file is the measuring stick and stays as it is.
    x = K.command({**two, "patch": "everybody"}, part, 0, 4, seeds, "forks", 4)
    assert "&patch=" not in x[x.index("--plain") + 1] and "patched:" not in x[x.index("--plain") + 1]


def test_without_a_rival_the_same_settings_give_the_first_exams_page(two, tmp_path, monkeypatch):
    """If C's own page refuses it, C doesn't sit: the bot without search is today's best then, and nothing has to be written down."""
    monkeypatch.setenv("W", str(tmp_path))
    alone = {**two, "rival": None}
    for more in ({}, {"second": "raises=average"}, {"patch": "candidate"}):
        cfg = {**alone, **more}
        assert K.names_of(cfg, K.parts(cfg)["formula-1"]) == ["council", "both", *["second"] * ("second" in more), *["still"] * ("patch" in more), "same", "cut"]
        assert K.names_of(cfg, K.parts(cfg)["wide-t"]) == ["both"]
        text = K.page(*rows(cfg, {"strong": 2.0}))
        assert "passes" in LINE(text) and "`C`" not in text
        assert "don't adopt" in LINE(K.page(*rows(cfg, {"strong": 2.0, "amateur": -4.0})))
    K.command(alone, K.parts(alone)["formula-1"], 0, 4, {"deals": 1000, "players": [1, 2], "people": 3}, "forks", 4)


def test_the_attackers_are_counted_from_todays_best_with_its_patch(two):
    """fcpa6's limit stands against today's best. If that one has the patch, what he wins more from the patch itself is no fault of the thinking. wide-T's stands against the fixed file."""
    cfg = {**two, "against": "council", "patch": "everybody"}
    whole, got = rows(cfg, {"strong": 2.0, "fcpa6": 7.0})
    for name in ("fcpa6", "wide-t"):
        for r in got[name][1].values():
            r["arms"][2]["ways"] = [6.0 * r["hands"]] * 3
    figs = K.measured(whole, got, K.parts(whole))[0]
    assert abs(figs["fcpa6"].mean - 1.0) < 0.5 and abs(figs["wide-t"].mean) < 0.5
    text = K.page(whole, got)
    assert "passes" in LINE(text) and "without the big-raise patch" in text and "Both bots have the big-raise patch" in text
    assert "No bot here has the big-raise patch" in K.page(*rows({**two, "against": "council", "patch": None}, {"strong": 2.0}))
    # The same rows without the patch: there today's best is the plain file for him, and he wins 7 more.
    assert "fcpa6" in "".join(K.verdict({**two, "against": "council"}, K.measured(*(lambda c, g: (c, g, K.parts(c)))(*rows({**two, "against": "council"}, {"strong": 2.0, "fcpa6": 7.0})))[0])[1])


def LINE(text):
    """The page's headline."""
    return next(x for x in text.split("\n") if x.startswith("# The exam"))


def test_bad_thinking_cant_hide_behind_the_patch(two):
    page = lambda better, **more: (lambda c, g: K.page(c, g))(*rows({**two, "against": "council", "patch": "candidate", **more}, better, spread=1.2))
    assert "passes" in LINE(page({"strong": 2.0}))
    # It wins 2, and without its thinking the same bot wins 1.9 of it: the win is the patch's.
    text = page({"strong": 2.0, "still": 1.9})
    assert "): don't adopt" in LINE(text) and "it may be the patch's" in text
    # The thinking loses 2.5 at a weak table, and the patch gives it back.
    text = page({"strong": 5.0, "still": 2.5, "amateur": 0.0})
    assert "): don't adopt" in LINE(text) and "against itself without its thinking" in text
    # Where today's best has the patch too, there is nothing to tell apart.
    assert "passes" in LINE(page({"strong": 2.0}, patch="everybody"))


def test_the_second_candidate_is_asked_about_only_once_the_first_has_passed(two, tmp_path, monkeypatch):
    # As it is in the settings: the gate from the first hand, the patch off. The gate's own test said no on 26 December, after the exam had begun.
    assert (K.settings()["second"], K.settings()["patch"], K.settings()["second's own test"]["holds"]) == ("raises=average", None, False)
    on = {**two, "against": "council", "second": "raises=average"}
    yes, no = ({"holds": x, "said": "Its test, 15:15 UTC."} for x in (True, False))

    def page(better, own=yes, first=False, **more):
        whole, got = rows({**on, **more}, better, spread=1.2)
        got = {n: x for n, x in got.items() if not first or K.parts(whole)[n]["table"] not in K.OURS}
        return K.page({**whole, "second's own test": own}, got, first)
    second = lambda text: next(x for x in text.split("\n") if "The second candidate" in x)
    text = page({"strong": 2.0, "second more": 3.0})
    assert "passes" in LINE(text) and "it passes too, and is the better one" in second(text)
    assert "it doesn't take the first one's place" in second(page({"strong": 2.0, "second more": 0.0}))
    # Its own test first, then the first candidate: whatever else it wins.
    assert "isn't read yet" in second(page({"strong": 2.0, "second more": 3.0}, own=None)) and "says no" in second(page({"strong": 2.0, "second more": 3.0}, own=no))
    text = page({"strong": 0.0, "second more": 9.0})
    assert "don't adopt" in LINE(text) and "the first one hasn't passed" in second(text) and "9.0" not in second(text)
    assert "the last page alone" in second(page({"strong": 2.0, "second more": 3.0}, first=True))
    # A no for it leaves the first one's word as it is, and so does its sitting there.
    plain = page({"strong": 2.0, "second more": -9.0}, own=no)
    assert "passes" in LINE(plain)
    # Its own test may be written down after the first hand; that it sits there may not.
    assert K.made_by({**on, "second's own test": yes}) == K.made_by(on) != K.made_by({**on, "second": None})
    monkeypatch.setenv("W", str(tmp_path))
    seeds = {"deals": 1000, "players": [1, 2], "people": 3}
    for more in ({}, {"patch": "candidate"}):
        c = {**on, **more}
        x = K.command(c, K.parts(c)["formula-1"], 0, 4, seeds, "forks", 4)
        arms = dict(zip(K.names_of(c, K.parts(c)["formula-1"]), x[x.index("--arms") + 1].split(",")))
        assert list(arms)[1:3] == ["both", "second"] and arms["second"] == arms["both"].replace("|over:", "&raises=average|over:")


def test_what_comes_in_after_the_first_hand_is_a_commit_of_its_own_and_the_page_names_it(two, tmp_path, monkeypatch):
    run = lambda *what: K.subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=a", "-c", "user.email=a@b", *what], check=True, capture_output=True, text=True).stdout.strip()
    at = tmp_path / "settings-D.json"
    lines = {"candidate": "D", "against": None, "tries before": [], "second's own test": None, "session": 300}

    def write(**more):
        lines.update({k.replace("_", " "): v for k, v in more.items()})
        at.write_text("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in lines.items()) + "\n}\n")
        return {**two, **lines}
    monkeypatch.setattr(K, "HERE", str(tmp_path))
    monkeypatch.setattr(K, "ROOT", str(tmp_path))
    run("init", "-q")
    cfg = write()
    run("add", "-A")
    run("commit", "-qm", "closed")
    assert K.wrote(cfg) == {}
    cfg = write(against="C")
    with pytest.raises(SystemExit, match="a commit of its own"):
        K.wrote(cfg)
    run("commit", "-qam", "against")
    first = run("rev-parse", "--short", "HEAD")
    said = K.wrote(cfg)
    assert list(said) == ["against"] and said["against"].startswith(f"commit {first}, ") and said["against"].endswith(" UTC")
    cfg = write(**{"second's own test": {"holds": True, "said": "yes"}})
    run("commit", "-qam", "own test")
    assert K.wrote(cfg)["against"] == said["against"] and run("rev-parse", "--short", "HEAD") in K.wrote(cfg)["second's own test"]
    cfg = write(against="council", session=301)
    run("commit", "-qam", "two things")
    with pytest.raises(SystemExit, match="together with something else"):
        K.wrote(cfg)
    monkeypatch.undo()
    monkeypatch.setenv("EXAM", "D")
    whole, got = rows({**two, "against": "C", "second": "raises=average", "second's own test": {"holds": True, "said": "It won there."}}, {"strong": 3.0, "second more": 2.0})
    text = K.page(whole, got, by=said)
    assert f"before this page was read ({said['against']})" in text and "last page of `C`'s own exam alone" in text and "nobody has tried to fool its notes" in text and "said yes: It won there." in text


def test_before_its_settled_who_todays_best_is_the_first_page_is_whole_for_each_case(two):
    whole, got = rows({**two, "second": "raises=average"}, {"strong": 3.0, "weak": 3.0, "alone": -3.0, "rival": 3.0, "second more": 2.0})
    for name in [n for n in got if "small" in n or "second" in n]:
        del got[name]
    text = K.both_cases(whole, got, {})
    other, one = text.split("# CASE: ")[1:]
    assert one.startswith("`C` passes") and other.startswith("`C` hasn't passed") and "The word of this page is the first case's" in text
    assert "still open" in one and "ready to adopt, strangers missing" in other and "NOT THE LAST WORD" in one and "NOT THE LAST WORD" in other
    assert "In this case today's best is `C`." in one and "In this case today's best is the bot without search." in other and "Written into the settings" not in text and text.count("it is read on the last page alone") == 2
    with pytest.raises(SystemExit, match='"against" in the settings'):
        K.page(whole, got)
    # Written down for the first page, it says until when.
    text = K.page({**whole, "against": "council"}, got, True, {"against": "commit abc"})
    assert "On this first page today's best is the bot without search, because `C` hasn't passed its own exam yet (commit abc)" in text and "it alone decides whom that one is held against" in text
    assert "ready to adopt, strangers missing" in text and "Beside the exam, what this bot wins more than `C`" in text


def test_failed_for_good_against_the_bot_without_search_is_final(two):
    """The first page's word while the other thinker hasn't passed: whoever it throws out is thrown out by the whole page too, whoever is today's best by then. Not by itself: a bot far
    behind against the outside bot and good against our own two strangers would pass the last page, so that one looks back at the first."""
    rng, seen = random.Random(5), []
    drawn = [{x: rng.choice([0, 2, -1.5, -3, rng.uniform(-3, 4)]) for x in rng.sample(["strong", "weak", "amateur", "copies", "bot", "alone", "fcpa6", "wide-t", "rival"], 5)} for _ in range(20)]
    # The last one is ahead of the bot without search and far behind the other thinker: refused only if that one passes.
    for more in [*drawn, {"strong": 2.0, "rival": 5.0}]:
        whole, got = rows(two, more, spread=rng.choice([0.3, 1.2]))
        few = {n: x for n, x in got.items() if K.parts(whole)[n]["table"] not in K.OURS}
        first = {case: "failed for good" in K.page({**whole, "against": case}, few, True) for case in ("council", "C")}
        pages = {case: K.page({**whole, "against": case}, got) for case in ("council", "C")}
        last = {case: "passes the tables" in LINE(x) for case, x in pages.items()}
        assert not first["council"] or first["C"] and not any(last.values()), more
        # The first page is read against the bot without search. The last one, against either bot, says that it refused only if it did (the reviewer's find, 26 December 2026, 16:24 UTC).
        assert all(("the first page refused it for good" in x) == first["council"] for x in pages.values()), more
        seen.append((first["council"], first["C"], any(last.values())))
    whole, got = rows({**two, "against": "council"}, {"strong": 2.0, "bot": -1.5})
    text = K.page(whole, got)
    assert "): don't adopt" in LINE(text) and "- the first page refused it for good, and that stays: the outside bot: -1.5" in text
    # Ahead of the bot without search at every table, and behind `C` against the outside bot alone: the first page said "ready", so the last one is about what every row says.
    whole, got = rows({**two, "against": "C"}, {"strong": 6.0, "bot": 2.0, "rival": 3.5, "alone": -3.0, "weak": 4.0})
    few = {n: x for n, x in got.items() if K.parts(whole)[n]["table"] not in K.OURS}
    assert "ready to adopt" in LINE(K.page({**whole, "against": "council"}, few, True)) and "failed for good" in K.page(whole, few, True)
    text = K.page(whole, got)
    assert "refused it for good" not in text and "passes the tables" in LINE(text)
    # Where it did refuse, the last page against `C` says against whom that was.
    whole, got = rows({**two, "against": "C"}, {"strong": 2.0, "bot": -3.0, "rival": 1.0})
    assert "that stays: the outside bot: -3.0" in (text := K.page(whole, got)) and "against the bot without search, today's best then, the limit is -0.75" in text and "don't adopt" in LINE(text)
    assert {x[0] for x in seen} == {True, False} and seen[-1] == (False, True, True)


def test_the_page_of_an_exam_with_two_that_may_be_todays_best_names_them_rightly(two):
    whole, got = rows({**two, "against": "C", "tries before": ["`C`, 26 December"]}, {"strong": 3.0})
    text = K.page(whole, got)
    assert "fcpa6, more than from our file without search" in text and "What is known about the bot without search over the fixed file" in text
    assert "Try number 2 of a bot that thinks. Before it: `C`, 26 December." in text and "than from today's best" not in text


def test_a_part_whose_file_is_missing_waits_and_stops_nobody_else(cfg, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("W", str(tmp_path))
    monkeypatch.setenv("SHARE", "1/1")
    here, played = {"big-tree", "bot", "small"}, []

    def play(cfg, which):
        for f in K.needs(cfg, K.parts(cfg)[which[0]]):
            if f not in here:
                raise K.Waits(f"{f} isn't here")
        played.append((which[0], os.environ["SHARE"]))
    monkeypatch.setattr(K, "play", play)
    jobs = K.machines(cfg, 2)[0][1]
    ours = [x for x in jobs if "second" in x[0]]
    with pytest.raises(SystemExit, match="DONE BUT FOR .*second"):
        K.machine(cfg, 1, 2)
    assert ours and played == [x for x in jobs if x not in ours] and "WAITS" in capsys.readouterr().out
    here.add("second")
    played.clear()
    K.machine(cfg, 1, 2)
    assert played == jobs and "ALL DONE" in capsys.readouterr().out


def test_the_attackers_play_the_exams_own_deals(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    commands = {name: A.command(cfg, name, 7, 9, "search", 4, "out") for name in A.ROWS}
    of = lambda name, key: commands[name][commands[name].index(key) + 1]
    for name, (who, against, seed, deals, _) in A.ROWS.items():
        assert of(name, "--settings") == who and int(of(name, "--seed")) == seed
        assert of(name, "--against").startswith("cut:0.1:blueprint:" if against == "cut" else "blueprint:")
        assert (of(name, "--first-deal"), of(name, "--deals")) == ("7", "9")
        assert ("--play" in commands[name]) == (who == "fcpa6") and (who != "fcpa6" or of(name, "--play") == of("fcpa6-file", "--against")), "the plain file's first round"
        if name in A.AGAIN:
            then = A.stored([A.AGAIN[name]])
            assert then[0] == seed and len(then[1]) >= deals
        else:
            assert deals == R.DEALS[who], "the exam's own size"
    seed, fixed = A.stored(A.FIXED)
    assert (seed, len(fixed)) == A.ROWS["wide-t-cut"][2:4], "the fixed file sat on the same deals"
    assert A.ROWS["fcpa6-cut"][2:] == A.ROWS["fcpa6-file"][2:]


def test_the_attackers_are_read_whole_and_against_the_right_file(cfg, tmp_path):
    then = A.stored([A.AGAIN["repeat-wide-t"]])[1]
    assert A.others("repeat-wide-t", then[:80]) == 0 and A.others("repeat-wide-t", [then[0] + 1e-9] + then[1:80]) == 1
    made = {"fcpa6-file": [50.0 * (k % 7) for k in range(R.DEALS["fcpa6"])]}
    for name, more, over in (("fcpa6-cut", 7.0, made["fcpa6-file"]), ("wide-t-cut", 3.0, A.stored(A.FIXED)[1])):
        made[name] = [x + more + 400 * (-1) ** k for k, x in enumerate(over)]
    for name, deals in made.items():
        (tmp_path / (name + ".json")).write_text(json.dumps(deals))
    page = lambda: A.pack(cfg, str(tmp_path), str(tmp_path / "rows.tar.xz")) or A.read(cfg, str(tmp_path / "rows.tar.xz"))
    text = page()
    assert "| fcpa6 | 100,000 | today's best | +7.00 ± 1.26 | 5 | refuses it |" in text
    assert "| wide-t | 22,000 | the fixed file | +3.00 ± 2.70 | 20 | lets it pass |" in text
    cfg["cut and the attackers"] = json.loads(text.split("For settings.json: ")[1])["cut and the attackers"]
    assert cfg["cut and the attackers"] == {"fcpa6": [7.0, 1.26], "wide-t": [3.0, 2.7]}
    (tmp_path / "fcpa6-file.json").write_text(json.dumps(made["fcpa6-file"][:-1]))
    text = page()
    assert "not whole, not read" in text and "refuses" not in text and "lets it pass" in text


def test_the_attackers_rows_are_not_taken_for_the_exams(cfg):
    """Both lie in kit/rows/."""
    assert os.path.exists(A.OUT) and "attackers" not in " ".join(K.load())


def test_the_strong_and_the_weak_tables_may_have_sizes_of_their_own(cfg):
    raw = json.load(open(os.path.join(KIT, "settings.json"), encoding="utf-8"))
    raw["searchers"][raw["candidate"]]["hands"] = {"strong": 90_000, "weak": 150_000, "alone": 60_000}
    got = K.chosen(raw)
    n = {name: p["sessions"] * p["hands"] for name, p in K.parts(got).items()}
    for t in (1, 2):
        assert {n[f"{x}-{t}"] for x in cfg["strong"]} == {90_000} and {n[f"alone-{x}-{t}"] for x in cfg["strong"]} == {60_000}
        assert (n[f"formula-{t}"], n[f"learned-{t}"], n[f"amateur-{t}"]) == (150_000, 150_000, 300_000)
    assert n["tiny"] == 150_000 and n["wide-t"] == sum(p["sessions"] * p["hands"] for k, p in K.parts(cfg).items() if k == "wide-t")
    assert K.made_by(got) != K.made_by(cfg), "rows of two sizes are never read together"


def test_three_sizes_chosen_apart_give_the_same_chance_as_one():
    """The three kinds of table are played on cards of their own, so their chances multiply. With one size for all that has to be the old figure."""
    z = sizes_program()
    rng = random.Random(4)
    draws = [[rng.gauss(0, 1) for _ in range(18)] for _ in range(4000)]
    for strong, weak, n in ((1, 0, 125_000), (0.5, 0.5, 125_000), (0, 2, 50_000), (2, -0.5, 125_000)):
        h = z.halves(z.MEASURED, strong, weak, n, draws)
        assert abs(z.together(h, h, h) - z.chance(z.MEASURED, strong, weak, n, draws)) < 0.025
    core, got, c = z.apart(z.MEASURED, 1, 0, draws, steps=(50_000, 100_000, 125_000, 150_000))
    assert c >= 0.9 and core < z.hours(z.MEASURED, 125_000) and got["weak"] > got["alone"]
    assert z.apart(z.MEASURED, 0, 0, draws[:200], steps=(50_000, 100_000)) is None, "a bot that is no better never gets a size"


def sizes_program():
    spec = importlib.util.spec_from_file_location("thinker_sizes", os.path.join(KIT, "..", "sizes.py"))
    z = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(z)
    return z


def test_how_often_a_bot_gets_through_of_which_something_is_known():
    """One weak table over its limit is enough to fall, whatever the others say; and what is known for sure gives the same chance as the table of sizes."""
    z = sizes_program()
    rng = random.Random(3)
    draws = [[rng.gauss(0, 1) for _ in range(18)] for _ in range(1000)]
    known = lambda **k: {**{t: (1.0, 0.0) for t in z.TABLES["strong"]}, **{t: (0.0, 0.0) for t in z.TABLES["weak"]}, **k}
    ask = lambda k: z.by_what_is_known(z.MEASURED, k, 125_000, draws, rng)
    assert ask(known()) == z.chance(z.MEASURED, 1, 0, 125_000, draws) > 0.85
    assert ask(known(amateur=(-3.0, 0.0), learned=(6.0, 0.0))) == 0
    assert 0 < ask(known(amateur=(-1.5, 1.0))) < ask(known(amateur=(-1.0, 0.3))) < ask(known())
