"""The next exam's kit (docs/research/runs/exam/kit/): whole exams on three pretended machines with a bare repository on this disk (kit_lab.py), and what each part of it has to do by itself. The looks and the sizes are
tested in test_looks.py, tonight's kit in test_pieces.py."""
import copy
import importlib.util
import json
import os
import re
import subprocess
import sys

import pytest

from tools.exam.tests import kit_lab
from tools.exam.tests.kit_lab import KIT, ROOT, Lab

QUIET = {"fcpa6": 0.01, "wide-t": 0.01}         # attackers who are held for certain, however few hands they get here
LEADS = {"strong": 4.0, "formula": 9.0, "amateur": 9.0, "learned": 9.0}


def program(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


X = program("kit", f"{KIT}/kit.py")
C = program("kit_collector", f"{KIT}/collector.py")
O = program("kit_pieces_alone", "docs/research/runs/exam/pieces/pieces.py")


@pytest.fixture
def lab(tmp_path, tmp_path_factory):
    made = []

    def make(*a, **k):
        made.append(Lab(tmp_path, tmp_path_factory.mktemp("closed"), *a, **k))
        return made[-1]
    yield make
    for x in made:
        x.end()


def win(lead, **more):
    """What the made-up engine answers: the candidate truly wins this much everywhere."""
    return {"leads": {**dict.fromkeys(("small", "second", "bot", "think", "formula", "amateur", "learned", "mixed"), lead), **more.pop("leads", {})}, "noise": {**QUIET, **more.pop("noise", {})}, **more}


# A candidate that truly has half of its lead at the weak tables and less than that at the strong ones: no limit refuses it, and the strong tables go on to the last look.
SLOW = win(1.2, leads={"formula": 4.5, "amateur": 4.5, "learned": 4.5}, sleep=0.3)


def rounds(lab):
    """The collector's headlines, oldest first, from whichever branch they are on."""
    return [x.split("PRACTICE: ")[1] for x in sum((lab.heads(j)[::-1] for j in range(1, lab.n + 1)), []) if re.search("PRACTICE: (ROUND|LOOK|THE COLL)", x)]


def whole(lab, verdict, j=1):
    page = lab.last(j)
    assert page.returncode == 0, page.stderr[-2000:]
    assert f"# The exam of the lab's candidate: {verdict}" in page.stdout, page.stdout[:3000]
    return page.stdout


# --- whole exams -----------------------------------------------------------------------------------------------

def test_a_whole_exam_that_is_settled_after_round_1(lab):
    """All of its tables stop, the others go to their end, and nobody reads before."""
    x = lab(fake=win(400))
    for j in (1, 2, 3):
        x.play(j)
    assert "isn't over" in x.last().stderr or x.state() and x.state()["over"]
    x.over()
    first, look = rounds(x)
    assert first.startswith("ROUND 1 IS WHOLE. The hours are split anew") and look.startswith("LOOK 4 OF 4: strong tables settled yes; weak tables settled yes; no limit refuses. THE LOOKS ARE OVER")
    page = whole(x, "passes")
    assert "| strong tables | 1 | the four strong tables, 2.5 errors | settled yes | 1 |" in page
    d = json.loads(x.file(1, "state.json"))["split"]["tables"]
    assert max(t["win"] for t in d.values() if "win" in t) < 20          # nobody plays what no look needs
    assert all("IS THERE" in y or "ARE THERE" in y or "rows, unread" in y or "ROUND 1" in y or "LOOK" in y for j in (1, 2, 3) for y in x.heads(j))


def test_an_exam_that_is_never_settled_before_its_end_and_a_machine_that_dies_in_round_2(lab):
    x = lab(fake=SLOW, leads=LEADS)
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: (s := x.state()) and s["round"] == 1 and len(x.heads(3)) > 3)
    x.dies(3)
    x.over((1, 2))
    said = rounds(x)
    assert [y[:13] for y in said] == ["ROUND 1 IS WH", "LOOK 1 OF 4: ", "LOOK 2 OF 4: ", "LOOK 3 OF 4: ", "LOOK 4 OF 4: "], said
    assert all("strong tables go on" in y for y in said[1:4]) and "THE LOOKS ARE OVER" in said[4]
    whole(x, "")


def test_a_collector_that_is_stopped_in_the_middle_goes_on_with_the_same_line(lab):
    x = lab(fake=SLOW, leads=LEADS)
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: (s := x.state()) and s["round"] == 1)
    split = x.state()["split"]
    x.dies(1)           # a new container too: nothing of it is left but its branch
    x.play(1)
    x.over()
    assert x.state()["split"] == split and not x.file(2, "state.json") and not x.file(3, "state.json")
    whole(x, "")


def test_a_collector_that_never_comes_back_is_followed_by_the_next_number(lab):
    x = lab(fake=SLOW, leads=LEADS)
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: (s := x.state()) and s["round"] == 1)
    split = x.state()["split"]
    x.dies(1)
    x.over((2, 3))
    assert x.state()["split"] == split and x.file(2, "state.json")
    whole(x, "", 2)
