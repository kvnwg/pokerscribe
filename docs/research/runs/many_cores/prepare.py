"""LAUNCH.md's small steps for the speed test on many cores: ``settings``, ``sources`` and ``result DIR``. The first two are the bigger
tree's (``../big_tree/prepare.py``) with this folder's names. Standard library only."""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location("big_tree_prepare", os.path.join(HERE, "..", "big_tree", "prepare.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.HERE, B.SETTINGS, B.CONFIG, B.PLAN = HERE, "cloud-many-cores-2.env", "many-cores-2-launch.json", "many-cores.json"


def make_config():
    from tools.many_cores import make_config as MC
    return MC


B.make_config = make_config
settings, sources = B.settings, B.sources
WHAT = {"train": "TRAIN AS PLANNED", "ask": "ASK THE OWNER FIRST", "stop": "DON'T TRAIN", "unfinished": "NOT FINISHED"}


def result(folder: str) -> str:
    """The table of every leg, and what PLAN.md's rules say."""
    with open(os.path.join(os.path.expanduser(folder), "many-cores-summary.json"), encoding="utf-8") as f:
        s = json.load(f)
    out = [f"{'start':14} {'leg':15} {'rounds/s':>9} {'nodes/s':>8} {'waits':>6} {'huge GB':>8} {'in use GB':>9} {'taken off':>9} {'faults':>10}"]
    gb = lambda x: f"{x / 1e9:.1f}" if x is not None else "?"      # noqa: E731
    for x in s["lines"]:
        if x["event"] == "speed":
            u = x["usage"] or {}
            out.append(f"{x['start']:14} {x['leg']:15} {x['rounds_per_second']:9,.0f} {x['nodes_per_second'] / 1e6:7.1f}M {x['waits_per_round']:6.2f} "
                       f"{gb(x['anon_huge_bytes']):>8} {gb(x['resident_bytes']):>9} {u.get('involuntary_switches', 0):9,} {u.get('minor_faults', 0):10,}")
        elif x["event"] == "start" and x["written_first_bytes"]:
            out.append(f"{x['start']:14} {gb(x['written_first_bytes'])} GB written first in {x['written_first_seconds']:.0f} seconds")
        elif x["event"] == "updates":
            out.append(f"{x['start']:14} added {x['added']['regrets']:,} regret units and {x['added']['strategies']:,} strategies; lost "
                       f"{x['lost']['regrets']:,} and {x['lost']['strategies']:.3f}")
    o = s["outcome"]
    out += [f"note: {x}" for x in s["notes"]]
    if o["threads"]:
        first = {True: "on", False: "off", None: "not measured"}[o["written_first"]]
        out.append(f"The training would get {o['threads']} threads that merge every {o['merge_every'] or 64} rounds, memory written first: {first}")
    out.append(f"{WHAT[o['verdict']]}: {o['why']}" + ("" if s["complete"] else " (the job didn't reach its end)"))
    return "\n".join(out)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
