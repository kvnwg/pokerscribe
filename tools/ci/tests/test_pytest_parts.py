"""The three parts of the suite (tools/ci/pytest_parts.py) are the whole suite, once."""
import configparser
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
    assert [n for n in P.PART_1 + P.PART_2 + P.PART_3 if not os.path.exists(os.path.join(ROOT, n))] == []


def test_every_folder_of_tests_is_on_the_list():
    """A folder that pytest.ini doesn't name is never run on GitHub, and nobody hears of a test that breaks there. This folder is run by the workflow itself."""
    files = subprocess.run(["git", "ls-files", "app", "tools"], cwd=ROOT, stdout=subprocess.PIPE, text=True, check=True).stdout.split("\n")
    folders = {os.path.dirname(f) for f in files if os.path.basename(f).startswith("test_") and f.endswith(".py")}
    ini = configparser.ConfigParser()
    ini.read(os.path.join(ROOT, "pytest.ini"))
    assert len(folders) > 20 and folders - {"tools/ci/tests"} - set(ini["pytest"]["testpaths"].split()) == set()
