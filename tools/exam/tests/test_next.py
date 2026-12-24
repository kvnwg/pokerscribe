"""The next exam's kit (docs/research/runs/exam/next/): one new file against today's best, from its training's record to the answer."""
import importlib.util
import json
import os

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "next")
FILE = {"file": "big-tree-8136000000.bps", "bytes": 16500000000, "sha256": "ab" * 32, "iterations": 8136000000}
DONE = {"complete": True, "outcome": {"end": "trained", "exam": FILE["file"]}, "training": {"files": [{**FILE, "file": "early.bps"}, FILE]}}


@pytest.fixture
def kit(monkeypatch, tmp_path):
    spec = importlib.util.spec_from_file_location("exam_next_prepare", os.path.join(FOLDER, "prepare.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    monkeypatch.setattr(MC, "NEXT", str(tmp_path / "file.json"))
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s\nRUN_NAME=old\n")
    return m


def record(folder, **change):
    (folder / "s1b-bp2-summary.json").write_text(json.dumps({**DONE, **change}))
    return str(folder)


def test_the_new_file_comes_from_the_trainings_own_record(kit, tmp_path):
    with pytest.raises(SystemExit, match="file DIR"):
        kit.config()
    for change in ({"complete": False}, {"outcome": {"end": "too slow"}}, {"outcome": None, "training": None},
                   {"outcome": {"end": "trained", "exam": "early.bps"}}):
        assert kit.file(record(tmp_path, **change)).endswith("stop") and not os.path.exists(MC.NEXT)
    assert "NO WHOLE FILE" in kit.file(record(tmp_path, training={"files": [{**FILE, "sha256": "ab"}]}))
    assert kit.file(record(tmp_path)).startswith("wrote ")
    assert kit.new_file() == {"name": "big-tree", "file": FILE["file"], "bytes": FILE["bytes"], "sha256": FILE["sha256"], "run": "big-tree-1"}
    assert "already exists" in kit.file(record(tmp_path))


def test_each_kits_file_comes_from_its_own_run(kit, tmp_path):
    from tools.cloud import settings as cloud
    for kind, folder in (("big-tree", "big_tree/cloud-big-tree.env.example"), ("hands-file", "trainer_hands/full_size/cloud-hands-file.env.example")):
        kit.file(record(tmp_path, kind=kind))
        example = cloud.load(os.path.join(FOLDER, "..", "..", folder), environ={}, require_file=True)
        assert kit.new_file()["run"] == example.RUN_NAME == kit.TRAININGS[kind]
        os.remove(MC.NEXT)


def test_the_config(kit, tmp_path):
    kit.file(record(tmp_path))
    cfg = kit.config()
    J.check_config(cfg)
    assert (cfg["best"], cfg["fixed"], cfg["pool"]) == ("r4", "r-plus", ["r4", "stranger", "outside", "second"])
    assert cfg["files"]["big-tree"]["sha256"] == FILE["sha256"] and len(R.full_strangers(cfg)) == 2 and cfg["both_seatings"] and cfg["old_tables"]
    # Never played: the first real exam had 1,316,710 to 1,316,712, and 704 to 709 are kept for the trial.
    assert cfg["seeds"] == {"test": [1316713, 1316714], "attack": 1316715}
    trees = {R.PREFIX + "sources.json": {"trees": {**dict.fromkeys(cfg["files"], "lean"), "big-tree": "mwi"}}}
    assert J.own_trees(cfg, trees) == {"big-tree": "r-plus"}


def test_the_settings_and_the_files(kit, tmp_path, monkeypatch):
    kit.file(record(tmp_path))
    assert kit.settings(str(tmp_path)) == "ready" and "already exists" in kit.settings(str(tmp_path))
    got = dict(x.split("=", 1) for x in (tmp_path / kit.SETTINGS).read_text().splitlines() if "=" in x and x[0] != "#")
    assert (got["PROJECT"], got["RUN_NAME"], got["BUDGET_USD"]) == ("p", "exam-next-1", "4.00") and got["TRAINER_CONFIG"] == str(tmp_path / kit.CONFIG)
    cfg = json.loads((tmp_path / kit.CONFIG).read_text())
    there = {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")}
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps"} == there
    assert f"big-tree-1:{FILE['file']}" in got["REUSE_ARTIFACTS"]
    changed, size = [], {f["file"]: f["bytes"] for f in cfg["files"].values()}

    def run(cmd, **_):
        if cmd[0] == "git":
            out = "abc1234" if cmd[1] == "log" else "\n".join(f"?? {x}" for x in changed if any(x.startswith(p) for p in cmd[4:]))
        else:
            assert cmd[:4] == ["gcloud", "storage", "ls", "-l"] and cmd[4].startswith("gs://secret-bucket/runs/")
            out = f"  {size.get(cmd[4].rsplit('/', 1)[1], 7)}  2026-12-24T00:00:00Z  {cmd[4]}"
        return kit.subprocess.CompletedProcess(cmd, 0, out + "\n", "")

    monkeypatch.setattr(kit.subprocess, "run", run)
    said = kit.files(str(tmp_path))
    assert said.endswith("all 6 files are there") and "secret" not in said
    size[FILE["file"]] = 5
    assert kit.files(str(tmp_path)).endswith("1 WRONG: stop")
    assert kit.sources(str(tmp_path)) == "sources match: commit abc1234, and the new file's file.json is in it"
    changed.append("tools/exam/job.py")
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"
    changed.clear()
    monkeypatch.setattr(MC, "BEST", "r-plus")       # another checkout would make another config
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def answer(kit, gains, own=None, **more):
    """The kit's answer on made-up results. ``own``: BR6 on the new file, which then plays another tree."""
    cfg = M.config()
    got = M.good_exam(cfg, gains, **more)
    if own is not None:
        got["exam-sources.json"]["trees"]["new"] = "bigger"
        got[R.br6_name("new")] = own
    return " ".join(kit.outcome(cfg, got))


def test_the_answer(kit):
    said = answer(kit, {"weak": 2.0, "strong": 0.1})
    assert said.startswith("**new is adopted.** It clearly beats best at the weak tables, and fails nothing. It is today's best from now on, no longer best.")
    assert '`BEST = "new"`' in said
    assert "**new isn't shown to be better.**" in answer(kit, {"all": 0.0}) and "best stays today's best" in answer(kit, {"all": 0.0})
    assert "**new is refused.**" in answer(kit, {"all": 2.0}, fcpa6=30.0)
    assert "can't be trusted" in answer(kit, {"all": 2.0}, pot=1.0)
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 2.0})
    assert kit.outcome(cfg, M.without(got, R.play_name("versions", 2, "formula")))[0].startswith("No answer yet: not yet")
    # Better than the fixed file, but not than today's best: not adopted.
    assert "**new isn't shown to be better.**" in answer(kit, {"all": 0.0, ("fixed", "all"): 3.0})


def test_br6_in_the_new_tree_can_hold_the_switch(kit):
    for own, words in (({"value": 9.9, "se": 0.5}, "+4.90 more: not over 5, so it can be switched"),
                       ({"value": 10.1, "se": 0.5}, "+5.10 more: over 5. The owner sees that first"),
                       ({"why": "it needs about 114 GB of memory and 90 GB are free"}, "wasn't read, because it needs about 114 GB"),
                       ({"tries": 1}, "it isn't done yet")):
        said = answer(kit, {"all": 2.0}, own)
        held = own.get("value") != 9.9
        assert words in said and "**new is adopted.**" in said and ("**Not switched yet.**" in said) == held == ("Until then best stays today's best" in said)


def test_one_more_attacker_is_said_beside_the_answer(kit, tmp_path):
    kit.file(record(tmp_path))
    cfg = kit.config()
    assert cfg[J.MORE] == {"setting": "off6", "against": ["big-tree", "r4"], "deals": 100000, "seed": 1317254}
    assert kit.one_more(cfg, {}) == ["Reported only: off6 wasn't read, because it isn't done yet."]
    wins = {pot: {"big-tree": [40.0 + i, 0.5], "r4": [38.0, 0.5], "more": {"r4": [2.0 + i, 0.6]}} for i, pot in enumerate(J.POTS)}
    said = kit.one_more(cfg, {"exam-more-off6.json": {**cfg[J.MORE], "wins": wins}})[0]
    assert "wins +40.00 ± 0.50 from big-tree and +38.00 ± 0.50 from r4" in said and "+4.00 ± 0.60 (limped pots of three or more)" in said and said.endswith("It decides nothing.")
    assert "because it failed" in kit.one_more(cfg, {"exam-more-off6.json": {"why": "it failed (x)"}})[0]
    assert kit.one_more({}, {}) == []


def test_the_chances_page_plays_the_real_exam():
    spec = importlib.util.spec_from_file_location("exam_next_chances", os.path.join(FOLDER, "chances.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rng = m.random.Random(1)
    assert m.chances(m.CASES["1. As in the lab"], 40, rng)["adopt"] > 0.9
    assert m.chances({**m.CASES["1. As in the lab"], "fcpa6": 20.0}, 40, rng)["fails fcpa6"] > 0.9
