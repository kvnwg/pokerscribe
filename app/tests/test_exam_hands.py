"""`tools/exam_hands.py`: public recorded hands to nameless lines for the exam's learned players."""

import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from tools import exam_hands

ROOT = Path(__file__).resolve().parents[2]
NAMES = ["ann", "bob", "cat", "dan", "eve", "fay"]
HAND = """[1]
variant = 'NT'
antes = [0, 0, 0, 0, 0, 0]
blinds_or_straddles = [0.5, 1, 0, 0, 0, 0]
starting_stacks = [inf, 100, 80.5, inf, 40, 20]
actions = ['d dh p1 ????', 'd dh p2 AcQd', 'p3 f', 'p4 cbr 3', 'p5 f', 'p6 f', 'p1 f', 'p2 cc', 'd db 4s3hQh', 'p2 cc', 'p4 cbr 4.25', 'p2 cc', 'd db Qd', 'd db 9h', 'p2 sm AcQd']
players = ['ann', 'bob', 'cat', 'dan', 'eve', 'fay']
"""


def block(text: str = HAND) -> str:
    return text.split("[1]\n", 1)[1]


def test_a_hand_becomes_a_line_without_names():
    ids = {}
    why, line = exam_hands.line_of(block(), 7, ids)
    assert why == ""
    assert line == ("7|0 1 2 3 4 5|9999.0 100.0 80.5 9999.0 40.0 20.0|-- AcQd -- -- -- --|4s3hQhQd9h|"
                    "2:f 3:r:300 4:f 5:f 0:f 1:c 1:c 3:r:425 1:c")
    assert not any(name in line for name in NAMES)


@pytest.mark.parametrize("old, new, why", [
    ("'NT'", "'FT'", "another game"),
    ("[0.5, 1, 0, 0, 0, 0]", "[0.5, 1, 0, 0, 0]", "not six players"),
    ("[0.5, 1, 0, 0, 0, 0]", "[0.5, 1, 2, 0, 0, 0]", "other blinds"),
    ("antes = [0,", "antes = [1,", "other blinds"),
    ("'p3 f'", "'p3 xx'", "not readable"),
])
def test_other_hands_are_left_out(old, new, why):
    assert exam_hands.line_of(block(HAND.replace(old, new)), 0, {}) == (why, "")


def test_nobody_counts_in_two_parts():
    seen = []
    for part in (1, 2, 3):
        _, line = exam_hands.line_of(block(), 0, {}, part, 3)
        stacks = line.split("|")[2].split()
        seen.append({n for n, s in zip(NAMES, stacks) if s != "0.0"})
        # the moves of the others stay
        assert line.split("|")[5].count(":r:") == 2
    assert set().union(*seen) == set(NAMES)
    assert sum(map(len, seen)) == len(NAMES)


def test_the_tool_reads_only_the_files_asked_for(tmp_path):
    archive, out = tmp_path / "hands.zip", tmp_path / "lines.txt"
    with zipfile.ZipFile(archive, "w") as z:
        for i in range(3):
            z.writestr(f"data/handhq/SITE/1/f_{i}-X.phhs", HAND + HAND.replace("[1]", "[2]"))
        z.writestr("data/handhq/OTHER/1/f_0-X.phhs", HAND)
    run = [sys.executable, "-I", str(ROOT / "tools" / "exam_hands.py"), str(archive), str(out), "1/1"]
    subprocess.run([*run, "SITE:1:2"], check=True, capture_output=True)
    lines = out.read_text().splitlines()
    assert len(lines) == 4 and {line.split("|")[0] for line in lines} == {"0", "1"}
    assert subprocess.run([*run, "SITE:2:2"], capture_output=True).returncode != 0
