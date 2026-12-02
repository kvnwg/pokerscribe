"""docs/research/leaderboard.csv (the roadmap of 2 Dec 2026, S0-min item 6): it parses with
tools/leaderboard.py, every row cites a source in the repository whose words it quotes, and the
rows recorded so far (B0, Marks 1 to 3, the Slumbot match) are there with their figures.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")


@pytest.fixture(scope="module")
def lb():
    sys.path.insert(0, TOOLS)
    try:
        import leaderboard
    finally:
        sys.path.remove(TOOLS)
    return leaderboard


def test_the_leaderboard_parses_and_every_row_cites_its_source(lb):
    rows = lb.read()  # the columns, in order, or ValueError
    assert rows
    assert lb.problems(rows) == []
    for r in rows:
        assert r["source"].strip(), r["version"]
        assert lb.source_problem(r["source"]) is None, r["version"]


def test_the_recorded_versions_are_there_with_their_figures(lb):
    rows = {r["version"]: r for r in lb.read()}
    assert rows["B0"]["status"] == "baseline"
    m1, m2, m3 = rows["Mark 1"], rows["Mark 2"], rows["Mark 3"]
    assert (m1["b0_bb100"], m1["b0_se"]) == ("16.3", "4.1")
    assert (m2["eq_bb100"], m2["eq_se"]) == ("20.88", "3.94")
    assert (m3["b0_bb100"], m3["b0_se"], m3["heldout_bb100"], m3["heldout_se"]) == ("2.54", "3.20", "-37.91", "2.35")
    assert m3["status"] == "rejected"
    # The Slumbot match stays blank until its write-up lands.
    slumbot = rows["Mark 2 (Slumbot match)"]
    assert slumbot["status"] == "pending"
    assert not any(slumbot[c] for c in lb.NUMBERS)
