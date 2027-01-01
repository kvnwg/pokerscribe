"""The kit of docs/research/runs/council/rest/MORE_DICE_REAL.md: it plays our best bot's council to the letter, and its reader keeps to the rule."""
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "docs/research/runs/council/rest/more_dice_real"
R = runpy.run_path(str(HOME / "read.py"), run_name="read")


def test_the_kit_plays_our_best_bots_council_to_the_letter():
    kit = (HOME / "play.sh").read_text()
    word = lambda name: re.search(rf'\b{name}="([^"]*)"', kit)[1]
    ours = "&".join([word("FILE"), word("WORDS"), word("PLAN"), word("TOLD")])
    ours = ours.replace("${PATCH:+&patch=$PATCH?from=1.6}", "&patch=MEND?from=1.6").replace("$FIVE_CARDS", "DIR").replace("$FIVE", "FILE")
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text()
    assert next(x for x in page.splitlines() if x.startswith("council:")) == "council:" + ours


def evenings(rounds, worth, noise=0.3):
    """Rows as the ruler writes them: one open decision an evening, in which each form is worth `worth` blinds, give or take."""
    got = {}
    for t in R["TABLES"]:
        for r in range(rounds):
            swing = noise * (1 if r % 2 else -1)
            cells = [str(x + (swing * (i + 1) / 5 if i not in (0, 1) else 0)) for i, x in enumerate(worth)]
            got[t, R["FIRST"] + r] = [["7", "1", "0", "3", "0", *["f"] * 5, *cells, *["0.1"] * 5, *["10"] * 5, "9"]]
    return got


def test_no_reading_before_48_whole_rounds_and_a_small_error():
    assert R["enough"](evenings(47, [0, 0, 15, 0, 15]))[0] is None
    got = evenings(48, [0, 0, 15, 0, 15])
    assert R["enough"](got)[0] == 48
    del got["folk", R["FIRST"] + 3]
    assert R["enough"](got)[0] is None
    assert R["enough"](evenings(64, [0, 0, 15, 0, 15], noise=60))[0] is None      # too wide, and the next step isn't whole
    assert R["enough"](evenings(96, [0, 0, 15, 0, 15], noise=60))[0] == 96


def test_the_form_that_goes_on():
    best = lambda *worth: R["verdict"](evenings(48, [0, 0, *worth]), 48)[1]
    assert best(15, 2, 15) == 2         # 15 blinds in 300 hands: 5 bb/100
    assert best(15, 15, 15) == 3        # the dice win no more than the daring
    assert best(15, 12, 30) == 4
    assert best(6, 3, 6) is None        # 2 bb/100 are too few
    assert best(-15, -15, -15) is None


def test_the_same_evening_twice_counts_once(tmp_path):
    row = "7,1,0,3,0,f,f,f,f,f,0,0,1,1,1,0,0,0,0,0,1,1,1,1,1,9\n"
    for d in "ab":
        (tmp_path / d).mkdir()
        (tmp_path / d / "folk-7000.csv").write_text(row)
    assert list(R["gather"](str(tmp_path))) == [("folk", 7000)]
