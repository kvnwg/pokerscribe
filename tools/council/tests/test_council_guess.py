"""The reader of `docs/research/runs/council_guess`, on rows made by hand."""
import importlib.util
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/council_guess"
spec = importlib.util.spec_from_file_location("council_guess_read", HERE / "read.py")
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)
spec = importlib.util.spec_from_file_location("council_guess_same", HERE / "same.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

WAYS = ["file", "guess", "truth", "posterior", "posterior+0.2", "council", "council+guess", "council+truth", "truth-open", "council+posterior", "posterior-open", "council+posterior+0.2",
        "posterior+0.2-open", "council+35"]


def session(number, gain, failed=0):
    """One river in 300 hands: the council's guess wins `gain` bb/100 more than today's, which wins 1 over the council alone."""
    values = dict.fromkeys(WAYS, 0.0) | {"council+guess": 300.0, "council+posterior": 300.0 * (1 + gain), "council+posterior+0.2": 300.0, "council+truth": 900.0, "council+35": 270.0}
    river = {"deal": number * 300 + 250, "pot": 100, "values": [values[w] for w in WAYS], "asked": 4, "open": 2, "silent": 0}
    return {"number": number, "hands": 300, "failed": failed, "seconds": 9.0, "ways": WAYS, "rivers": [river], "moods": [10, 9]}


def play(folder, gains, sessions=200, failed=0):
    for kind, gain in zip(G.KINDS, gains):
        rows = [session(3000 + n, gain + (0.5 if n % 2 else -0.5), failed) for n in range(sessions)]
        (folder / f"{kind}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


# With 200 sessions that go up and down by 0.5 a kind's error is 0.035, and the mean's 0.016.
@pytest.mark.parametrize("gains, failed, says", [
    ([0.2, 0.2, 0.1, 0.1, 0.0], 0, "**YES.**"),
    ([0.05, 0.05, 0.03, 0.03, 0.0], 0, "**NO.**"),
    ([0.5, 0.5, 0.5, 0.5, -0.1], 0, "**NO.**"),
    ([0.2, 0.2, 0.1, 0.1, 0.0], 1, "Nothing is concluded"),
])
def test_the_rule(tmp_path, capsys, gains, failed, says):
    play(tmp_path, gains, failed=failed)
    assert G.rule(tmp_path).startswith(says)
    out = capsys.readouterr().out
    assert "| `formula` | 200" in out and f"| Mean of the five | | | {sum(gains) / 5:+.2f} ± 0.02 | -0.10 ± 0.00 | +0.00 ± 0.00 | +2.00 ± 0.00 | +1.00 ± 0.00 |" in out
    assert "35% in place of 20% is behind by 2 errors at the mean of the five (-0.10 ± 0.00)" in out


def test_nothing_is_read_before_it_is_whole(tmp_path, capsys):
    play(tmp_path, [0.2] * 5, sessions=199)
    with pytest.raises(SystemExit, match="formula lacks 1 sessions"):
        G.rule(tmp_path)
    assert "±" not in capsys.readouterr().out
    G.whole(tmp_path)
    G.speed(tmp_path)
    G.when(tmp_path)
    out = capsys.readouterr().out
    assert "gut: 199 of 200 sessions" in out and "does the same at 90.0% of 1990 decisions" in out and "| `folk` | 200 to 300 | 199 | 0.50 | +0.20" in out


def test_two_machines_are_held_against_each_other(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.write_text(json.dumps(session(3000, 0.1)))
    b.write_text(json.dumps(session(3000, 0.1) | {"seconds": 1.0}))
    with pytest.raises(SystemExit) as good:
        S.same(a, b)
    b.write_text(json.dumps(session(3000, 0.2)))
    with pytest.raises(SystemExit) as bad:
        S.same(a, b)
    assert (good.value.code, bad.value.code) == (False, True)
