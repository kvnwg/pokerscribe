"""tools/latency/condition.sh: the approved load conditions' settings (dry run, so no root,
cgroup or stress-ng needed)."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "condition.sh"
W = 29_000_000_000  # Mark 4's working set, about 29 GB


def plan(cond: str, *extra: str) -> str:
    out = subprocess.run(
        ["bash", str(SCRIPT), cond, "--cores", "0-15", "--w-bytes", str(W), "--dry-run", *extra,
         "--", "latency", "run", "--cgroup", "{cgroup}", "--condition", "{condition}",
         "--out", "r{copy}.json"],
        capture_output=True, text=True, check=True,
    )
    return out.stdout


@pytest.mark.parametrize(
    "cond,limit,stress,copies",
    [
        ("D", "max", 0, 1),
        ("C50", "max", 8, 1),
        ("C100", "max", 16, 1),
        ("CA", "max", 0, 2),
        ("M125", str(W * 125 // 100), 0, 1),
        ("M105", str(W * 105 // 100), 0, 1),
        ("C50+M105", str(W * 105 // 100), 8, 1),
    ],
)
def test_each_condition(cond, limit, stress, copies):
    text = plan(cond)
    assert f"memory.max {limit}," in text
    assert f"stress threads {stress}," in text
    assert f"copies {copies}" in text
    assert ("stress-ng --cpu" in text) == (stress > 0)
    for c in range(1, copies + 1):
        assert f"--out r{c}.json" in text
    assert f"--condition {cond}" in text
    assert "{cgroup}" not in text


def test_split_core_lists_count():
    out = subprocess.run(
        ["bash", str(SCRIPT), "C100", "--cores", "0-7,16-23", "--dry-run", "--", "true"],
        capture_output=True, text=True, check=True,
    ).stdout
    assert "(16)" in out and "stress threads 16," in out


def test_memory_conditions_need_w():
    r = subprocess.run(
        ["bash", str(SCRIPT), "M105", "--cores", "0-15", "--dry-run", "--", "true"],
        capture_output=True, text=True,
    )
    assert r.returncode == 2


def test_unknown_condition_refused():
    r = subprocess.run(
        ["bash", str(SCRIPT), "C75", "--cores", "0-15", "--dry-run", "--", "true"],
        capture_output=True, text=True,
    )
    assert r.returncode == 2


SEARCHER = "search6:m.bps?iters=400/300/1000&min=32&multi={}&leaf=m.bps.leaf&map=1"


@pytest.mark.parametrize("multi,refused", [
    ("average&miters=6976/33984/4096&mmin=4096", True),
    ("average&miters=6976/33984/4096&mmin=4096&mcache=32", True),
    ("final", True),
    ("average&mfocus=on", True),
    ("average&miters=6976/33984/4096&mmin=4096&mcache=32&mfocus=on&mkeys=bucket", False),
    ("off", False),
])
def test_the_faulty_multiway_setting_is_refused(multi, refused):
    r = subprocess.run(
        ["bash", str(SCRIPT), "D", "--cores", "0-15", "--dry-run", "--", "search",
         "table-latency", "run", "--agent", SEARCHER.format(multi)],
        capture_output=True, text=True,
    )
    assert r.returncode == (2 if refused else 0), r.stderr
    assert ("docs/research/runs/s1b/launch/PLAN.md, line 70" in r.stderr) == refused


def test_the_message_names_the_line_that_forbids_it():
    root = SCRIPT.parents[2]
    line = (root / "docs/research/runs/s1b/launch/PLAN.md").read_text().splitlines()[69]
    assert "must not launch" in line
