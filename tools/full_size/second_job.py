"""tools/full_size's job for a file that never sits down alone (docs/research/runs/trainer_hands/second_file_full/README.md), run by tools/cloud
(``TRAINER_PYTHON_MODULE=tools.full_size.second_job``) or by hand::

    python3 -m tools.full_size.second_job --config F --checkpoint-dir D [--resume]

The training is tools/full_size/job.py's: the lengths, the speeds, the time and the cap, the saves, a stop and a restart. What the files are measured
by is another thing. The council plays from big-tree and takes this file for one hand only, when everybody still in is surely unlike us. So nothing
that strong players or attackers win from it ends the run. It is measured instead, because it is the price of a mistake at the table:

- After each file: the exam's three weak kinds (``trainer exam play``), the new file and big-tree in the same seat, on the same cards. **A file that
  isn't clearly ahead there is broken**, because that is all it is for. The run ends after an early file like that.
- After the last file: every attacker in ``attack.attackers`` against it and against big-tree, on the same deals; and both seatings beside big-tree.

After the last file a reading that fails is only named in the results: the training is paid for by then. Standard library only."""
from __future__ import annotations

import json
import math
import sys
from typing import Callable, List, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import CURVE, PREFIX, Failed, Refused, need, read_json, write_json
from tools.full_size import job as J
from tools.going_on import job as G
from tools.going_on.job import LABELS
from tools.s1b_bp2 import read as R

FORMAT = "second-file/1"
PYTHON_FILES = tuple(sorted({*J.PYTHON_FILES, "tools/full_size/second_job.py"}))
MATCHES = tuple(LABELS[-1] + s for s in J.SEATS.values())       # the last file beside big-tree, in both seatings
KINDS = ("formula", "amateur", "learned")                       # the exam's weak tables (engine/crates/exam)
TUNING = range(1316601, 1316701)                                # the exam's seeds that anybody may look at
ATTACKERS = ("fcpa6", "off6", "trap6")


def python_sources(root: str = J.ROOT) -> dict:
    return {rel: J.sha256_of(J.os.path.join(root, rel)) for rel in PYTHON_FILES}


def check_config(cfg: dict) -> None:
    J.check_training(cfg, FORMAT, PYTHON_FILES, MATCHES)
    w, a = cfg.get("weak"), cfg.get("attack")
    need(isinstance(w, dict) and set(w) == {"tables", "sessions", "seed", "least"} and tuple(w["tables"]) == KINDS and w["sessions"] > 1 and w["seed"] in TUNING
         and type(w["least"]) in (int, float), "weak: the exam's three weak kinds, the sessions of each, a tuning seed, and the least that an early file has to win more there")
    need(isinstance(a, dict) and set(a) == {"attackers", "deals", "shard_deals", "seed"} and a["attackers"] and set(a["attackers"]) <= set(ATTACKERS) and J.whole_attack(a),
         f"attack: attackers out of {', '.join(ATTACKERS)}, and their deals")


def of_sums(x: Sequence[float], n: int) -> dict:
    """A mean and its error from the sum and the sum of squares over ``n`` sessions."""
    m = x[0] / n
    return {"bb100": m, "se": math.sqrt(max(x[1] / n - m * m, 0.0) / (n - 1))}


class Job(J.Job):
    FORMAT = FORMAT

    def check_config(self) -> None:
        check_config(self.cfg)

    def weak(self, label: str) -> dict:
        """The file and big-tree in the same seat at each weak kind, on the same cards. Each table is played once."""
        w, out = self.cfg["weak"], {}
        for stream, kind in enumerate(w["tables"]):
            name = f"{PREFIX}weak-{label}-{kind}.json"
            line = read_json(self.dir, name)
            if line is None:
                got = self.one(f"weak-{label}-{kind}", [self.engine, "exam", "play", "--table", kind, "--arms", ",".join(R.compare_agent(self.cfg, k) for k in (label, "plain")),
                                                        "--seed", w["seed"], "--stream", stream, "--sessions", w["sessions"], "--threads", self.cores], self.cores)
                if got["rc"] != 0:
                    raise Failed(f"the weak table {kind} exited with status {got['rc']}: {got['tail'].strip()[-300:]}")
                line = json.loads(got["out"].strip().splitlines()[-1])
                write_json(self.dir, name, line)
            if any(line["illegal"]):
                raise Refused(f"illegal moves at the weak table {kind}: {line['illegal']}")
            n = line["sessions"]
            out[kind] = {**{k: of_sums(x, n) for k, x in zip(("file", "plain"), line["arms"])}, "more": of_sums(line["minus"][0]["sums"], n)}
        more = [x["more"] for x in out.values()]
        out["all"] = {"more": {"bb100": sum(x["bb100"] for x in more) / len(more), "se": math.hypot(*(x["se"] for x in more)) / len(more)}}
        return out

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
                rec[-1][name + "_failed"] = str(e)
            write()

        if x["label"] != LABELS[-1]:
            rec[-1]["weak"] = self.weak(x["label"])     # a file that can't be played at all ends the run here
            write()
            return rec
        report("weak", lambda: self.weak(x["label"]))
        for s in self.cfg["attack"]["attackers"]:
            report(s, lambda: self.attacked([x], {**self.cfg["attack"], "settings": s}, f"attack-{s}")[x["label"]])
        report("plain", lambda: self.seats(x))
        return rec

    def seats(self, x: dict) -> dict:
        self.play({"label": "curve-" + x["label"], "conditions": self.cfg["matches"]})
        got = {k: G.F.matches(self.cfg, self.dir, "curve-" + x["label"], x["label"] + s, self.cfg["matches"][x["label"] + s]) for k, s in J.SEATS.items()}
        return {k: {f: v[f] for f in ("bb100", "se")} for k, v in got.items()}

    def over(self, label: str, x: dict) -> Optional[dict]:
        """Broken: an early file that isn't clearly ahead of big-tree where weak players sit."""
        more, least = x["weak"]["all"]["more"], self.cfg["weak"]["least"]
        return None if J.clearly_over(more, least) else {"seat": "weak", "allowed": least, **more}


def main(argv: Optional[Sequence[str]] = None) -> int:
    return B.main(argv, Job, "tools.full_size.second_job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
