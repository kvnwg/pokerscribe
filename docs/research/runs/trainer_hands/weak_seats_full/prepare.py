"""LAUNCH.md's small steps for the full-size training with weak seats: ``form CHANCE KINDS "WHERE THE READING IS"``, ``settings``, ``sources``,
``bucket`` (the two files that the machine will fetch are there) and ``result DIR``. They are tools/full_size/kit.py's. Standard library only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.full_size import kit, weak_seats  # noqa: E402

STEPS = kit.Steps(HERE, weak_seats, "hands-file-3", "weak-seats-full.json", lambda f: (kit.BIG_TREE[2], "big-tree's rounds"))


def form(chance: str, kinds: str, reading: str) -> str:
    """The last file's rounds go with the chance."""
    return STEPS.form({"chance": float(chance), "kinds": kinds, "reading": reading})


if __name__ == "__main__":
    kit.steps_main(STEPS, form, __doc__)
