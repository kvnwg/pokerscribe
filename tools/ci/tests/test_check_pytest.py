"""The check that every test ran (tools/ci/check_pytest.py). python.yml runs these in a step of
their own; they aren't in pytest.ini's folders, so they don't count among the suite's tests."""
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import check_pytest as C  # noqa: E402

SUITE = """
import os, pytest

class TestC:
    @pytest.mark.parametrize("x", ["a::b", "c[d]", "e/f.py", "a space"])
    def test_in_a_class(self, x):
        pass

@pytest.mark.parametrize("n", range(20))
def test_plain(n):
    pass

@pytest.mark.alone
def test_by_itself():
    pass
"""


@pytest.fixture()
def runs(tmp_path):
    """A small suite, listed and run as the workflow does."""
    (tmp_path / "sub").mkdir()
    (tmp_path / "pytest.ini").write_text("[pytest]\naddopts = -q\nmarkers =\n    alone: x\n")
    (tmp_path / "sub" / "test_s.py").write_text(SUITE)

    def pytest_(*args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
        return subprocess.run([sys.executable, "-m", "pytest", *args], cwd=tmp_path, env=env,
                              capture_output=True, text=True, timeout=120)

    def go(extra=""):
        with open(tmp_path / "sub" / "test_s.py", "a") as f:
            f.write(extra)
        (tmp_path / "collected.txt").write_text(pytest_("--collect-only").stdout)
        go.code = pytest_("-n", "2", "-m", "not alone", "--junitxml=parallel.xml").returncode
        pytest_("-m", "alone", "--junitxml=alone.xml")
        return check()

    def check():
        return C.check(str(tmp_path / "collected.txt"), [str(tmp_path / "parallel.xml"), str(tmp_path / "alone.xml")])

    go.check, go.path = check, tmp_path
    return go


def test_a_whole_run_passes(runs):
    assert runs() == ([], 25)


def test_a_skipped_test_or_file_is_told(runs):
    (runs.path / "sub" / "test_whole.py").write_text(
        "import pytest\npytest.importorskip('no_such_package')\ndef test_x():\n    pass\n")
    problems, _ = runs("\n@pytest.mark.skip(reason='no screen')\ndef test_z():\n    pass\n")
    assert any(p.startswith("Skipped: sub.test_s::test_z: no screen") for p in problems)
    assert any(p.startswith("Skipped: ") and "no_such_package" in p for p in problems)


def test_a_dead_process_is_told(runs):
    """xdist fails the test its process died in and gives the rest to a new one: pytest's own exit
    code is red, and no test is lost."""
    problems, ran = runs("\ndef test_dies():\n    os._exit(0)\n")
    assert runs.code == 1 and problems == [] and ran == 26


def test_a_missing_or_cut_report_and_missing_tests_are_told(runs):
    runs()
    alone, parallel = runs.path / "alone.xml", runs.path / "parallel.xml"
    kept = alone.read_text()
    alone.unlink()
    problems, ran = runs.check()
    assert ran == 24 and len(problems) == 2 and "no alone.xml" in problems[0]
    assert problems[1] == "Never ran: sub.test_s::test_by_itself"
    alone.write_text(kept[: len(kept) // 2])
    assert "not a whole report" in runs.check()[0][0]
    alone.write_text(kept)
    assert runs.check() == ([], 25)
    alone.write_text(parallel.read_text())  # the same tests twice, one never
    problems, _ = runs.check()
    assert "Never ran: sub.test_s::test_by_itself" in problems
    assert sum(p.startswith("Ran more often") for p in problems) == 24


def test_a_list_of_a_part_counts_the_part():
    text = "a/test_b.py::test_c[x y]\na/test_b.py::D::test_e\n\n2/7 tests collected (5 deselected) in 0.10s\n"
    assert C.read_collected(text) == ["a.test_b::test_c[x y]", "a.test_b.D::test_e"]


def test_a_list_that_is_not_whole_is_refused(runs):
    runs()
    listed = runs.path / "collected.txt"
    lines = listed.read_text().splitlines()
    for text in ("", "\n".join(lines[1:]), "\n".join(lines[:-1])):
        listed.write_text(text)
        problems, _ = runs.check()
        assert "No list of the tests" in problems[0]
