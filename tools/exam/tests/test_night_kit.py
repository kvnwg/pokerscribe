"""The review's night kit (docs/research/runs/review_2026_12_31/night): who plays what, and what its reader says."""
import io
import json
import sys
import tarfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "docs/research/runs/review_2026_12_31/night"))
import names  # noqa: E402
import night  # noqa: E402


def test_the_bots_are_those_of_their_pages():
    bots = names.check()
    assert bots["on"].startswith("council:FILE") and "ahead=" not in bots["on"] and "trust=" not in bots["on"]
    assert bots["alone"].startswith("over:streets=") and bots["next"].endswith(bots["alone"][5:]) and "council" not in bots["alone"]
    for kind, left in names.LEFT.items():
        for bot in ("next", "B", "on"):
            assert names.names("FILE", "DIR", "MEND", left)[bot] == bots[bot].replace("kinds=GTDR", f"kinds={left}") != bots[bot], kind


@pytest.mark.parametrize("n", [1, 12, 17])
def test_every_evening_is_played_once_and_part_two_comes_last(n):
    played = {}
    for m in range(1, n + 1):
        mine, load = night.share(m, n)
        parts = [night.ORDER.index(night.PIECES[what][0]) for what, _, _ in mine]
        assert mine and parts == sorted(parts)
        for what, first, count in mine:
            played.setdefault(what, []).extend(range(first, first + count))
    assert {what: sorted(x) for what, x in played.items()} == {what: list(range(p[6])) for what, p in night.PIECES.items()}
    assert max(load) < 1.1 * sum(load) / n


def rows(folder, leave_out=None):
    for what, p in night.PIECES.items():
        lines = []
        for i in range(p[6]):
            x = {"folk-price": 15, "gut-price": 5, "week": 0}.get(what, 8 if what.endswith("without") else 30) + (-1) ** i
            if p[1] == "chips":
                lines.append({"session": i, "bb_per_100": [x], "illegal": [0]})
            else:
                lines.append({"number": i, "hands": 300, "arms": [{"ways": [0, x * 300, 0], "chips": x * 300, "odd": 0}]})
        (folder / f"{what}.0.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines[: -1 if what == leave_out else None]))


def test_the_reader_reads_only_what_is_whole(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(night, "LAB", True)      # without the old rule engine's rows
    rows(tmp_path, leave_out="week")
    with pytest.raises(SystemExit, match="NOT WHOLE.*week"):
        night.read(tmp_path)
    assert "±" not in capsys.readouterr().out
    rows(tmp_path)
    night.read(tmp_path)
    said = capsys.readouterr().out
    assert "FALLS" in said and ": HANGS ON RELATIVES" in said and ": HOLDS" in said


def test_the_rules_to_the_letter():
    assert [night.people(x) for x in ((30, 2), (27, 2), (20, 2))] == ["STANDS", "OPEN", "FALLS"]
    assert night.relatives((30, 9), (10, 2)) == "HANGS ON RELATIVES" and night.relatives((30, 0), (10, 3)).startswith("NOT SHOWN")
    assert night.stranger((0, 0.3)) == "HOLDS" and night.stranger((0, 0.4)) == "DOES NOT HOLD"
    assert night.ahead((10, 5)) == "AHEAD" and night.ahead((9.9, 5)) != "AHEAD"


def test_machines_whose_practice_differs_are_named(tmp_path):
    for m, said in ((1, b"week 1"), (2, b"week 1"), (3, b"week 2")):
        with tarfile.open(tmp_path / f"machine-{m}-of-3.tar.xz", "w:xz") as z:
            info = tarfile.TarInfo("./practice.txt")
            info.size = len(said)
            z.addfile(info, io.BytesIO(said))
    with pytest.raises(SystemExit, match="PRACTICE HANDS DIFFER.*machine-3-of-3"):
        night.read(tmp_path)
    (tmp_path / "machine-3-of-3.tar.xz").unlink()
    with pytest.raises(SystemExit, match="NOT WHOLE"):
        night.read(tmp_path)
