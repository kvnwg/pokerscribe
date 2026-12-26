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
ARMS = {"plain": "plain", "today": V0, **{p + more: V0.replace("0.06", p) + "&plans=" + word for more, word in (("", "file-before"), (", every street", "file")) for p in R.PRICES}}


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
    assert [R.arm(w + "&kinds=TDR" if w != "plain" else w) for w in ARMS.values()] == ["plain", "today", *R.PRICES, *R.BESIDE]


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


def test_the_look_can_only_stop_it(tmp_path):
    for name, wins, stops in (("behind", {"0.06": -1.0}, True), ("nothing", {"0.06": 0.0, "today": -0.1}, True), ("ahead", {"0.06": 1.0}, False)):
        for t in R.KINDS[:2]:
            write(tmp_path / name, t, wins, sessions=400, jump=1)
        assert R.look(tmp_path / name, "0.06") is stops, name
    # A small gain with a wide error goes on.
    for t in R.KINDS[:2]:
        write(tmp_path / "wide", t, {"0.06": 1.0}, sessions=400, jump=6)
    cells = [R.less(R.rows(tmp_path / "wide", t), "0.06", R.TODAY) for t in R.KINDS[:2]]
    m, e = R.together(cells)
    assert R.look(tmp_path / "wide", "0.06") == (m < 0 or m < 0.2 and e < 0.3)
    write(tmp_path / "half", "formula", {}, sessions=200)
    with pytest.raises(SystemExit, match="200 of 400"):
        R.look(tmp_path / "half", "0.06")


def test_the_price_is_the_lowest_safe_one():
    bounds = {"0.06": 11.0, "0.09": 9.0, "0.13": 7.0}
    assert [R.pick(bounds, bar, False) for bar in (11.0, 10.0, 7.5, 5.0)] == ["0.06", "0.09", "0.13", None]
    assert R.pick(bounds, 12.0, True) == "0.09"


def test_practice_knows_other_hands(tmp_path, capsys):
    known = write(tmp_path, "formula", {}, sessions=2)
    R.practice(known, known)
    assert "16 of 16 rows" in capsys.readouterr().out
    other = write(tmp_path / "other", "formula", {"today": 1.0}, sessions=3)
    with pytest.raises(SystemExit, match="OTHER HANDS"):
        R.practice(other, known)
    R.practice(known, tmp_path / "nothing.csv")


def test_bets_are_matched_by_the_spot(tmp_path, capsys):
    for t in R.KINDS:
        path = write(tmp_path, t, {}, sessions=2)
        head = "arm,session,hand,street,live,pot,bet,ours_in,home,move,beats,file_chance,file_most,bb"
        spots = {"1": [(7, 1, "X", 3.0), (8, 1, "X", 1.0), (9, 0, "X", 50.0), (9, 2, "C", 50.0)], "2": [(8, 1, "X", 2.0)], "5": [(8, 1, "X", 2.0), (7, 2, "X", 6.0)]}
        moves = [f"{arm},2000,{hand},{street},1,650,0,0,{home},R429,0.7,0,650,{won}" for arm, x in spots.items() for hand, street, home, won in x]
        Path(f"{path}.moves").write_text("\n".join(["# 0 plain", head, *moves]))
    R.bets(tmp_path)
    lines = [x for x in capsys.readouterr().out.splitlines() if x.startswith("| 0.06")]
    assert [x.split(" | ")[-1] for x in lines] == ["4 |", "4 |", "0 |", "4 |", "4 |", "4 |"]
    assert "+0.50" in lines[0] and "| 0.06, every street: only it | +1.00" in lines[5]


def test_the_known_rows_are_there_and_hold_against_themselves():
    for t in [*R.KINDS, "copies"]:
        path = HERE / "known" / f"{t}.csv"
        assert path.exists(), t
        R.practice(path, path)


def test_the_helper_plays_what_the_page_says():
    helper, page = (HERE / "helper.sh").read_text(), (HERE / "README.md").read_text()
    subprocess.run(["bash", "-n", str(HERE / "helper.sh")], check=True)
    assert f"V0='{V0}'" in helper and f"`{V0}`" in page
    said = subprocess.run(["bash", "-c", "\n".join(x for x in helper.splitlines() if x.startswith(("V0=", "arms()"))) + "\narms TDR"], capture_output=True, text=True, check=True).stdout
    assert said.strip().split(",") == [words + "&kinds=TDR" for words in list(ARMS.values())[1:]]
    seeds = {int(x) for x in re.findall(r"\b1319\d{3}\b", helper)}
    assert seeds == {*range(1319681, 1319687), *range(1319688, 1319692), 1319710}
    assert re.fullmatch(r"[0-9a-f]{40}", (HERE / "engine.txt").read_text().strip())
    assert "helper.sh" in page and "@@" not in page
