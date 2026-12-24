"""The first real exam's kit (docs/research/runs/exam/first/): its config, its settings, and its rule for two versions."""
import importlib.util
import json
import os

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "first")
SECOND = os.path.join(FOLDER, "second-made-up.json")


@pytest.fixture
def kit(monkeypatch):
    spec = importlib.util.spec_from_file_location("exam_first_prepare", os.path.join(FOLDER, "prepare.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    monkeypatch.setattr(m, "config", lambda: json.loads(json.dumps(MC.first(SECOND))))
    return m


def test_the_config(kit, tmp_path):
    cfg = kit.config()
    J.check_config(cfg)
    assert [n for n in cfg["rows"] if cfg["rows"][n].get("group") == "versions"] == ["l4096", "r4"]
    assert cfg["strangers"] == ["stranger", "outside", "second"] and len(R.full_strangers(cfg)) == 2
    assert cfg["both_seatings"] and cfg["old_tables"] and cfg["b0"] and cfg["attack"] == {"fcpa6": 100000, "wide-t": 22000}
    assert cfg["seeds"] == {"test": [1316710, 1316711], "attack": 1316712}      # never used by the trial or kept for it
    # BR6 is asked for both. L4096 plays another tree, so there it is the last step and only reported.
    assert R.row_config(cfg, "l4096")["br6"] is R.row_config(cfg, "r4")["br6"] is True
    trees = {R.PREFIX + "sources.json": {"trees": {**dict.fromkeys(cfg["files"], "lean"), "l4096": "limps"}}}
    assert J.own_trees(cfg, trees) == {"l4096": "r-plus"} and "r-plus" in J.answered(cfg)
    # Both sit at the same tables on the same cards, and nothing is trained again.
    assert all(sorted(x["arms"]) == ["l4096", "r-plus", "r4"] for x in J.plays(cfg) if x["group"] == "versions")
    assert {len(x["sha256"]) for x in cfg["trained"].values()} == {64}
    with pytest.raises(SystemExit, match="second stranger"):
        MC.first(str(tmp_path / "file.json"))


def test_the_settings(kit, tmp_path):
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=s\nRUN_NAME=old\n")
    assert kit.settings(str(tmp_path)) == "ready"
    got = dict(x.split("=", 1) for x in (tmp_path / kit.SETTINGS).read_text().splitlines() if "=" in x and x[0] != "#")
    assert (got["PROJECT"], got["RUN_NAME"], got["BUDGET_USD"]) == ("p", "exam-first-1", "4.00")
    assert got["TRAINER_CONFIG"] == str(tmp_path / kit.CONFIG) and "k200-second" in got["TRAINER_FILES"]
    cfg = json.loads((tmp_path / kit.CONFIG).read_text())
    there = {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")}
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps", "s1b-bp2-stage-s4096.json"} == there
    assert "already exists" in kit.settings(str(tmp_path))


def test_the_sources_may_have_an_uncommitted_stranger_and_nothing_else(kit, tmp_path, monkeypatch):
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=s\n")
    kit.settings(str(tmp_path))
    changed = []

    def git(cmd, **_):
        out = "abc1234" if cmd[1] == "log" else "\n".join(f"?? {x}" for x in changed if any(x.startswith(p) for p in cmd[4:]))
        return kit.subprocess.CompletedProcess(cmd, 0, out + "\n", "")

    monkeypatch.setattr(kit.subprocess, "run", git)
    assert kit.sources(str(tmp_path)) == "sources match: commit abc1234, and the second stranger's file.json is in it"
    changed.append(kit.STRANGER)
    assert kit.sources(str(tmp_path)).endswith("isn't committed yet") and os.path.join(J.ROOT, kit.STRANGER) == MC.SECOND
    changed.append("tools/exam/job.py")
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"
    changed.clear()
    cfg = kit.config()
    monkeypatch.setattr(kit, "config", lambda: {**cfg, "threads": 1})       # another checkout would make another config
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def test_the_files_step_names_no_bucket(kit, tmp_path, monkeypatch):
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s\n")
    kit.settings(str(tmp_path))
    size = {f["file"]: f["bytes"] for f in kit.config()["files"].values()}

    def gcloud(gone="", other=""):
        def run(cmd, **_):
            name = cmd[-1].rsplit("/", 1)[1]
            assert cmd[:4] == ["gcloud", "storage", "ls", "-l"] and cmd[4].startswith("gs://secret-bucket/runs/")
            if name == gone:
                return kit.subprocess.CompletedProcess(cmd, 1, "", f"ERROR: {cmd[-1]} matched no objects")
            n = size.get(name, 7) + (name == other)
            return kit.subprocess.CompletedProcess(cmd, 0, f"  {n}  2026-12-24T00:00:00Z  {cmd[-1]}\nTOTAL: 1 objects, {n} bytes\n", "")
        return run

    monkeypatch.setattr(kit.subprocess, "run", gcloud())
    assert kit.files(str(tmp_path)).endswith("all 7 files are there")
    monkeypatch.setattr(kit.subprocess, "run", gcloud(gone="made-up.bps", other="route-l-4096000000.bps"))
    said = kit.files(str(tmp_path))
    assert "made-up.bps: NOT THERE" in said and "WRONG SIZE" in said and said.endswith("2 WRONG: stop") and "secret" not in said


def test_the_owner_sees_br6_in_the_other_tree_before_the_base_is_switched(kit):
    mine, base = R.br6_name("l4096"), {R.br6_name("r-plus"): {"value": -1.0, "se": 0.4}}
    for own, words in (({"value": 3.9, "se": 0.5}, "+4.90 more: not over 5, so the base can be switched"),
                       ({"value": 4.1, "se": 0.5}, "+5.10 more: over 5. The owner sees that first"),
                       ({"why": "it was started 2 times and never came to its end"}, "wasn't read, because it was started 2 times"),
                       ({"tries": 1}, "it isn't done yet"), (None, "it isn't done yet")):
        said = kit.switch({**base, **({mine: own} if own else {})})[0]
        assert words in said and said.startswith("**Not switched yet.**") == (own is None or own.get("value") != 3.9)


def test_which_of_two_adopted_files_is_the_base(kit, monkeypatch):
    f = R.Fig
    assert kit.ahead(f(0.5, 0.1), f(-9.0, 0.1))[0] == "l4096"      # strong players come first
    assert kit.ahead(f(-0.5, 0.1), f(9.0, 0.1))[0] == "r4"
    assert kit.ahead(f(0.1, 0.1), f(3.0, 0.1))[0] == "l4096"       # a draw there: the weak tables
    assert kit.ahead(f(0.1, 0.1), f(0.1, 0.1))[0] == "r4"          # a draw everywhere: the one BR6 has seen
    says = {}
    monkeypatch.setattr(R, "reading", lambda cfg, got: {"faults": says.get("faults", []), "rows": {
        n: {"judged": {"verdict": says[n]}} for n in ("l4096", "r4")}})
    monkeypatch.setattr(kit, "direct", lambda cfg, got, part: f(1.0, 0.1))
    for a, b, words in (("adopt", "adopt", "new base is l4096"), ("don't adopt", "adopt", "new base is r4"),
                        ("don't adopt", "don't adopt", "R+ stays"), ("adopt", "not yet", "No answer yet"), (R.READY, R.READY, "No answer yet")):
        says.update(l4096=a, r4=b)
        assert words in kit.outcome({}, {})[0]
    says["faults"] = ["the known reading didn't repeat"]
    assert "can't be trusted" in kit.outcome({}, {})[0]


def test_the_direct_comparison_is_on_the_same_cards(kit):
    cfg, got = kit.config(), {}
    for k in (1, 2):
        for t in cfg["pool"]:
            # arms r-plus, l4096, r4: l4096 - r4 is +2 a session at every table
            got[R.play_name("versions", k, t)] = {"names": ["r-plus", "l4096", "r4"], "sessions": 100, "minus": [
                {"a": 0, "b": 1, "sums": [0, 1]}, {"a": 0, "b": 2, "sums": [0, 1]}, {"a": 1, "b": 2, "sums": [200.0, 100 * 104.0]}]}
    d = kit.direct(cfg, got, "strong")
    assert d.mean == pytest.approx(2.0) and d.se == pytest.approx(10 / 99 ** 0.5 / 8 ** 0.5, rel=0.02)
    assert kit.direct(cfg, got, "weak") is None
