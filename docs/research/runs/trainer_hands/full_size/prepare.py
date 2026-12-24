"""LAUNCH.md's small steps for the full-size file with 128 hands a deal: ``settings``, ``sources`` and ``result DIR``. They are the bigger
tree's (``../../big_tree/prepare.py``) with this folder's names. Standard library only."""
import importlib.util
import json
import os
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = "bigger"         # tools/hands_file/make_config.py, TREES

spec = importlib.util.spec_from_file_location("big_tree_prepare", os.path.join(HERE, *[".."] * 2, "big_tree", "prepare.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.HERE, B.SETTINGS, B.CONFIG, B.PLAN = HERE, "cloud-hands-file.env", "hands-file-launch.json", "hands-file.json"


def make_config():
    from tools.hands_file import make_config as MC
    return SimpleNamespace(launch=lambda: MC.launch(TREE), plan=lambda: MC.plan(TREE), same_plan=MC.same_plan)


B.make_config = make_config
settings, sources = B.settings, B.sources
BEHIND = 0.6            # the exam's chance is about 0.2 there and none at 0.8 (PLAN.md): the owner's word first


def result(folder: str) -> str:
    """The bigger tree's, with the second speed and the rule on the longest file."""
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
        s = json.load(f)
    lines, again = [B.result(folder)], (s["points"] or {}).get("again")
    if again:
        lines.insert(0, f"speed between the first two files: {again['iterations_per_second']:,.0f} iterations/s, "
                        f"{again['minutes_so_far']:.0f} minutes trained then, {again['minutes_left']:.0f} more planned")
    if s["complete"] and s["outcome"]["end"] == "trained" and s["curve"][-1]["both"]["bb100"] <= -BEHIND + 1e-9:
        lines.append(f"NO EXAM before the owner has seen this: the longest file is {-s['curve'][-1]['both']['bb100']:.2f} behind R4, "
                     f"and from {BEHIND} on the exam is probably lost money")
    return "\n".join(lines)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
