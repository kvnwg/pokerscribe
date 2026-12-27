"""The dry run of what is new in the longer training ($0; PLAN.md, part 7): the job, the supervisor and the real trainer from start to end, with `five`'s lengths and
discounts at a thousandth, the REAL finer card tables (1,000 / 550 / 200, looked at by their sums) on the lab's small tree, a Spot stop, a new machine with an
empty disk, a last file that doesn't get through at first, and the small form::

    python3 docs/research/runs/next_tree/long_training/dry_run/rehearse.py --root DIR --tables K5 --own FLOPTURN --lab LAB.json --places N --threads 2 --outage

LAB.json: the lab's spec of the small tree. N: the numbers that the lab's own file of it has."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))
from docs.research.runs.next_tree.long_training.dry_run import small_job  # noqa: E402
from tools.full_size import finer, longer, rehearsal  # noqa: E402

AT = [round(x / 1e6) * 1000 for x in longer.AT["four"]]
rehearsal.AT, rehearsal.LINEAR = AT, [x // 1000 for x in longer.LINEAR]
OWN, LAB, NUMBERS = os.path.realpath(rehearsal.option("--own", "")), rehearsal.option("--lab", ""), int(rehearsal.option("--places", "0"))
finer.ROWS["trial"] = {**finer.ROWS["flopturn"], "folder": OWN}
longer.LIMITS["four", "trial"] = longer.LIMITS["four", "flopturn"]
with open(LAB, encoding="utf-8") as x:
    TREE = {k: v for k, v in json.load(x).items() if k in ("menu", "limp")}


class Rehearsal(rehearsal.Rehearsal):
    KIT, SEED, OTHERS, JOB, PLACES = longer, 1320088, 1320089, small_job, NUMBERS
    FORM = {"form": "five", "cards": "trial", "length": "four", "reading": "none: a dry run"}

    def small(self, spec: dict) -> None:
        spec.pop("share", None), spec.pop("limp", None)
        spec.update(TREE, abstraction=OWN)

    def plain(self, spec: dict) -> None:
        spec["abstraction"] = self.a.tables

    def measures(self, cfg: dict, few: dict) -> None:
        super().measures(cfg, few)
        cfg["match_threads"], cfg["memory"]["shard_gb"] = 1, {"arena": 1.5, "lbr6": 1.5}       # a small tree, and fewer cores than a process has threads there

    def checks(self, first: list, second: list, log: list, infos: list) -> None:
        memory = [x["written_first"]["bytes"] for x in first + second]
        assert all(0.98 < x / (12 * NUMBERS) <= 1 for x in memory), (memory, NUMBERS)
        assert all(x["slots"] == NUMBERS and x["game"]["buckets"] == [169, 1000, 550, 200] for x in infos), infos
        assert all(x["table"]["training"]["linear"] == rehearsal.LINEAR for x in infos), infos
        self.report.update(places=NUMBERS, groups=[1000, 550, 200], at=AT, linear=rehearsal.LINEAR, written_first_bytes=memory)


if __name__ == "__main__":
    sys.exit(rehearsal.main(Rehearsal, "long-tree-dry", os.path.join(HERE, "..", "cloud-long-tree-1.env.example")))
