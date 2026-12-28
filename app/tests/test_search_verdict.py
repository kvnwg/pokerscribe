"""The program that says what the deciding test of thinking ahead means (docs/research/runs/search_road/programs/verdict.py), on made-up rows."""

import datetime
import importlib.util
import json
import pathlib
import tarfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("verdict", ROOT / "docs/research/runs/search_road/programs/verdict.py")
verdict = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verdict)

LATE = datetime.datetime(2026, 12, 26, 9, 0, 1, tzinfo=datetime.timezone.utc)
EARLY = datetime.datetime(2026, 12, 26, 8, 59, tzinfo=datetime.timezone.utc)
HANDS = 20


def lines(full, river, error, n=100, first=0, odd=0, chips=0.0):
    """n table numbers whose mean is exactly `full` (and `river`) and whose standard error is `error`, in bb/100."""
    s = error * (n - 1) ** 0.5
    out = []
    for i in range(n):
        up = s if i % 2 else -s
        arm = lambda x, o: {"ways": [0, 0, (x + up) * HANDS], "chips": (x + chips - up) * HANDS, "odd": o}
        out.append(json.dumps({"number": first + i, "hands": HANDS, "arms": [arm(full, odd if i == 0 else 0), arm(river + up, 0)]}))
    return out


def folder(tmp_path, **rows):
    base = dict(outside=lines(2.0, 1.0, 0.35), strangers=lines(1, 0.5, 0.5), formula=lines(0, 0, 0.5), amateur=lines(0, 0, 0.5), learned=lines(0, 0, 0.5))
    for row, x in {**base, **rows}.items():
        (tmp_path / f"{row}-0-{len(x)}.jsonl").write_text("\n".join(x) + "\n")
    return str(tmp_path)


def said(capsys, path, *more, now=LATE):
    code = verdict.main([*more, path], now)
    return code, capsys.readouterr().out


@pytest.mark.parametrize(
    "rows, word, again",
    [
        ({}, "YES", []),
        ({"outside": lines(0.1, 0.0, 0.35)}, "NO", []),  # two errors more is still under +1
        ({"outside": lines(-1.0, -1.5, 0.35)}, "NO", []),
        ({"outside": lines(2.0, 2.1, 0.35)}, "THE RIVER", []),
        ({"outside": lines(1.5, 0.5, 0.8)}, "AGAIN", ["outside"]),
        ({"outside": lines(0.9, 0.5, 0.2)}, "AGAIN", ["outside"]),  # clear, but under the floor
        ({"amateur": lines(-2.0, 0, 0.5)}, "AGAIN", ["amateur"]),
        ({"amateur": lines(-1.0, 0, 0.5)}, "YES", []),  # two errors below zero don't trip a brake
        ({"outside": lines(1.5, 0.5, 0.8), "strangers": lines(-2.0, 0, 0.5)}, "AGAIN", ["outside", "strangers"]),
    ],
)
def test_the_first_reading(tmp_path, capsys, rows, word, again):
    code, out = said(capsys, folder(tmp_path, **rows))
    assert code == 0 and f"\n{word}: " in out
    assert [x.split()[1] for x in out.splitlines() if x.startswith("Play ")] == again


@pytest.mark.parametrize(
    "rows, twice, word",
    [
        ({"outside": lines(1.5, 0.5, 0.55)}, "outside", "NO"),  # 2.7 errors: enough at first, not the second time
        ({"outside": lines(1.5, 0.5, 0.5)}, "outside", "YES"),
        ({"amateur": lines(-1.5, 0, 0.5)}, "amateur", "HELD"),
        ({"amateur": lines(-1.35, 0, 0.5)}, "amateur", "YES"),  # 2.7 errors below zero
    ],
)
def test_the_second_reading_asks_for_2_8_errors_and_is_the_last(tmp_path, capsys, rows, twice, word):
    code, out = said(capsys, folder(tmp_path, **rows), "--again", twice)
    assert code == 0 and f"\n{word}: " in out and "Play " not in out


@pytest.mark.parametrize("wrong, words", [({"odd": 3}, "learned, full: odd is 3"), ({"chips": 9.0}, "learned, full: the plain chips are")])
def test_a_broken_instrument_shows_no_figure(tmp_path, capsys, wrong, words):
    code, out = said(capsys, folder(tmp_path, learned=lines(0, 0, 0.5, **wrong)))
    assert code == 1 and "THE INSTRUMENT FIRST" in out and words in out
    assert "+2.00" not in out and "YES" not in out


@pytest.mark.parametrize("numbers", [100, 2000])  # its full length doesn't open it earlier
def test_nothing_is_opened_before_its_time(tmp_path, capsys, monkeypatch, numbers):
    monkeypatch.setattr(verdict, "parse", lambda *a: pytest.fail("a row was opened"))
    code, out = said(capsys, folder(tmp_path, outside=lines(2.0, 1.0, 0.35, n=numbers)), now=EARLY)
    assert code == 2 and "NOT YET" in out and f"outside {numbers:,}" in out


@pytest.mark.parametrize(
    "rows, words",
    [
        ({}, "strangers +0.00, formula -1.00, amateur -1.00, learned -1.00. Nowhere is that"),
        ({"amateur": lines(0, 0, 1.2), "strangers": lines(0.1, 0, 0.5)}, "isn't ruled out at strangers (0.75), amateur (2)."),
    ],
)
def test_it_says_how_large_a_loss_the_brakes_still_allow(tmp_path, capsys, rows, words):
    code, out = said(capsys, folder(tmp_path, **rows))
    assert code == 0 and "\nYES: " in out and words in out  # and it changes no verdict


def test_packed_rows_the_cut_and_the_rows_that_explain(tmp_path, capsys):
    """The machines' packages together. The weak kinds are cut to the shortest of them, and rows that only explain are left alone."""
    src, pack = tmp_path / "src", tmp_path / "rows"
    src.mkdir()
    folder(src, formula=lines(0, 0, 0.5, n=150), amateur=lines(0, 0, 0.5, n=60), outside=lines(2.0, 1.0, 0.5))
    (src / "outside-100-100.jsonl").write_text("\n".join(lines(2.0, 1.0, 0.5, first=100)))
    (src / "told-0-1.jsonl").write_text("not a row\n")
    pack.mkdir()
    for i, f in enumerate(sorted(src.iterdir())):
        (pack / str(i)).mkdir()
        with tarfile.open(pack / str(i) / "rows.tar.gz", "w:gz") as t:
            t.add(f, "./" + f.name)
    code, out = said(capsys, str(pack))
    hands = {x.split()[0]: x.split()[1] for x in out.splitlines() if x.split()[:1] and x.split()[0] in verdict.JUDGED}
    assert code == 0 and hands == {"outside": "4,000", "strangers": "2,000", "formula": "1,200", "amateur": "1,200", "learned": "1,200"}


def test_a_table_number_twice_is_an_error(tmp_path):
    path = folder(tmp_path)
    (tmp_path / "outside-0-1.jsonl").write_text(lines(2.0, 1.0, 0.35, n=2)[0] + "\n")
    with pytest.raises(AssertionError, match="twice"):
        verdict.main([path], LATE)
