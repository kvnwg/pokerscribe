"""How well single people foretell players, beside the four kinds and their average (PLAN.md, part 1).

    python3 bits.py DIR MAKER [MAKER ...]      DIR is OUT/bits/own of run.sh. At the folk "the right maker" is the people that the folk's network lends

Bits lost a decision against the truth by measure F of ../reading/ (the cards known, weighted by the pot). Less is better. The session is the unit
of every error. The reader is ../reading/bits.py, told that there is a fifth kind. Needs numpy.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reading"))
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("reading_bits", os.path.join(HERE, "..", "reading", "bits.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

F = "F by the pot"
FOUR = list("GTDR")
# A voice of a half beside four others is the same as being there four times.
ARMS = {"the right maker": ["maker"], "P alone": ["P"], "average of four": FOUR, "average of five": FOUR + ["P"], "P with a voice of a half": FOUR + ["P"] * 4,
        "average of four and the right maker": FOUR + ["maker"],
        "G alone": ["G"], "T alone": ["T"], "D alone": ["D"], "R alone": ["R"], "our file": ["file"]}


def main():
    folder, makers = sys.argv[1], sys.argv[2:]
    for maker in makers:
        with open(f"{folder}/{maker}.json", encoding="utf-8") as f:
            B.KINDS = json.load(f)["letters"]
        about, sessions = B.load(folder, maker)
        lost = {name: np.array([[B.lost(s, B.says(s, about, groups, i), F) for i in range(len(about["at"]))] for s in sessions])
                for name, groups in ARMS.items() if about["crowd"] or "maker" not in groups}
        print(f"\n== {maker}: {len(sessions)} sessions, bits lost a decision. The truth itself needs {B.cell(*B.mean([B.level(s, F) for s in sessions]))}")
        print(f"{'':36}" + "".join(f" | {f'after {n} hands':>15}" for n in about["at"]) + f" | {'all three':>15} | {'less the average of four':>25}")
        base = lost["average of four"].mean(1)
        for name, x in lost.items():
            m, e = B.mean(x.mean(1) - base) if name != "average of four" else (0.0, 0.0)
            print(f"{name:36}" + "".join(f" | {B.cell(*B.mean(x[:, i])):>15}" for i in range(x.shape[1])) + f" | {B.cell(*B.mean(x.mean(1))):>15}"
                  + (f" | {m:+7.3f} ± {e:5.3f} ({m / e:+.1f})" if e else ""))


if __name__ == "__main__":
    main()
