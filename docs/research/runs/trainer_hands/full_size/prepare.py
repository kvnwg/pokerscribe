"""LAUNCH.md's small steps for the full-size file with 128 hands a deal: ``settings``, ``sources`` and ``result DIR``. They are the bigger
tree's (``../../big_tree/prepare.py``) with this folder's names. Standard library only."""
import importlib.util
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
settings, sources, result = B.settings, B.sources, B.result

if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
