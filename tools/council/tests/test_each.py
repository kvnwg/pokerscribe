"""docs/research/runs/council/rest/EACH.md: its evenings play our best bot's council (on another file), and its reader keeps to the rule."""
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "docs/research/runs/council/rest/each"
R = runpy.run_path(str(HOME / "read.py"), run_name="read")
DAY = (HOME / "day.sh").read_text()


def test_it_is_our_best_bots_council_and_the_next_exams_dice():
    word = lambda name: re.search(rf'\b{name}="([^"]*)"', DAY)[1]
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text()
    best = next(x for x in page.splitlines() if x.startswith("council:"))
    ours = set("&".join([word("F").split("?")[1], word("W").lstrip("="), word("P")]).split("&"))
    theirs = set(best.split("?", 1)[1].replace("&patch=MEND?from=1.6", "").split("&"))
    plain = lambda all_: {x for x in all_ if not x.startswith("tables=")}
    assert plain(ours) == plain(theirs) | {"deals=2", "margin=0.7"}


def test_the_columns_are_the_forms_of_the_reader():
    line = next(x for x in DAY.splitlines() if x.strip().startswith('"$BIN"'))
    assert re.findall(r'"(\$W\S*?)"', line) == ["$W", "$W&$P", "$W&$P&each=0"] and " 1+4 0 $o.part " in line
    assert len(R["FORMS"]) == 3 and "n=$((310 + r))" in DAY


def test_the_rule():
    word = lambda x, e, folk=0.0, g=1.0: R["word"]({"weak": (x, e), "folk": (folk, g)})
    assert word(1.6, 0.6) == "YES" and word(1.6, 0.7) == "NOT DECIDED" and word(1.4, 0.1) == "NOT DECIDED"
    assert word(0.4, 0.1) == "NO" and word(3.0, 0.5, folk=-2.1) == "NO" and word(3.0, 0.5, folk=-1.9) == "YES"


def test_it_counts_a_form_on_its_own_way(tmp_path, capsys, monkeypatch):
    """One decision at the table that is worth 3 blinds an evening more, and no word before the last evening is there."""
    forms = R["setup"]()
    n = len(forms)
    got = {(t, 310 + r): [["7", "1", "0", "3", "0", *["f"] * n, 0.0, 0.0, 3.0 + 0.3 * (-1) ** r, *[0.1] * n, *[10.0] * n, 9.0, *[1.0] * n, 1.0, 4.0]] for t in R["D"].TABLES for r in range(48)}
    by = R["D"].over(got, 2)
    assert abs(by["weak"][0] - 1) < 1e-9 and R["word"](by) == "NOT DECIDED"
    monkeypatch.setattr("sys.argv", ["read.py", str(tmp_path)])
    R["main"]()
    assert capsys.readouterr().out == "NOT YET: 0 of 192 evenings\n"
