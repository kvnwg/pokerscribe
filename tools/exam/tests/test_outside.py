"""The outside bot at the exam's tables: beside the others, in parts, locked up or not at all."""
import json
import os
import threading

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M
from tools.exam.tests.test_job import GOOD, Lab
from tools.s1b_b.job import Refused


class Stand:
    """Stands in for tools/outside_bot/bot.py's Bot, whose own tests show that its lock holds."""
    calls, why = [], None       # type: ignore[var-annotated]

    def __init__(self, folder, run, *, cargo, secret, env):
        self.secret, self.checks, self.run = secret, [{"reached": []}], run
        Stand.calls = []

    def fetch(self):
        self.calls.append("fetch")

    def build(self):
        self.calls.append("build")

    def start(self, ports):
        self.calls.append(("start", ports))
        if Stand.why:
            raise Refused(Stand.why)

    def beside(self, cmd):
        self.calls.append("beside")
        return ["env", "IN_THE_CAGE=1", *cmd]

    def stop(self):
        self.calls.append("stop")


@pytest.fixture
def lab(tmp_path):
    Stand.why = None
    out = Lab(tmp_path)
    c = out.cfg
    c["agents"]["outsider"], c["pool"], c["strangers"] = "outside", ["rplus", "cousin", "stranger", "outsider"], ["stranger", "outsider"]
    c["engine"], c["cargo"] = {"path": os.path.join(J.ROOT, "engine")}, {"path": "cargo", "env": {}}
    c["rows"]["new"]["sessions"] = {**M.SESSIONS, "outsider": 9000}
    return out


def run(lab):
    text = json.dumps(lab.cfg)
    job = J.Job(json.loads(text), str(lab.dir), text=text, bins=str(lab.bins), tick=0.01, bot=Stand)
    return job, job.run()


def test_its_tables_are_played_in_parts_beside_the_others(lab):
    job, code = run(lab)
    assert code == 0
    assert [x for x in Stand.calls if x != "beside"] == ["fetch", "build", ("start", [8391, 8392]), "stop"]
    mine = lab.calls("strong:outside:127.0.0.1:8391-8392")
    # Three parts of the version's table and one of the second name's, in each test. The same in the other seating.
    alone = lab.calls("lone:outside:127.0.0.1:8391-8392")
    assert len(mine) == len(alone) == 2 * (3 + 1) and Stand.calls.count("beside") == 16
    assert all("--threads 3" in c for c in mine + alone)
    assert [c.split("--first ")[1].split()[0] for c in mine[:4]] == ["0", "4000", "8000", "0"]
    whole = json.loads((lab.dir / R.play_name("versions", 1, "outsider")).read_text())
    turned = json.loads((lab.dir / R.turned_name("versions", 1, "outsider")).read_text())
    assert whole["sessions"] == turned["sessions"] == 9000 and whole["outside"]["decisions"] == 9_000_000
    got = lab.reading()
    assert got["faults"] == [] and got["rows"]["new"]["verdict"] == R.READY
    assert "1 full-size strangers and needs 2" in (lab.dir / "exam-scorecard.md").read_text()
    assert json.loads((lab.dir / J.LOCK).read_text()) == {"checks": [{"reached": []}]}
    # The same gain as at a table of one piece, and the error of all its sessions.
    f = R.minus(whole, "new", "best")
    assert abs(f.mean - 2.0) < 1e-9 and abs(f.se - 40 / 9000 ** 0.5) < 0.01
    assert R.guest(got_all := {p.name: json.loads(p.read_text()) for p in lab.dir.glob("exam-*.json")})["decisions"] == 2 * 2 * 9_300_000
    assert "part-turned-versions-1-outsider-002" in " ".join(got_all)
    # Everything is there: it isn't started again. A lost part is played alone.
    Stand.calls = []
    assert run(lab)[1] == 0 and Stand.calls == []
    (lab.dir / R.play_name("versions", 1, "outsider")).unlink()
    (lab.dir / R.part_name(R.play_name("versions", 1, "outsider"), 1)).unlink()
    before = len(lab.calls("exam play"))
    assert run(lab)[1] == 0 and Stand.calls.count("beside") == 1 and len(lab.calls("exam play")) == before + 1
    assert json.loads((lab.dir / R.play_name("versions", 1, "outsider")).read_text()) == whole


def test_a_lock_that_doesnt_hold_ends_it_for_good(lab):
    Stand.why = "the metadata address can be reached"
    assert run(lab)[1] == 2
    assert Stand.calls[-1] == "stop" and "beside" not in Stand.calls and lab.calls("outside:") == []
    Stand.why, Stand.calls = None, []
    job, code = run(lab)
    assert code == 2 and Stand.calls == []
    assert lab.reading()["rows"]["new"]["verdict"] == "not yet"


def test_nothing_of_ours_is_left_out_of_what_it_must_not_read(lab):
    job, _ = run(lab)
    ours = set(job.ours())
    assert {str(lab.dir), str(lab.bins / "exam"), J.ROOT, lab.cfg["cards"]["k200"]["dir"], "/root", "/etc/shadow"} <= ours
    assert all(str(lab.dir / f["file"]) in ours for f in lab.cfg["files"].values())


def test_the_others_end_its_tables_when_they_fail(lab):
    lab.plan({**GOOD, "fail": ["--table amateur"], "hang": ["strong:outside:"]})
    job, code = run(lab)
    assert code == 1 and Stand.calls[-1] == "stop" and threading.active_count() == 1


@pytest.mark.parametrize("bad, fault", [(0, False), (40, False), (60, True)])
def test_its_unusable_answers_are_no_illegal_moves_until_there_are_too_many(bad, fault):
    """9 million answers: the limit of the bot's own run, 1 in 100,000, counts each twice (unusable, and illegal)."""
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 2.0})
    line = got[R.play_name("versions", 1, "outsider")]
    line["illegal"][0] = bad
    line["outside"] = {"decisions": 9_000_000, "asked": 1, "refused": 0, "bad_answers": bad, "sources": {"blueprint": 9_000_000}, "examples": []}
    assert R.measured(cfg, got, "new")["illegal"] == 0
    assert R.guest(got)["too many"] is fault
    faults = R.reading(cfg, got)["faults"]
    assert any("too many of the outside bot's answers" in f for f in faults) is fault
    line["illegal"][1] += 1      # one of ours
    assert R.measured(cfg, got, "new")["illegal"] == 1


@pytest.mark.parametrize("change, word", [
    ({"agents": "outside:127.0.0.1:80"}, "no address or options"),
    ({"outside": {}}, "outside: servers, threads, part"),
    ({"strangers": ["stranger"]}, "one stranger in the pool"),
    ({"row": {"agent": "outsider"}}, "an opponent, nothing else"),
])
def test_a_config_that_seats_it_wrongly_is_refused(change, word):
    cfg = M.config()
    if "agents" in change:
        cfg["agents"]["outsider"] = change["agents"]
    cfg["rows"]["new"].update(change.get("row", {}))
    cfg.update({k: v for k, v in change.items() if k in ("outside", "strangers")})
    with pytest.raises(Refused, match=word):
        J.check_config(cfg)


def test_our_own_second_stranger_joins_once_its_file_is_there(tmp_path):
    base = {"agents": {}, "cards": {}, "files": {}, "pool": ["r-plus"], "strangers": [], "trained": {},
            "rows": {"new": {"group": "versions", "sessions": {"strong": 15000, "weak": 18000}}, "twin": {"sessions": {"strong": 300}}}}
    at = tmp_path / "file.json"
    one = MC.with_strangers(json.loads(json.dumps(base)), str(at))
    assert one["pool"] == ["r-plus", "outside"] and R.full_strangers(one) == ["outside"]
    assert one["rows"]["new"]["sessions"] == {"strong": 15000, "weak": 18000, "outside": MC.OUTSIDE_SESSIONS}
    assert one["rows"]["twin"]["sessions"] == {"strong": 300}
    sha = {x: x[0].encode().hex() * 32 for x in J.ABS}
    at.write_text(json.dumps({"file": "second.bps", "bytes": 5, "sha256": "ab" * 32, "cards": sha}))
    two = MC.with_strangers(json.loads(json.dumps(base)), str(at))
    assert two["strangers"] == ["outside", "second"] and R.full_strangers(two) == ["outside", "second"]
    assert two["files"]["second"]["cards"] == "second" and two["cards"]["second"]["files"] == sha
