"""The reader of "Every street" in `docs/research/runs/council_guess`, on rows made by hand."""
import gzip
import importlib.util
import json
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/council_guess"
spec = importlib.util.spec_from_file_location("council_guess_every", HERE / "every.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)

SIZE = 50


@pytest.fixture
def sized(monkeypatch):
    monkeypatch.setattr(E, "SIZE", dict.fromkeys(E.SIZE, SIZE))
    monkeypatch.setattr(E, "STRANGERS", SIZE)


def session(number, gain, odd=0, river=0):
    """The guess adds `gain`, up and down by a half: a quarter of it on the flop and the rest on the turn. What stands at the river counts only among the strangers."""
    gain += 0.5 if number % 2 else -0.5
    arm = {"chips": 0, "ways": [0, 300 * gain, 300 * gain], "noise": [0, 1, 1], "streets": [0, 75 * gain, 225 * gain, 300 * river], "decisions": 300, "forks": 30, "odd": odd, "thinking": 60.0, "pricing": 30.0}
    return {"number": number, "hands": 300, "seconds": 100.0, "file": 0, "arms": [arm], "each": []}


def play(folder, gains, sessions=SIZE, odd=0, river=0):
    for kind, gain in zip([*E.SIZE, "strangers"], gains):
        with gzip.open(folder / f"{kind}-3200.jsonl.gz", "wt") as f:
            f.writelines(json.dumps(session(3200 + n, gain, odd, river)) + "\n" for n in range(sessions))


# With 50 sessions that go up and down by 0.5 a table's error is 0.07, and the mean's 0.03.
@pytest.mark.parametrize("gains, says", [
    ([0.2, 0.2, 0.1, 0.1, 0.0, 0.0], "**YES.**"),
    ([0.12, 0.1, 0.05, 0.05, 0.0, 0.0], "**NO, but the last card stays.**"),
    ([0.5, 0.5, 0.5, 0.5, -0.2, 0.0], "**NO, but the last card stays.**"),
    ([0.5, 0.5, 0.5, 0.5, 0.5, -0.2], "**NO, but the last card stays.**"),
])
def test_the_rule(tmp_path, capsys, sized, gains, says):
    play(tmp_path, gains)
    assert E.rule(tmp_path) == says
    out = capsys.readouterr().out
    assert f"| `formula` | 15,000 | {gains[0]:+.2f} ± 0.07 | {gains[0] / 4:+.2f} ± 0.02 | {gains[0] * 0.75:+.2f} ± 0.05 | the first question |" in out
    assert f"| Mean of the five weak kinds | | {sum(gains[:5]) / 5:+.2f} ± 0.03 |" in out


def test_the_last_card_goes_too_if_it_costs_among_strangers(tmp_path, capsys, sized):
    play(tmp_path, [0.0] * 6, river=-0.1)
    assert E.rule(tmp_path) == "**NO.**"
    assert "3. The strangers' river alone: -0.10 ± 0.00, behind by 2 errors." in capsys.readouterr().out


def test_nothing_is_read_before_it_is_whole(tmp_path, capsys, sized):
    play(tmp_path, [0.2] * 6, sessions=SIZE - 1)
    with pytest.raises(SystemExit, match="formula lacks 1 sessions.*strangers lacks 1 sessions"):
        E.rule(tmp_path)
    E.whole(tmp_path)
    E.speed(tmp_path)
    out = capsys.readouterr().out
    assert "±" not in out and "gut: 49 sessions there, 1 of 50 missing, odd 0" in out and "| `gut` | 49 | 0.33 | 0.20 | 0.51 | 0.05 |" in out


def test_the_river_counts_only_among_the_strangers():
    rows = [session(3201, 0.5)]
    rows[0]["arms"][0]["streets"][3] = 600
    assert E.worth(rows, *E.judged("gut")) == [1.0] and E.worth(rows, *E.judged("strangers")) == [3.0]


def test_nothing_is_read_without_a_size_or_with_an_odd_hand(tmp_path, monkeypatch):
    play(tmp_path, [0.2] * 6, odd=1)
    monkeypatch.setattr(E, "SIZE", dict.fromkeys(E.SIZE))
    with pytest.raises(SystemExit, match="size isn't written yet"):
        E.rule(tmp_path)
    monkeypatch.setattr(E, "SIZE", dict.fromkeys(E.SIZE, SIZE))
    monkeypatch.setattr(E, "STRANGERS", SIZE)
    with pytest.raises(SystemExit, match="odd isn't 0"):
        E.rule(tmp_path)


def test_a_session_played_twice_has_to_be_the_same(tmp_path, capsys):
    a, b = tmp_path / "gut-3200.jsonl", tmp_path / "gut-3300.jsonl"
    slower = session(3200, 0.1)
    slower["seconds"], slower["arms"][0]["thinking"] = 1.0, 9.0
    a.write_text(json.dumps(session(3200, 0.1)) + "\n")
    b.write_text(json.dumps(slower) + "\n")
    assert len(E.tables(tmp_path)["gut"]) == 1
    with pytest.raises(SystemExit) as good:
        E.same(a, b)
    b.write_text(json.dumps(session(3200, 0.2)) + "\n")
    with pytest.raises(SystemExit) as bad:
        E.same(a, b)
    assert (good.value.code, bad.value.code) == (False, True) and "DIFFERENT" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="session 3200 twice"):
        E.tables(tmp_path)


def test_the_script_plays_the_two_bots_that_differ_in_one_word():
    script = (HERE / "every.sh").read_text()
    new, now = re.search(r'^ARM="more:(.*) than (.*)"$', script, re.M).groups()
    assert now == "both:$COUNCIL|$D" and new == now.replace("both:", "both:hands=posterior:")
    assert "UNTIL=turn; [ \"$PART\" != strangers ] || UNTIL=river" in script
    cards = dict(re.findall(r"^  ([a-z]+)\) TABLE=.*? PLAYERS=\d+ CARDS=(\d+)", script, re.M))
    assert cards == {"formula": "1319888", "amateur": "1319889", "learned": "1319890", "gut": "1319891", "folk": "1319892", "strangers": "1319893"}
    assert all((HERE / f"known/every-{k}.jsonl").exists() for k in E.SIZE)


def test_the_shares_on_the_page_are_the_sessions_that_count():
    page = (HERE / "README.md").read_text()
    table = page[page.index("| Five of | A practice session's figure spreads by |"):].split("\n\n")[0].splitlines()[2:]
    wanted = [*E.SIZE.values(), E.STRANGERS]
    assert len(table) == len(wanted)
    for line, size in zip(table, wanted):
        cells = [x.strip() for x in line.strip("|").split("|")]
        shares = [tuple(map(int, x)) for x in re.findall(r"(\d{4}) to (\d{4})", cells[4])]
        assert int(cells[2]) == size and shares[0][0] == E.FIRST and shares[-1][1] == E.FIRST + size
        assert all(a[1] == b[0] for a, b in zip(shares, shares[1:]))
