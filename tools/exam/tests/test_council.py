"""The council's exam (docs/research/runs/exam/council/): its settings, its config, its kit, and what the page says."""
import importlib.util
import json
import os
import re

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "council")
WITH = "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat"
MADE_UP = {"options": WITH, "frozen in": "abc1234", "label": "A label, made up.", "fakes weakness": "+12.0 ± 4.0", "how": "limping, made up", "owner on memory": "yes, made up"}


@pytest.fixture(autouse=True)
def that_days_best(monkeypatch):
    """This exam is the council on R4 (its PLAN.md), made while R4 was today's best."""
    monkeypatch.setattr(MC, "BEST", "r4")
    monkeypatch.setattr(MC, "COUNCIL_ON", "r4")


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
    assert "options, frozen in, label, fakes weakness, how still empty" in refused(filled, **empty)
    for one in ("options", "frozen in", "label", "fakes weakness", "how"):
        assert f"{one} still empty" in refused(filled, **{one: " "})
    (tmp_path / "settings.json").write_text("{}")
    with pytest.raises(SystemExit, match="each in quotes"):
        MC.main(["council", str(tmp_path / "out.json")])
    assert not (tmp_path / "out.json").exists()


def test_the_repositorys_own_settings_are_empty_or_whole():
    """Empty until the council's session has frozen them. Then this test holds them to the same rules as any."""
    with open(MC.COUNCIL, encoding="utf-8") as f:
        mine = json.load(f)
    if all(mine.values()):
        J.check_config(MC.council())
        return
    with pytest.raises(SystemExit, match="still empty|owner's word"):
        MC.council()
    if not any(v for k, v in mine.items() if k != "owner on memory"):
        return
    # Frozen, and only the owner's word is missing: with it, this is the config. The council's own pages have the same name and label.
    cfg = MC.council(made_up={**mine, "owner on memory": "made up"})
    J.check_config(cfg)
    theirs = os.path.join(J.ROOT, "docs", "research", "runs", "council")
    with open(os.path.join(theirs, "FROZEN.md"), encoding="utf-8") as f:
        name = next(x for x in f if x.startswith("council:FILE")).strip()
    assert name == cfg["agents"]["council"].replace("{r4}", f"FILE?tables=DIR&read={MC.READ}")
    with open(os.path.join(theirs, "FOR_THE_EXAM.md"), encoding="utf-8") as f:
        assert f"> {mine['label']}\n" in f.read() and f'"{mine["label"]}"' in cfg["rows"]["council"]["beside"][0]


def test_settings_that_are_refused(filled):
    for wrong, words in (("&limit=250", "limit=250 isn't allowed"), ("&kinds=GTD", "kinds=GTD isn't allowed"), ("&kinds=none", "kinds=none isn't allowed"), ("&tables=k", "tables=k isn't allowed"),
                         ("&salt=2", "one named twice"), ("&loudest=loud", "loudest=loud isn't allowed")):
        assert words in refused(filled, options=WITH + wrong)
    assert "hedge not named" in refused(filled, options=WITH.replace("&hedge=0.3", ""))
    assert "home=salt isn't allowed" in refused(filled, options=WITH.replace("seat", "salt"))
    # Only the version with memory is left.
    assert "notes=off, gate=off isn't allowed" in refused(filled, options=WITH.replace("on", "off"))
    assert "the commit" in refused(filled, **{"frozen in": "today"})
    assert "a figure in bb/100" in refused(filled, **{"fakes weakness": "a lot"})
    # The attackers only meet the file underneath: the owner says first that this is enough.
    assert "owner on memory" in refused(filled, **{"owner on memory": " "})


def test_the_config(filled):
    for options in (WITH, WITH + "&loudest=1"):
        cfg = filled(options=options)
        J.check_config(cfg)
        assert (cfg["best"], cfg["fixed"], cfg["pool"]) == ("r4", "r-plus", ["r4", "stranger", "outside", "second"])
        assert cfg["agents"]["council"] == "council:{r4}&map=1&" + options and list(cfg["files"]) == ["r-plus", "r4", "second"]
        assert cfg["seeds"] == {"test": [1316716, 1316717], "attack": 1316718} and len(R.full_strangers(cfg)) == 2
        row = R.row_config(cfg, "council")
        # It is no plain file and no searcher: a file's limits, two attackers, no BR6.
        assert (row["kind"], row["plain"], row["attack"], row["version"]) == ("file", False, True, True) and "plain files only" in row["br6"]
        assert J.attacked(cfg)["council"] == cfg[J.BEFORE] == "r-plus" and "council" not in J.answered(cfg)
        mine = [x for x in J.plays(cfg) if x["group"] == "council" or x["group"] == "versions"]
        assert mine and all((x["arms"], x["sessions"]) == (["council", "r4", "r-plus"], MC.COUNCIL_SESSIONS[x["part"]]) for x in mine)
        # What the exam can't see is on the page, whatever the verdict, and for one opponent too.
        label, faker, attackers = row["beside"]
        assert label.endswith('"A label, made up."')
        assert "+12.0 ± 4.0 bb/100" in faker and "limping, made up" in faker and "about 2.4 from each" in faker and "about a fifth" in faker
        assert "about r4 and not about the council" in attackers and "yes, made up" in attackers
        # Everything else is as in any new file's exam.
        other = MC.version("new", "n.bps", 1, "a" * 64, 1316716)
        assert {k: v for k, v in cfg["rows"].items() if k != "council"} == {k: v for k, v in other["rows"].items() if k != "new"}
        assert all(cfg[k] == other[k] for k in ("attack", "br6", "known", "strangers", "trained", "processed", "faulty", "outside"))


def test_another_file_underneath(filled, monkeypatch):
    """One place names the file underneath the council, and everything that hangs on it follows."""
    files = {**MC.our_files(), "later": {**MC.STRONG["r4"], "file": "later.bps", "sha256": "b" * 64}}
    monkeypatch.setattr(MC, "our_files", lambda: files)
    monkeypatch.setattr(MC, "COUNCIL_ON", "later")
    cfg = filled()
    J.check_config(cfg)
    assert (cfg["best"], cfg["pool"][0], cfg["agents"]["council"]) == ("later", "later", "council:{later}&map=1&" + WITH)
    assert set(cfg["files"]) == {"r-plus", "r4", "later", "second"} and cfg["known"] == MC.KNOWN
    assert "about later and not about the council" in cfg["rows"]["council"]["beside"][2]
    assert next(x for x in J.plays(cfg) if x["group"] == "versions")["arms"] == ["council", "later", "r-plus"]


def test_a_file_that_another_reader_opens():
    """The outside bot's file as the base: its own reader's name stays in front of the file, whatever other options it has."""
    assert MC.council_on(MC.FILE % "r4", WITH) == "council:{r4}&map=1&" + WITH
    assert MC.council_on("plcp:{b}", WITH) == "council:plcp:{b}&map=1&" + WITH
    assert MC.council_on("plcp:{b}&else={r4}", WITH) == "council:plcp:{b}&else={r4}&map=1&" + WITH
    beside = MC.council_beside("b", MADE_UP)
    assert len(beside) == 3 and "about b and not about the council" in beside[2]


def test_the_job_asks_the_programs_for_the_council(filled, tmp_path):
    cfg = filled()
    job = J.Job(cfg, str(tmp_path), text="", bins=str(tmp_path))
    where = f"council:{tmp_path}/strategy-4096000000.bps?tables={MC.FILES}/k200&read={MC.READ}&map=1&{WITH}"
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
                assert cmd[3:5] == ["abc1234", "HEAD"] and set(kit.COUNCIL) <= set(cmd)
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
    filled(options=WITH.replace("0.3", "0.9"))       # settings changed after the config was written
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def test_every_crate_the_council_uses_is_held_to_the_freeze():
    seen, todo = [], ["council"]
    while todo:
        c = todo.pop()
        if c not in seen:
            seen.append(c)
            with open(os.path.join(J.ROOT, "engine", "crates", c, "Cargo.toml"), encoding="utf-8") as f:
                todo += re.findall(r'path = "\.\./([a-z0-9_-]+)"', re.split(r"\[(?:dev|build)-dependencies\]", f.read())[0])
    assert sorted(seen) == sorted(program("prepare").CRATES)


def answered(gains, fakes="+12.0 ± 4.0", **more):
    cfg = M.config()
    cfg["agents"]["council"] = "council:{best}&map=1&" + WITH
    beside = MC.council(made_up={**MADE_UP, "fakes weakness": fakes})["rows"]["council"]["beside"]
    cfg["rows"]["council"] = {**cfg["rows"].pop("new"), "agent": "council", "br6": MC.NOT_A_FILE, "beside": beside}
    got = M.good_exam({**cfg, "rows": {**cfg["rows"], "new": cfg["rows"]["council"]}}, {}, **more)
    M.played(cfg, "council", gains, got=got)
    for s, x in (("fcpa6", more.get("fcpa6", 0.0)), ("wide-t", more.get("wide", 0.0))):
        M.attacked(cfg, s, "council", x, 40.0, got)
    return cfg, got


def test_the_answer():
    kit = program("prepare")

    def said(gains, **more):
        cfg, got = answered(gains, **more)
        words = " ".join(kit.outcome(cfg, got))
        # Whatever the answer is, what the exam can't see stands beside it, for five opponents and for one.
        assert "+12.0 ± 4.0" in words and "not about the council" in words and "**For one opponent.**" in words and "would cost it about 2.4" in words
        return words

    good = {"weak": 9.0, "strong": 0.1}
    words = said(good)
    assert words.startswith("**The council is adopted.** It clearly beats best alone at the weak tables, and fails nothing.")
    # 9.0 from five is 1.8 from each, a faker takes 2.4: it pays below 1.8 / 4.2.
    assert "about +1.8 from each" in words and "fewer than about 43 in 100" in words
    page = R.page(R.reading(*answered(good)))
    assert "What this exam can't see:\n\n- Its label, in its makers' words from before this exam: \"A label, made up.\"\n- **Somebody who has our file, knows the council" in page and "| attacker BR6, not asked: it runs on plain files only" in page
    assert page.index("With every word about council") < page.index("**The exam itself.**")
    assert said(good, fcpa6=15.0).startswith("**The council is refused.** best alone stays today's best.")
    assert said({**good, "turned": -2.0}).startswith("**The council is refused.**")
    words = said({"all": 0.0})
    assert words.startswith("**The council isn't shown to be better.**") and "it pays as long as" not in words
    cfg, got = answered(good)
    known = next(k for k in got if "known" in k)
    del got[known]
    assert "+12.0 ± 4.0" in " ".join(kit.outcome(cfg, got))
    # The words change nothing in the verdict.
    a, b = (R.reading(*answered(good, fakes=x))["rows"]["council"] for x in ("+0.0 ± 0.1", "+99.0 ± 0.1"))
    assert (a["verdict"], a["reasons"], a["judged"]) == (b["verdict"], b["reasons"], b["judged"])


def test_the_chances_page_plays_the_real_exam():
    m = program("chances")
    rng = m.random.Random(1)
    assert m.chances({**m.LAB, "strangers": 0.0}, 40, rng)["adopt"] > 0.8
    assert m.chances({**m.LAB, "fcpa6": 25.0}, 40, rng)["fails fcpa6"] > 0.9
    assert m.chances({**m.LAB, "turned": (3.0, 3.0)}, 40, rng)["fails turned"] > 0.9
    assert m.chances({**m.LAB, "strangers": -2.0}, 40, rng)["fails strangers"] > 0.9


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
    assert cfg["agents"]["council"].startswith("council:{mid}&map=1&") and cfg["agents"]["nobody"] == cfg["agents"]["council"].replace("GTDR", "none")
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
    assert all(WITH in c[c.index("--arms") + 1] for c in asked)
    for table, x, stops in (("lone", 6.0, 2), ("lone", -6.0, 0), ("strong", -6.0, 2), ("strong", 6.0, 0), ("weak", 9.0, 0), ("learned", -9.0, 1)):
        more.clear()
        more[table] = x
        assert m.main(argv) == int(stops > 0)
        assert capsys.readouterr().out.count("STOP") == stops + int(stops > 0)
