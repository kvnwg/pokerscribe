"""every.py on made-up rows: it says yes and no where it should, and refuses what isn't whole. Run: python3 -m pytest docs/research/runs/anchored/programs/test_every.py"""
import gzip
import json
import pathlib
import random
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import every  # noqa: E402


def play(folder, table, gain, count=40, spread=3.0, arms=None, packed=False, first=0, dice=None):
    dice, h = dice or random.Random(table), every.HANDS[table]
    arm = lambda g: {"odd": 0, "chips": 0, "thinking": 1, "pricing": 1, "ways": [0, 0, h * (g + dice.gauss(0, spread))], "streets": [0, 0, 0, 0.1 * dice.random()]}
    gains = arms or [gain]
    text = "".join(json.dumps({"number": n, "hands": h, "arms": [arm(g) for g in gains]}) + "\n" for n in range(first, first + count))
    pathlib.Path(folder).mkdir(parents=True, exist_ok=True)
    name = pathlib.Path(folder) / f"{table}-{first}-{count}.jsonl"
    if packed:
        gzip.open(f"{name}.gz", "wt").write(text)
    else:
        name.write_text(text)


@pytest.fixture(autouse=True)
def small(monkeypatch):
    monkeypatch.setattr(every, "COUNT", dict.fromkeys(every.COUNT, 40))


def verdict(capsys, *args):
    every.main(*map(str, args))
    return capsys.readouterr().out.strip().splitlines()[-1]


@pytest.mark.parametrize("gain, says", [(3, "YES"), (0, "NO"), (-3, "NO")])
def test_the_row_that_decides(tmp_path, capsys, gain, says):
    dice = random.Random(5)
    play(tmp_path / "a", "outside", gain, 20, dice=dice)
    play(tmp_path / "b" / "deep", "outside", gain, 20, first=20, packed=True, dice=dice)
    play(tmp_path / "b", "outside", -99, 5, first=40)  # sessions that don't count
    assert verdict(capsys, "outside", tmp_path / "a", tmp_path / "b") == says


@pytest.mark.parametrize("weak, attackers, says", [
    ({}, {}, "YES"),
    ({"amateur": -3}, {}, "NO"),
    ({"formula": -0.7, "amateur": -0.7, "learned": -0.7}, {}, "NO"),  # each alone could pass, the mean doesn't
    ({"formula": 5}, {"fcpa6": -5}, "YES"),
    ({}, {"wide-t": 5}, "NO"),
])
def test_the_weak_kinds_and_the_attackers(tmp_path, capsys, weak, attackers, says):
    for t in every.WEAK:
        play(tmp_path / "weak", t, weak.get(t, 0.3))
    for t in every.ATTACKERS:
        play(tmp_path / "him", t, 0, arms=[attackers.get(t, -1), 50, 0])
    assert verdict(capsys, "lines", "every", tmp_path / "weak", tmp_path / "him") == says
    assert verdict(capsys, "lines", "river", tmp_path / "weak", tmp_path / "him") == "NO"  # he wins 50 more from that one


def test_what_isnt_whole_isnt_read(tmp_path, capsys):
    play(tmp_path, "outside", 3, 39)
    with pytest.raises(SystemExit, match="isn't whole: 39 of 40"):
        every.main("outside", str(tmp_path))
    (tmp_path / "same").mkdir()
    (tmp_path / "same" / "outside-0-1.jsonl").write_text((tmp_path / "outside-0-39.jsonl").read_text().splitlines()[0].replace('"thinking": 1', '"thinking": 9'))
    with pytest.raises(SystemExit, match="isn't whole: 39 of 40"):  # the same session from two machines is one
        every.main("outside", str(tmp_path))
    play(tmp_path / "again", "outside", 7, 5)
    with pytest.raises(SystemExit, match="there twice and not the same"):
        every.main("outside", str(tmp_path))
    assert capsys.readouterr().out == ""


def test_the_spread_says_nothing_of_the_gain(tmp_path, capsys):
    play(tmp_path / "a", "amateur", 0, dice=random.Random(1))
    play(tmp_path / "b", "amateur", 77, dice=random.Random(1))
    every.main("spread", "amateur", str(tmp_path / "a"))
    first = capsys.readouterr().out
    every.main("spread", "amateur", str(tmp_path / "b"))
    assert capsys.readouterr().out == first and "spread" in first


def test_an_attackers_row_may_leave_out_the_bot_that_is_out(tmp_path, capsys):
    for t in every.WEAK:
        play(tmp_path / "weak", t, 0.3)
    play(tmp_path / "him", "fcpa6", 0, arms=[50, -1, 0])
    play(tmp_path / "him", "wide-t", 0, 20, arms=[50, -1, 0], dice=random.Random(3))
    play(tmp_path / "him", "wide-t", 0, 20, arms=[-1, 0], first=20, dice=random.Random(4))
    row = json.loads((tmp_path / "him" / "wide-t-0-20.jsonl").read_text().splitlines()[7])
    (tmp_path / "him" / "again").mkdir()
    (tmp_path / "him" / "again" / "wide-t-7-1.jsonl").write_text(json.dumps(row | {"arms": row["arms"][1:]}))  # the same session without it, from another machine
    assert verdict(capsys, "lines", "river", tmp_path / "weak", tmp_path / "him") == "YES"
    with pytest.raises(SystemExit, match="without `every`"):
        every.main("lines", "every", str(tmp_path / "weak"), str(tmp_path / "him"))


def test_the_weak_tables_alone(tmp_path, capsys):
    for t in every.WEAK:
        play(tmp_path, t, 0.3)
    assert verdict(capsys, "weak", "river", tmp_path) == "YES"
    play(tmp_path / "low", "formula", -9), [play(tmp_path / "low", t, 0.3) for t in ("amateur", "learned")]
    assert verdict(capsys, "weak", "river", tmp_path / "low") == "NO"
    next((tmp_path / "low").glob("learned*")).unlink()
    with pytest.raises(SystemExit, match="learned isn't whole"):
        every.main("weak", "river", str(tmp_path / "low"))


def test_the_split_adds_up_and_refuses_another_game(tmp_path, capsys):
    for t in every.WEAK:
        play(tmp_path / "counted", t, 1)
        rows = [json.loads(x) for x in next((tmp_path / "counted").glob(t + "*")).read_text().splitlines()][:10]
        for r in rows:
            r["arms"][0]["open"] = r["arms"][0]["ways"][2] / 4
        (tmp_path / "again").mkdir(exist_ok=True)
        (tmp_path / "again" / f"{t}-0-10.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    figures = verdict(capsys, "split", tmp_path / "counted", tmp_path / "again").replace(",", "").split()
    whole, opened, shut = (float(figures[figures.index(w) + 1]) for w in ("all", "open", "shut"))
    assert abs(opened - whole / 4) < 0.02 and abs(whole - opened - shut) < 0.02
    rows[0]["arms"][0]["ways"][2] += 1
    (tmp_path / "again" / "learned-0-10.jsonl").write_text(json.dumps(rows[0]) + "\n")
    with pytest.raises(SystemExit, match="otherwise"):
        every.main("split", str(tmp_path / "counted"), str(tmp_path / "again"))


def test_the_weak_tables_again(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(every, "AGAIN", {"formula": range(30000, 30060), "amateur": range(10000, 10060), "learned": range(20000, 20060)})
    monkeypatch.setattr(every, "BLOCK", dict.fromkeys(every.WEAK, 5))
    for t in every.WEAK:
        play(tmp_path / "old", t, -50)  # the first rows lie beside and don't count
        play(tmp_path / "new", t, -5, 50, first=every.AGAIN[t][0])
    play(tmp_path / "more", "formula", 99, 5, first=30050)  # half a block, without the other two kinds
    for file in [*(tmp_path / "new").iterdir(), *(tmp_path / "more").iterdir()]:
        rows = [json.loads(x) for x in file.read_text().splitlines()]
        for r in rows:
            r["arms"][0]["open"] = r["arms"][0]["ways"][2] / 5
        file.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(SystemExit, match="not whole"):
        every.main("again", "whole", str(tmp_path))
    capsys.readouterr()
    every.main("again", "so-far", str(tmp_path))
    out = capsys.readouterr().out
    assert "\nNO\n" in out and "formula: 50 of 60" in out
    assert "10 of 12 blocks" in out
    figures = out.strip().splitlines()[-2].replace(",", "").split()
    whole, opened = (float(figures[figures.index(w) + 1]) for w in ("all", "open"))
    assert -7 < whole < -3 and abs(opened - whole / 5) < 0.02
