"""tools/full_size's job for a file that practised at another stack than 100 big blinds, run by tools/cloud (``TRAINER_PYTHON_MODULE``) or by hand::

    python3 -m tools.full_size.stack_job --config F --checkpoint-dir D [--resume]

The training is tools/full_size/job.py's: the lengths, the speeds, the time and the cap, the saves, a stop and a restart. What the files are measured by has
to be another thing: `table-match`, which plays job.py's matches, refuses two files of different stacks, and its attackers sit down with 100 blinds. Here
everybody sits down with the new file's own stack, ``stacks``:

- After each file, ``chair``: the new file and `five` ("plain") in the same chair among five of `five`, on the same cards (``trainer exam play``). `five`
  has never practised there, so **a file that isn't clearly ahead of it there is broken**, and the run ends after an early file like that. It is a
  check that nothing is broken, never strength: they all sort cards the same way.
- After the last file: the exam's three weak kinds, the same way. They are only reported, also if they fail: the training is paid for by then, and the
  exam on free machines decides.

The attackers don't sit here: they would stop nothing, and on a free machine they cost nothing (``trainer lbr6 --stack-bb``). Standard library only."""
from __future__ import annotations

import json
import sys
from typing import Callable, List, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import CURVE, PREFIX, Failed, Refused, need, read_json, write_json
from tools.full_size import job as J
from tools.full_size import second_job as S
from tools.full_size import small_form
from tools.going_on.job import LABELS
from tools.s1b_bp2 import read as R

FORMAT = "other-stack/1"
PYTHON_FILES = tuple(sorted({*S.PYTHON_FILES, "tools/full_size/stack_job.py"}))
STACKS = (25, 300)      # big blinds, the least and the most that anybody has counted a tree for


def python_sources(root: str = J.ROOT) -> dict:
    return {rel: J.sha256_of(J.os.path.join(root, rel)) for rel in PYTHON_FILES}


def table(x: object, *more: str) -> bool:
    return isinstance(x, dict) and set(x) == {"sessions", "seed", *more} and type(x["sessions"]) is int and x["sessions"] > 1 and type(x["seed"]) is int


def check_config(cfg: dict) -> None:
    J.check_training(cfg, FORMAT, PYTHON_FILES, ())
    stacks, c, w = (cfg.get(k) for k in ("stacks", "chair", "weak"))
    need(type(stacks) is int and STACKS[0] <= stacks <= STACKS[1] and stacks != 100, "stacks: what everybody sits down with, in big blinds, and not 100")
    need(cfg["training"]["trainer"]["spec"]["stack_bb"] == stacks, "the training and the tables have the same stack")
    need(table(c, "stream", "least") and type(c["stream"]) is int and c["seed"] in S.TUNING and type(c["least"]) in (int, float),
         "chair: the sessions, a tuning seed of the exam's (its program refuses any other), the cards' own number, and the least that an early file has to win more than `five`")
    need(table(w, "tables") and tuple(w["tables"]) == S.KINDS and w["seed"] in S.TUNING, "weak: the exam's three weak kinds, the sessions of each, and a tuning seed")


class Job(J.Job):
    FORMAT = FORMAT

    def check_config(self) -> None:
        check_config(self.cfg)

    def seat(self, name: str, table: str, x: dict, label: str, stream: int = 0) -> dict:
        """The new file and `five` in one chair at ``table``, on the same cards. Each table is played once."""
        file = f"{PREFIX}{name}.json"
        line = read_json(self.dir, file)
        if line is None:
            arms = ",".join(R.compare_agent(self.cfg, k) for k in (label, "plain"))
            got = self.one(name, [self.engine, "exam", "play", "--table", table, "--arms", arms, "--stacks", self.cfg["stacks"], "--seed", x["seed"], "--stream", stream,
                                  "--sessions", x["sessions"], "--threads", self.cores], self.cores)
            if got["rc"] != 0:
                raise Failed(f"the table {name} exited with status {got['rc']}: {got['tail'].strip()[-300:]}")
            line = json.loads(got["out"].strip().splitlines()[-1])
            write_json(self.dir, file, line)
        if line.get("stacks") != str(self.cfg["stacks"]):
            raise Refused(f"the table {name} was played with {line.get('stacks') or 100} blinds, not with {self.cfg['stacks']}")
        if any(line["illegal"]):
            raise Refused(f"illegal moves at the table {name}: {line['illegal']}")
        n = line["sessions"]
        return {**{k: S.of_sums(v, n) for k, v in zip(("file", "plain"), line["arms"])}, "more": S.of_sums(line["minus"][0]["sums"], n)}

    def beside(self, files: List[dict]) -> List[dict]:
        rec, x = read_json(self.dir, CURVE) or [], files[-1]
        rec = [r for r in rec if r["label"] != x["label"]] + [{k: x[k] for k in ("label", "iterations", "core_hours")}]

        def write() -> None:
            write_json(self.dir, CURVE, rec)
            self.summarize()

        def report(name: str, what: Callable[[], dict]) -> None:
            try:
                rec[-1][name] = what()
            except (Refused, Failed, R.ReadError) as e:
                if x["label"] != LABELS[-1]:
                    raise           # an early file that can't be played at all ends the run here
                rec[-1][name + "_failed"] = str(e)
            write()

        report("chair", lambda: self.seat("chair-" + x["label"], "strong:" + R.compare_agent(self.cfg, "plain"), self.cfg["chair"], x["label"], self.cfg["chair"]["stream"]))
        if x["label"] == LABELS[-1]:
            for n, kind in enumerate(self.cfg["weak"]["tables"]):
                report(kind, lambda: self.seat(f"weak-{kind}", kind, self.cfg["weak"], x["label"], n))
        return rec

    def over(self, label: str, x: dict) -> Optional[dict]:
        """Broken: an early file that isn't clearly ahead of `five` at a stack that `five` has never practised."""
        more, least = x["chair"]["more"], self.cfg["chair"]["least"]
        return None if J.clearly_over(more, least) else {"seat": "chair", "allowed": least, **more}


def main(argv: Optional[Sequence[str]] = None) -> int:
    if small_form.asked(argv):
        return small_form.main(small_form.asked(argv))
    return B.main(argv, Job, "tools.full_size.stack_job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
