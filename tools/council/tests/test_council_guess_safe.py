"""The reader of "Safety" in `docs/research/runs/council_guess`, on rows made by hand, and its three old lines against the reader they come from."""
import importlib.util
import json
import re
import tarfile
from pathlib import Path

import pytest

RUNS = Path(__file__).resolve().parents[3] / "docs/research/runs"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    new = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(new)
    return new


S = module("council_guess_safe", RUNS / "council_guess/safe.py")
OLD = module("read_fooled", RUNS / "one_bot/read_fooled.py")


def play(folder, wins, sets=40, spread=0.1, odd=0, who=("trap6", "fcpa6")):
    """What the attacker wins a hand (big blinds) from D shut, D fooled, D with the guess, the council; the last three go up and down together, the guess a little by itself."""
    for name in who:
        for k in range(sets):
            up, own = spread * (1 if k % 2 else -1), 0.02 * (1 if k % 4 < 2 else -1)
            got = [wins[0], wins[1] + up, wins[2] + up + own, wins[3] + up]
            row = {"number": 12 * k, "hands": 25, "seconds": 50.0, "arms": [{"chips": 0, "ways": [0, 0, 2500 * x], "odd": odd} for x in got]}
            (folder / f"{name}-{k}.jsonl").write_text("".join(json.dumps(row | {"number": 12 * k + t}) + "\n" for t in range(6)))


@pytest.mark.parametrize("wins, says", [
    ([-0.10, 0.20, 0.20, 0.30], "passed"),
    ([-0.10, 0.20, 0.30, 0.30], "passed"),
    # The guess gives him 0.7 a hand more: 8 x 0.7 is over 5.
    ([-0.10, 0.20, 0.90, 0.90], "FAILED"),
    # Fooling pays more than it costs, and he takes more than from today's best.
    ([-0.10, 0.20, 0.40, 0.30], "FAILED"),
    # The same, but he takes less than from today's best.
    ([-0.10, 0.20, 0.40, 0.45], "passed"),
])
def test_the_rule(tmp_path, wins, says):
    play(tmp_path, wins)
    assert S.main([str(tmp_path)]) == says


def test_what_is_too_uncertain_stays_open(tmp_path, capsys):
    # The error of S is 8 x 0.16 x 1.645 = 2.1, and S itself 8 x 0.45 = 3.6: between the two answers.
    play(tmp_path, [0.0, 0.45, 0.45, 0.50], spread=1.0)
    assert S.main([str(tmp_path)]) == "still open"
    assert "fooling pays for itself: no, line 3 holds" in capsys.readouterr().out


def test_nothing_is_read_before_it_is_whole(tmp_path, capsys):
    play(tmp_path, [0.0] * 4, sets=39)
    with pytest.raises(SystemExit, match="trap6: 39 of 40 sets, fcpa6: 39 of 40 sets"):
        S.main([str(tmp_path)])
    play(tmp_path, [0.0] * 4, odd=1)
    with pytest.raises(SystemExit, match="odd isn't 0"):
        S.main([str(tmp_path)])
    assert not capsys.readouterr().out


def test_two_machines_archives_are_read_together(tmp_path, capsys):
    loose, packed = tmp_path / "loose", tmp_path / "packed"
    loose.mkdir(), packed.mkdir()
    play(loose, [-0.10, 0.20, 0.25, 0.30])
    S.main([str(loose)])
    alone = capsys.readouterr().out
    for name, half in (("rows-0.tar.gz", range(20)), ("rows-20.tar.gz", range(20, 40))):
        with tarfile.open(packed / name, "w:gz") as t:
            for who in ("trap6", "fcpa6"):
                for k in half:
                    t.add(loose / f"{who}-{k}.jsonl", f"rows/{who}-{k}.jsonl")
    S.main([str(packed)])
    assert capsys.readouterr().out == alone and "W: what the guess gives him more" in alone


@pytest.mark.parametrize("m", [(-0.1, 0.05), (0.2, 0.05), (0.7, 0.05), (0.1, 0.4)])
@pytest.mark.parametrize("s", [(0.2, 0.05), (0.45, 0.05), (0.8, 0.05), (0.5, 0.2)])
def test_the_three_old_lines_are_the_old_readers(m, s):
    passed, failed, *_ = OLD.verdict(m, s)
    assert S.verdict(m, s, (0.0, 0.01))[:2] == (passed, failed)


def test_the_script_plays_the_arms_in_the_readers_order():
    script = (RUNS / "council_guess/safe.sh").read_text()
    arms = re.search(r'--arms "(.*?)" --table', script)[1].split(",")
    assert arms[S.SHUT] == "$D" and arms[S.OLD].startswith("$open:both:council:") and arms[S.NEW].startswith("$open:both:hands=posterior:council:") and arms[S.COUNCIL].startswith("$open:council:")
    d = re.compile(r'"(over:streets=\S+?)@blueprint')
    assert d.search(script)[1] == d.search((RUNS / "council_guess/every.sh").read_text())[1]
