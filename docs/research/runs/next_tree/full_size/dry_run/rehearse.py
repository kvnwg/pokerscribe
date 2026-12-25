"""The dry run of the next tree's full-size training, against a small file of big-tree's tree (tools/full_size/rehearsal.py says what it does)::

    python3 docs/research/runs/next_tree/full_size/dry_run/rehearse.py --root DIR --tables K10 [--form wide:long] [--at 80000,160000,282000]
        [--room 1000] [--cap 14] [--same-disk]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))

from tools.full_size import next_tree  # noqa: E402
from tools.full_size import rehearsal  # noqa: E402

FORM, LENGTH = rehearsal.option("--form", "wide:long").split(":")


class Rehearsal(rehearsal.Rehearsal):
    KIT, SEED, OTHERS = next_tree, 1318293, 1318294
    PLACES = {"wide": 766757951, "two": 727535027}[FORM]
    FORM = {"form": FORM, "length": LENGTH, "reading": "none: a dry run"}

    def plain(self, spec: dict) -> None:
        spec.update(menu="six-mwi", limp="merged")

    def checks(self, first: list, second: list, log: list, infos: list) -> None:
        """Every start took all of its memory first, and every file holds the tree that was asked for, not big-tree's."""
        menu, memory = self.trainer()["spec"]["menu"], [x["written_first"]["bytes"] for x in first + second]
        # 12 bytes a slot. Only whole huge pages (2 MB) are written first, and how many fit depends on where the system puts the arrays.
        assert all(0.99 < x / (12 * infos[0]["slots"]) <= 1 for x in memory), (memory, infos[0]["slots"])
        assert all(x["table"]["menu"] == menu for x in infos), infos
        big = json.loads(subprocess.run([self.engine, "info", self.beside], check=True, capture_output=True).stdout)
        places = {x["game"]["decision_points"] for x in infos}
        assert len(places) == 1 and big["table"]["menu"] == "six-mwi" and big["game"]["decision_points"] < min(places), (places, big)
        self.report.update(tree=menu, written_first_bytes=memory, decision_points={"new": places.pop(), "big-tree": big["game"]["decision_points"]})


if __name__ == "__main__":
    sys.exit(rehearsal.main(Rehearsal, "next-tree-dry", os.path.join(HERE, "..", "cloud-next-tree-1.env.example")))
