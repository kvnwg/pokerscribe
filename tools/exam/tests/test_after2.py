"""The second rented job of 25 December 2026 (docs/research/runs/exam/after2/): its steps, files and settings, and how another job's folder is taken."""
import importlib.util
import json
import os
import shutil

import pytest

from tools.cloud import settings as cloud
from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam import steps as S

RUNS = os.path.join(J.ROOT, "docs", "research", "runs")
FOLDER = os.path.join(RUNS, "exam", "after2")
STAGES = ("big-tree-409", "big-tree-818", "big-tree-1128")


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def kit(tmp_path, monkeypatch):
    """The job's folder, on a Mac that has the training's record."""
    monkeypatch.setenv("HOME", str(tmp_path))
    m = module("exam_after2_prepare", os.path.join(RUNS, "exam", "after", "prepare.py"))
    m.job(FOLDER)
    big = MC.our_files()["big-tree"]
    made = [{"file": m.load("steps.json")["files"][n]["file"], "bytes": 16501669700 + k, "sha256": str(k) * 64, "iterations": 5} for k, n in enumerate(STAGES)] + [{k: big[k] for k in ("file", "bytes", "sha256")}]
    (tmp_path / "hands-file-2" / "results").mkdir(parents=True)
    record(tmp_path, made)
    m.made = made
    return m


def record(home, made):
    (home / "hands-file-2" / "results" / "s1b-bp2-summary.json").write_text(json.dumps({"complete": True, "training": {"files": made}}))


def step(cfg, name):
    return next(s for s in cfg["steps"] if s["name"] == name)


def test_three_steps_in_the_order_that_was_asked(kit):
    cfg = kit.config()
    assert [(s["name"], s["on"]) for s in cfg["steps"]] == [("small", "yes"), ("where", "yes"), ("longer", "yes")] and cfg["name"] == "after-2"
    assert set(cfg["files"]) == {"big-tree", "r4", "second", *STAGES} and set(cfg["trained"]) == {"stranger"} and cfg["fetched"] == ["b"]
    assert [cfg["files"][n]["sha256"] for n in STAGES] == ["0" * 64, "1" * 64, "2" * 64] and set(cfg["cards"]) == {"k200", "second"}


def test_the_shorter_trainings_come_from_the_trainings_own_record(kit, tmp_path):
    record(tmp_path, [*kit.made[:3], {**kit.made[3], "sha256": "f" * 64}])
    with pytest.raises(SystemExit, match="another training's record"):
        kit.config()
    record(tmp_path, [kit.made[1], kit.made[0], *kit.made[2:]])
    with pytest.raises(SystemExit, match="another training's record"):
        kit.config()
    os.remove(tmp_path / "hands-file-2" / "results" / "s1b-bp2-summary.json")
    with pytest.raises(SystemExit, match="isn't there"):
        kit.config()
    steps = kit.load("steps.json")["steps"]
    step({"steps": steps}, "longer").update(on="no", **{"why off": "told to"})
    assert set(kit.config(steps)["files"]) == {"big-tree", "r4", "second"}      # with that step off nobody asks for the record


def test_the_nine_tables_are_those_of_their_own_page(kit, monkeypatch, tmp_path):
    cfg = kit.config()
    s, F = step(cfg, "longer"), module("four_files_after2", os.path.join(RUNS, "trainer_hands", "full_size", "longer", "four_files.py"))
    job = S.Steps(cfg, str(tmp_path / "d"), text="", blueprint="/bin/blueprint")
    agents = json.loads(job.fill(s, s["runs"][0]["env"]["AGENTS"]))
    read = "&read=" + MC.READ + "&map=1"
    assert [os.path.basename(a.split("?")[0]) for a in agents["files"]] == [x["file"] for x in kit.made] and all(a.endswith(read) for a in agents["files"])
    assert agents["strangers"]["bot"].startswith("plcp:") and all(agents["strangers"][x].endswith(read) for x in ("small", "second"))
    got = F.commands("exam", agents, 64)
    assert len(got) == 9 and {c[c.index("--seed") + 1] for c in got.values()} == {"1316658"} and R.RANGES["tuning"][0] <= F.SEED <= R.RANGES["tuning"][1]
    assert "four_files.py" in s["kit"]["files"] and s["runs"][1]["to"] == "answer.txt"
    # As the third exam seated the same players.
    then = MC.version("big-tree", *(cfg["files"]["big-tree"][k] for k in ("file", "bytes", "sha256")), 1316713, reader=True)["agents"]
    assert [cfg["agents"][n] for n in ("big-tree", "stranger", "second", "b")] == [then[n] for n in ("big-tree", "stranger", "second", "bot")]


def test_the_small_file_goes_out_only_after_a_clean_check(kit, tmp_path):
    s = step(kit.config(), "small")
    assert [r["cmd"][2] for r in s["runs"]] == ["look", "make", "check"] and s["keep"] == {s["runs"][1]["cmd"][-1]: "big-tree-small.bps"}
    (tmp_path / "after-small--check.json").write_text(json.dumps({"numbers": 1234567, "different": 0, "the_same": True}))
    (tmp_path / "after-small--make.json").write_text(json.dumps({"old_bytes": 16.5e9, "small_bytes": 1.3e9, "times_smaller": 12.7}))
    assert "all 1,234,567 numbers" in kit.small(str(tmp_path))[0]


def test_the_step_about_bs_lead_is_that_of_its_page(kit):
    top = os.path.join(RUNS, "outside_bot", "where")
    with open(os.path.join(top, "step.json"), encoding="utf-8") as f:
        assert step({"steps": kit.load("steps.json")["steps"]}, "where") == json.load(f)      # its author's own step, nothing changed
    s = step(kit.config(), "where")
    seeds = [r["env"][k] for r in s["runs"] for k in ("SEED", "FRESH", "CARDS") if k in r["env"]]
    assert [r["cmd"][1] for r in s["runs"]] == ["{kit}/run.sh", "{kit}/sizes.sh", "{kit}/after.sh"] and seeds == ["1318170", "1318170", "1318172", "1318176"]
    assert set(s["kit"]["files"]) == {"run.sh", "sizes.sh", "after.sh", "read.py"}
    for r in s["runs"]:     # its script reads every one of these names, so none was renamed there
        with open(os.path.join(top, r["cmd"][1].rsplit("/", 1)[1]), encoding="utf-8") as f:
            said = f.read()
        assert all("$" + k in said or "${" + k in said for k in r["env"])


def test_its_settings_are_its_own(kit, tmp_path):
    (tmp_path / kit.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s@p.iam.gserviceaccount.com\nRUN_NAME=old\n")
    assert kit.settings(str(tmp_path)) == "ready: small, where, longer" and (kit.SETTINGS, kit.CONFIG) == ("cloud-after-2.env", "after-2.json")
    s = cloud.load(str(tmp_path / kit.SETTINGS), environ={}, require_file=True)
    assert s.RUN_NAME == "after-2" and 0 < s.BUDGET_USD <= 4 and s.DELETE_WHEN_FINISHED
    got = kit.env(str(tmp_path / kit.SETTINGS))
    assert got["REUSE_ARTIFACTS"].split(",") == ["exam-trial-1:exam-stranger.bps" if n == "stranger" else ({"second": "stranger2:", "r4": "six-lean-1:"}.get(n, "hands-file-2:")) + kit.files(STAGES)[n]["file"]
                                                 for n in (*json.loads((tmp_path / kit.CONFIG).read_text())["files"], "stranger")]
    files = got["TRAINER_FILES"].split(",")
    assert set(files) == {"~/abstraction/k200", "~/abstraction/k200-second", "docs/research/runs/outside_bot/where", "docs/research/runs/trainer_hands/full_size/longer"}
    assert len({os.path.basename(f) for f in files}) == 4


def test_every_step_can_run_into_its_limit_and_the_next_one_still_starts(kit):
    said = kit.price()
    cost, cap = (float(x.split()[0].rstrip(",")) for x in said.rsplit("$", 2)[1:])
    assert cost < 2.5 and cap == 4 and said.count(": on,") == 3
    minutes = cap / kit.PRICE * 60 - 15 - kit.load("steps.json")["start"]
    for s in kit.load("steps.json")["steps"]:
        assert 0 < s["expects"] <= s["minutes"] <= s["limit"] and s["minutes"] < minutes
        minutes -= s["limit"]


def test_the_page_shows_each_steps_own_answer(kit, tmp_path):
    for n in ("small", "where", "longer"):
        (tmp_path / f"after-{n}.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 60}))
    (tmp_path / "after-longer--answer.txt").write_text("| a |\n\n**DON'T BUY: no gain worth the money**\n")
    for n in ("reading", "reading-places", "reading-after"):
        (tmp_path / f"after-where--{n}.txt").write_text(f"about {n}")
    page = kit.result(str(tmp_path))
    assert "# The rented job after-2" in page and "**DON'T BUY: no gain worth the money**" in page and "about reading-after" in page
    assert "COULDN'T BE READ" in page.split("## where")[0]      # `small` said done and left no check


# --- how another session adds a job ---

def test_any_folder_with_its_own_steps_and_settings_is_a_job(kit, tmp_path):
    mine = tmp_path / "council-1"
    mine.mkdir()
    with pytest.raises(SystemExit, match="RUN_NAME"):
        kit.job(str(mine))
    with open(os.path.join(FOLDER, "cloud-after-2.env.example"), encoding="utf-8") as f:
        (mine / "cloud-council-1.env.example").write_text(f.read().replace("RUN_NAME=after-2", "RUN_NAME=council-1"))
    (mine / "steps.json").write_text(json.dumps({
        "agents": {"mine": "council:{big-tree}&map=1&kinds=GTDR"},
        "steps": [{"name": "price", "about": "a step of its own", "on": "yes", "expects": 1, "minutes": 1, "limit": 2, "needs": ["big-tree"], "build": [["folk", "example", "seats"]],
                   "known": [{"name": "k", "cmd": ["true"]}], "runs": [{"to": "one.jsonl", "cmd": ["{program:seats}", "--agent", "{agent:mine}", "--seed", "1317844"]}]}]}))
    (mine / "known.json").write_text(json.dumps({"k": {"rows": [[1.0]]}}))
    (mine / "readers.py").write_text("READERS = {'price': lambda folder: ['my own words']}\n")
    kit.job(str(mine))
    cfg = kit.config()
    assert (cfg["name"], kit.SETTINGS, kit.CONFIG) == ("council-1", "cloud-council-1.env", "council-1.json") and set(cfg["agents"]) >= {"mine", "big-tree"} and cfg["steps"][0]["known"][0]["rows"] == [[1.0]]
    (tmp_path / "got").mkdir()
    (tmp_path / "got" / "after-price.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 60}))
    assert "my own words" in kit.result(str(tmp_path / "got"))
    kit.job(os.path.join(RUNS, "exam", "after"))
    assert kit.NAME == "after-1" and [s["name"] for s in kit.config()["steps"]] == ["folk", "br6"]
    shutil.rmtree(mine)
