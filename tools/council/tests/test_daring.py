"""docs/research/runs/council/rest/DARING.md: its evenings play our best bot's council (on another file, the tighter line apart), and its reader keeps to the rule."""
import re
import runpy
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "docs/research/runs/council/rest/daring"
R = runpy.run_path(str(HOME / "read.py"), run_name="read")


def test_it_is_our_best_bots_council():
    day = (HOME / "day.sh").read_text()
    word = lambda name: re.search(rf'\b{name}="([^"]*)"', day)[1]
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text()
    best = next(x for x in page.splitlines() if x.startswith("council:"))
    ours = set("&".join([word("F").split("?")[1], word("W"), word("TODAY"), word("P")]).split("&"))
    theirs = set(best.split("?", 1)[1].replace("&patch=MEND?from=1.6", "").split("&"))
    assert {x for x in ours if not x.startswith("tables=")} == {x for x in theirs if not x.startswith("tables=")}


def evenings(worth, shut=0, folk=None, rounds=48, noise=0.6):
    """One open decision an evening, at which each form (and at last the file) is worth so many bb/100, give or take. `shut`: at every how many evenings the tighter door is."""
    got = {}
    for t in R["TABLES"]:
        for r in range(rounds):
            swing = noise * (1 if r % 2 else -1)
            cells = [3.0 * x + (swing * (i + 1) if i else 0) for i, x in enumerate(folk if folk and t == "folk" else worth)]
            got[t, R["FIRST"] + r] = [["7", "1", "0", "3", "0", *["f"] * 6, *cells, *[0.1] * 6, *[10.0] * 6, 9.0, 1.0, float(not shut or r % shut > 0)]]
    return got


def test_the_rule():
    v = R["verdict"]
    assert v(evenings([0, 0, 0, 0, 0, 0])) == ([], None, 3)                      # nobody is ahead, and the usual dice do as well for half the time
    ok, goes, half = v(evenings([0, 3, 3.01, -4, -4, -9]))
    assert set(ok) == {(1, False), (1, True), (2, False), (2, True)} and goes == (1, True) and half is None      # the least daring, by the tighter line
    assert v(evenings([0, 3, 9, -4, -4, -9]))[1] == (2, True)                      # a braver one that is clearly better
    assert v(evenings([0, 9, -4, -4, -4, -30], shut=4))[:2] == ([(1, False)], (1, False))      # the tighter line costs it too much
    assert v(evenings([0, 5, 0, 0, 0, 0], folk=[0, -5, 0, 0, 0, 0]))[:2] == ([], None)      # behind at the folk
    assert v(evenings([0, 0, 0, -3, 0, 0]))[2] == 4 and v(evenings([0, 0, 0, 0, 5, 0]))[2] == 4


def test_behind_the_shut_door_the_file_plays():
    got = evenings([0, 1, 2, 3, 4, -1], shut=1, noise=0)
    assert abs(R["over"](got, (4, True))["weak"][0] + 1) < 1e-9 and abs(R["over"](got, (0, True))["weak"][0] + 1) < 1e-9 and abs(R["over"](got, (4, False))["weak"][0] - 4) < 1e-9


def test_no_figure_before_the_end(tmp_path):
    (tmp_path / "formula-200.csv").write_text(",".join(["7", "1", "0", "3", "0", *["f"] * 6, *["1"] * 18, "9", "1", "1"]) + "\n")
    got = subprocess.run([sys.executable, "-I", str(HOME / "read.py"), str(tmp_path)], capture_output=True, text=True)
    assert got.returncode == 1 and "NOT YET" in got.stderr and "±" not in got.stdout
