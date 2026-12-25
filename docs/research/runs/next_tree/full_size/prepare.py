"""LAUNCH.md's small steps for the next tree's full-size training: ``form FORM LENGTH "WHERE THE READING IS"``, ``settings``, ``sources``,
``bucket`` (the two files that the machine will fetch are there) and ``result DIR``. They are tools/full_size/kit.py's. Standard library only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.full_size import kit, next_tree  # noqa: E402

STEPS = kit.Steps(HERE, next_tree, "next-tree-1", "next-tree-full.json", lambda f: (next_tree.LENGTH[f["length"]]["at"][-1], "the planned rounds"))


def form(which: str, length: str, reading: str) -> str:
    """``wide`` or ``two``, ``long`` or ``short``. The lab's trees must be in this checkout, with this kit's menu."""
    f = {"form": which, "length": length, "reading": reading}
    next_tree.plan(f)       # refuses a word that it doesn't know
    next_tree.known(f)
    return STEPS.form(f)


if __name__ == "__main__":
    kit.steps_main(STEPS, form, __doc__)
