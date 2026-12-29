"""The reader of docs/research/runs/council/fitting: the rule, the price, and that nothing is read before every planned session has played."""
import importlib.util
import sys
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[3] / "docs/research/runs/council/fitting"
HEAD = "table,tables,seed,session,hands,arm,played,priced,moves,changed,illegal\n"


@pytest.fixture
def reader(monkeypatch):
    """The reader under a name of its own: other tests know other files by the names that it loads."""
    monkeypatch.setattr(sys, "path", list(sys.path))
    for name in ("read", "bound", "pays"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    spec = importlib.util.spec_from_file_location("fitting_read", FOLDER / "read.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    for name in ("read", "bound", "pays"):
        sys.modules.pop(name, None)


@pytest.mark.parametrize("lead, folk, says", [
    (2.6, None, "YES"),
    (2.4, None, "no: V2 without the fitting stays"),
    (4.0, -2.4, "YES"),
    (4.0, -2.6, "no: it is behind at folk"),
])
def test_the_rule(reader, lead, folk, says):
    each = lead / 5 ** 0.5     # five kinds with an error of 1: the mean's error is 1 / sqrt(5)
    cells = {k: (each, 1.0) for k in reader.KINDS}
    if folk is not None:
        cells = {k: (each + (each - folk) / 4, 1.0) for k in reader.KINDS} | {"folk": (folk, 1.0)}
    assert reader.answer(cells).startswith(says)


def readings(level, more):
    """V2 at 0.6, 0.4 and 0.5; V2F `level` at the first, its worst one, with `more` as the difference on the same deals."""
    return {("small1", "trap6"): {"V2": (0.6, 0.08), "V2F": (level, 0.08), "more": more}, ("small1", "fcpa6"): {"V2": (0.4, 0.08), "V2F": (0.4, 0.08), "more": (0.0, 0.04)},
            ("gives6", "trap6"): {"V2": (0.5, 0.08), "V2F": (0.5, 0.08), "more": (0.0, 0.04)}}


@pytest.mark.parametrize("level, more, pays", [
    (0.7, (0.10, 0.04), 0.22),       # it needs two cents more, and that is no accident
    (0.7, (0.03, 0.04), 0.20),       # less than one error: noise doesn't change the price
    (0.5, (-0.10, 0.04), 0.20),      # a cheaper one doesn't get a lower price: only the fitting is measured
])
def test_the_price(reader, level, more, pays):
    assert reader.price(readings(level, more), cents=lambda s, e: round(s / 5 + 0.07, 2))[0] == pays


def test_a_new_weak_point_of_the_fitting_counts(reader):
    read = readings(0.6, (0.0, 0.04))
    read["gives6", "trap6"]["V2F"], read["gives6", "trap6"]["more"] = (0.9, 0.1), (0.4, 0.1)
    paid, worst, _ = reader.price(read, cents=lambda s, e: round(s / 5 + 0.07, 2))
    assert (paid, worst["V2F"], worst["V2"]) == (0.26, ("gives6", "trap6"), ("small1", "trap6"))


def test_the_bound_is_the_planners(reader):
    assert reader.cents(0.623, 0.077) == 0.19       # ../planner/forms.txt, a credit of 5
    assert reader.cents(0.8, 0.1) > 0.20


def test_the_price_goes_on_where_the_planners_table_ends(reader):
    """The table ends at 0.25. The first reading of the strikes called both councils 0.25, though one loses more: the end of the table, no price."""
    by = [reader.cents(s, 0.114) for s in (0.7, 0.8, 0.9, 1.0, 1.1)]
    assert by == sorted(set(by)) and by[-1] > 0.25
    read = {("gives6", "trap6"): {"V2": (0.913, 0.114), "V2F": (0.978, 0.114), "more": (0.065, 0.035)}}
    paid, _, needs = reader.price(read)
    assert needs["V2F"] > needs["V2"] > 0.25 and paid == round(0.20 + needs["V2F"] - needs["V2"], 2)
    with pytest.raises(AssertionError, match="no price"):
        reader.cents(9.0, 0.1)


def rows(reader, folder, kind, sessions, seed=1318773, pays=0.23):
    v2, v2f = ("&".join(sorted(x)) for x in reader.arms(kind, pays))
    text = HEAD
    for s in sessions:
        won = 3.0 * (s % 5)
        text += "".join(f"{kind},1,{seed},{s},300,{arm},{x:.3f},{p:.3f},10,1,0\n" for arm, x, p in (("plain", won, 0), (v2, won + 3 + s % 3, 3), (v2f, won + 6 + s % 2, 6 + s % 2)))
    (Path(folder) / "chips").mkdir(exist_ok=True)
    (Path(folder) / "chips" / f"{kind}-1-{sessions[0]:03}.csv").write_text(text)


def test_nothing_is_shown_before_all_have_played(reader, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(reader, "PLANNED", {1: dict.fromkeys(reader.KINDS, 12)})
    for kind in reader.KINDS:
        rows(reader, tmp_path, kind, range(6))
    with pytest.raises(AssertionError, match="nothing is read"):
        reader.read_tables([tmp_path])
    assert capsys.readouterr().out == ""
    for kind in reader.KINDS:
        rows(reader, tmp_path, kind, range(6, 12))
    reader.read_tables([tmp_path])
    out = capsys.readouterr().out
    assert "THE ANSWER: YES" in out and "V2F at pays=0.23" in out
    by, _ = reader.tables([tmp_path])
    assert by["gut"]["1318773", 1] == [(pytest.approx(4 / 3), 1.0), (pytest.approx(7 / 3), pytest.approx(7 / 3))]


def test_tables_at_the_first_price_are_never_read(reader, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(reader, "PLANNED", {1: dict.fromkeys(reader.KINDS, 6)})
    for kind in reader.KINDS:
        rows(reader, tmp_path, kind, range(6), pays=0.20)
    with pytest.raises(AssertionError, match="never read"):
        reader.read_tables([tmp_path])
    assert capsys.readouterr().out == ""


def test_another_council_is_refused(reader, tmp_path):
    rows(reader, tmp_path, "folk", range(3))
    path = next((tmp_path / "chips").glob("*.csv"))
    path.write_text(path.read_text().replace("bluffs=agree", "bluffs=off"))
    with pytest.raises(AssertionError):
        reader.tables([tmp_path])


def test_both_are_struck_in_the_same_sessions(reader, tmp_path):
    line = lambda s, h, open_: "".join(f"{s} {h} {me} 0 {9.0 if me < open_ else 0.0} 9.0\n" for me in range(5))
    (tmp_path / "a").write_text(line(0, 5, 3) + line(1, 5, 5) + line(1, 10, 5) + line(2, 5, 2) + line(2, 10, 4))
    (tmp_path / "b").write_text(line(0, 5, 2) + line(1, 5, 1) + line(1, 10, 3) + line(2, 5, 5) + line(2, 10, 5))
    told = reader.slots(tmp_path / "a", tmp_path / "b", 16)
    assert told == [(1, 10), (2, 10)]
