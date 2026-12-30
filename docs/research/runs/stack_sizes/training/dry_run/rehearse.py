"""The dry run of the training at another stack, against a small file of `five`'s tree that
practised with 100 blinds (tools/full_size/rehearsal.py says what it does)::

    python3 docs/research/runs/stack_sizes/training/dry_run/rehearse.py --root DIR --tables K5 [--stack 50] [--groups 5] --at 200000,400000,700000
        [--room 1000] [--cap 14] [--same-disk] [--outage]

At 50 blinds with 5 card groups it takes about 5 GB. The first file has to come later than the 20 seconds in which the speed is read, hence ``--at``. At 200 the tree alone has 3.2 GB and 5 groups take another 9.7: 2 groups (7.3) are what a container with 15 GB holds."""
import json
import os
import subprocess
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))

from tools.full_size import rehearsal, stack_job, stack_tree  # noqa: E402

STACK, GROUPS = int(rehearsal.option("--stack", "50")), int(rehearsal.option("--groups", "5"))


class Rehearsal(rehearsal.Rehearsal):
    KIT, JOB = SimpleNamespace(plan=stack_tree.plan, KIND=stack_tree.kind(STACK)), stack_job
    SEED, OTHERS = 1320789, 1320790
    FORM, PLACES = STACK, stack_tree.places(STACK, GROUPS)      # so the engine's first line checks the count behind the real number too

    def plain(self, spec: dict) -> None:
        spec["stack_bb"] = 100

    def measures(self, cfg: dict, few: dict) -> None:
        cfg["chair"].update(sessions=40, least=-10000)
        cfg["weak"].update(sessions=40)

    def measured(self, curve: list) -> None:
        assert [x["label"] for x in curve] == ["p1", "p2", "p3"] and all(x["chair"]["more"]["se"] > 0 for x in curve), curve
        assert all(curve[-1][k]["more"]["se"] > 0 for k in stack_job.S.KINDS), curve
        assert not [k for x in curve for k in x if k.endswith("_failed")], curve

    def checks(self, first: list, second: list, log: list, infos: list) -> None:
        """Every start took all of its memory first, every file has the tree and the stack that were asked for, and `five`'s stand-in has 100 blinds."""
        spec, memory = self.trainer()["spec"], [x["written_first"]["bytes"] for x in first + second]
        assert all(rehearsal.J.whole_tree(x, self.PLACES) for x in memory), (memory, self.PLACES)
        five = json.loads(subprocess.run([self.engine, "info", self.beside], check=True, capture_output=True).stdout)
        stacks = [x["table"]["stack_bb"] for x in [five, *infos]]
        assert stacks == [100] + [STACK] * len(infos), stacks
        assert all(x["table"]["menu"] == spec["menu"] and x["table"].get("share") == "spr13" for x in [five, *infos]) and all(x["slots"] == self.PLACES for x in infos), infos
        self.report.update(stack=STACK, groups=GROUPS, places=self.PLACES, written_first_bytes=memory)


if __name__ == "__main__":
    sys.exit(rehearsal.main(Rehearsal, "stack-dry", os.path.join(HERE, "..", f"cloud-stack-{STACK}-1.env.example")))
