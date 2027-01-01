"""docs/research/runs/council/rest/cheats/read.py on made-up pieces: nothing before all are there, the differences on the same cards, the bars."""
import importlib.util
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parents[3] / "docs/research/runs/council/rest/cheats"
spec = importlib.util.spec_from_file_location("cheats", HERE / "read.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def make(folder, more, other=False, rounds=6):
    """Every piece of both and each. `more`: blinds a hand that the form gives more than both"""
    for job, (pieces, size) in C.PIECES.items():
        for k in range(2 if job == "costume" else round(rounds * pieces)):
            for f in ["each"] if job == "strike" else ["both", "each"]:
                d = folder / f"{job}-{f}-{k * size}"
                d.mkdir()
                (d / "done").touch()
                plus = more if f == "each" else 0.0
                spread = lambda s: 0.01 * (s % 3)
                if job == "calm":
                    (d / "cloak_x.csv").write_text("session,his,cost\n" + "".join(f"{s},{spread(s) + plus},9\n{s},,9\n" for s in range(k * size, k * size + size)))
                elif job in ("costume", "newname"):
                    (d / "fits_x.csv").write_text("session,gave,cost\n" + "".join(f"{s},{spread(s) + plus + 0.5},0.5\n" for s in range(k * size, k * size + size)))
                elif job == "strike":
                    for name, x in (("both", 0.0), ("each", more)):
                        (d / f"{name}.csv").write_text("session,with_council,with_file\n" + "".join(f"{s},{6 * (spread(s) + x + 1)},6\n" for s in range(k * size, k * size + size)))
                else:
                    (d / "it.csv").write_text("deal,actual\n" + "".join(f"{i},{7 if other and f == 'each' else 1}\n" for i in range(3)))


def test_nothing_is_shown_before_all_pieces_are_there(tmp_path, capsys):
    make(tmp_path, 0.0)
    (tmp_path / "newname-each-8" / "done").unlink()
    C.main("read", str(tmp_path), "each", 6, 2)
    assert capsys.readouterr().out.startswith("NOT YET: 1 pieces are missing, newname-each-8")
    C.main("errors", str(tmp_path), "each", 6, 2)
    out = capsys.readouterr().out
    assert "calm: 24, error 0.0" in out and "+" not in out


def test_the_differences_are_taken_on_the_same_cards(tmp_path, capsys):
    make(tmp_path, 0.01)
    C.COSTUME = 2
    got, fc, missing = C.gather(str(tmp_path), "each", 6)
    assert not missing and len(got["calm"]) == len(got["newname"]) == len(got["strike"]) == 24 and len(got["costume"]) == 4
    more = {job: C.est([b - a for a, b in x]) for job, x in got.items()}
    # Half of the calm one's hands have no figure of his: they count as nothing.
    assert more["calm"] == pytest.approx((0.5, 0), abs=1e-9) and more["costume"] == pytest.approx((1.0, 0), abs=1e-9)
    assert more["strike"][0] == pytest.approx(0.01 * 77 / 3)
    C.main("read", str(tmp_path), "each", 6, 2)
    out = capsys.readouterr().out
    assert "one and the same bot" in out and "each: HOLDS" in out


def test_a_form_that_gives_more_breaks_a_bar_and_another_bot_is_said(tmp_path, capsys):
    make(tmp_path, 0.05, other=True)
    C.main("read", str(tmp_path), "each", 6, 2)
    out = capsys.readouterr().out
    assert "each: BREAKS" in out and "ANOTHER BOT" in out


def test_the_bars_are_those_of_the_dice_page():
    assert C.line("calm", (0.0, 0.0)) == pytest.approx((2.2, 4.3)) and C.line("strike", (0.0, 0.0))[1] == pytest.approx(6.5, abs=0.01)
    assert C.verdict(5.1, 9) == "BREAKS" and C.verdict(4.9, 7.6) == "not decided" and C.verdict(4.9, 7.4) == "holds"
