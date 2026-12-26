"""Runs one of the three parts of the suite (.github/workflows/python.yml):

    python -m pytest -p tools.ci.pytest_parts --part 1        (or 2, or 3)

Each part takes about as long as the others. Every test has exactly one part, whatever its file:
a new file in app/tests is in part 2, one in any other folder in part 3. If a part grows too long,
move its longest files to another list (each part's log ends with its slowest tests).
"""
import pytest

PART_1 = (  # the learners, whose tests train on PyTorch, and long tests of the app
    "tools/abr6/", "tools/n0/", "tools/n1/", "tools/valuenet/",
    "app/tests/test_avatar_tables.py", "app/tests/test_camera.py", "app/tests/test_camera_ocr.py",
    "app/tests/test_fanned.py", "app/tests/test_engine_bindings.py", "app/tests/test_l3.py",
)
PART_2 = ("tools/council/",)  # beside the rest of app/
PART_3 = (  # beside every folder but app/: more long tests of the app
    "app/tests/test_advice_fuzz.py", "app/tests/test_b0_arena.py",
)


def part_of(node_id):
    if node_id.startswith(PART_1):
        return 1
    if node_id.startswith(PART_3):
        return 3
    return 2 if node_id.startswith(("app/", *PART_2)) else 3


def pytest_addoption(parser):
    parser.addoption("--part", type=int, choices=(1, 2, 3), help="run one of the suite's three parts")


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    part = config.getoption("--part")
    if part is not None:
        others = [i for i in items if part_of(i.nodeid) != part]
        config.hook.pytest_deselected(items=others)
        items[:] = [i for i in items if part_of(i.nodeid) == part]
