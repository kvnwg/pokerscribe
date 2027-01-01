"""docs/research/runs/council/rest/STREETS.md: the evenings of EACH.md once more with another form, and a reader that keeps to the rule."""
import re
import runpy
from pathlib import Path

REST = Path(__file__).resolve().parents[3] / "docs/research/runs/council/rest"
R = runpy.run_path(str(REST / "streets/read.py"), run_name="read")
DAY, EACH = ((REST / x / "day.sh").read_text() for x in ("streets", "each"))


def test_the_same_evenings_and_the_same_council():
    part = lambda day, name: re.search(rf'\b{name}="([^"]*)"', day)[1]
    for name in ("F", "W", "P"):
        assert part(DAY, name) == part(EACH, name)
    last = lambda day: [x for x in day.splitlines() if x.startswith(("folk=", "for ((r"))]
    assert last(DAY) == last(EACH) and len(last(DAY)) == 2
    line = next(x for x in DAY.splitlines() if x.strip().startswith('"$BIN"'))
    assert re.findall(r'"(\$W\S*?)"', line) == ["$W", "$W&$P", "$W&$P&streets=2:4:10&boards=40"] and " 1 300 200 1+4 0 $o.part 1 " in line


def test_the_rule():
    word = lambda x, e: R["word"]({"weak": (x, e)})
    assert word(1.6, 0.6) == "YES" and word(1.6, 0.7) == "NOT DECIDED" and word(1.4, 0.1) == "NOT DECIDED"
    assert word(0.0, 0.2) == "NO" and word(0.0, 0.3) == "NOT DECIDED" and word(-1.0, 0.7) == "NO"


def test_times_and_no_figure_too_early(tmp_path, capsys, monkeypatch):
    assert R["times"](list(range(100, 0, -1))) == (50, 95, 100, 50.5) and R["times"]([7.0]) == (7.0, 7.0, 7.0, 7.0)
    monkeypatch.setattr("sys.argv", ["read.py", str(tmp_path)])
    R["main"]()
    assert capsys.readouterr().out == "NOT YET: 0 of 192 evenings\n"


def test_a_whole_set_is_read(tmp_path, capsys, monkeypatch):
    """Made-up evenings: the form is worth 2 bb/100 more at every table."""
    for t in R["D"].TABLES:
        for r in range(48):
            row = [7, 1, 3, 3, 0, "f", "f", "c", 0.0, 1.0, 7.0 + 0.3 * (-1) ** r, *[0.1] * 3, 5.0, 10.0, 20.0, 9.0, 1, 1, 1, 1, 4]
            (tmp_path / f"{t}-{310 + r}.csv").write_text("".join(",".join(map(str, row[:2] + [k] + row[3:])) + "\n" for k in (3,)) + ",".join(map(str, [7, 2, 0, 3, 0, "f", "f", "f", *[0.0] * 6, 5.0, 30.0, 30.0, 0.0, 1, 1, 1, 1, 4])) + "\n"
                                                       + ",".join(map(str, [7, 3, 4, 2, 0, "f", "f", "f", *[0.0] * 6, 5.0, 30.0, 30.0, 0.0, 1, 1, 1, 1, 4])) + "\n" + ",".join(map(str, [7, 3, 5, 2, 0, "f", "f", "f", *[0.0] * 6, 5.0, 30.0, 30.0, 0.0, 1, 1, 1, 1, 4])) + "\n")
    monkeypatch.setattr("sys.argv", ["read.py", str(tmp_path)])
    R["main"]()
    out = capsys.readouterr().out
    assert "weak  +2.00 ± 0.01" in out and out.splitlines()[1].endswith("YES") and "flop 100.0 (192)" in out and "flop 20, 20, 20, 20" in out
