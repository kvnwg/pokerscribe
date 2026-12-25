"""The dry run of the full-size file with 128 hands a deal: the bigger tree's rehearsal
(``../../../big_tree/dry_run/rehearse.py`` says what stands in for what) with this kit's job, config and settings::

    python3 docs/research/runs/trainer_hands/full_size/dry_run/rehearse.py --root DIR --tables K10 [--menu six-mwi] [--minutes 0.5,1,1.5,2]

The early looks are played and read, but allow 1,000 bb/100: files of a few seconds are far behind the stand-in for R4. The speed is read
twice as in the real run, but no speed is too slow. The training has one thread fewer than there are cores, shares the busiest rows in the new
way and writes its memory first, whatever the speed test says: that is the most that can differ from the first start."""
import importlib.util
import os
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("big_tree_rehearse", os.path.join(FOLDER, *[".."] * 2, "big_tree", "dry_run", "rehearse.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

from tools.hands_file import job as J  # noqa: E402
from tools.hands_file import make_config as MC  # noqa: E402


def plan() -> dict:
    return {**MC.plan("bigger", {**MC.numbers(), "written_first": True}), "stop_behind": {"p1": 1000.0, "p2": 1000.0}, "again": {"slowest": 1, "least_minutes": 0.25}}


# What the rehearsal asks of a job's module, from this kit's and from the job under it.
R.J = SimpleNamespace(**{**vars(R.J), **vars(J)})
R.MC = SimpleNamespace(plan=plan)
R.RUN, R.MODULE, R.SETTINGS = "hands-file-dry", "tools.hands_file.job", os.path.join(FOLDER, "cloud-hands-file-2.env.example")
R.LINEAR = [20000, 800000]
R.FEWER = 1             # the speed test may say fewer threads than cores

if __name__ == "__main__":
    sys.exit(R.main())
