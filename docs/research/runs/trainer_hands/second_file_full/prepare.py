"""LAUNCH.md's small steps for the full-size training of a second file for open hands: ``form CHANCE KINDS "WHERE THE READING IS"``, ``settings``,
``sources``, ``bucket`` (the two files that the machine will fetch are there) and ``result DIR``. They are tools/full_size/kit.py's, but for what
``result`` says (tools/full_size/second_file.py). Standard library only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.full_size import kit, second_file  # noqa: E402

STEPS = second_file.Steps(HERE, second_file, "second-file-1", "second-file-full.json", lambda f: (second_file.LAST, "the planned rounds"))


def form(chance: str, kinds: str, reading: str, word: str = "") -> str:
    return STEPS.form({"chance": float(chance), "kinds": kinds, "reading": reading}, word)


if __name__ == "__main__":
    kit.steps_main(STEPS, form, __doc__)
