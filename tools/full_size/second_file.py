"""Writes the config of the full-size training of a second file for open hands (``docs/research/runs/trainer_hands/second_file_full/README.md``)::

    python3 -m tools.full_size.second_file OUT              # the plan, committed
    python3 -m tools.full_size.second_file OUT --launch     # with this checkout's commit and the digests of the code

It is the training with weak seats (tools/full_size/weak_seats.py), shorter, with its discounts ending where that kit's review said, and measured by
tools/full_size/second_job.py. The form stands in ``FORM``, which ``second_file_full/prepare.py form`` writes. No launch before that."""
from __future__ import annotations

import math
import os
import sys
from typing import List, Optional

from tools.big_tree.make_config import same_plan  # noqa: F401 (the launch's steps use it here)
from tools.full_size import kit as K
from tools.full_size import second_job as S
from tools.full_size import weak_seats as W

KIND = "second-file"
FORM = os.path.join(K.RUNS, "trainer_hands", "second_file_full", "form.json")
ABOUT = ("A second file for open hands, trained with weak seats: docs/research/runs/trainer_hands/second_file_full/README.md. "
         "Written by tools/full_size/second_file.py; never changed once launched.")
EARLY = [204250000, 408750000]                  # rounds of the first two files, as the next tree's kit has them
LAST = 817750000                                # the third file's, whatever the chance: README.md, "The length"
CHANCES = (0.1, 0.2, 0.4)                       # what the lab of the two files reads
DISCOUNTS, STEPS, UNIT = 370 / 1190, 40, 250000                 # the discounts end at this share of the training (../weak_seats/REVIEW.md, finding 4)
SLOWEST, SLOWEST_START = 80000, 91000           # rounds a second, with the saves and without them: slower, and the last file has under K.ENOUGH of its rounds
END_BY = 135                                    # the machine's minute by which all training is over: the cap comes at 187, less 30 for the last uploads and 22
WEAK = {"sessions": 100000, "seed": 1316632, "least": 0}        # at each of the exam's three weak kinds, 300 hands a session
ATTACK = {"deals": 300000, "shard_deals": 9375} # against one file: an error of about 1.1
RELATIVES = {"formula": "G", "amateur": "R", "learned": "TD"}   # who of the kinds is of the same make as a weak table
ANYWAY = "NO-HONEST-TABLE"                      # the word that lets a form through at which no weak table is honest
SEED, ATTACKER = W.SEED, W.ATTACKER             # the block hands-file-3, from which nothing has been trained


def form() -> dict:
    """``chance`` and ``kinds``, and the ``reading`` they come from: nothing until the lab has said yes."""
    return K.read_form(FORM)


def honest(kinds: str) -> List[str]:
    """The weak tables whose makers a file with these ``kinds`` at its practice table never met."""
    return [k for k in S.KINDS if not set(RELATIVES[k]) & set(kinds)]


def say(f: dict) -> str:
    return "a second file, " + W.say(f)


def discounts(last: int) -> List[int]:
    every = round(last * DISCOUNTS / STEPS / UNIT) * UNIT
    return [every, STEPS * every]


def plan(f: Optional[dict] = None) -> dict:
    """Before the lab has chosen, the committed plan has no weak seats in it, and the job refuses it."""
    f = f or form()
    seats = W.weak_seats(f, CHANCES) if f["chance"] else None
    cfg = K.plan(KIND, "weak_seats", ABOUT, SEED, [*EARLY, LAST], {}, {"attackers": list(S.ATTACKERS), **ATTACK, "seed": ATTACKER},
                 SLOWEST, SLOWEST_START, END_BY, {"reserve_gb": 40, "shard_gb": {"arena": 2.3, "lbr6": 2.3}})
    cfg.pop("stop")
    cfg.update(format=S.FORMAT, matches={k: cfg["matches"][k] for k in S.MATCHES}, weak={"tables": list(S.KINDS), **WEAK})
    spec = cfg["training"]["trainer"]["spec"]["training"]
    spec.update(linear=discounts(LAST), weak_seats=seats)
    return cfg


def price(more: List[dict]) -> float:
    """What an open hand has to cost a player's account, in big blinds, from what each attacker wins more (bb/100): the worst with two errors on top,
    paid by five of us, of whom an attacker may get 0.65 for each blind paid."""
    return max(0.0, *(x["bb100"] + 2 * x["se"] for x in more)) / 100 / (5 * 0.65)


def launch(f: Optional[dict] = None, **kw) -> dict:
    f = f or form()
    if not f["chance"] or not f["reading"]:
        raise SystemExit("the second file's form isn't chosen yet (LAUNCH.md, step 0): stop")
    return K.launch(plan(f), job=S, **kw)


class Steps(K.Steps):
    """What ``result`` says of a file that never sits down alone."""
    FOR, WAIT = "The second file", "ASK THE MANAGER before it plays"
    ABOUT = ("It isn't for the exam by itself, and it never sits down alone. The cost of an open hand above is the least that keeps an attacker's best "
             "plan under +5 bb/100, before what he is booked. It isn't the one that will be used: the council's job sets that, for the same safety as "
             "today's bot has, with the strongest learned attacker on this file as its first step.")

    def form(self, f: dict, word: str = "") -> str:
        if not honest(f["kinds"]) and word != ANYWAY:
            return (f"NOTHING WRITTEN: a file that practised with {f['kinds']} has met a relative of every weak table here, so only `gut` could judge it, and "
                    f"the council's job refuses a file with fewer than three honest tables. GR or TD have three. If it is meant, add the word {ANYWAY}")
        return super().form(f)

    def at_honest(self, c: dict) -> Optional[dict]:
        """What it wins more than big-tree on average over the honest tables, or nothing without one."""
        more = [c["weak"][k]["more"] for k in honest(self.kit.form()["kinds"])]
        return {"bb100": sum(x["bb100"] for x in more) / len(more), "se": math.hypot(*(x["se"] for x in more)) / len(more)} if more else None

    def line(self, x: dict, c: Optional[dict]) -> str:
        said = [K.trained_line(x)]
        if c and "weak" in c:
            w = c["weak"]
            said.append(f"from weak players it wins {K.figure(w['all']['more'])} more than big-tree ("
                        + ", ".join(f"{k} {K.figure(w[k]['more'])}" for k in S.KINDS) + ")")
            names, own = honest(self.kit.form()["kinds"]), self.at_honest(c)
            said.append(f"HONEST, tables whose makers it never met ({', '.join(names)}): {K.figure(own)}" if own else "no honest table among these")
        for a in S.ATTACKERS:
            if c and a in c:
                said.append(f"{a} wins {K.figure(c[a]['wins'])} from it, {K.figure(c[a]['more'])} more than from big-tree")
        if c and any(a in c for a in S.ATTACKERS):
            said.append(f"by the rule for under +5 an open hand costs at least {price([c[a]['more'] for a in S.ATTACKERS if a in c]):.3f} big blinds")
        if c and "plain" in c:
            said.append("; ".join(f"{K.SEATS[k]} {K.figure(v)}" for k, v in c["plain"].items()))
        return "; ".join(said)

    def doubts(self, last: dict, curve: dict) -> List[str]:
        x, share = curve[last["label"]], last["iterations"] / self.whole(self.kit.form())[0]
        out = [f"it has only {100 * share:.0f}% of the planned rounds"] if share < K.ENOUGH else []
        out += [f"no reading of {k[:-7]}: {v}" for k, v in x.items() if k.endswith("_failed")]
        if "weak" in x and not S.J.clearly_over(self.at_honest(x) or x["weak"]["all"]["more"], 0):
            out.append("it isn't clearly ahead of big-tree at the honest weak tables, and that is all it is for")
        return out


def main(argv: Optional[List[str]] = None) -> int:
    return K.main(sys.modules[__name__], __doc__, argv)


if __name__ == "__main__":
    sys.exit(main())
