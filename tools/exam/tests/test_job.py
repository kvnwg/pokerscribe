"""The exam's job on stand-ins for the programs: a whole run, going on after a stop, every refusal."""
import copy
import csv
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

SHA = "0" * 64
FAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_bins.py")
GOOD = {"agents": {
    "new": {"all": 2.0}, "likeliest": {"br6": 259.0, "fcpa6": 30.0}, "cut": {"br6": 20.0},
    "think-rplus": {"rplus": 33.0, "stranger": -6.0}, "search6-small": {"small": -24.0}}}
VERDICTS = {"new": R.READY, "likeliest": "don't adopt", "cut": "don't adopt", "thinker": "don't adopt", "big-pot": "don't adopt",
            "twin": "the same"}


class Lab:
    """A run's folder: strategy files, card tables, stand-ins and the config. The rows are the real ones;
    the one stranger is a small file trained on the machine, as in the trial."""

    def __init__(self, tmp, plan=GOOD):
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
        cfg = M.config()
        cfg["rows"] = {"new": cfg["rows"]["new"], **MC.check_rows("rplus", "stranger", think=3000, search=400)}
        cfg["cards"] = {"k200": {"dir": str(k200), "files": {x: sha(x) for x in J.ABS}}}
        del cfg["files"]["stranger"], cfg["agents"]["outsider"]
        cfg.update(pool=["rplus", "cousin", "stranger"], strangers=["stranger"])
        for n, f in cfg["files"].items():
            self.file(n, f)
        cfg["trained"] = {"stranger": MC.trained(10, 1, seconds=2, threads=2),
                          "small": MC.trained(10, 2, seconds=1, threads=2, leaf={"deals": 5, "lanes": 16, "seed": 1})}
        cfg["processed"]["cut"] = {"of": "rplus", "how": "threshold:0.1"}
        cfg["agents"].update(small="blueprint:{small}&map=1", cut="blueprint:{cut}&map=1", **{"big-pot": MC.FAULTY})
        cfg.update(faulty=["big-pot"], trainer={"dir": os.path.join(J.ROOT, J.TRAINER), "files": {}})
        cfg["known"].update(mean="+0.00", se="0.00")
        cfg["attack"] = {"fcpa6": 200, "wide-t": 200}
        self.cfg = cfg

    def file(self, name, f, menu="lean"):
        data = M.strategy(name, menu)
        (self.dir / f["file"]).write_bytes(data)
        f.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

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
    assert {n: r["verdict"] for n, r in got["rows"].items()} == VERDICTS
    card = (lab.dir / "exam-scorecard.md").read_text()
    assert f"# new: {R.READY}" in card and card.index("# new: ") < card.index("# likeliest")
    assert "0 full-size strangers and needs 2" in card
    assert len((lab.dir / "exam-ledger.csv").read_text().splitlines()) == 2
    # The known reading comes before any table, and no two tables of a test share cards.
    calls = lab.calls()
    first = [i for i, c in enumerate(calls) if c.startswith("exam ")][0]
    assert sum("lbr6" in c for c in calls[:first]) == 2
    streams = [(c.split("--seed ")[1].split()[0], c.split("--stream ")[1].split()[0]) for c in lab.calls("exam play")]
    assert len(set(streams)) == len(streams) == 2 * ((3 + 3) + (2 + 3) + 1 + (3 + 3) + (3 + 3) + 7)
    # The other seating: every strong file alone among five of the version, today's best and the fixed file.
    lone = [c for c in lab.calls("exam play") if "--table lone:" in c]
    assert len(lone) == 2 * (3 + 3) and {len(c.split("--arms ")[1].split()[0].split(",")) for c in lone} == {3, 2}
    assert "one strong file among five of it" in card and got["rows"]["twin"]["measured"]["turned"]["cousin"]["tests"]["1"]["fixed"] == {"mean": 0, "se": 0}
    # The first sessions of the versions' tables are kept by themselves, for B0.
    assert {c.split("--table ")[1].split()[0] for c in lab.calls("--keep 20")} == set(R.WEAK)
    assert "nobody may say that this version beats weak players" in card
    # The fixed file's deals are played once, whoever is measured against it.
    asked = [c.split("--deal-rows")[0] for c in lab.calls("search lbr6")]
    assert len(set(asked)) == len(asked)
    # Again: everything is there, so nothing is played.
    before = len(lab.calls("exam play") + lab.calls("lbr6") + lab.calls("respond"))
    assert lab.run()[0] == 0
    assert len(lab.calls("exam play") + lab.calls("lbr6") + lab.calls("respond")) == before


def test_the_play_before_the_flop_is_kept_for_later_and_nothing_waits_for_it(tmp_path):
    lab = Lab(tmp_path, {**GOOD, "fail": ["--how before-the-flop"]})        # a program that doesn't know how
    lab.cfg[J.BEFORE] = "rplus"
    code, err = lab.run()
    assert code == 0 and "wasn't kept, and nothing here needs it" in err
    kept, card = lab.dir / "exam-before-the-flop.pack", (lab.dir / "exam-scorecard.md").read_text()
    assert not kept.exists() and not lab.calls("blueprint pack")
    lab.plan(GOOD)
    assert lab.run()[0] == 0
    cut, packed = lab.calls()[-2:]
    assert "post-process" in cut and lab.cfg["files"]["rplus"]["file"] in cut and cut.endswith("--how before-the-flop") and packed.startswith("blueprint pack")
    assert kept.exists() and (lab.dir / "exam-scorecard.md").read_text() == card
    before = len(lab.calls())
    assert lab.run()[0] == 0 and not any("before-the-flop" in c for c in lab.calls()[before:])
    lab.cfg[J.BEFORE] = "nobody"
    with pytest.raises(J.Refused, match="before the flop: a file in files"):
        J.check_config(lab.cfg)


def test_one_more_attacker_is_reported_and_decides_nothing(tmp_path):
    lab = Lab(tmp_path, {"agents": {**GOOD["agents"], "new": {"all": 2.0, "off6": 9.0}, "rplus": {**GOOD["agents"].get("rplus", {}), "off6": 4.0}}})
    more = lab.cfg[J.MORE] = {"setting": "off6", "against": ["new", "rplus"], "deals": 50, "seed": 5}
    code, err = lab.run()
    assert code == 0, err
    got = json.loads((lab.dir / "exam-more-off6.json").read_text())
    assert {k: got[k] for k in more} == more
    # A hand in six is the limped pot, another the raised one, and a limped pot of two is neither.
    limped, many, whole = (got["wins"][p] for p in reversed(J.POTS))
    assert (limped["new"][0], many["new"][0], whole["new"][0]) == pytest.approx((9, 109, 119)) and limped["new"][1] == pytest.approx(20 / 6 / 7)
    assert all(x["more"] == {"rplus": [pytest.approx(5), pytest.approx(0, abs=1e-9)]} for x in (limped, many, whole))        # the same deals, the same luck
    calls = [c for c in lab.calls("search lbr6") if "off6" in c]
    assert len(calls) == 2 and all("--seed 5 " in c and "--play" in c for c in calls) and lab.calls()[-2:] == calls
    card = (lab.dir / "exam-scorecard.md").read_text()
    assert "off6" not in card and lab.reading()["rows"]["new"]["verdict"] == R.READY
    assert lab.run()[0] == 0 and len([c for c in lab.calls("search lbr6") if "off6" in c]) == 2
    for bad in ({**more, "against": ["new", "nobody"]}, {**more, "against": ["new"]}, {"setting": "off6"}):
        with pytest.raises(J.Refused, match="one more attacker"):
            J.check_config({**lab.cfg, J.MORE: bad})


def test_one_more_attacker_that_fails_costs_the_exam_nothing(tmp_path):
    lab = Lab(tmp_path, {**GOOD, "fail": ["--settings off6"]})
    lab.cfg[J.MORE] = {"setting": "off6", "against": ["new", "rplus"], "deals": 50, "seed": 5}
    code, err = lab.run()
    assert code == 0, err
    assert "it failed (exam-more-off6-" in json.loads((lab.dir / "exam-more-off6.json").read_text())["why"]
    assert lab.reading()["rows"]["new"]["verdict"] == R.READY and lab.run()[0] == 0
    assert len([c for c in lab.calls("search lbr6") if "off6" in c]) <= 2       # not again


def in_another_tree(tmp_path, plan=GOOD):
    lab = Lab(tmp_path, plan)
    lab.file("new", lab.cfg["files"]["new"], menu="limps")
    return lab


def test_br6_in_another_tree_is_the_last_step_and_decides_nothing(tmp_path):
    # It wins 90 there, and the word is the same as without it.
    lab = in_another_tree(tmp_path, {"agents": {**GOOD["agents"], "new": {"all": 2.0, "br6": 90.0}}})
    code, err = lab.run()
    assert code == 0, err
    got, card = lab.reading(), (lab.dir / "exam-scorecard.md").read_text()
    assert got["faults"] == [] and got["rows"]["new"]["verdict"] == R.READY
    line = next(x for x in card.splitlines() if "+90.00 ± 0.30 and +5.00 ± 0.30" in x)
    assert "fcpa6 and wide-T decide" in line and line.endswith("| reported only |")
    asked = [c.split("--strategy ")[1].split()[0] for c in lab.calls("respond")]
    assert lab.calls()[-1].startswith("blueprint respond") and asked[-1].endswith("new.bps") and len(asked) == len(set(asked))
    ledger = dict(zip(*csv.reader((lab.dir / "exam-ledger.csv").read_text().splitlines())))
    assert ledger["br6"] == "" and ledger["fcpa6"]      # two trees: no difference is written down
    assert lab.run()[0] == 0 and len(lab.calls("respond")) == len(asked)


def test_br6_in_a_larger_tree_trains_longer(tmp_path):
    lab = in_another_tree(tmp_path)
    f = lab.cfg["files"]["new"]
    data = (lab.dir / f["file"]).read_bytes()
    data += b"x" * (3 * lab.cfg["files"]["rplus"]["bytes"] - len(data))
    (lab.dir / f["file"]).write_bytes(data)
    f.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    assert lab.run()[0] == 0
    its = {c.split("--strategy ")[1].split()[0].rsplit("/")[-1]: [int(x) for x in (c.split("--iterations ")[1].split()[0], *c.split("--linear ")[1].split()[0].split(","))]
           for c in lab.calls("respond")}
    assert its[f["file"]] == [3 * x for x in its["rplus.bps"]]


def shared(actions, **game):
    """The header of a file whose lines share their copies, as the engine writes it."""
    return {"buckets": [169, 200, 200, 200], "decision_points": actions // 2, "actions": actions,
            "groups": {"count": actions // 5, "share": "spr13", "fingerprint": 1}, **game}


def test_br6_against_shared_copies_trains_for_the_exact_tree(tmp_path):
    # Every line by itself, so the rounds follow that tree and not the file, which is no larger here than the fixed one.
    lab = in_another_tree(tmp_path)
    f, fixed = lab.cfg["files"]["new"], lab.cfg["files"]["rplus"]["bytes"]
    data = M.strategy("new", "limps", **shared(1000))
    (lab.dir / f["file"]).write_bytes(data)
    f.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    code, err = lab.run()
    assert code == 0, err
    asked = next(c for c in lab.calls("respond") if f["file"] in c)
    b, times = lab.cfg["br6"], 2 * 200 * 1000 / fixed
    assert times > 1000 and f"--iterations {round(b['iterations'] * times)} --linear {round(times)},{round(2 * times)} " in asked
    assert lab.reading()["rows"]["new"]["verdict"] == R.READY


def test_what_br6_needs_in_another_tree(tmp_path, monkeypatch):
    sizes = {"rplus": 5_884_000_000, "big-tree": 16_507_000_000, "six": 12_100_000_000}       # about the real files
    for name, game in (("rplus", {}), ("big-tree", {"actions": 41_350_633, "buckets": [169, 200, 200, 200]}), ("six", shared(73_708_595))):
        (tmp_path / name).write_bytes(M.strategy(name, name, **game))
    monkeypatch.setattr(J.os.path, "getsize", lambda p: sizes[os.path.basename(p)])
    needs = {n: J.own_tree_needs(str(tmp_path / n), str(tmp_path / "rplus")) for n in sizes}
    # A plain file: its own size and nothing else, as before.
    for n in ("rplus", "big-tree"):
        assert needs[n] == {"times": sizes[n] / sizes["rplus"], "gb": 3.0 + 6.7 * sizes[n] / 1e9, "seconds": 3600}
    # The tree `six`: 14,656,294,315 places with every line by itself (counted by the engine), two bytes each. Never less, and under 1% more.
    exact = 2 * 14_656_294_315
    assert 1 <= needs["six"]["times"] * sizes["rplus"] / exact < 1.01 and 1 <= (needs["six"]["gb"] - 3) / (6.7 * exact / 1e9) < 1.01
    assert needs["six"]["seconds"] == pytest.approx(3600 * exact / 12e9, rel=0.01)
    # A tiny one still gets the hour.
    (tmp_path / "six").write_bytes(M.strategy("six", "six", **shared(1000)))
    sizes["six"] = 1000
    assert J.own_tree_needs(str(tmp_path / "six"), str(tmp_path / "rplus"))["seconds"] == 3600


def test_a_failure_in_another_tree_costs_the_exam_nothing(tmp_path):
    lab = in_another_tree(tmp_path, {**GOOD, "fail": ["respond --strategy " + str(tmp_path / "run" / "new.bps")]})
    code, err = lab.run()
    assert code == 0, err
    card = (lab.dir / "exam-scorecard.md").read_text()
    assert lab.reading()["rows"]["new"]["verdict"] == R.READY and "In its own tree: not read, because it failed (br6-new: exit" in card
    assert lab.run()[0] == 0 and len([c for c in lab.calls("respond") if "new.bps" in c]) == 1      # not again


def test_a_machine_that_dies_in_another_tree_does_not_go_round(tmp_path):
    lab = in_another_tree(tmp_path, {**GOOD, "hang": ["respond --strategy " + str(tmp_path / "run" / "new.bps")]})
    for tries in (1, 2):
        p = subprocess.Popen(lab.command(), cwd=J.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.monotonic() + 60
        while len([c for c in lab.calls("respond") if "new.bps" in c]) < tries and time.monotonic() < end:
            time.sleep(0.05)
        p.send_signal(signal.SIGTERM)
        assert p.wait(30) == 75
        assert json.loads((lab.dir / R.br6_name("new")).read_text()) == {"tries": tries}
        assert lab.reading()["rows"]["new"]["verdict"] == R.READY       # the page was there before
    assert lab.run()[0] == 0
    assert "never came to its end" in (lab.dir / "exam-scorecard.md").read_text() and len([c for c in lab.calls("respond") if "new.bps" in c]) == 2


def test_too_little_memory_for_another_tree_is_known_before_it_starts(tmp_path, monkeypatch):
    lab = in_another_tree(tmp_path)
    assert lab.run()[0] == 0
    os.remove(lab.dir / R.br6_name("new"))
    monkeypatch.setattr(J, "free_memory", lambda: 2e9)
    before = len(lab.calls("respond"))
    job = J.Job(lab.cfg, str(lab.dir), text="", bins=str(lab.bins))
    job.own_tree()
    assert "it needs about 3 GB of memory and 2 GB are free" in (lab.dir / "exam-scorecard.md").read_text() and len(lab.calls("respond")) == before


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
    assert code == 2 and "rplus.bps is not the planned file" in err and "rplus.bps is not a strategy file" in err and lab.calls() == []


def test_a_sha256_can_come_from_the_files_own_run(tmp_path):
    lab = Lab(tmp_path)
    new, cousin = lab.cfg["files"]["new"], lab.cfg["files"]["cousin"]
    new["sha256"] = new["sha256"][:12]         # the start of one is enough
    record = {k: cousin[k] for k in ("file", "bytes", "sha256")}
    cousin.update(sha256=None, record="stage.json")
    assert "is not the stage record" in lab.run()[1]
    os.remove(lab.dir / J.JOB)
    (lab.dir / "stage.json").write_text(json.dumps(record))
    assert lab.run()[0] == 0


def test_br6_is_left_out_only_when_the_tree_in_the_files_header_is_another_one(tmp_path):
    lab = Lab(tmp_path)
    lab.cfg["rows"]["new"]["br6"] = "there was no time"
    code, err = lab.run()
    assert code == 2 and "new plays the same tree as rplus, so BR6 can't be left out" in err and lab.calls() == []
    lab.file("new", lab.cfg["files"]["new"], menu="limps")
    assert lab.run()[0] == 2            # another config on a started run
    os.remove(lab.dir / J.JOB)
    code, err = lab.run()
    assert code == 0, err
    assert lab.reading()["rows"]["new"]["verdict"] == R.READY
    assert "| attacker BR6, not asked: there was no time |" in (lab.dir / "exam-scorecard.md").read_text()
    assert lab.reading()["rows"]["cut"]["right"]        # a spoiled file has the tree of the file it was made of


def test_the_small_files_of_an_earlier_exam_are_used_again(tmp_path):
    (tmp_path / "1").mkdir()
    (tmp_path / "2").mkdir()
    first = Lab(tmp_path / "1")
    assert first.run()[0] == 0
    made = json.loads((first.dir / J.PREPARED).read_text())
    lab = Lab(tmp_path / "2")
    lab.cfg["trained"]["stranger"].update({k: made["stranger"][k] for k in ("sha256", "cards")})
    code, err = lab.run()
    assert code == 2 and "exam-stranger.bps is not the planned file" in err and lab.calls() == []
    shutil.copy(first.dir / "exam-stranger.bps", lab.dir)
    code, err = lab.run()
    assert code == 0, err
    assert len(lab.calls("vec_lab")) == 1 and "--name small" in lab.calls("vec_lab")[0]
    assert len(lab.calls("abstraction-build")) == 2        # its card tables are built, and must be the same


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


def test_nothing_that_loosens_the_rule_can_be_typed_in():
    assert "its kind comes from its agent's name" in refused(lambda c: c["rows"]["new"].update(kind="searcher"))
    assert "against today's best and the fixed file" in refused(lambda c: c["rows"]["new"].update(best="cousin"))
    assert "against today's best and the fixed file" in refused(lambda c: c["rows"]["new"].update(fixed="cousin"))
    assert "BR6 runs on plain files only" in refused(lambda c: c["agents"].update(new="think:{new}&map=1"))
    assert "cousin sorts cards as new does" in refused(lambda c: c["strangers"].append("cousin"))
    assert "likeliest sorts cards as new does" in refused(lambda c: c["strangers"].append("likeliest") or c["pool"].append("likeliest"))
    assert "the fixed file under another name" in refused(lambda c: c["agents"].update(twin="blueprint:{cousin}&map=1"))
    assert "the fixed file under another name" in refused(lambda c: c["rows"]["new"].update(same="rplus"))
    assert "how" in refused(lambda c: c["processed"].update(cut={"of": "rplus", "how": "polish"}))


def test_both_seatings_cant_be_loosened():
    assert "isn't typed in" in refused(lambda c: c["rows"]["new"].update(turned=[]))
    assert "isn't typed in" in refused(lambda c: c["rows"]["twin"].update(turned=["rplus"]))
    assert "how many sessions of the other seating" in refused(lambda c: c["rows"]["new"]["sessions"].pop("turned"))
    assert "both_seatings is true" in refused(lambda c: c.update(both_seatings="no time"))
    # A known bad version may name its own.
    cfg = M.config()
    cfg["rows"]["thinker"].update(turned=["stranger"], sessions={"strong": 3000, "weak": 3000, "turned": 3000})
    J.check_config(cfg)
    assert [x["table"] for x in J.plays(cfg) if x["part"] == "turned" and x["group"] == "thinker"] == ["stranger"] * 2


def test_the_first_seatings_tables_keep_their_cards():
    # A table's number names its cards: with the second seating and the old tables added, the others keep theirs.
    more, one = M.config(), M.config()
    del one["both_seatings"], one["old_tables"]
    cards = [{(x["test"], x["group"], x["part"], x["table"]): x["stream"] for x in J.plays(c)} for c in (more, one)]
    assert cards[1].items() < cards[0].items() and len(set(cards[0].values())) == len(cards[0]) / 2


def test_the_old_tables_are_the_seven_and_only_versions_sit_them():
    cfg = M.config()
    old = [x for x in J.plays(cfg) if x["part"] == "old"]
    assert [x["table"] for x in old] == [*R.OLD, *R.OLD] and {x["group"] for x in old} == {"versions"}
    assert "aren't typed in" in refused(lambda c: c["rows"]["new"].update(old=["wildcards"]))
    assert "how many sessions at the old tables" in refused(lambda c: c["rows"]["new"]["sessions"].pop("old"))


def test_the_tree_is_the_game_without_its_card_groups(tmp_path):
    for name, menu in (("a", "lean"), ("longer", "lean"), ("b", "limps")):
        (tmp_path / name).write_bytes(M.strategy(name, menu))
    a, longer, b = (J.tree_of(str(tmp_path / x)) for x in ("a", "longer", "b"))
    assert a == longer != b and None not in (a, b)
    # a file in the small form (`blueprint small`) has the same header behind another first word
    (tmp_path / "small").write_bytes(b"PSBLUES\n" + M.strategy("a", "lean")[8:])
    assert J.tree_of(str(tmp_path / "small")) == a
    (tmp_path / "c").write_text("something else")
    assert J.tree_of(str(tmp_path / "c")) is J.tree_of(str(tmp_path / "none")) is None


def test_the_faulty_searcher_is_played_only_on_purpose_and_by_name():
    row = M.bad("big-pot", "strong", pool=["rplus"], sessions={"strong": 40, "weak": 2, "turned": 40, "old": 2})

    def put(cfg, faulty, **more):
        cfg["rows"]["big-pot"] = {**row, **more}
        cfg["faulty"] = faulty
    assert "must not launch" in refused(lambda c: put(c, []))
    assert "must not launch" in refused(lambda c: put(c, ["big-pot"], bad=None, best="best", pool=c["pool"], weak=list(R.WEAK)))
    assert "as an opponent" in refused(lambda c: put(c, ["big-pot"], pool=["big-pot"]) or c.update(strangers=["stranger"]))
    cfg = M.config()
    put(cfg, ["big-pot"])
    J.check_config(cfg)


def test_the_configs_that_are_written(tmp_path, monkeypatch):
    made = {n: {"sha256": n[0].encode().hex() * 32, "cards": {x: SHA for x in J.ABS}, "made": []} for n in ("stranger", "small")}
    (tmp_path / "made.json").write_text(json.dumps(made))
    J.check_config(MC.second("r4"))         # with the files that the trial made on 24 December 2026
    monkeypatch.setattr(MC, "KEPT", str(tmp_path / "not-made-yet.json"))
    with pytest.raises(SystemExit):
        MC.second("r4")         # not before the trial has made its small files
    trial = MC.trial()
    monkeypatch.setattr(MC, "KEPT", str(tmp_path / "made.json"))
    second, version = MC.second("r4"), MC.version("mark-5", "m5.bps", 7, "a" * 64, 1316711)
    J.check_config(MC.second("l4096"))
    for cfg in (trial, second, version):
        J.check_config(copy.deepcopy(cfg))
        assert {r["bad"] for r in cfg["rows"].values() if r.get("bad")} == set(R.MUST_CATCH)
        assert set(cfg["strangers"]) and cfg["fixed"] == "r-plus" and cfg["best"] == ("big-tree" if cfg is version else "r-plus")
        assert cfg["known"]["mean"] == "+0.00" and cfg["known"]["se"] == "1.27"
        # The two full-size strangers that the exam needs sit at a version's exam only.
        assert R.full_strangers(cfg) == (["outside", "second"] if cfg is version else [])
    # The trial and its second look are the exam as it was then: one seating. Every later one has both.
    for key in ("both_seatings", "old_tables", "b0"):
        assert key not in trial and key not in second and key in version
    # The seven old tables were reported in two exams of new versions, the first one and the outside bot's, and no more since.
    assert version["both_seatings"] and version["b0"] and MC.first()["old_tables"] and not version["old_tables"]
    # The stranger is trained once. The second look has the same strong files and other seeds.
    assert MC.trial() == trial and "sha256" not in trial["trained"]["stranger"]
    assert second["trained"]["stranger"]["sha256"] == version["trained"]["stranger"]["sha256"] == made["stranger"]["sha256"]
    assert second["pool"] == trial["pool"] and not {*second["seeds"]["test"], second["seeds"]["attack"]} & {*trial["seeds"]["test"], trial["seeds"]["attack"]}
    longer = MC.longer_br6(2400000000)
    J.check_config(longer)
    assert J.plays(longer) == [] and J.answered(longer) == ["r-plus", "cut"]


def as_pinned(cfg, engine, python, trainer):
    """A config's text, byte for byte as ``make_config`` writes it, with the sha256s of another day's code."""
    cfg = json.loads(json.dumps(cfg))
    cfg["engine"]["digest"], cfg["python"], cfg["trainer"]["files"] = engine, python, trainer
    return json.dumps(cfg, indent=1) + "\n"


def test_the_exams_that_were_played_keep_their_configs():
    """To the last byte. The trial's config is in the repo. Of the first real exam's the job wrote down the start of its sha256
    (exam/first/results/raw.tar.xz, exam-job.json); the pins are those of the commit it was launched from, 434a1c2."""
    with open(os.path.join(MC.RUN, "trial.json"), encoding="utf-8") as f:
        text = f.read()
    old = json.loads(text)
    assert as_pinned(MC.trial(), old["engine"]["digest"], old["python"], old["trainer"]["files"]) == text
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "first_exam_pins.json"), encoding="utf-8") as f:
        pins = json.load(f)
    assert sha(as_pinned(MC.first(), **pins)).startswith("88ac35d9ce872b43")


def test_a_new_version_meets_todays_best_and_the_fixed_file():
    cfg = MC.version("new-one", "new.bps", 7, "a" * 64, 1316601)
    J.check_config(cfg)
    assert (cfg["best"], cfg["fixed"]) == ("big-tree", "r-plus") and cfg["pool"] == ["big-tree", "stranger", "outside", "second"]
    # At every table the version, today's best and the fixed file sit in the same seat on the same cards.
    mine = [x for x in J.plays(cfg) if x["group"] == "versions"]
    assert mine and all(x["arms"] == ["new-one", "big-tree", "r-plus"] for x in mine) and "r-plus" not in {x["table"] for x in mine}
    # Whatever the exam checks itself with stays on the fixed file, and so do the attackers and BR6.
    rows = {n: R.row_config(cfg, n) for n in cfg["rows"]}
    assert {n: (r["best"], r["fixed"]) for n, r in rows.items()} == {
        "new-one": ("big-tree", "r-plus"), "big-pot": ("small", "small"), **dict.fromkeys(("likeliest", "cut", "thinker", "twin"), ("r-plus", "r-plus"))}
    assert cfg["agents"]["twin"] == cfg["agents"]["r-plus"] and rows["twin"]["turned"] == cfg["pool"] and rows["thinker"]["pool"] == ["r-plus", "stranger"]
    assert {x["of"] for x in cfg["processed"].values()} == {"r-plus"} and (cfg["known"]["agent"], cfg["known"]["fixed"]) == ("r4", "r-plus")
    assert set(J.attacked(cfg).values()) == {"r-plus"} and J.answered(cfg) == ["r-plus", "new-one", "likeliest", "cut"]
    assert cfg["br6"] == MC.BR6 and MC.first()["br6"] == MC.BR6_THEN == {"iterations": 600000000, "linear": "20000000,300000000", "value_hands": 6000000}


def test_the_next_adoption_is_a_change_of_one_line(tmp_path, monkeypatch):
    (tmp_path / "file.json").write_text(json.dumps({"name": "bigger", "file": "b.bps", "bytes": 9, "sha256": "b" * 64, "run": "r"}))
    monkeypatch.setattr(MC, "NEXT", str(tmp_path / "file.json"))
    monkeypatch.setattr(MC, "BEST", "bigger")
    cfg = MC.version("newer", "new.bps", 7, "a" * 64, 1316601)
    J.check_config(cfg)
    assert cfg["best"] == "bigger" and cfg["pool"][0] == "bigger" and list(cfg["files"]) == ["r-plus", "bigger", "r4", "newer", "second"]
    assert "against bigger" in cfg["about"]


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
