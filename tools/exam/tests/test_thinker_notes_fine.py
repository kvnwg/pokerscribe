"""The quieter count of what the council's notes lose when small pots are looked at less often (docs/research/runs/exam/thinker/notes_fine.py)."""
import importlib.util
import json
import pathlib
import random

import pytest

HERE = pathlib.Path(__file__).resolve().parents[3] / "docs/research/runs/exam/thinker/notes_fine.py"
spec = importlib.util.spec_from_file_location("notes_fine", HERE)
N = importlib.util.module_from_spec(spec)
spec.loader.exec_module(N)

SEED, LIMIT, HANDS = 1318967, 2000.0, 300


def written(path, sessions):
    """Rows as `forks --detail 1` writes them: a session is a list of bots, a bot {hand: (pot at the flop, before, after)}."""
    with open(path, "w", encoding="utf-8") as f:
        for n, bots in enumerate(sessions):
            each = [[[250.0, 0.0, b + a, 0.0, flop, h] for h, (flop, b, a) in bot.items()] for bot in bots]
            detail = [[[n * HANDS + h, s, 3, 100, 0, x, 0.1, []] for h, (_, b, a) in bot.items() for s, x in ((0, b), (3, a)) if x] for bot in bots]
            arms = [{"odd": 0, "ways": [0.0, sum(b + a for _, b, a in bot.values()), 0.0]} for bot in bots]
            f.write(json.dumps({"number": n, "hands": HANDS, "arms": arms, "each": each}) + "\n" + json.dumps({"number": n, "detail": detail}) + "\n")


def less_often(bot, n):
    """The same hands as the program weighs them with small pots looked at less often."""
    out = {}
    for h, (flop, b, a) in bot.items():
        share = min(1.0, flop / LIMIT) if flop else 1.0
        looked = N.die(SEED, n * HANDS + h) < share
        out[h] = (flop if looked else 0.0, b, a / share if looked else 0.0)
    return out


def made(rng):
    return {h: (rng.choice([0.0, 250.0, 700.0, 2600.0]), rng.gauss(0, 50), 0.0) for h in range(HANDS)}


def session(rng):
    bot = made(rng)
    return {h: (flop, b, rng.gauss(0, 300) if flop else 0.0) for h, (flop, b, _) in bot.items()}


def test_the_die_stays_the_program_s():
    """Three hands of a practice session of 26 December 2026. With this die the council's two real rows came out the same hand for hand, 1,200 hands."""
    assert [round(N.die(SEED, d), 12) for d in (0, 1, 899)] == [0.611330730082, 0.635374813922, 0.555320500438]


def test_notes_that_change_nothing_leave_nothing(tmp_path):
    rng = random.Random(1)
    whole = [[session(rng), session(rng)] for _ in range(6)]
    written(tmp_path / "amateur-0.jsonl", whole)
    written(tmp_path / "amateur-20.jsonl", [[less_often(bot, n) for bot in bots] for n, bots in enumerate(whole)])
    rows, apart, hands = N.table(str(tmp_path), "amateur", SEED, 6, 20, HANDS)
    assert apart == [0, 0] and hands == 6 * HANDS
    assert max(abs(x) for r in rows for x in r) < 1e-9


def test_what_the_notes_change_comes_out_whole(tmp_path):
    """The second bot wins 40 chips more in every hand that is looked at once, so 40 a hand after the weights, whatever the draw."""
    rng = random.Random(2)
    whole = [[session(rng), session(rng)] for _ in range(40)]
    more = [[bots[0], {h: (flop, b + 40, a) for h, (flop, b, a) in bots[1].items()}] for bots in whole]
    written(tmp_path / "amateur-0.jsonl", whole)
    written(tmp_path / "amateur-20.jsonl", [[less_often(bot, n) for bot in bots] for n, bots in enumerate(more)])
    rows, *_ = N.table(str(tmp_path), "amateur", SEED, 40, 20, HANDS)
    assert all(abs(a) < 1e-9 and abs(b - 40) < 1e-6 for a, b in rows)


def test_the_draw_keeps_the_mean():
    rng = random.Random(3)
    bot = {h: (500.0, 0.0, 100.0 + rng.gauss(0, 10)) for h in range(40000)}
    out = N.drawn(bot, SEED, LIMIT)
    assert abs(sum(out.values()) / len(out) - 100) < 4        # one in four counts four times: the error is 0.87


def test_a_broken_row_is_refused(tmp_path):
    rng = random.Random(4)
    for w in (0, 20):
        written(tmp_path / f"amateur-{w}.jsonl", [[session(rng), session(rng)]])
    row, detail = map(json.loads, (tmp_path / "amateur-20.jsonl").read_text().splitlines())

    def read(count, off=0.0, odd=0):
        arms = [{**row["arms"][0], "odd": odd}, {**row["arms"][1], "ways": [0.0, row["arms"][1]["ways"][1] + off, 0.0]}]
        (tmp_path / "amateur-20.jsonl").write_text(json.dumps({**row, "arms": arms}) + "\n" + json.dumps(detail) + "\n")
        return N.table(str(tmp_path), "amateur", SEED, count, 20, HANDS)

    assert len(read(1)[0]) == 1
    with pytest.raises(SystemExit, match="don't add up"):
        read(1, off=500.0)
    with pytest.raises(SystemExit, match="something else"):
        read(1, odd=1)
    with pytest.raises(SystemExit, match="Not read"):
        read(2)


def test_the_rule_asks_for_both_lines():
    assert "**Holds.**" in N.verdict([(0.2, 0.05), (0.3, 0.2), (-0.1, 0.05)])
    assert "**Does not hold.**" in N.verdict([(0.5, 0.05), (0.5, 0.1), (0.4, 0.05)])         # 0.55 together
    assert "**Does not hold.**" in N.verdict([(0.0, 0.05), (0.7, 0.2), (-0.7, 0.05)])        # nothing together, 1.1 at one table


def test_a_council_that_differs_is_not_read(tmp_path, capsys):
    rng = random.Random(5)
    for w in (0, 20):
        written(tmp_path / f"amateur-{w}.jsonl", [[session(rng), session(rng)] for _ in range(2)])
    with pytest.raises(SystemExit, match="draw isn't copied"):
        N.main(str(tmp_path), f"amateur={SEED}", 2, 20)
    assert "±" not in capsys.readouterr().out
