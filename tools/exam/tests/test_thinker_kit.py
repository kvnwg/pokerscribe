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
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W"):
        monkeypatch.delenv(name, raising=False)
    return K.settings()


def rows(cfg, better, spread=1.2, sessions=40):
    """Rows of every part. ``better``: what search adds at a table (``strong``, ``weak``, a table's or a part's name), in bb/100. The noise is made to be small
    beside the rule, and its mean is exactly 0."""
    cfg = copy.deepcopy(cfg)
    cfg["sessions"] = dict.fromkeys(cfg["sessions"], sessions)
    got, rng = {}, random.Random(1)
    usual = {"cut": 0.5, "strong": 0.0, "weak": 0.0, "alone": 0.0, "fcpa6": 0.0, "wide-t": 0.0, "check-bad": -9.0, "check-strong": 3.0, "check-weak": 8.0}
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
            arms = [council, both, zero, cut] if len(K.names_of(part)) == 4 else [arm(x, loud)]
            out[k] = {"number": k, "hands": part["hands"], "seconds": 1.0, "arms": arms, "each": [[] for _ in arms]}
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
    assert (lim["fcpa6"], lim["wide-t"]) == (R.LIMITS["fcpa6"], R.LIMITS["wide-t"])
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
    for a, much in (("fcpa6", 9.0), ("wide-t", 15.0)):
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
    text = first(fcpa6=[1.0, 2.0], wide_t=[2.0, 4.0])
    assert text[2].startswith("**Nobody has looked") and "let it pass too (fcpa6 +1.00 ± 2.00, wide-t +2.00 ± 4.00" in text[2]
    text = first(fcpa6=[1.0, 2.0], wide_t=[12.5, 4.0])
    assert "no table refused it, but wide-t did" in text[2] and text[4].startswith("- wide-t: he wins +12.50 ± 4.00 more from it") and not text[5].startswith("- fcpa6")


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


def test_fcpa6_plays_the_fixed_files_first_round(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    seeds, all_ = {"deals": 1000, "players": [1, 2]}, K.parts(cfg)
    if not cfg["files"][cfg["his"]]["sha256"]:
        with pytest.raises(SystemExit, match="its sha256 isn't in the settings yet"):
            K.ready(cfg, cfg["his"], "")
    cfg["files"][cfg["his"]]["sha256"] = "0" * 64
    his = {name for name, p in all_.items() if "--his" in K.command(cfg, p, 0, 4, seeds, "forks", 4)}
    assert his == {"fcpa6"} and cfg["his"] in K.needs(cfg, all_["fcpa6"])


def test_no_short_exam(cfg):
    """In short runs luck passes more often than the bell curve says (the review: once in 3,400 at 2,500 hands a table)."""
    assert all(p["sessions"] * p["hands"] >= 50_000 for p in K.parts(cfg).values() if p["kind"] in ("strong", "weak", "alone") and "again" not in p)


def test_no_judging_without_seeds_and_no_two_parts_on_the_same_cards(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    with pytest.raises(SystemExit, match="no judging seeds yet"):
        K.play(cfg, ["formula-1"])
    all_ = K.parts(cfg)
    seeds = {"deals": 1000, "players": [1, 2]}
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
    for n, left_out in ((1, ()), (3, ("attackers",)), (10, ()), (10, ("small", "second")), (25, ("bot",))):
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
        assert len(dealt) == n and max(h for h, _ in dealt) < min(h for h, _ in dealt) + 0.5


def test_a_file_may_come_in_its_small_form_and_no_other(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    at = tmp_path / "strategy.bps"
    cfg["files"]["small"].update(at=str(at), cards="none")
    for text, right in ((b"the small form", True), (b"something else", False)):
        at.write_bytes(text)
        cfg["files"]["small"]["small forms"] = [K.hashlib.sha256(b"the small form").hexdigest()]
        if right:
            K.ready(cfg, "small", "")
        else:
            with pytest.raises(SystemExit, match="another file"):
                K.ready(cfg, "small", "")


def test_the_attackers_play_the_exams_own_deals(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    assert A.rows_of(cfg) == (list(A.ROWS) if cfg["files"][cfg["his"]]["sha256"] else ["repeat-wide-t", "wide-t-cut"])
    cfg["files"][cfg["his"]]["sha256"] = "0" * 64
    assert A.rows_of(cfg) == list(A.ROWS)
    commands = {name: A.command(cfg, name, 7, 9, "search", 4, "out") for name in A.ROWS}
    of = lambda name, key: commands[name][commands[name].index(key) + 1]
    for name, (who, against, seed, deals, _) in A.ROWS.items():
        assert of(name, "--settings") == who and int(of(name, "--seed")) == seed and ("--play" in commands[name]) == (who == "fcpa6")
        assert of(name, "--against").startswith("cut:0.1:blueprint:" if against == "cut" else "blueprint:")
        assert (of(name, "--first-deal"), of(name, "--deals")) == ("7", "9")
        if name in A.AGAIN:
            then = A.stored([A.AGAIN[name]])
            assert then[0] == seed and len(then[1]) >= deals
        else:
            assert deals == R.DEALS[who], "the exam's own size"
            assert A.stored(A.FIXED[who])[0] == seed and len(A.stored(A.FIXED[who])[1]) == deals, "the fixed file sat on the same deals"


def test_the_attackers_are_read_whole_and_against_the_fixed_file(cfg, tmp_path):
    then = A.stored([A.AGAIN["repeat-wide-t"]])[1]
    assert A.others("repeat-wide-t", then[:80]) == 0 and A.others("repeat-wide-t", [then[0] + 1e-9] + then[1:80]) == 1
    made = {}
    for name, more in (("fcpa6-file", 2.0), ("fcpa6-cut", 30.0), ("wide-t-cut", 3.0)):
        made[name] = [x + more + 400 * (-1) ** k for k, x in enumerate(A.stored(A.FIXED[A.ROWS[name][0]])[1])]
        (tmp_path / (name + ".json")).write_text(json.dumps(made[name]))
    page = lambda: A.pack(cfg, str(tmp_path), str(tmp_path / "rows.tar.xz")) or A.read(cfg, str(tmp_path / "rows.tar.xz"))
    text = page()
    assert "- fcpa6 refuses `cut`: +30.00 ± 1.26" in text and "- wide-t lets pass `cut`: +3.00 ± 2.70" in text and "- fcpa6 lets pass today's best without search: +2.00 ± 1.26" in text
    settings = json.loads(text.split("For settings.json: ")[1])
    assert set(settings["cut and the attackers"]) == {"fcpa6", "wide-t"} and set(settings["known"]) == {"fcpa6"}
    (tmp_path / "fcpa6-cut.json").write_text(json.dumps(made["fcpa6-cut"][:-1]))
    text = page()
    assert "not whole, not read" in text and "- fcpa6 refuses" not in text
