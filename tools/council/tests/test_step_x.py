"""Step X's program (docs/research/runs/adapting/x): who plays what, the rule, and that nothing is read before it is whole."""
import importlib.util
import io
import json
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


def test_the_rule_asks_the_strangers_together_and_each_weak_kind(x):
    fig = x.K.Fig
    good = {t: fig(0.0, 0.05) for t in x.MINE["tables"]}
    assert all(x.verdict(good)[1].values())
    assert not x.verdict({**good, "amateur": fig(-0.2, 0.05)})[1]["amateur"]       # -0.2 less 2.5 errors is under -0.3
    one = x.verdict({**good, "small": fig(-0.3, 0.05)})[1]                       # a third of it counts, with the errors of three
    assert one["the strangers together"]
    assert not x.verdict({t: fig(0.0, 0.2) for t in good})[1]["formula"], "a figure too rough to tell is no yes"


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
