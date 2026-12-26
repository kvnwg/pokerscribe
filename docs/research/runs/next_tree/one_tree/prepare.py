"""LAUNCH.md's small steps for the one tree's full-size training: ``form FORM "WHERE THE READING IS"``, ``settings``, ``sources``, ``bucket`` (the two
files that the machine will fetch are there) and ``result DIR`` (it says DONE only if the new files are in the bucket). They are tools/full_size/kit.py's. Standard library only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.full_size import kit, one_tree  # noqa: E402

STEPS = kit.Steps(HERE, one_tree, "one-tree-1", "one-tree-full.json", lambda f: (one_tree.AT[-1], "the planned rounds"), look=True)


def form(which: str, reading: str) -> str:
    """``five`` or ``wide`` (``six`` is out, README.md). The lab's trees must be in this checkout, with this kit's sharing and menu."""
    f = {"form": which, "reading": reading}
    one_tree.plan(f)        # refuses a word that it doesn't know
    one_tree.known(f)
    return STEPS.form(f)


if __name__ == "__main__":
    kit.steps_main(STEPS, form, __doc__)
