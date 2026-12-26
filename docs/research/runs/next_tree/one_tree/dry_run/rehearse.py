"""The dry run of the one tree's full-size training, against a small file of big-tree's tree (tools/full_size/rehearsal.py says what it does)::

    python3 docs/research/runs/next_tree/one_tree/dry_run/rehearse.py --root DIR --tables K5 [--form six] [--at 80000,160000,282000]
        [--room 1000] [--cap 14] [--same-disk] [--outage] [--shard-deals 2000]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))

from tools.full_size import one_tree  # noqa: E402
from tools.full_size import rehearsal  # noqa: E402

FORM = rehearsal.option("--form", one_tree.FIRST)
GROUPS = 5      # card groups in K5


class Rehearsal(rehearsal.Rehearsal):
    KIT, SEED, OTHERS = one_tree, 1319728, 1319729
    PLACES = one_tree.places(FORM, GROUPS)      # so the engine's first line checks the count behind the real number too
    FORM = {"form": FORM, "reading": "none: a dry run"}

    def plain(self, spec: dict) -> None:
        spec.pop("share", None)         # `wide` has none
        spec.update(menu="six-mwi", limp="merged")

    def checks(self, first: list, second: list, log: list, infos: list) -> None:
        """Every start took all of its memory first, every file holds the tree that was asked for, shared (big-tree's isn't), and machine 2 went on
        from a saved state on another disk: that needs the groups.json that went through the bucket."""
        spec, memory = self.trainer()["spec"], [x["written_first"]["bytes"] for x in first + second]
        # 12 bytes a slot. Only whole huge pages (2 MB) are written first, and how many fit depends on where the system puts the arrays.
        assert all(0.99 < x / (12 * self.PLACES) <= 1 for x in memory), (memory, self.PLACES)
        assert all(x["table"]["menu"] == spec["menu"] and x["table"].get("share") == spec.get("share") and x["slots"] == self.PLACES for x in infos), infos
        big = json.loads(subprocess.run([self.engine, "info", self.beside], check=True, capture_output=True).stdout)
        places = {x["game"]["decision_points"] for x in infos}
        assert len(places) == 1 and big["table"]["menu"] == "six-mwi" and not big["table"].get("share"), (places, big)
        self.report.update(tree=spec["menu"], share=spec.get("share"), written_first_bytes=memory,
                           decision_points={"new": places.pop(), "big-tree": big["game"]["decision_points"]})


if __name__ == "__main__":
    sys.exit(rehearsal.main(Rehearsal, "one-tree-dry", os.path.join(HERE, "..", "cloud-one-tree-1.env.example")))
