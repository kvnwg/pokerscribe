"""LAUNCH.md's small steps for the one tree's full-size training: ``form FORM "WHERE THE READING IS"``, ``settings``, ``sources``, ``bucket`` (the two
files that the machine will fetch are there) and ``result DIR``. They are tools/full_size/kit.py's. Standard library only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.full_size import kit, one_tree  # noqa: E402

STEPS = kit.Steps(HERE, one_tree, "one-tree-1", "one-tree-full.json", lambda f: (one_tree.LENGTH["at"][-1], "the planned rounds"))


def form(which: str, reading: str) -> str:
    """``wide`` or ``raises``. The lab's trees must be in this checkout, with this kit's sharing and menu."""
    f = {"form": which, "reading": reading}
    one_tree.plan(f)        # refuses a word that it doesn't know
    one_tree.known(f)
    return STEPS.form(f)


if __name__ == "__main__":
    kit.steps_main(STEPS, form, __doc__)
