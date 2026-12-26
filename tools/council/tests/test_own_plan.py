"""The reader and the helper of the council's fifth plan (docs/research/runs/council/own_plan/), on made-up rows."""
import csv
import importlib.util
import random
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "docs/research/runs/council/own_plan"
spec = importlib.util.spec_from_file_location("own_plan_read", HERE / "read.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

V0 = "salt=1&home=seat&pays=0.06&credit=7.5"
ARMS = {"plain": "plain", "today": V0, **{p: V0.replace("0.06", p) + "&plans=file" for p in R.PRICES}}


def write(folder, table, wins, sessions=60, first=2000, part=None, illegal=0, jump=3):
    """Rows of `room` in which each arm wins what `wins` says on average, in bb/100."""
    dice = random.Random(table)
    path = Path(folder, part or table, f"{table}-{first:04}.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow("table,session,hands,arm,played,priced,illegal".split(","))
        for s in range(first, first + sessions):
            luck = dice.gauss(0, 100)
            for name, words in ARMS.items():
                won = wins.get(name, 0.0) + dice.gauss(0, jump)
                kinds = "&kinds=TDR" if table == "formula" and name != "plain" else ""
                out.writerow([table, s, 300, words + kinds, (won + luck) * 3, won * 3, illegal])
    return path


def test_an_arm_is_named_by_its_words():
    assert [R.arm(w + "&kinds=TDR" if w != "plain" else w) for w in ARMS.values()] == ["plain", "today", *R.PRICES]


def test_a_session_counts_once_and_an_illegal_move_stops_it(tmp_path):
    write(tmp_path, "formula", {}, part="formula-from-0")
    assert len(R.rows(tmp_path, "formula")["today"]) == 60
    write(tmp_path, "formula", {}, part="formula-from-0", first=2060)
    assert len(R.rows(tmp_path, "formula")["0.09"]) == 120
    write(tmp_path, "formula", {}, part="formula-from-400")
    with pytest.raises(SystemExit, match="twice"):
        R.rows(tmp_path, "formula")
    write(tmp_path, "folk", {}, illegal=1)
    with pytest.raises(SystemExit, match="illegal"):
        R.rows(tmp_path, "folk")


def everything(folder, wins, strong=None):
    for t in R.KINDS:
        write(folder, t, wins.get(t, {"0.06": 5.0, "0.09": 5.0, "0.13": 5.0}))
    for t in R.STRONG:
        write(folder, t, strong or {}, part="strong", jump=1)


def test_the_rule_passes_and_fails(tmp_path, capsys):
    everything(tmp_path / "good", {})
    assert R.rule(tmp_path / "good", "0.09")
    assert "Passes, at the price 0.09" in capsys.readouterr().out
    # Better in the mean, but clearly behind at one kind.
    everything(tmp_path / "behind", {"amateur": {"0.06": -4.0}})
    assert not R.rule(tmp_path / "behind", "0.06")
    assert "behind by 2.5 errors at: amateur" in capsys.readouterr().out
    # Among strong players it gives something away.
    everything(tmp_path / "strong", {}, strong={"0.06": -3.0})
    assert not R.rule(tmp_path / "strong", "0.06")
    # Nothing gained.
    everything(tmp_path / "none", {k: {} for k in R.KINDS})
    assert not R.rule(tmp_path / "none", "0.06")
    with pytest.raises(SystemExit):
        R.rule(tmp_path / "good", "0.10")
    with pytest.raises(SystemExit, match="not there"):
        R.rule(tmp_path, "0.06")


def test_the_price_is_the_lowest_safe_one():
    bounds = {"0.06": 11.0, "0.09": 9.0, "0.13": 7.0}
    assert [R.pick(bounds, bar, False) for bar in (11.0, 10.0, 7.5, 5.0)] == ["0.06", "0.09", "0.13", None]
    assert R.pick(bounds, 12.0, True) == "0.09"


def test_practice_knows_other_hands(tmp_path, capsys):
    known = write(tmp_path, "formula", {}, sessions=2)
    R.practice(known, known)
    assert "10 of 10 rows" in capsys.readouterr().out
    other = write(tmp_path / "other", "formula", {"today": 1.0}, sessions=3)
    with pytest.raises(SystemExit, match="OTHER HANDS"):
        R.practice(other, known)
    R.practice(known, tmp_path / "nothing.csv")


def test_the_known_rows_are_there_and_hold_against_themselves():
    for t in [*R.KINDS, "copies"]:
        path = HERE / "known" / f"{t}.csv"
        assert path.exists(), t
        R.practice(path, path)


def test_the_helper_plays_what_the_page_says():
    helper, page = (HERE / "helper.sh").read_text(), (HERE / "README.md").read_text()
    subprocess.run(["bash", "-n", str(HERE / "helper.sh")], check=True)
    assert f"V0='{V0}'" in helper and f"`{V0}`" in page
    seeds = {int(x) for x in re.findall(r"\b1319\d{3}\b", helper)}
    assert seeds == {*range(1319681, 1319687), *range(1319688, 1319692), 1319710}
    assert re.fullmatch(r"[0-9a-f]{40}", (HERE / "engine.txt").read_text().strip())
    assert "helper.sh" in page and "@@" not in page
