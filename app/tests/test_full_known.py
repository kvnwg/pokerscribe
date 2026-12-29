"""The program that reads D, the full thinker held to its file's moves (docs/research/runs/anchored/full/read.py), on made-up rows."""

import datetime
import importlib.util
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("full_known", ROOT / "docs/research/runs/anchored/full/read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)

LATE = datetime.datetime(2026, 12, 26, 11, 0, tzinfo=datetime.timezone.utc)
EARLY = datetime.datetime(2026, 12, 26, 8, 59, tzinfo=datetime.timezone.utc)
HANDS = 20


def lines(first, second, error, apart=0.0, n=100, odd=0):
    """n table numbers: the first arm's mean and error, the second's mean. `apart`: a wobble of the first arm alone, an error of its own."""
    s, own = error * (n - 1) ** 0.5, apart * (n - 1) ** 0.5
    out = []
    for i in range(n):
        up, mine = (s if i % 2 else -s), (own if i // 2 % 2 else -own)

        def arm(x, more, o):
            w = (x + up + more) * HANDS
            return {"ways": [0, w, w], "chips": (x - up) * HANDS, "streets": [0, 0, 0, w], "decisions": 1, "forks": 1, "odd": o}

        out.append(json.dumps({"number": i, "hands": HANDS, "arms": [arm(first, mine, odd if i == 0 else 0), arm(second, 0, 0)]}))
    return out


def folder(path, rows):
    path.mkdir()
    for row, x in rows.items():
        (path / f"{row}-0-{len(x)}.jsonl").write_text("\n".join(x) + "\n")
    return str(path)


FULL = dict(outside=lines(2, 1, 0.35), strangers=lines(1, 0.5, 0.5), formula=lines(0, 0, 0.5), amateur=lines(0, 0, 0.5), learned=lines(0, 0, 0.5))
BAD = {**FULL, "outside": lines(0.1, 0.0, 0.35)}
GOOD_D = dict(outside=lines(3, 1.5, 0.35, 0.2), formula=lines(0, 0, 0.5, 0.2), amateur=lines(0, 0, 0.5, 0.2), learned=lines(0, 0, 0.5, 0.2))


@pytest.mark.parametrize(
    "full, d, who",
    [
        (FULL, GOOD_D, "D goes"),
        (FULL, {**GOOD_D, "outside": lines(2.2, 1.5, 0.35, 0.2)}, "`full` goes"),  # ahead by one error only
        (FULL, {**GOOD_D, "learned": lines(-0.5, 0, 0.5, 0.2)}, "`full` goes"),  # 2 errors behind `full` at a weak table
        (FULL, {**GOOD_D, "outside": lines(0.1, 0, 0.35, 0.2)}, "`full` goes"),
        (BAD, GOOD_D, "D goes"),
        (BAD, {**GOOD_D, "outside": lines(1.07, 0.5, 0.35, 0.2)}, "nobody yet"),  # 2.65 errors: enough for one candidate, not for a second
        (BAD, {**GOOD_D, "outside": lines(0.1, 0, 0.35, 0.2)}, "nobody."),
        (BAD, {**GOOD_D, "outside": lines(2, 2.1, 0.35, 0.2)}, "nobody; C"),
    ],
)
def test_who_goes_to_the_exam(tmp_path, capsys, full, d, who):
    assert read.main(["--full", folder(tmp_path / "full", full), "--d", folder(tmp_path / "d", d)], LATE) == 0
    assert f"\nWHO: {who}" in capsys.readouterr().out


def test_it_opens_nothing_before_the_deciding_test(tmp_path, capsys):
    assert read.main(["--full", "nowhere", "--d", "nowhere"], EARLY) == 2
    assert "NOT YET" in capsys.readouterr().out


def test_the_instrument_comes_first(tmp_path, capsys):
    rows = {**GOOD_D, "outside": lines(3, 1.5, 0.35, 0.2, odd=1)}
    assert read.main(["--full", folder(tmp_path / "full", FULL), "--d", folder(tmp_path / "d", rows)], LATE) == 1
    assert "WHO" not in capsys.readouterr().out


def look(rows, forks):
    """The part d-look: `full` and D, with a line of single forks after each."""
    out = []
    for x in rows:
        r = json.loads(x)
        out += [x, json.dumps({"number": r["number"], "detail": [forks, []]})]
    return out


def test_the_two_engines_must_play_the_same_full(tmp_path, capsys):
    full, d = folder(tmp_path / "full", FULL), folder(tmp_path / "d", GOOD_D)
    forks = [[0, 3, 2, 900, 0, 5.0, 0.2, [[4, 1, -40.0], [3, 1, 45.0]]]]
    same = folder(tmp_path / "same", {"look": look(FULL["outside"][:40], forks)})
    assert read.main(["--full", full, "--d", d, "--look", same], LATE) == 0
    out = capsys.readouterr().out
    assert "40 table numbers, 0 differ" in out and "with a raise the file hardly makes, worth -2.00 ± 0.00" in out
    other = folder(tmp_path / "other", {"look": look(lines(2.1, 1, 0.35)[:40], forks)})
    assert read.main(["--full", full, "--d", d, "--look", other], LATE) == 1
    assert "WHO" not in capsys.readouterr().out


GOOD_D2 = {**GOOD_D, "outside": lines(2.9, 1.5, 0.35, 0.2)}


@pytest.mark.parametrize(
    "d2, said",
    [
        (GOOD_D2, "D2 GOES TO THE EXAM"),
        ({**GOOD_D2, "outside": lines(2.7, 1.5, 0.35, 0.2)}, "D2 GOES TO THE EXAM"),  # 0.25 behind D, a little over one error
        ({**GOOD_D2, "outside": lines(2.5, 1.5, 0.35, 0.2)}, "OUT, point 3"),  # 0.45 behind D, more than 2 errors
        ({**GOOD_D2, "outside": lines(1.1, 0.5, 0.35, 0.2)}, "OUT, point 1"),
        ({**GOOD_D2, "amateur": lines(-0.5, 0, 0.5, 0.2)}, "OUT, point 4"),
        ({**GOOD_D2, "learned": lines(-1.5, 0, 0.5, 0.2)}, "OUT, point 2"),
    ],
)
def test_the_third_try_has_a_rule_of_its_own(tmp_path, capsys, d2, said):
    # D's wobble is taken away, so that the differences have an error that is known.
    d = {r: lines(x, 0, e) for r, (x, e) in dict(outside=(2.95, 0.35), formula=(0, 0.5), amateur=(0, 0.5), learned=(0, 0.5)).items()}
    args = ["--full", folder(tmp_path / "full", FULL), "--d", folder(tmp_path / "d", d), "--d2", folder(tmp_path / "d2", d2)]
    assert read.main(args, LATE) == 0
    out = capsys.readouterr().out
    assert "all three have: D\n" in out and said in out


def test_the_third_try_needs_its_weak_tables(tmp_path, capsys):
    args = ["--full", folder(tmp_path / "full", FULL), "--d", folder(tmp_path / "d", GOOD_D), "--d2", folder(tmp_path / "d2", {"outside": GOOD_D2["outside"]})]
    assert read.main(args, LATE) == 1
    assert "EXAM" not in capsys.readouterr().out.split("D2, THE INSTRUMENT")[1]
