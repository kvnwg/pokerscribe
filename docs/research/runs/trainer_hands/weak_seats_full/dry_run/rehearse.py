"""The dry run of the full-size training with weak seats, against a small file trained without them (tools/full_size/rehearsal.py says what it does)::

    python3 docs/research/runs/trainer_hands/weak_seats_full/dry_run/rehearse.py --root DIR --tables K20 [--menu six-mwi] [--form 0.1:GTDR]
        [--at 80000,160000,282000] [--room 1000]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))

from tools.full_size import rehearsal  # noqa: E402
from tools.full_size import weak_seats  # noqa: E402

CHANCE, KINDS = rehearsal.option("--form", "0.1:GTDR").split(":")


class Rehearsal(rehearsal.Rehearsal):
    KIT, SEED, OTHERS = weak_seats, 1318283, 1318284
    FORM = {"chance": float(CHANCE), "kinds": KINDS, "reading": "none: a dry run"}

    def small(self, spec: dict) -> None:
        spec["menu"] = self.a.menu
        if self.a.menu != "six-mwi":
            spec.pop("limp")
        spec["training"]["weak_seats"]["people"] = self.OTHERS

    def plain(self, spec: dict) -> None:
        del spec["training"]["weak_seats"]

    def checks(self, first: list, second: list, log: list, infos: list) -> None:
        seats = self.trainer()["spec"]["training"]["weak_seats"]
        assert all(x["weak_seats"] == seats for x in first + second) and all(x["weak_seats"] == seats for x in log), (seats, log)
        self.report["weak_seats"] = seats


if __name__ == "__main__":
    sys.exit(rehearsal.main(Rehearsal, "weak-seats-dry", os.path.join(HERE, "..", "cloud-hands-file-3.env.example")))
