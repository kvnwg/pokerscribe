"""Step X's program (docs/research/runs/adapting/x): who plays what, the rule, and that nothing is read before it is whole."""
import importlib.util
import io
import json
import subprocess
import tarfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/adapting/x"


@pytest.fixture
def x(monkeypatch, tmp_path):
    monkeypatch.setenv("W", str(tmp_path / "w"))
    monkeypatch.setenv("SET", "1")
    monkeypatch.setenv("HOMEREPO", str(tmp_path))
    spec = importlib.util.spec_from_file_location("step_x", HERE / "x.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def row(number, value, forks=1):
    arm = {"chips": value, "ways": [0.0, value, value], "streets": [0.0, value, 0.0, 0.0], "forks": forks, "odd": 0, "thinking": 1.0, "pricing": 1.0}
    return {"number": number, "hands": 300, "arms": [arm], "each": [[]], "seconds": 1.0, "file": 0.0}


def lay(x, folder, table, sessions, value, engine="e"):
    folder.mkdir(exist_ok=True)
    first = x.MINE["tables"][table]["from"]
    lines = "".join(json.dumps(row(first + n, value + n % 2)) + "\n" for n in sessions).encode()
    head = json.dumps({"engine": engine, "settings": "s", "files": {"five": "f"}}).encode()
    with tarfile.open(folder / f"set-{table}.tar.xz", "w:xz") as tar:
        for name, data in ((f"{table}.0-{len(sessions)}.jsonl", lines), (f"set-{table}.json", head)):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))


def test_every_session_has_a_player_and_nobody_reaches_into_the_next_tables_numbers(x):
    froms = sorted(t["from"] for t in x.MINE["tables"].values())
    want = {}
    for s in x.MINE["sets"].values():
        for t, a, b in s["plays"]:
            assert 0 <= a <= b < froms[1] - froms[0], "one table's numbers run into the next one's"
            want.setdefault(t, set()).update(range(a, b + 1))
    assert set(want) == set(x.MINE["tables"])
    assert all(v == set(range(len(v))) for v in want.values()), "a gap that nobody plays"
    assert set(x.MINE["strangers"] + x.MINE["weak"]) <= set(want)


def test_the_two_bots_differ_in_one_word_and_the_old_one_is_the_frozen_one(x):
    _, new, old = x.bots(x.exam())
    assert new.replace("&unless=odd", "") == old and new != old
    page = (HERE / "../../exam/thinker/FROZEN_FIVE.md").read_text()
    at, cards = x.K.place_of(x.exam(), "five")
    assert old.replace(at, "FILE").replace(cards, "DIR") in page.splitlines()


def test_the_rule_asks_both_groups_and_lets_nobody_pay_much_alone(x):
    fig, good = x.K.Fig, {t: x.K.Fig(0.0, 0.1) for t in x.MINE["tables"]}
    fails = lambda **other: [name for name, _, _, holds in x.verdict({**good, **other}) if not holds]
    assert fails() == []
    assert fails(tiny=fig(-9.0, 0.1), still=fig(-9.0, 0.1)) == [], "the folk are shown, not asked"
    assert fails(amateur=fig(-0.6, 0.1)) == ["the weak kinds together"]        # -0.2 together, less 2.5 errors of 0.058
    assert fails(small=fig(-0.4, 0.1)) == []
    assert fails(bot=fig(0.0, 0.41)) == ["the strangers together", "bot alone"], "a figure too rough to tell is no yes"


def test_nothing_is_read_before_it_is_whole_or_when_machines_disagree(x, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(x, "HERE", str(tmp_path))
    monkeypatch.setitem(x.MINE, "sets", {"1": {"plays": [[t, 0, 5] for t in x.MINE["tables"]]}})
    for t in x.MINE["tables"]:
        lay(x, tmp_path / "rows", t, range(5 if t == "learned" else 6), 30.0)
    with pytest.raises(SystemExit, match="not yet: learned lacks 1 sessions"):
        x.read()
    lay(x, tmp_path / "rows", "learned", range(6), 30.0, engine="another")
    with pytest.raises(SystemExit, match="different settings or engines"):
        x.read()
    lay(x, tmp_path / "rows", "learned", range(6), 30.0)
    x.read()
    assert "Step X says YES" in capsys.readouterr().out


def test_a_reading_before_the_end_needs_half_of_every_table_that_is_asked(x, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(x, "HERE", str(tmp_path))
    monkeypatch.setitem(x.MINE, "sets", {"1": {"plays": [[t, 0, 9] for t in x.MINE["tables"]]}})
    for t in x.MINE["tables"]:
        lay(x, tmp_path / "rows", t, range({"amateur": 4, "tiny": 2}.get(t, 5)), 30.0)
    with pytest.raises(SystemExit, match="not yet: amateur lacks 6 sessions$"):
        x.read(now=True)
    lay(x, tmp_path / "rows", "amateur", range(5), 30.0)
    x.read(now=True)
    assert "Step X says YES" in capsys.readouterr().out


def test_the_rows_are_committed_unread_on_the_branch_that_is_checked_out(x, monkeypatch, tmp_path):
    git = lambda *what, at: subprocess.run(["git", "-C", str(at), *what], check=True, capture_output=True, text=True).stdout
    far, home, w = tmp_path / "far.git", tmp_path / "home", tmp_path / "w"
    subprocess.run(["git", "init", "-q", "--bare", str(far)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "claude/line", str(home)], check=True)
    git("remote", "add", "origin", str(far), at=home)
    git("config", "user.email", "a@example.com", at=home)
    git("config", "user.name", "a", at=home)
    (w / "rows").mkdir(parents=True)
    (w / "rows/learned.0-1.jsonl").write_text("{}")
    monkeypatch.setattr(x, "HOME", str(home))
    x.log("everything is here")
    x.save("ALL DONE")
    assert git("log", "--format=%s", "claude/line", at=far).strip() == "STEP X, set 1: ALL DONE, unread"
    assert "set-1.tar.xz" in git("ls-tree", "-r", "--name-only", "claude/line", at=far)
