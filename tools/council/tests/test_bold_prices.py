"""The second rented job for the braver council (docs/research/runs/council/bold/prices/play.py): its queue, and how its rows are laid beside the first job's."""
import importlib.util
import io
import os
import subprocess
import sys
import tarfile

import pytest

AT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "docs", "research", "runs", "council", "bold", "prices")


@pytest.fixture
def play(monkeypatch):
    monkeypatch.delenv("SMALL", raising=False)
    spec = importlib.util.spec_from_file_location("bold_prices", os.path.join(AT, "play.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_queue_can_be_played(play):
    pieces = play.queue()
    names = [x["name"] for x in pieces]
    assert len(names) == len(set(names))
    looks = {n for n in names if n.startswith(play.R.LOOKS)}
    assert "notes-small1-fitted-late" in looks and len(looks) == 9
    ways = {x.split("\t")[0] for x in open(os.path.join(AT, "ways.txt"), encoding="utf-8")}
    assert all(s.split(":")[2 if s.startswith("strike") else 1] in ways for x in pieces for s in x["steps"] if s.startswith(("strike:", "lone:")))
    assert all(n == "search" or n in names for x in pieces for n in x["needs"])
    forms = [x["env"] for x in pieces if x["name"].startswith("prices-")]
    assert {(e["KINDS"], e["FIRST"]) for e in forms} == {(kind, str(70000 + 20 * k)) for kind in play.R.KINDS for k in range(20)}
    lone = [x["name"].split("-")[1] for x in pieces if x["name"].startswith("lone-")]
    assert [lone.count(way) for way in ("fitted", "today", "agreed", "averagefitted", "todayfitted")] == [24, 18, 18, 12, 12]


def test_the_searchs_best_is_not_priced_twice(play, tmp_path):
    at = tmp_path / "best-fitted-late-small1-00"
    (at / "notes").mkdir(parents=True)
    (at / "notes" / "n.slots").write_text("0 3 100\n1 5 100\n")
    step = "strike:n:fitted:{}:1320363:300:2"
    assert play.with_notes(step.format("trap-all"), str(at), 0) is None and play.with_notes("plainfile:trap6:1320363:300:2", str(at), 0) is None
    assert play.with_notes(step.format("half6"), str(at), 0) == step.format("half6")
    assert play.with_notes("tables", str(tmp_path / "prices-folk-00"), 0) == "tables"


def rows(folder, name, files):
    with tarfile.open(folder / f"{name}.tar.xz", "w:xz") as tar:
        for at, text in files.items():
            info = tarfile.TarInfo(at)
            info.size = len(text)
            tar.addfile(info, io.BytesIO(text.encode()))


@pytest.mark.parametrize("plain, lone, wrong", [("plain,1,1", 8, None), ("plain,1,2", 8, "plain file's rows differ"), ("plain,1,1", 0, "a session that was there")])
def test_the_rows_stand_beside_the_first_jobs(play, tmp_path, plain, lone, wrong):
    head, was, new = "attacker,session,x\n", tmp_path / "was", tmp_path / "new"
    for at, text in {"forms/folk-00.csv": "arm,session,x\nplain,1,1\ntoday,1,5\n", "safety/lone/today-formula.csv": head + "trap6,0,1\n"}.items():
        (was / at).parent.mkdir(parents=True)
        (was / at).write_text(text)
    new.mkdir()
    rows(new, "prices-folk-00", {"rows/folk-00.csv": f"arm,session,x\n{plain}\nV2-0.26,1,7\n"})
    rows(new, "lone-today-formula-08", {"lone/today-formula.csv": f"{head}trap6,{lone},2\n"})
    if wrong:
        with pytest.raises(SystemExit, match=wrong):
            play.gather(str(new), str(tmp_path / "all"), str(was))
        return
    play.gather(str(new), str(tmp_path / "all"), str(was))
    assert (tmp_path / "all" / "together" / "folk-00.csv").read_text().split() == ["arm,session,x", "plain,1,1", "today,1,5", "V2-0.26,1,7"]
    assert (tmp_path / "all" / "safety" / "lone" / "today-formula.csv").read_text() == head + "trap6,0,1\ntrap6,8,2\n"


def test_late_notes_are_the_ones_after_100_hands(tmp_path):
    """The odds are told after every hand: session 0 is open to three of five at both counts, session 1 only early."""
    odds = tmp_path / "n.odds"
    odds.write_text("".join(f"{s} {h} {me} 0 {9.0 if (h == 5 or s == 0) and me < 4 else 0.0:.3f} 1.0000\n" for s in (0, 1) for h in (5, 100) for me in range(1, 6)))
    told = lambda what: subprocess.run([sys.executable, os.path.join(AT, "read.py"), what, str(odds), "16"], check=True, capture_output=True, text=True).stdout.split("\n")[:-1]
    assert (told("choose"), told("late")) == (["0 0 5", "1 1 5"], ["0 0 100"])
