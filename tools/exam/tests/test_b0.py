"""B0 at the exam's weak tables: its fast card simulation gives the old one's answers, so it plays the same moves,
and it sits the exam's own tables. These tests need the engine's Python module, like app/tests/test_b0_arena.py."""
import json
import random

import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

from app.poker import equity as E  # noqa: E402
from app.poker import ranges  # noqa: E402
from app.poker.hands import DECK  # noqa: E402
from tools.exam import b0 as B  # noqa: E402
from tools.exam import read as R  # noqa: E402
from tools.exam.tests import made_up as M  # noqa: E402

SEED = 1316606


def test_the_fast_simulation_gives_the_same_answers():
    fast, slow, rng = B.fast_equity(), E._equity_cached.__wrapped__, random.Random(7)
    # Any two cards, B0's two ranges, a narrow one (hands that are often taken), and one with every hand but one ruled out.
    narrow = (("Ah", "Ad"), ("Ah", "Ac"), ("Kh", "Kd"), ("Kh", "Ks"), ("2c", "3c"), ("7h", "8h"), ("Qd", "Qs"), ("9c", "9d"))
    kinds = [None, ranges.make_range("any").combos, ranges.make_range("medium").combos, ranges.top_fraction(0.05), narrow]
    seen = set()
    for i in range(200):
        board = (0, 3, 4, 5)[i % 4]
        cards = rng.sample(DECK, 2 + board)
        opponents, kind = 1 + i // 4 % 5, rng.randrange(len(kinds))
        if kind == 4:
            opponents = min(opponents, 2)
        asked = (tuple(cards[:2]), tuple(cards[2:]), opponents, kinds[kind], 60.0, 60)
        try:
            want = slow(*asked)
        except ValueError as e:
            with pytest.raises(ValueError, match=str(e)):
                fast(*asked)
            continue
        got = fast(*asked)
        assert got == want, asked[:3]
        seen.add((board, min(opponents, 2), kind, got.exact))
    assert len(seen) > 30 and {x[3] for x in seen} == {True, False}
    for wrong in ((("Ah", "Ah"), (), 1, None, 60.0, 60), (("Ah", "Kh"), (), 0, None, 60.0, 60), (("Ah", "Kh"), (), 1, (("Ah", "2c"),), 60.0, 60)):
        for f in (fast, slow):
            with pytest.raises(ValueError):
                f(*wrong)


@pytest.mark.parametrize("table", R.WEAK)
def test_b0_plays_the_same_moves(table):
    fast, slow = (B.shard((table, SEED, 3, 0, 2, 12, slow)) for slow in (False, True))
    assert fast["bb"] == slow["bb"] and fast["decisions"] == slow["decisions"] > 20
    assert fast["illegal"] == slow["illegal"] == 0
    assert E._equity_cached.__module__ == "app.poker.equity"        # the old one is back


def test_it_sits_the_exams_own_tables():
    # The figures engine/crates/exam/tests/play.rs pins for the same seats: `exam play` and this module play one game.
    line = json.loads(pe.exam_play("formula", SEED, ["tag", "lbr-call"], 3, stream=3, hands=30, keep=2))
    assert line["kept"] == KEPT and line["sessions"] == 3 and len(line["minus"]) == 1
    with pytest.raises(ValueError, match="sealed"):
        pe.exam_play("formula", 1316801, ["tag"], 1)
    with pytest.raises(ValueError, match="held out"):
        pe.exam_play("old:wildcards", SEED, ["tag"], 1)


KEPT = [[10.867, -39.833], [-583.4, -689.067]]


def test_it_sits_at_a_table_for_two():
    def play(table, agents, **words):
        return json.loads(pe.exam_play(table, SEED, agents, 3, stream=3, hands=30, keep=3, **words))
    full, two = play("strong:call", ["tag", "tag"]), play("strong:call", ["tag", "tag"], chairs=2)
    assert "chairs" not in full and two["chairs"] == 2 and two["kept"] != full["kept"]
    assert all(line["kept"][0] == line["kept"][1] and line["illegal"] == [0, 0] for line in (full, two))
    # The old rule engine takes the chair too, against a weak one and against a strong one.
    import b0_arena
    for table in ("formula", "strong:tag"):
        b0 = b0_arena.B0Player()
        assert play(table, [b0], chairs=2)["illegal"] == [0] and b0.instructions > 20 and not sum(b0.illegal.values())
    for table, chairs, why in (("strong:nobody", 2, "nobody"), ("formula", 1, "2 to 6"), ("formula", 7, "2 to 6")):
        with pytest.raises(ValueError, match=why):
            play(table, ["tag"], chairs=chairs)


def test_a_whole_run_goes_on_after_a_stop(tmp_path, monkeypatch, capsys):
    cfg = M.config()
    cfg["b0"] = {"sessions": 3}
    monkeypatch.setattr(B, "PIECE", 2)
    B.play(cfg, str(tmp_path), 3, 2)
    names = {R.b0_name("versions", t, k) for t in (1, 2) for k in R.WEAK}
    lines = {n: json.loads((tmp_path / n).read_text()) for n in names}
    assert all(len(x["bb"]) == 3 and x["illegal"] == 0 for x in lines.values())
    # The seeds and the tables' numbers are the exam's: the four strong tables come first.
    assert {(x["seed"], x["stream"], x["table"]) for x in lines.values()} == {
        (1316620 + t, 4 + i, k) for t in (1, 2) for i, k in enumerate(R.WEAK)}
    piece = tmp_path / "b0-pieces" / "exam-b0-versions-1-formula-1316621-4-2-1.json"
    piece.unlink()
    monkeypatch.setattr(B, "shard", None)       # only the missing piece is played, in a process of its own
    B.play(cfg, str(tmp_path), 3, 2)
    assert {n: json.loads((tmp_path / n).read_text())["bb"] for n in names} == {n: x["bb"] for n, x in lines.items()}
    cfg["name"] = "made-up"
    (tmp_path / "exam.json").write_text(json.dumps(cfg))
    assert B.main(["--config", str(tmp_path / "exam.json"), str(tmp_path)]) == 0
    assert "# The exam: made-up" in capsys.readouterr().out
