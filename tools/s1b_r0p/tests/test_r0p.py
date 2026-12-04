"""R0-P against B0 on the Mac (tools/s1b_r0p/r0p.py) on a stand-in compare.py (fake_compare.py):
the agent and seeds as registered, the check's refusals, a run that stops and goes on, progress,
and the summary's pooling."""
import hashlib
import json
import os
import sys

import pytest

from tools.s1b_r0p import r0p as R

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_compare.py")
HANDS = 60


# --- as registered ---

def test_agent_is_r0_minus_p_memory_mapped():
    with open(os.path.join(ROOT, "docs", "research", "runs", "roadmap", "r0_minus_p.json")) as f:
        frozen = json.load(f)
    assert frozen["file"]["sha256"] == R.SHA256 and frozen["base"]["bytes"] == R.SIZE
    assert frozen["read_rules"] == {"N": "never-all-in"}
    assert R.agent("/m/s.bps", "/t/k200") == "blueprint:/m/s.bps?tables=/t/k200&read=never-all-in&map=1"


def test_tables_and_seeds_as_registered():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import simulate

    assert R.TRAINING == simulate.TUNING_TABLES and R.HELD_OUT == simulate.HELD_OUT_TABLES
    with open(os.path.join(ROOT, "docs", "research", "seeds.json")) as f:
        alloc = {a["name"]: a["seeds"] for a in json.load(f)["allocations"]}
    first, last = alloc["s1b0-r0p-b0-mac"]
    seeds = [R.seed_of(t) for t in R.TABLES] + [R.CHECK_SEED]
    assert seeds == list(range(first, last + 1))
    assert R.HANDS % 6 == 0


# --- the steps on the stand-in ---

@pytest.fixture
def setup(tmp_path):
    strategy = tmp_path / "strategy.bps"
    strategy.write_bytes(b"not Mark 3, a stand-in" * 10)
    tables = tmp_path / "k200"
    tables.mkdir()
    for name in R.TABLE_FILES:
        (tables / name).write_bytes(b"x")
    sha = hashlib.sha256(strategy.read_bytes()).hexdigest()
    base = ["--strategy", str(strategy), "--tables", str(tables), "--work", str(tmp_path / "work"),
            "--compare", FAKE, "--python", sys.executable, "--hands", str(HANDS),
            "--size", str(strategy.stat().st_size), "--sha256", sha]
    return tmp_path, base


def lines(capsys):
    return capsys.readouterr().out.splitlines()


def test_check_passes_and_records_the_machine(setup, capsys):
    tmp, base = setup
    assert R.main(["check"] + base) == 0
    out = lines(capsys)
    assert out[-1] == "DONE: check"
    rec = json.load(open(tmp / "work" / "check.json"))
    assert rec["sha256"] == hashlib.sha256((tmp / "strategy.bps").read_bytes()).hexdigest()
    assert os.path.exists(tmp / "work" / "check-deck.json")


@pytest.mark.parametrize("change, says", [
    (["--sha256", "0" * 64], "this file is not Mark 3"),
    (["--size", "1"], "not Mark 3's file"),
    (["--strategy", "/nowhere/strategy.bps"], "no strategy file"),
])
def test_check_stops_on_the_wrong_file(setup, capsys, change, says):
    _, base = setup
    assert R.main(["check"] + base + change) == 1
    out = lines(capsys)
    assert out[-1].startswith("STOP:") and says in out[-1]


def test_check_stops_without_the_tables(setup, capsys):
    tmp, base = setup
    os.remove(tmp / "k200" / "turn.abs")
    assert R.main(["check"] + base) == 1
    assert "no turn.abs" in lines(capsys)[-1]


def test_run_needs_the_check_first(setup, capsys):
    _, base = setup
    assert R.main(["run"] + base) == 1
    assert "run the check first" in lines(capsys)[-1]


def test_run_stops_and_goes_on_where_it_was(setup, capsys, monkeypatch):
    tmp, base = setup
    work = tmp / "work"
    assert R.main(["check"] + base) == 0
    monkeypatch.setenv("R0P_FAIL_TABLE", "maniacs")
    assert R.main(["run"] + base) == 1
    out = lines(capsys)
    assert out[-1].startswith("STOP: maniacs failed (exit 1)")
    done = [t for t in R.TABLES if (work / f"{t}.json").exists()]
    assert done == list(R.TABLES[:R.TABLES.index("maniacs")])
    # a stale partial file is deleted unread when the table runs again
    (work / "maniacs.part.json").write_text("half")
    R.main(["progress"] + base)
    out = lines(capsys)
    assert out[0] == f"{len(done)} of {len(R.TABLES)} tables done"
    assert any(l.split()[:2] == ["maniacs", "stopped"] for l in out)
    assert any(l.split()[:3] == ["fish247", "not", "started"] for l in out)
    assert R.main(["summary"] + base) == 1  # not finished: a STOP, never a partial figure
    assert lines(capsys)[-1].startswith("STOP: not finished: maniacs, fish247")
    monkeypatch.delenv("R0P_FAIL_TABLE")
    before = {t: (work / f"{t}.json").stat().st_mtime_ns for t in done}
    assert R.main(["run"] + base) == 0
    out = lines(capsys)
    assert out[-1] == "DONE: run"
    assert sum("done already" in l for l in out) == len(done)
    assert all((work / f"{t}.json").stat().st_mtime_ns == before[t] for t in done)
    assert all((work / f"{t}.json").exists() for t in R.TABLES)
    assert not list(work.glob("*.part.json"))
    seeds = [json.load(open(work / f"{t}.json"))["args"]["seed"] for t in R.TABLES]
    assert seeds == [R.seed_of(t) for t in R.TABLES]
    R.main(["progress"] + base)
    assert lines(capsys)[0] == f"{len(R.TABLES)} of {len(R.TABLES)} tables done"


def test_summary_pools_each_set_on_its_own(setup, capsys):
    tmp, base = setup
    assert R.main(["check"] + base) == 0
    assert R.main(["run"] + base) == 0
    capsys.readouterr()
    assert R.main(["summary"] + base) == 0
    out = lines(capsys)
    assert out[-1] == "DONE: summary"
    rec = json.load(open(tmp / "work" / "summary.json"))
    for name, tables in (("training", R.TRAINING), ("held-out", R.HELD_OUT)):
        merged = rec["sets"][name]
        assert sorted(merged["tables"]) == sorted(tables)
        assert merged["all"]["hands"] == HANDS * len(tables)
        values = []
        for t in tables:
            seed = R.seed_of(t)
            values += [-0.2 + 0.05 * ((i * 7 + seed) % 5 - 2) for i in range(HANDS)]
        assert merged["all"]["replayed"]["bb100"] == pytest.approx(100 * sum(values) / len(values))
        assert merged["split_3_dec"]["bb100"] == R.SPLIT[name][0]
    pooled = [l for l in out if l.strip().startswith("pooled")]
    assert len(pooled) == 2 and "3 Dec split -19.4 ± 3.3" in pooled[0]
    assert sum(l.strip().startswith(R.TABLES) for l in out) == len(R.TABLES)


def test_summary_refuses_until_every_table_is_done(setup, capsys):
    tmp, base = setup
    (tmp / "work").mkdir()
    assert R.main(["summary"] + base) == 1
    assert lines(capsys)[-1].startswith("STOP: not finished: mixed, stations")


def test_a_second_run_stops_while_one_is_going(setup, capsys):
    import fcntl

    tmp, base = setup
    assert R.main(["check"] + base) == 0
    with open(tmp / "work" / "run.lock", "w") as held:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert R.main(["run"] + base) == 1
    assert "a run is going already" in lines(capsys)[-1]
    assert not any((tmp / "work" / f"{t}.json").exists() for t in R.TABLES)
