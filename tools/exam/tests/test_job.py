"""The exam's job on stand-ins for the programs: a whole run, going on after a stop, every refusal."""
import copy
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M

FAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_bins.py")
GOOD = {"agents": {
    "new": {"all": 2.0}, "likeliest": {"br6": 259.0, "fcpa6": 30.0},
    "think-rplus": {"rplus": 33.0, "stranger": -6.0}, "search6-small": {"small": -24.0}}}


class Lab:
    """A run's folder: strategy files, card tables, stand-ins and the config."""

    def __init__(self, tmp, plan=GOOD, rows=None):
        self.dir, self.bins = tmp / "run", tmp / "bins"
        self.dir.mkdir()
        self.bins.mkdir()
        for b in J.BINS:
            (self.bins / b).write_text(f"#!{sys.executable}\n{open(FAKE).read()}")
            (self.bins / b).chmod(0o755)
        self.plan(plan)
        k200 = tmp / "k200"
        k200.mkdir()
        for x in J.ABS:
            (k200 / x).write_text(x)
        cfg = M.config(rows if rows is not None else {
            k: v for k, v in MC.bad_rows("rplus", "stranger", think=400, search=400).items() if k != "likeliest"})
        cfg["cards"]["k200"] = {"dir": str(k200), "files": {x: sha(x) for x in J.ABS}}
        for n, f in cfg["files"].items():
            (self.dir / f["file"]).write_text(n)
            f.update(bytes=len(n), sha256=sha(n))
        cfg["trained"]["small"] = MC.trained(10, 2, seconds=1, threads=2, leaf={"deals": 5, "lanes": 16, "seed": 1})
        cfg["agents"].update(small="blueprint:{small}&map=1", **{"big-pot": MC.FAULTY})
        cfg.update(faulty=["big-pot"], trainer={"dir": os.path.join(J.ROOT, J.TRAINER), "files": {}})
        cfg["known"].update(mean="+0.00", se="0.00")
        cfg["attack"] = {"fcpa6": 200, "wide-t": 200}
        self.cfg = cfg

    def plan(self, plan):
        (self.bins / "fake.json").write_text(json.dumps(plan))

    def command(self):
        path = self.dir.parent / "exam.json"
        path.write_text(json.dumps(self.cfg))
        return [sys.executable, "-m", "tools.exam.job", "--config", str(path), "--checkpoint-dir", str(self.dir), "--bins",
                str(self.bins), "--tick", "0.01"]

    def run(self):
        got = subprocess.run(self.command(), cwd=J.ROOT, capture_output=True, text=True, timeout=120)
        return got.returncode, got.stderr

    def calls(self, word=""):
        path = self.bins / "calls.log"
        return [x for x in path.read_text().splitlines() if word in x] if path.exists() else []

    def reading(self):
        return json.loads((self.dir / "exam-reading.json").read_text())


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def test_a_whole_run(tmp_path):
    lab = Lab(tmp_path)
    code, err = lab.run()
    assert code == 0, err
    got = lab.reading()
    assert got["faults"] == [] and got["range"] == "tuning"
    assert {n: r["verdict"] for n, r in got["rows"].items()} == {
        "new": "adopt", "likeliest": "don't adopt", "thinker": "don't adopt", "big-pot": "don't adopt"}
    card = (lab.dir / "exam-scorecard.md").read_text()
    assert "# new: adopt" in card and card.index("# new: adopt") < card.index("# likeliest")
    assert len((lab.dir / "exam-ledger.csv").read_text().splitlines()) == 2
    # The known reading comes before any table, and no two tables of a test share cards.
    calls = lab.calls()
    first = [i for i, c in enumerate(calls) if c.startswith("exam ")][0]
    assert sum("lbr6" in c for c in calls[:first]) == 2
    streams = [(c.split("--seed ")[1].split()[0], c.split("--stream ")[1].split()[0]) for c in lab.calls("exam play")]
    assert len(set(streams)) == len(streams) == 2 * (3 + 3 + 2 + 1)
    # The fixed file's deals are played once, whoever is measured against it.
    asked = [c.split("--deal-rows")[0] for c in lab.calls("search lbr6")]
    assert len(set(asked)) == len(asked)
    # Again: everything is there, so nothing is played.
    before = len(lab.calls("exam play") + lab.calls("lbr6") + lab.calls("respond"))
    assert lab.run()[0] == 0
    assert len(lab.calls("exam play") + lab.calls("lbr6") + lab.calls("respond")) == before


def test_an_attacker_that_has_decided_stops_after_the_record(tmp_path):
    lab = Lab(tmp_path)
    assert lab.run()[0] == 0
    # The stand-in's version is as hard to beat as the fixed file, exactly: decided at once, three looks for the record.
    assert os.path.exists(lab.dir / R.attack_name("fcpa6", "new", 2)) and not os.path.exists(lab.dir / R.attack_name("fcpa6", "new", 3))


def test_a_known_reading_that_doesnt_repeat_stops_the_job(tmp_path):
    lab = Lab(tmp_path)
    lab.cfg["known"]["mean"] = "+0.01"
    code, err = lab.run()
    assert code == 2 and "didn't repeat" in err and lab.calls("exam play") == []
    assert lab.reading()["rows"]["new"]["verdict"] == "not yet"


def test_a_bad_version_that_gets_through_is_told(tmp_path):
    lab = Lab(tmp_path, {"agents": {**GOOD["agents"], "search6-small": {"small": 1.0}}})
    assert lab.run()[0] == 0
    got = lab.reading()
    assert got["faults"] == ["the known bad version big-pot was not caught by strong"] and got["rows"]["new"]["verdict"] == "not yet"


def test_it_goes_on_after_a_stop(tmp_path):
    lab = Lab(tmp_path, {**GOOD, "hang": ["--stream 4 --table"]})
    p = subprocess.Popen(lab.command(), cwd=J.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.monotonic() + 60
    while not lab.calls("--stream 4 --table") and time.monotonic() < end:
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    assert p.wait(30) == 75
    lab.plan(GOOD)
    assert lab.run()[0] == 0
    assert len(lab.calls("--stream 3 --table")) == 2 and len(lab.calls("--stream 4 --table")) == 3      # both tests, one again
    # Another config on this run is refused.
    lab.cfg["attack"]["fcpa6"] = 300
    code, err = lab.run()
    assert code == 2 and "another config" in err


def test_a_program_that_fails_is_told(tmp_path):
    lab = Lab(tmp_path, {**GOOD, "fail": ["--table learned"]})
    code, err = lab.run()
    assert code == 1 and "told to fail" in err


def test_a_wrong_file_is_refused_before_anything_runs(tmp_path):
    lab = Lab(tmp_path)
    (lab.dir / "rplus.bps").write_text("other")
    code, err = lab.run()
    assert code == 2 and "rplus.bps is not the planned file" in err and lab.calls() == []


def test_a_sha256_can_come_from_the_files_own_run(tmp_path):
    lab = Lab(tmp_path)
    lab.cfg["files"]["new"]["sha256"] = sha("new")[:12]         # the start of one is enough
    lab.cfg["files"]["cousin"].update(sha256=None, record="stage.json")
    assert "is not the stage record" in lab.run()[1]
    os.remove(lab.dir / J.JOB)
    (lab.dir / "stage.json").write_text(json.dumps({"file": "cousin.bps", "bytes": 6, "sha256": sha("cousin")}))
    assert lab.run()[0] == 0


def refused(change):
    cfg = M.config()
    J.check_config(cfg)
    change(cfg)
    with pytest.raises(J.Refused) as e:
        J.check_config(cfg)
    return str(e.value)


def test_configs_that_are_refused():
    assert "sealed" in refused(lambda c: c["seeds"].update(test=[1316801, 1316802], attack=1316803))
    assert "one of the exam's ranges" in refused(lambda c: c["seeds"].update(attack=1316701))
    assert "one of the exam's ranges" in refused(lambda c: c["seeds"].update(attack=7))
    assert "three different seeds" in refused(lambda c: c["seeds"].update(attack=1316621))
    assert "sits the whole exam" in refused(lambda c: c["rows"]["new"].update(weak=["formula"]))
    assert "sits the whole exam" in refused(lambda c: c["rows"]["new"].update(pool=["rplus"]))
    assert "the reason why not" in refused(lambda c: c["rows"]["new"].update(attack=False))
    assert "nobody named" in refused(lambda c: c["agents"].update(new="blueprint:{other}&map=1"))
    assert "a sha256 or its run's record" in refused(lambda c: c["files"]["new"].update(sha256=None))


def test_the_faulty_searcher_is_played_only_on_purpose_and_by_name():
    row = M.bad("big-pot", "strong", kind="searcher", pool=["rplus"], sessions={"strong": 40, "weak": 2})

    def put(cfg, faulty, **more):
        cfg["agents"]["big-pot"] = MC.FAULTY.replace("small", "stranger")
        cfg["rows"]["big-pot"] = {**row, **more}
        cfg["faulty"] = faulty
    assert "must not launch" in refused(lambda c: put(c, []))
    assert "must not launch" in refused(lambda c: put(c, ["big-pot"], bad=None, pool=c["pool"], weak=list(R.WEAK)))
    assert "as an opponent" in refused(lambda c: put(c, ["big-pot"], pool=["big-pot"]) or c.update(strangers=["stranger"]))
    cfg = M.config()
    put(cfg, ["big-pot"])
    J.check_config(cfg)


def test_the_configs_that_are_written(tmp_path):
    for cfg in (MC.trial(), MC.version("mark-5", "m5.bps", 7, "a" * 64, 1316704)):
        J.check_config(copy.deepcopy(cfg))
        assert {r["bad"] for r in cfg["rows"].values() if r.get("bad")} == {"br6", "strangers", "strong"}
        assert set(cfg["strangers"]) and cfg["best"] == cfg["fixed"] == "r-plus"
        assert cfg["known"]["mean"] == "+0.00" and cfg["known"]["se"] == "1.27"


def test_a_new_machine_uses_the_same_made_files(tmp_path):
    """A Spot stop deletes the machine: only the exam-* files come back from the bucket."""
    lab = Lab(tmp_path)
    assert lab.run()[0] == 0
    shutil.rmtree(lab.dir / "work")
    os.remove(lab.dir / R.br6_name("new"))
    trained = len(lab.calls("vec_lab"))
    code, err = lab.run()
    assert code == 0, err
    assert len(lab.calls("vec_lab")) == trained         # the strangers aren't trained again
    os.remove(lab.dir / "exam-stranger.bps")
    code, err = lab.run()
    assert code == 2 and "stranger: the file is gone, and tables were already played" in err
