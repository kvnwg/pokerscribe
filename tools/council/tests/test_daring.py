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


def evenings(worth, folk=None, rounds=48, noise=0.6):
    """One decision an evening at the table, at which each council is worth so many bb/100 more than the first, give or take, and one more where the third and the later ones have left."""
    got = {}
    for t in R["TABLES"]:
        for r in range(rounds):
            swing = noise * (1 if r % 2 else -1)
            cells = [3.0 * x + (swing * i if i > 1 else 0) for i, x in enumerate(folk if folk and t == "folk" else worth)]
            row = lambda cells, here, table=1.0: ["7", "1", "0", "3", "0", *["f"] * 7, *cells, *[0.1] * 7, *[10.0] * 7, 9.0, *here, table, 2.0]
            got[t, R["FIRST"] + r] = [row(cells, [1.0] * 7), row([0.0, 0.0] + [900.0] * 5, [1.0] * 2 + [0.0] * 5)]
    return got


def test_the_rule():
    v = lambda *x, **y: R["verdict"](evenings([0, 0, *x, 0], **y))
    assert v(0, 0, 0, 0) == ([], None, 4)                      # nobody is ahead, and the usual dice do as well for half the time
    assert v(3, 3.01, -4, -4) == ([2, 3], 2, None)             # the least daring
    assert v(3, 9, -4, -4)[1] == 3                             # a braver one that is clearly better
    assert v(5, 0, 0, 0, folk=[0, 0, -5, 0, 0, 0, 0])[:2] == ([], None)      # behind at the folk
    assert v(0, 0, -3, 0)[2] == 5 and v(0, 0, 0, 5)[2] == 5


def test_a_form_counts_on_its_own_way_alone():
    rows = evenings([0, 1, 3, 0, 0, 0, 0], noise=0)["folk", 200]
    lead = lambda a, b, **x: R["leads"](rows, a, b, **x)
    assert abs(lead(2, 1) - 2) < 1e-9 and abs(lead(2, 1, own=False) - 302) < 1e-9
    # After it has left: 12 blinds on its own way over two deals, and 6 on the one that both went on by.
    way = lambda cells, here: ["7", "1", "3", "3", "0", *["f"] * 7, *cells, *[0.1] * 7, *[10.0] * 7, 9.0, *here, 0.0, 2.0]
    rows += [way([0.0, 0.0, 12.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0]), way([0.0, 6.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, -1.0, 0.0, 0.0, 0.0, 0.0])]
    assert abs(lead(2, 1) - 3) < 1e-9 and abs(lead(1, 2) + 3) < 1e-9 and abs(lead(2, 3) - lead(2, 1) + lead(3, 1)) < 1e-9 and abs(lead(2, 1, own=False) - 302) < 1e-9


def test_the_columns_are_the_forms_of_the_reader():
    line = next(x for x in (HOME / "day.sh").read_text().splitlines() if x.strip().startswith("./more_price"))
    said = re.findall(r'"([=$]\S+?)"', line)[1:]
    assert said == ["=$W&$TODAY", "$c&deals=2&margin=0.7", "$c&deals=2&margin=0.5", "$c&deals=2&margin=0.35", "$c&margin=0.5", "$c&margin=0.35", "=$W&$TIGHT&$P&deals=2&margin=0.7"]
    assert " 1+4 0 $o.part " in line and len(R["FORMS"]) == 7


def test_no_figure_before_the_end(tmp_path):
    (tmp_path / "formula-200.csv").write_text(",".join(["7", "1", "0", "3", "0", *["f"] * 7, *["1"] * 21, "9", *["1"] * 9]) + "\n")
    got = subprocess.run([sys.executable, "-I", str(HOME / "read.py"), str(tmp_path)], capture_output=True, text=True)
    assert got.returncode == 1 and "NOT YET" in got.stderr and "±" not in got.stdout
