"""The council's exam (docs/research/runs/exam/council/): its settings, its config, its kit, and what the page says."""
import importlib.util
import json
import os

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "council")
WITHOUT = "salt=1&home=seat&asked=12&set=0&notes=off&gate=off&hedge=0.6"
WITH = "salt=1&home=seat&asked=12&set=0&notes=on&gate=on&hedge=0.6"
MADE_UP = {"options": WITHOUT, "frozen in": "abc1234", "fakes weakness": "made up, +1.0 ± 0.5", "owner on memory": ""}


def program(name):
    spec = importlib.util.spec_from_file_location(f"exam_council_{name}", os.path.join(FOLDER, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def filled(monkeypatch, tmp_path):
    """Fills the settings, made up, in place of the repository's own file."""
    def fill(**change):
        (tmp_path / "settings.json").write_text(json.dumps({**MADE_UP, **change}))
        return MC.council()
    monkeypatch.setattr(MC, "COUNCIL", str(tmp_path / "settings.json"))
    return fill


def refused(fill, **change):
    with pytest.raises(SystemExit) as e:
        fill(**change)
    return str(e.value)


def test_no_config_while_the_settings_are_empty(filled, tmp_path):
    empty = {k: "" for k in MADE_UP}
    assert "options, frozen in, fakes weakness still empty" in refused(filled, **empty)
    for one in ("options", "frozen in", "fakes weakness"):
        assert f"{one} still empty" in refused(filled, **{one: " "})
    (tmp_path / "settings.json").write_text("{}")
    with pytest.raises(SystemExit, match="each in quotes"):
        MC.main(["council", str(tmp_path / "out.json")])
    assert not (tmp_path / "out.json").exists()


def test_the_repositorys_own_settings_are_empty_or_whole():
    """Empty until the council's session has frozen them. Then this test holds them to the same rules as any."""
    with open(MC.COUNCIL, encoding="utf-8") as f:
        mine = json.load(f)
    if any(mine.values()):
        J.check_config(MC.council())
    else:
        with pytest.raises(SystemExit, match="still empty"):
            MC.council()


def test_settings_that_are_refused(filled):
    for wrong, words in (("&limit=250", "limit=250 isn't allowed"), ("&kinds=GTD", "kinds=GTD isn't allowed"), ("&tables=k", "tables=k isn't allowed"),
                         ("&salt=2", "one named twice"), ("&loudest=loud", "loudest=loud isn't allowed")):
        assert words in refused(filled, options=WITHOUT + wrong)
    assert "hedge not named" in refused(filled, options=WITHOUT.replace("&hedge=0.6", ""))
    assert "home=salt isn't allowed" in refused(filled, options=WITHOUT.replace("seat", "salt"))
    assert "both on (with memory) or both off" in refused(filled, options=WITHOUT.replace("gate=off", "gate=on"))
    assert "the commit" in refused(filled, **{"frozen in": "today"})
    # With memory the attackers only meet the file underneath: the owner says first that this is enough.
    assert "owner on memory" in refused(filled, options=WITH)


def test_the_config(filled):
    for options, words, memory in ((WITHOUT, "", False), (WITH + "&loudest=1", "yes, 24 December", True)):
        cfg = filled(options=options, **{"owner on memory": words})
        J.check_config(cfg)
        assert (cfg["best"], cfg["fixed"], cfg["pool"]) == ("r4", "r-plus", ["r4", "stranger", "outside", "second"])
        assert cfg["agents"]["council"] == "council:{r4}&map=1&" + options and list(cfg["files"]) == ["r-plus", "r4", "second"]
        assert cfg["seeds"] == {"test": [1316716, 1316717], "attack": 1316718} and len(R.full_strangers(cfg)) == 2
        row = R.row_config(cfg, "council")
        # It is no plain file and no searcher: a file's limits, two attackers, no BR6.
        assert (row["kind"], row["plain"], row["attack"], row["version"]) == ("file", False, True, True) and "plain files only" in row["br6"]
        assert J.attacked(cfg)["council"] == "r-plus" and "council" not in J.answered(cfg)
        assert row["sessions"] == MC.COUNCIL_SESSIONS[memory]
        mine = [x for x in J.plays(cfg) if x["group"] == "council" or x["group"] == "versions"]
        assert mine and all(x["arms"] == ["council", "r4", "r-plus"] for x in mine)
        # What the exam can't see is on the page, whatever the verdict.
        assert MADE_UP["fakes weakness"] in row["beside"][0] and (len(row["beside"]) == 2) == memory
        # Everything else is as in any new file's exam.
        other = MC.version("new", "n.bps", 1, "a" * 64, 1316716)
        assert {k: v for k, v in cfg["rows"].items() if k != "council"} == {k: v for k, v in other["rows"].items() if k != "new"}
        assert all(cfg[k] == other[k] for k in ("attack", "br6", "known", "strangers", "trained", "processed", "faulty", "outside"))


def test_the_job_asks_the_programs_for_the_council(filled, tmp_path):
    cfg = filled()
    job = J.Job(cfg, str(tmp_path), text="", bins=str(tmp_path))
    where = f"council:{tmp_path}/strategy-4096000000.bps?tables={MC.FILES}/k200&read={MC.READ}&map=1&{WITHOUT}"
    assert job.agent("council") == where
    lone = next(x for x in J.plays(cfg) if x["part"] == "turned" and "council" in x["arms"])
    assert where in job.table(lone, 4)[job.table(lone, 4).index("--arms") + 1].split(",")


def test_the_settings_and_the_files(filled, tmp_path, monkeypatch):
    kit = program("prepare")
    (tmp_path / kit.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s\nRUN_NAME=old\n")
    filled()
    assert kit.settings(str(tmp_path)) == "ready" and "already exists" in kit.settings(str(tmp_path))
    got = dict(x.split("=", 1) for x in (tmp_path / kit.SETTINGS).read_text().splitlines() if "=" in x and x[0] != "#")
    assert (got["PROJECT"], got["RUN_NAME"], got["MACHINE_TYPE"]) == ("p", "exam-council-1", "c4a-highcpu-64")
    assert got["TRAINER_CONFIG"] == str(tmp_path / kit.CONFIG)
    cfg = json.loads((tmp_path / kit.CONFIG).read_text())
    there = {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")}
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps"} == there
    changed, moved, size = [], [], {f["file"]: f["bytes"] for f in cfg["files"].values()}

    def run(cmd, **_):
        if cmd[0] == "git":
            if cmd[1] == "diff":
                assert cmd[3:5] == ["abc1234", "HEAD"] and "engine/crates/council/src" in cmd
                if moved is None:
                    raise kit.subprocess.CalledProcessError(128, cmd)
            out = "abc1234" if cmd[1] == "log" else "\n".join(moved) if cmd[1] == "diff" else "\n".join(f"?? {x}" for x in changed if any(x.startswith(p) for p in cmd[4:]))
        else:
            assert cmd[:4] == ["gcloud", "storage", "ls", "-l"] and cmd[4].startswith("gs://secret-bucket/runs/")
            out = f"  {size.get(cmd[4].rsplit('/', 1)[1], 7)}  2026-12-24T00:00:00Z  {cmd[4]}"
        return kit.subprocess.CompletedProcess(cmd, 0, out + "\n", "")

    monkeypatch.setattr(kit.subprocess, "run", run)
    said = kit.files(str(tmp_path))
    assert said.endswith("all 5 files are there") and "secret" not in said
    size[cfg["files"]["r4"]["file"]] = 5
    assert kit.files(str(tmp_path)).endswith("1 WRONG: stop")
    assert kit.sources(str(tmp_path)) == "sources match: commit abc1234, settings.json is in it, and the council is the one frozen in abc1234"
    moved.append("engine/crates/council/src/rule.rs")          # another council than the one that was measured
    assert kit.sources(str(tmp_path)).startswith("THE COUNCIL CHANGED after abc1234")
    moved = None
    assert "isn't on this computer" in kit.sources(str(tmp_path))
    moved = []
    changed.append(os.path.relpath(MC.COUNCIL, J.ROOT))
    assert kit.sources(str(tmp_path)) == "settings.json ISN'T COMMITTED: stop"
    changed.clear()
    changed.append("engine/crates/council/src/rule.rs")
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"
    changed.clear()
    filled(options=WITHOUT.replace("0.6", "0.9"))       # settings changed after the config was written
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def answered(gains, beside=("the lab's word",), **more):
    cfg = M.config()
    cfg["agents"]["council"] = "council:{best}&map=1&" + WITHOUT
    cfg["rows"]["council"] = {**cfg["rows"].pop("new"), "agent": "council", "br6": MC.NOT_A_FILE, "beside": list(beside)}
    got = M.good_exam({**cfg, "rows": {**cfg["rows"], "new": cfg["rows"]["council"]}}, {}, **more)
    M.played(cfg, "council", gains, got=got)
    for s, x in (("fcpa6", more.get("fcpa6", 0.0)), ("wide-t", more.get("wide", 0.0))):
        M.attacked(cfg, s, "council", x, 40.0, got)
    return cfg, got


def test_the_answer():
    kit = program("prepare")
    cfg, got = answered({"weak": 9.0, "strong": 0.1})
    said = " ".join(kit.outcome(cfg, got))
    assert said.startswith("**The council is adopted.** It clearly beats best alone at the weak tables, and fails nothing.") and "the lab's word" in said
    page = R.page(R.reading(cfg, got))
    assert "What this exam can't see:\n\n- the lab's word" in page and "| attacker BR6, not asked: it runs on plain files only" in page
    cfg, got = answered({"weak": 9.0, "strong": 0.1}, fcpa6=15.0)
    said = " ".join(kit.outcome(cfg, got))
    assert said.startswith("**The council is refused.** best alone stays today's best.") and "the lab's word" in said
    cfg, got = answered({"weak": 9.0, "strong": 0.1, "turned": -2.0})
    assert "**The council is refused.**" in " ".join(kit.outcome(cfg, got))
    cfg, got = answered({"all": 0.0})
    assert "**The council isn't shown to be better.**" in " ".join(kit.outcome(cfg, got))
    # The words change nothing in the verdict.
    a, b = (R.reading(*answered({"weak": 9.0}, beside=x))["rows"]["council"] for x in ((), ("adopt it!",)))
    assert (a["verdict"], a["reasons"], a["judged"]) == (b["verdict"], b["reasons"], b["judged"])


def test_the_chances_page_plays_the_real_exam():
    m = program("chances")
    rng = m.random.Random(1)
    without = next(true for memory, true in m.CASES.values() if not memory)
    assert m.chances(False, {**without, "fcpa6": 0.0, "turned": (0.0, 0.0)}, 40, rng)["adopt"] > 0.9
    assert m.chances(False, {**without, "fcpa6": 25.0}, 40, rng)["fails fcpa6"] > 0.9
    assert m.chances(False, {**without, "turned": (3.0, 3.0)}, 40, rng)["fails turned"] > 0.9
    assert m.chances(True, {**without, "strangers": -2.0}, 40, rng)["fails strangers"] > 0.9


def test_the_small_whole_run(tmp_path):
    """The dry run's config is a whole exam: the council, and a council that asks nobody, on the lab's files."""
    for f in ("one", "half", "mid", "two", "wide"):
        (tmp_path / f"{f}.bps").write_text(f)
    for k in ("k10", "k200"):
        (tmp_path / k).mkdir()
        for f in J.ABS:
            (tmp_path / k / f).write_text(k + f)
    (tmp_path / "known.json").write_text(json.dumps({**MC.KNOWN, "agent": "two", "fixed": "one"}))
    m = program("dry_run")
    cfg = m.config(str(tmp_path))
    J.check_config(cfg)
    assert all(R.RANGES["tuning"][0] <= x <= R.RANGES["tuning"][1] for x in (*cfg["seeds"]["test"], cfg["seeds"]["attack"]))
    assert cfg["agents"]["council"].startswith("council:{mid}&map=1&") and cfg["agents"]["nobody"] == cfg["agents"]["council"] + "&kinds=none"
    assert [n for n in cfg["rows"] if R.row_config(cfg, n)["version"]] == ["council", "nobody"]
    assert {r["bad"] for r in cfg["rows"].values() if r.get("bad")} == set(R.MUST_CATCH)


def test_the_free_check_before_anybody_pays(filled, monkeypatch, capsys):
    m = program("free_check")
    more, asked = {}, []

    def run(cmd, **_):
        table = cmd[cmd.index("--table") + 1].split(":")[0]
        asked.append(cmd)
        x, n = more.get(table, 0.0), 400
        line = {"sessions": n, "minus": [{"a": 0, "b": 1, "sums": [n * x, n * (x * x + 900.0)]}]}
        return m.subprocess.CompletedProcess(cmd, 0, json.dumps(line) + "\n", "")

    monkeypatch.setattr(m.subprocess, "run", run)
    filled()        # the settings come from settings.json, as the exam's do
    argv = ["exam", "/x/mid.bps:/x/k10", "/x/mid.bps:/x/k10,/x/wide.bps:/x/k200", "400"]
    assert m.main(argv) == 0 and "Nothing here stops the launch" in capsys.readouterr().out
    assert [c[c.index("--seed") + 1] for c in asked] == ["1316648"] * 7 and len({c[c.index("--stream") + 1] for c in asked}) == 7
    assert all(WITHOUT in c[c.index("--arms") + 1] for c in asked)
    for table, x, stops in (("lone", 6.0, 2), ("lone", -6.0, 0), ("strong", -6.0, 2), ("strong", 6.0, 0), ("weak", 9.0, 0), ("learned", -9.0, 1)):
        more.clear()
        more[table] = x
        assert m.main(argv) == int(stops > 0)
        assert capsys.readouterr().out.count("STOP") == stops + int(stops > 0)
