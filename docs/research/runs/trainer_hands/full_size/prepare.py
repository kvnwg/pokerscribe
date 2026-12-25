"""LAUNCH.md's small steps for the full-size file with 128 hands a deal: ``numbers DIR``, ``settings``, ``sources`` and ``result DIR``. The
first takes four numbers from the speed test's results. The others are the bigger tree's (``../../big_tree/prepare.py``) with this folder's
names: the first start's settings (run hands-file-1, $7) are never read. Standard library only."""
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
B.HERE, B.SETTINGS, B.CONFIG, B.PLAN = HERE, "cloud-hands-file-2.env", "hands-file-2-launch.json", "hands-file.json"


def make_config():
    from tools.hands_file import make_config as MC
    return SimpleNamespace(launch=lambda: MC.launch(TREE), plan=lambda: MC.plan(TREE), same_plan=MC.same_plan)


B.make_config = make_config
settings, sources = B.settings, B.sources
BEHIND = 0.6            # the exam's chance is about 0.2 there and none at 0.8 (PLAN.md): the owner's word first


def numbers(folder: str) -> str:
    """The speed test's answer goes into speed-test.json and hands-file.json, both committed: how many threads, how often they merge,
    memory written first or not, and the speed for the discounts. Nothing is typed, and a test that says "don't train" gives nothing."""
    from tools.hands_file import make_config as MC
    with open(os.path.join(os.path.expanduser(folder), "many-cores-summary.json"), encoding="utf-8") as f:
        s = json.load(f)
    o = s["outcome"]
    if not s["complete"] or o["verdict"] not in ("train", "ask"):
        return f"NOTHING WRITTEN, the test gives no numbers ({o['why']}): stop"
    n = {"test": s["build"], "verdict": o["verdict"], "threads": o["threads"], "merge_every": o["merge_every"] or 64,
         "written_first": bool(o["written_first"]), "speed": round(o["rounds_per_second"] / 5000) * 5000}
    for path, x in ((MC.NUMBERS, n), (os.path.join(HERE, B.PLAN), MC.plan(TREE, n))):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(x, f, indent=1)
            f.write("\n")
    return (f"wrote {n['threads']} threads that merge every {n['merge_every']} rounds, memory written first: {'yes' if n['written_first'] else 'no'}, {n['speed']:,} rounds a second"
            + ("\nASK THE OWNER FIRST: " + o["why"] if n["verdict"] == "ask" else ""))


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
    what = {"numbers": numbers, "sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
