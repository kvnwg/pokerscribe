"""The dry run of the second file's full-size training, against a small file trained without weak seats (tools/full_size/rehearsal.py says what it does)::

    python3 docs/research/runs/trainer_hands/second_file_full/dry_run/rehearse.py --root DIR --tables K10 [--form 0.2:GTDR]
        [--at 80000,160000,282000] [--room 1000] [--cap 14] [--same-disk]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))

from tools.full_size import rehearsal, second_file, second_job  # noqa: E402

CHANCE, KINDS = rehearsal.option("--form", "0.2:GTDR").split(":")


class Rehearsal(rehearsal.Rehearsal):
    KIT, JOB, SEED, OTHERS = second_file, second_job, 1318283, 1318284
    FORM = {"chance": float(CHANCE), "kinds": KINDS, "reading": "none: a dry run"}

    def small(self, spec: dict) -> None:
        spec["training"]["weak_seats"]["people"] = self.OTHERS

    def plain(self, spec: dict) -> None:
        del spec["training"]["weak_seats"]

    def measures(self, cfg: dict, few: dict) -> None:
        cfg["weak"].update(sessions=40, least=-10000)
        cfg["attack"].update(few)

    def measured(self, curve: list) -> None:
        assert [x["label"] for x in curve] == ["p1", "p2", "p3"] and all(set(x["weak"]) == {*second_job.KINDS, "all"} for x in curve), curve
        assert all(x["weak"][k]["more"]["se"] > 0 for x in curve for k in x["weak"]), curve
        assert all(curve[-1][a]["more"]["deals"] == 4000 and curve[-1][a]["more"]["se"] > 0 for a in second_job.ATTACKERS), curve
        assert set(curve[-1]["plain"]) == {"alone", "plain_alone"} and not [k for x in curve for k in x if k.endswith("_failed")], curve

    def checks(self, first: list, second: list, log: list, infos: list) -> None:
        seats = self.trainer()["spec"]["training"]["weak_seats"]
        assert all(x["weak_seats"] == seats for x in first + second) and all(x["weak_seats"] == seats for x in log), (seats, log)
        self.report["weak_seats"] = seats


if __name__ == "__main__":
    sys.exit(rehearsal.main(Rehearsal, "second-file-dry", os.path.join(HERE, "..", "cloud-second-file-1.env.example")))
