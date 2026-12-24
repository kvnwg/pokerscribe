"""The three parts of the suite (tools/ci/pytest_parts.py) are the whole suite, once."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "tools", "ci"))
import check_pytest as C  # noqa: E402
import pytest_parts as P  # noqa: E402


def test_the_parts_are_the_suite_and_share_nothing():
    listings = [subprocess.Popen([sys.executable, "-m", "pytest", "--collect-only", *args], cwd=ROOT,
                                 stdout=subprocess.PIPE, text=True)
                for args in ([], *(["-p", "tools.ci.pytest_parts", "--part", str(k)] for k in (1, 2, 3)))]
    whole, *parts = (C.read_collected(p.communicate(timeout=300)[0]) for p in listings)
    assert all(parts) and sorted(whole) == sorted(sum(parts, []))


def test_every_name_on_the_lists_exists():
    assert [n for n in P.PART_1 + P.PART_3 if not os.path.exists(os.path.join(ROOT, n))] == []
