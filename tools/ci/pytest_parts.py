"""Runs one of the three parts of the suite (.github/workflows/python.yml):

    python -m pytest -p tools.ci.pytest_parts --part 1        (or 2, or 3)

Each part takes about as long as the others. Every test has exactly one part, whatever its file:
a new file in app/tests is in part 2, one in any other folder in part 3.
"""
import pytest

PART_1 = (  # the learners, whose tests train on PyTorch, and the longest tests of the table reader
    "tools/abr6/", "tools/n0/", "tools/n1/", "tools/valuenet/",
    "app/tests/test_avatar_tables.py", "app/tests/test_camera.py", "app/tests/test_camera_bench.py",
    "app/tests/test_camera_ocr.py", "app/tests/test_fanned.py",
)


def part_of(node_id):
    if node_id.startswith(PART_1):
        return 1
    return 2 if node_id.startswith("app/") else 3


def pytest_addoption(parser):
    parser.addoption("--part", type=int, choices=(1, 2, 3), help="run one of the suite's three parts")


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    part = config.getoption("--part")
    if part is not None:
        others = [i for i in items if part_of(i.nodeid) != part]
        config.hook.pytest_deselected(items=others)
        items[:] = [i for i in items if part_of(i.nodeid) == part]
