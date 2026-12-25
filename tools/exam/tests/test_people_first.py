"""The sealed people before an exam (tools/exam/people_first.py), on stand-ins: nothing without the word, no block twice, and no exam after a no."""
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.council import sealed as S
from tools.exam import job as J
from tools.exam import people_first as P
from tools.exam import read as R
from tools.exam.tests import test_job as T

WORD = {"word": "the manager, 25 December 2026, 15:00 UTC, for the version frozen in abcdef0", "frozen in": "abcdef0"}
VERSIONS = {"today": "v0", "chosen": "v1", "plain": "new"}
PRACTICE = {"practice": {"seed": 1317850, "tables": 8, "block": 4, "clear": 2.5}}
# The exam's job is only told apart here: what it does itself is test_job.py's.
START = ("import sys; from tools.exam import job, people_first\n"
         "job.main = lambda argv: open(sys.argv[1], 'a').write(' '.join(argv) + '\\n') and 0\nsys.exit(people_first.main(sys.argv[2:]))")


class Lab(T.Lab):
    def __init__(self, tmp, more=10.0, how=WORD, **plan):
        super().__init__(tmp, {"agents": {}, "folk": more, **plan})
        folk = self.bins / "folk"
        folk.write_text((self.bins / "exam").read_text())
        folk.chmod(0o755)
        cfg = self.cfg
        cfg["agents"].update(v0="council:{new}&map=1&pays=0.06", v1="council:{new}&map=1&pays=0.15")
        cfg["rows"]["new"].update(group="file", best="rplus", measures=True, attack="no", br6="no")
        cfg["rows"]["v1"] = {**cfg["rows"]["new"], "agent": "v1", "group": "council", "through": "new", "attack": True}
        del cfg["rows"]["v1"]["best"], cfg["rows"]["v1"]["measures"]
        cfg.update({"best": "v0", "same cards": True}, **({P.SECTION: {"versions": dict(VERSIONS), **how}} if how is not None else {}))
        self.started = tmp / "exam-started"

    def command(self):
        return [sys.executable, "-c", START, str(self.started), *super().command()[3:]]

    def exams(self):
        return len(self.started.read_text().splitlines()) if self.started.exists() else 0

    def answer(self):
        return json.loads((self.dir / P.ANSWER).read_text())


def test_a_win_starts_the_exam_and_nothing_is_played_twice(tmp_path):
    lab = Lab(tmp_path)
    code, err = lab.run()
    assert code == 0 and lab.exams() == 1, err
    calls = lab.calls("folk play")
    assert [c.split("--first ")[1].split()[0] for c in calls] == [str(100 * k) for k in range(10)]
    assert all("--seed 1317861 " in c and "--sessions 100 " in c and f"--open-sealed {S.WHY}" in c for c in calls) and ">" not in calls[0]
    # Today's council first, then the next one, then the plain file.
    names = calls[0].split("--agent ")[1].split()[0].split(",")
    assert [n.rpartition("&")[2] for n in names] == ["pays=0.06", "pays=0.15", "map=1"] and names[2].startswith("blueprint:")
    got = lab.answer()
    assert got["passes"] and got["seed"] == S.SEED and got["word"] == WORD["word"] and got["page"].startswith("**It passes:**") and WORD["word"] in err
    # Each block is a file that goes to storage (exam-*), and the exam's reader doesn't take it for one of its own.
    assert len(list(lab.dir.glob("exam-sealed-*.jsonl"))) == 10 and not [n for n in R.load(str(lab.dir)) if "sealed" in n]
    # On a restart the answer is there: straight to the exam, and it gets the same words.
    assert lab.run()[0] == 0 and lab.exams() == 2 and len(lab.calls("folk play")) == 10
    assert "--config" in lab.started.read_text() and "--checkpoint-dir" in lab.started.read_text()


def test_a_no_leaves_the_exam_alone(tmp_path):
    lab = Lab(tmp_path, more=2.0)       # 1.3 errors
    for _ in range(2):                  # and it stays a no on a restart, without another table
        code, err = lab.run()
        assert code == 0 and lab.exams() == 0 and P.NO in err and "**It does not pass:**" in err
    assert not lab.answer()["passes"] and len(lab.calls("folk play")) == 10 and not lab.calls("exam ")
    seeds = [str(s) for s in (*lab.cfg["seeds"]["test"], lab.cfg["seeds"]["attack"])]
    assert not [c for c in lab.calls() for s in seeds if s in c]


def test_a_stop_in_the_middle_plays_no_whole_block_again(tmp_path):
    lab = Lab(tmp_path, hang=["--first 300"])
    p = subprocess.Popen(lab.command(), cwd=J.ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.monotonic() + 60
    while not lab.calls("--first 300") and time.monotonic() < end:
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    assert p.wait(30) == 75 and lab.exams() == 0 and not (lab.dir / P.ANSWER).exists() and len(list(lab.dir.glob("exam-sealed-*"))) == 3
    lab.plan({"agents": {}, "folk": 10.0})
    assert lab.run()[0] == 0 and lab.exams() == 1
    assert [len(lab.calls(f"--first {100 * k} ")) for k in range(10)] == [1, 1, 1, 2, 1, 1, 1, 1, 1, 1]


@pytest.mark.parametrize("how, words", [
    ({**WORD, "word": ""}, "no sealed seed without the manager's word"), ({**WORD, "word": "yes, today"}, "no sealed seed without the manager's word"),
    ({"word": " ", "frozen in": ""}, "no sealed seed without the manager's word"), ({}, "either the manager's word"), ({**WORD, **PRACTICE}, "either the manager's word"),
    ({"practice": {**PRACTICE["practice"], "seed": 1317861}}, "one of the folk's open seeds"), ({"practice": {**PRACTICE["practice"], "seed": 1316722}}, "one of the folk's open seeds"),
    ({"practice": {**PRACTICE["practice"], "block": 3}}, "whole blocks")])
def test_nothing_is_played_without_the_word(tmp_path, how, words):
    lab = Lab(tmp_path, how=how)
    code, err = lab.run()
    assert code == 2 and words in err and lab.exams() == 0 and not lab.calls()


@pytest.mark.parametrize("versions", [{**VERSIONS, "today": "best"}, {**VERSIONS, "plain": "rplus"}, {**VERSIONS, "chosen": "new"}, dict(reversed(VERSIONS.items()))])
def test_only_the_bots_of_the_exam_play_and_in_the_one_order(tmp_path, versions):
    lab = Lab(tmp_path)
    lab.cfg[P.SECTION]["versions"] = versions
    code, err = lab.run()
    assert code == 2 and P.SECTION in err and lab.exams() == 0 and not lab.calls()


def test_practice_takes_an_open_seed_and_cant_open_a_sealed_one(tmp_path):
    lab = Lab(tmp_path, how=PRACTICE)
    code, err = lab.run()
    assert code == 0 and lab.exams() == 1, err
    calls = lab.calls("folk play")
    assert len(calls) == 2 and all("--seed 1317850 " in c and "--open-sealed" not in c for c in calls) and lab.answer()["seed"] == 1317850


def test_a_wrong_file_an_illegal_move_or_a_failing_program_is_never_an_answer(tmp_path):
    lab = Lab(tmp_path)
    (lab.dir / lab.cfg["files"]["new"]["file"]).write_bytes(b"x")
    code, err = lab.run()
    assert code == 2 and lab.exams() == 0 and not lab.calls(), err
    for k, (plan, want) in enumerate((({"illegal": 1}, 2), ({"fail": ["--first 500"]}, 1))):
        (tmp_path / str(k)).mkdir()
        lab = Lab(tmp_path / str(k), **plan)
        assert lab.run()[0] == want and lab.exams() == 0 and not (lab.dir / P.ANSWER).exists()


def test_without_the_section_it_is_the_exams_job(tmp_path):
    lab = Lab(tmp_path, how=None)
    assert lab.run()[0] == 0 and lab.exams() == 1 and not lab.calls() and not (lab.dir / P.ANSWER).exists()
