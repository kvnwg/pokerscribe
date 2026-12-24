"""Every collected test ran, once, and none was skipped (.github/workflows/python.yml).

The workflow lists the tests first (`python -m pytest --collect-only`), then runs them in two
calls: most on several processes at once, the ones marked `alone` afterwards by themselves. Each
call writes a JUnit report. This compares the reports with the list, name by name, so a process
that died, a call that never started or a test that fell between the two calls can't look green.

    python tools/ci/check_pytest.py collected.txt parallel.xml alone.xml
"""
import collections
import os
import sys
import xml.etree.ElementTree as ET


def report_name(node_id):
    """The name pytest's JUnit report gives a test: `a/test_b.py::C::test_d[e::f]` is
    `a.test_b.C::test_d[e::f]` (the class name, `::`, the test's own name)."""
    path, bracket, params = node_id.partition("[")
    parts = path.split("::")
    parts[0] = parts[0].replace("/", ".")
    if parts[0].endswith(".py"):
        parts[0] = parts[0][:-3]
    return ".".join(parts[:-1]) + "::" + parts[-1] + bracket + params


def read_collected(text):
    """The tests in the output of `pytest --collect-only -q`: one node id a line, then a blank
    line and the count, which must agree."""
    names, count = [], None
    for line in text.splitlines():
        if count is None and "::" in line and not line.startswith((" ", "=")):
            names.append(report_name(line))
        words = line.split()
        if len(words) >= 3 and words[1] in ("test", "tests") and words[2] == "collected":
            count = int(words[0].split("/")[0])  # "20/25 tests collected (5 deselected)" lists 20
    if not names or count != len(names):
        raise ValueError(f"the list of tests is not whole: {len(names)} names, and pytest counted {count}")
    return names


def read_report(path):
    """The names in one JUnit report, and its skipped tests with their reasons."""
    ran, skipped = [], []
    for case in ET.parse(path).getroot().iter("testcase"):
        name = "::".join(p for p in (case.get("classname"), case.get("name")) if p)
        skip = case.find("skipped")
        if skip is not None and skip.get("type") != "pytest.xfail":
            why = skip.get("message")
            if why == "collection skipped":  # a whole file: the reason is in the text
                why = " ".join((skip.text or why).split())
            skipped.append(f"{name}: {why}")
        ran.append(name)
    return ran, skipped


def check(collected_path, report_paths):
    """The problems found, one line each, and the number of tests that ran."""
    problems = []
    try:
        with open(collected_path, encoding="utf-8") as f:
            collected = collections.Counter(read_collected(f.read()))
    except (OSError, ValueError) as e:
        return [f"No list of the tests: {e}"], 0
    ran = collections.Counter()
    for path in report_paths:
        if not os.path.exists(path):
            problems.append(f"pytest wrote no {os.path.basename(path)}, so its tests can't be counted.")
            continue
        try:
            names, skipped = read_report(path)
        except ET.ParseError as e:
            problems.append(f"{os.path.basename(path)} is not a whole report: {e}")
            continue
        ran.update(names)
        problems += [f"Skipped: {s}" for s in skipped]
    problems += [f"Never ran: {n}" for n in sorted((collected - ran).elements())]
    problems += [f"Ran more often than it was collected: {n}" for n in sorted((ran - collected).elements())]
    return problems, sum(ran.values())


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    problems, ran = check(argv[0], argv[1:])
    for line in problems[:200]:
        print(f"::error::{line}")
    if problems:
        sys.exit(f"{len(problems)} problems. A skipped test needs what it lacks installed in this workflow; "
                 "a test that never ran means a process died or a call didn't start.")
    print(f"Every collected test ran, and none was skipped: {ran} tests.")


if __name__ == "__main__":
    main(sys.argv[1:])
