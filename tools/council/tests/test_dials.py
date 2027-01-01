"""The kit of all small dials (docs/research/runs/council/rest/dials): who plays what, and what its reader says."""
import importlib
import io
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "docs/research/runs/council/rest/dials"
sys.path.insert(0, str(HOME))
import dials  # noqa: E402


@pytest.fixture
def look(monkeypatch):
    """The module as the words in front of it make it."""
    def fresh(**words):
        for k in ("SECOND", "ROUNDS", "HANDS", "DEALS"):
            monkeypatch.delenv(k, raising=False)
        for k, x in {"FIVE": "FILE", "CARDS": "DIR", "MEND": "MEND", "BIN": "dials", **words}.items():
            monkeypatch.setenv(k, str(x))
        return importlib.reload(dials)
    return fresh


def test_the_base_bot_is_the_one_of_its_page(look):
    d = look()
    _, file, _, _, _, _, _, _, _, _, _, base, on, *forms = d.command("folk", 9000, "OUT")
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text()
    frozen = next(x for x in page.splitlines() if x.startswith("council:"))
    assert f"council:{file}&{base}" == frozen.replace("&ahead=", "&deals=2&margin=0.7&ahead=") and "deals=2" not in frozen
    assert f"council:{file}&{on}" == frozen.replace("&ahead=12:2&trust=10:0.2", "")
    assert tuple(forms) == d.FORMS and len(set(d.FORMS)) == len(d.FORMS)


@pytest.mark.parametrize("n", [1, 12, 17])
def test_every_evening_is_played_once(look, n):
    d = look()
    played, loads = [], []
    for m in range(1, n + 1):
        mine, load = d.share(m, n)
        played += mine
        loads = load
    assert sorted(played) == sorted(d.evenings()) and len(played) == 5 * d.FIRST["rounds"]
    assert max(loads) < 1.1 * sum(loads) / n


def test_the_second_look_has_evenings_of_its_own(look):
    first, second = look(), None
    had = {(t, n, first.command(t, n, "")[4]) for t, n in first.evenings()}
    second = look(SECOND="margin=0.5 say=G:2")
    now = {(t, n, second.command(t, n, "")[4]) for t, n in second.evenings()}
    assert not {x[:2] for x in had} & {x[:2] for x in now} and not {x[2] for x in had} & {x[2] for x in now}
    assert second.command("gut", 9500, "")[13:] == ["margin=0.5", "say=G:2"]


def rows(d, folder, worth, leave_out=None):
    """An evening of one open decision: each form has a move of its own that is worth so many blinds, give or take one."""
    for t, n in d.evenings():
        if (t, n) == leave_out:
            continue
        x = [worth(f, t) for f in d.forms]
        x = [0.0] + [0.0 if a is None else a + (-1) ** (n >> i % 4) for i, a in enumerate(x)]
        cells = ["5", "1", "0", "3", "0", "1", "1.0", "10.0", "20.0", "|".join("f" for _ in x), "|".join(f"{a:.4f}" for a in x), "|".join("0.1" for _ in x), "".join(chr(97 + i) for i in range(len(x)))]
        (folder / f"{t}-{n}.csv").write_text("# base " + " ".join(d.forms) + "\n" + ",".join(cells) + "\n")


def test_the_reader_reads_only_what_is_whole_and_keeps_to_the_rule(look, tmp_path, capsys):
    d = look()
    worth = {"margin=1": -14.4, "margin=0.5": 6, "say=G:2": 9, "hedge=0": 9, "say=T:2": 2.5}      # blinds an evening: a third of it is bb/100

    def each(form, table):
        return -9 if (form, table) == ("say=G:2", "gut") else worth.get(form)
    rows(d, tmp_path, each, leave_out=("gut", 9003))
    with pytest.raises(SystemExit, match="NOT WHOLE.*1 evenings.*gut"):
        d.read(tmp_path)
    assert "±" not in capsys.readouterr().out
    rows(d, tmp_path, each)
    d.read(tmp_path)
    said = capsys.readouterr().out
    assert "THE CHAIR AGREES" in said
    assert "GO ON to the second look: hedge=0, margin=0.5\n" in said      # G's double say loses at gut, T's wins less than 1
    assert "hedge=0 loosens the safety" in said and "TO THE EXAM" not in said
    assert "SECOND=hedge=0~~margin=0.5~~margin=0.5&hedge=0\n" in said      # and the cross of the two, which nobody asked yet
    worth.update({"margin=0.35": 8, "margin=0.35&hedge=0": 15, "margin=0.35&hedge=0&door=0.01": 15.1})
    rows(d, tmp_path, each)
    d.read(tmp_path)
    assert "SECOND=margin=0.35&hedge=0~~hedge=0~~margin=0.35~~margin=0.5\n" in capsys.readouterr().out      # the door adds nothing to the two


def test_the_second_look_names_one(look, tmp_path, capsys):
    d = look(SECOND="margin=0.5 say=G:2 margin=0.5&say=G:2", ROUNDS=40)
    rows(d, tmp_path, lambda f, t: {"margin=0.5": 6, "say=G:2": 4}.get(f, 6.0))
    d.read(tmp_path)
    assert "TO THE EXAM: margin=0.5\n" in capsys.readouterr().out      # the cross wins as much, and no more
    rows(d, tmp_path, lambda f, t: {"margin=0.5": 6, "say=G:2": 4}.get(f, 9.0))
    d.read(tmp_path)
    assert "TO THE EXAM: margin=0.5&say=G:2\n" in capsys.readouterr().out


def test_the_rule_to_the_letter(look):
    d = look()
    by = lambda weak, folk=(0, 1), gut=(0, 1): {"weak": weak, "folk": folk, "gut": gut}
    assert d.holds(by((1.0, 0.4)), 2.5) and not d.holds(by((0.9, 0.1)), 2.5) and not d.holds(by((1.2, 0.5)), 2.5)
    assert not d.holds(by((5, 1), folk=(-2, 1)), 2.5) and not d.holds(by((5, 1), gut=(-2.1, 1)), 2.5) and d.holds(by((5, 1), folk=(-1.9, 1)), 2.5)
    assert d.unsafe("margin=1") == [] and d.unsafe("say=G:2") == [] and all(d.unsafe(x) for x in d.LOOSER)


def test_machines_whose_practice_differs_are_named(look, tmp_path):
    d = look()
    for m, said in ((1, b"gut 1"), (2, b"gut 1"), (3, b"gut 2")):
        with tarfile.open(tmp_path / f"machine-{m}-of-3.tar.xz", "w:xz") as z:
            info = tarfile.TarInfo("./practice.txt")
            info.size = len(said)
            z.addfile(info, io.BytesIO(said))
    with pytest.raises(SystemExit, match="PRACTICE HANDS DIFFER.*machine-3-of-3"):
        d.read(tmp_path)


def test_the_kit_says_where_it_stands_before_it_was_ever_started(tmp_path):
    env = {**os.environ, "HOME": str(tmp_path)}
    done = subprocess.run(["bash", str(HOME / "play.sh"), "look"], env=env, capture_output=True, text=True, check=True)
    assert "Nothing was started here yet" in done.stdout
    done = subprocess.run(["bash", str(HOME / "play.sh")], env={**env, "MACHINE": "1/17", "BRANCH": "main", "COMMIT": "0" * 40}, capture_output=True, text=True)
    assert done.returncode and "NOT STARTED" in done.stdout
