"""The reading: the parts put together, the signs, the words."""
import math
import random

import pytest

from tools.outside_bot import make_config as MC, read as R
from tools.outside_bot.tests import fake_match


def made(monkeypatch, *, edge=0.0, deals=400, part=100, keep=lambda p: True):
    monkeypatch.setenv("FAKE_EDGE", str(edge))
    cfg = {**MC.make(), "deals": deals, "part_deals": part}
    got = {}
    for p in R.parts(cfg):
        if keep(p):
            pair = ["outside:127.0.0.1:1", "ours.bps?read=x"]
            line = fake_match.line({"deals": part, "seed": p["seed"], "first-deal": p["first"], "threads": 1,
                                    "strategies": ",".join(pair if p["seating"] == "ours-alone" else pair[::-1])})
            R.part(line, p["seating"], p["seed"], p["first"], part)
            got[R.name(p)] = line
    return cfg, got


def test_parts_put_together_are_the_whole_match():
    rng = random.Random(1)
    xs = [rng.gauss(3, 50) for _ in range(600)]

    def fig(v):
        m = sum(v) / len(v)
        return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
    got, want = R.pool([fig(xs[i:i + 100]) for i in range(0, 600, 100)], 100), fig(xs)
    assert got == pytest.approx(want, rel=1e-12)


@pytest.mark.parametrize("edge, word", [(20, "ahead"), (-20, "behind")])
def test_both_seatings_are_from_our_side(monkeypatch, edge, word):
    """The stand-in gives the first agent of the pair the edge's sign that makes ours win by ``edge``."""
    cfg, got = made(monkeypatch, edge=edge)
    r = R.reading(cfg, got)
    for f in r["files"].values():
        for row in f["tests"]:
            assert all(row[s]["plain"][0] * edge > 0 for s in R.SEATINGS)
        assert f["word"] == word and all(f["gaps"][k][0] * edge > 0 for k in R.STREETS if k != "no-decision")
    assert R.WORDS[word] in R.text(r)


def test_where_adds_up_to_the_score(monkeypatch):
    cfg, got = made(monkeypatch, edge=5)
    f = R.reading(cfg, got)["files"]["r4"]
    score = R.average([row[s]["plain"] for row in f["tests"] for s in R.SEATINGS])[0]
    assert sum(f["gaps"][p][0] for p in R.POSITIONS) / 6 == pytest.approx(1.2 * score)
    assert sum(f["gaps"][s][0] for s in R.STREETS) == pytest.approx(1.2 * score)


@pytest.mark.parametrize("tests, word", [
    # (figure, error) of the two seatings, in test 1 and test 2; 0.31 is the plan's error.
    ([[(1, .31), (1, .31)], [(1, .31), (1, .31)]], "ahead"),
    ([[(-1, .31), (-1, .31)], [(-1, .31), (-1, .31)]], "behind"),
    ([[(2, .31), (-.1, .31)], [(1, .31), (1, .31)]], "unclear"),        # a seating points the other way
    ([[(1, .31), (1, .31)], [(.5, .31), (.5, .31)]], "unclear"),        # the second test is under 2.5 errors
    ([[(.5, .31), (.6, .31)], [(.5, .31), (.5, .31)]], "level"),
    ([[(.2, .31), (-.3, .31)], [(-.1, .31), (0, .31)]], "level"),
    ([[(1.5, .31), (-1.5, .31)], [(1.5, .31), (-1.5, .31)]], "level"),  # whoever sits alone wins
    ([[(.2, 3), (-.3, 3)], [(-.1, 3), (0, 3)]], "unclear"),             # too few deals to say
])
def test_the_words(tests, word):
    assert R.word(tests) == word


def test_no_word_without_every_deal(monkeypatch):
    cfg, got = made(monkeypatch, edge=20, keep=lambda p: p["file"] == "r4" and (p["test"], p["part"]) != (2, 3))
    r = R.reading(cfg, got)
    assert r["files"]["r4"]["word"] is None and r["files"]["r-plus"]["word"] is None and r["compared"]["gap"] is None
    text = R.text(r)
    assert text.count("NOT FINISHED") == 2 and "only 300 deals" in text and "not yet" in text
    assert R.text(R.reading(cfg, {})).count("NOT FINISHED") == 2


def test_answers_that_could_not_be_used(monkeypatch):
    cfg, got = made(monkeypatch, edge=20)
    one = next(iter(got.values()))
    one["other_seats"][0]["bad_answers"] = 1        # 1 in 16,000 decisions
    assert "NOT READ" in R.text(R.reading(cfg, got))
    monkeypatch.setattr(R, "TROUBLE", 1e-3)
    assert "1 bad answers" in R.text(R.reading(cfg, got)) and R.reading(cfg, got)["files"]["r4"]["word"] == "ahead"


def test_the_two_files_are_compared_on_the_same_deals(monkeypatch):
    cfg, got = made(monkeypatch, edge=3)
    gap = R.reading(cfg, got)["compared"]["gap"]
    assert gap == (0, 0)        # the stand-in plays both the same, so nothing is left of the luck


@pytest.mark.parametrize("change", [
    lambda x: x.update(seed=1), lambda x: x.update(deals=99), lambda x: x["strategies"].reverse(),
    lambda x: x.update(lineup=[0, 0, 0, 1, 1, 1]), lambda x: x["report"]["results"][0].update(bb_per_100=float("nan")),
    lambda x: x["by_street"]["1"].pop("river"), lambda x: x["report"]["results"][1].update(se=None)])
def test_a_line_that_is_not_the_part_asked_for(monkeypatch, change):
    cfg, got = made(monkeypatch)
    p = R.parts(cfg)[1]
    line = got[R.name(p)]
    change(line)
    with pytest.raises(ValueError):
        R.part(line, p["seating"], p["seed"], p["first"], 100)
