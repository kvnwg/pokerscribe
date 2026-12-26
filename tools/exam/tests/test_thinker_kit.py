"""The kit for a bot that thinks (docs/research/runs/exam/thinker/kit/kit.py): its rule on made-up rows."""
import copy
import importlib.util
import json
import os
import random

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R

PATH = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "thinker", "kit", "kit.py")
spec = importlib.util.spec_from_file_location("thinker_kit", PATH)
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)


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
    usual = {"strong": 0.0, "weak": 0.0, "alone": 0.0, "fcpa6": 0.0, "wide-t": 0.0, "check-bad": -9.0, "check-strong": 3.0, "check-weak": 8.0}
    for name, part in K.parts(cfg).items():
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
            arms = [council, both, zero] if len(K.names_of(part)) == 3 else [arm(x, loud)]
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


def test_no_judging_without_seeds_and_no_two_parts_on_the_same_cards(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path))
    with pytest.raises(SystemExit, match="no judging seeds yet"):
        K.play(cfg, ["formula-1"])
    all_ = K.parts(cfg)
    seeds = {"deals": 1000, "players": [1, 2]}
    commands = [K.command(cfg, p, 0, 4, seeds, "forks", 4) for p in all_.values()]
    of = lambda c, key: c[c.index(key) + 1]
    assert len({of(c, "--seed") for c in commands}) == len(all_)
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
