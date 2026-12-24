"""The reader of the two council tests on the bigger tree (docs/research/runs/trainer_hands/council_tricks/read.py)."""
import csv
import importlib.util
import random
import re
import tarfile
from pathlib import Path

import pytest

RUNS = Path(__file__).resolve().parents[3] / "docs/research/runs"
spec = importlib.util.spec_from_file_location("council_tricks", RUNS / "trainer_hands/council_tricks/read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)


@pytest.fixture
def outside(tmp_path, monkeypatch):
    """The raw rows of the same test on the outside bot's file, under this reader's names."""
    faker = RUNS / "outside_bot/council_on_b/faker"
    for name in ("strikes", "live"):
        with tarfile.open(faker / f"{name}.tar.xz") as t: t.extractall(tmp_path / "raw", filter="data")
    found = {p.name: p for p in (tmp_path / "raw").rglob("*") if p.is_file()}
    (tmp_path / "strikes").mkdir()
    for name in ("acts_gave.csv", "odds_limps1.txt"): found[name].rename(tmp_path / name)
    found["wise_never.csv"].rename(tmp_path / "live_limps1.csv")
    for k in range(8):
        found[f"plain_{k}.csv"].rename(tmp_path / f"strikes/plain_{k}.csv")
        found[f"limps1_{k}_5.csv"].rename(tmp_path / f"strikes/limps1_{k}_{k}_5.csv")
    monkeypatch.setattr(read, "COUNTS", (5,)); monkeypatch.setattr(read, "LIVE", 80)
    return tmp_path


def test_it_reads_the_outside_bots_run_as_its_own_reader_did(outside, capsys, monkeypatch):
    """council_on_b/faker/reading.txt: +0.83 ± 0.47 on paper, +1.26 ± 1.11 live, a strike +0.171 ± 0.076. There the strikes met the
    notes after five hands, open or not."""
    monkeypatch.setattr(read, "MOST", 0)
    read.trick(outside)
    out = re.sub(r"  +", " ", capsys.readouterr().out)
    for figure in ("+0.171 ± 0.076", "+0.83 ± 0.47", "worth +1.26 ± 1.11", "+10.70 ± 6.00", "+2.58 ± 1.45", "live, limps1, +1.26 ± 1.11", "IT HOLDS"): assert figure in out


def test_a_strike_at_shut_councils_is_refused(outside):
    odds = outside / "odds_limps1.txt"
    lines = [line.split() for line in odds.read_text().splitlines()]
    for x in lines:
        if x[0] == "3" and x[3] == "0": x[4] = "-9.000"
    odds.write_text("".join(" ".join(x) + "\n" for x in lines))
    with pytest.raises(AssertionError, match="struck at shut councils"): read.trick(outside)


def test_choose_takes_the_first_sessions_with_three_open(tmp_path, capsys):
    """Session 0 opens after 10 hands, session 1 never, session 2 after 5 with three councils and session 3 with only two."""
    rows, opens = [], {0: (10, 5), 2: (5, 3), 3: (5, 2)}
    for s in range(4):
        for h in (5, 10):
            for me in range(1, 6):
                at, many = opens.get(s, (99, 0))
                rows += [f"{s} {h} {me} {about} {9.0 if about == 0 and h >= at and me <= many else -1.0} 7.5" for about in range(6) if about != me]
    (tmp_path / "odds.txt").write_text("\n".join(rows) + "\n")
    read.choose(tmp_path / "odds.txt", 8)
    assert capsys.readouterr().out == "0 0 10\n1 2 5\n"


@pytest.mark.parametrize("lost, illegal, answer", [(0.0, 0, "IT HOLDS"), (3.0, 0, "IT DOES NOT HOLD"), (0.0, 1, "STOPPED")])
def test_among_strangers(tmp_path, capsys, lost, illegal, answer):
    dice = random.Random(1)
    for name in ("lean", "small"):
        for first in range(0, 600, 150):
            with open(tmp_path / f"strong-{name}-{first}.csv", "w", newline="") as f:
                w = csv.writer(f); w.writerow(["session", "arm", "played", "priced", "moves", "changed", "illegal"])
                for s in range(first, first + 150):
                    base = dice.gauss(5, 30)
                    w.writerow([s, "plain", base, 0, 400, 0, 0])
                    w.writerow([s, "salt=1", base + dice.gauss(-lost, 5), dice.gauss(-lost, 2), 400, 4, illegal * (s == 7)])
    read.strong(tmp_path)
    assert f"ANSWER: {answer}" in capsys.readouterr().out
