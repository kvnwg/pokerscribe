"""Looked at after everything else, so it decides nothing: do the notes find the right kind of model by themselves?

    python3 between.py DIR [MAKER ...]      DIR is OUT/bits/own of run.sh

Bits lost by measure F, as in bits.py. A kind's say follows how well it foretold the player so far, to the power N / (N + hands) (`between=N` in
../reading/). 0: every kind has the same say, as in every named council. The kind that is related to the players is left out, as in the runs for chips.
"""
import json
import sys

import numpy as np

from bits import B, F  # noqa: E402

RELATED = {"formula": "G", "amateur": "R", "learned": "TD"}


def main():
    folder, makers = sys.argv[1], sys.argv[2:] or ["folk", *RELATED]
    for maker in makers:
        with open(f"{folder}/{maker}.json", encoding="utf-8") as f:
            B.KINDS = json.load(f)["letters"]
        about, sessions = B.load(folder, maker)
        for kinds in ([k for k in "GTDR" if k not in RELATED.get(maker, "")], [k for k in "GTDRP" if k not in RELATED.get(maker, "")]):
            plain = None
            for n in (0.0, 5, 15, 60):
                lost = np.array([[B.lost(s, B.says(s, about, kinds, i, between=n), F) for i in range(len(about["at"]))] for s in sessions]).mean(1)
                plain = lost if plain is None else plain
                print(f"{maker:8} {''.join(kinds):6} between {n:>4}: {B.cell(*B.mean(lost))}" + (f", less the same say for all {B.cell(*B.mean(lost - plain))}" if n else ""), flush=True)


if __name__ == "__main__":
    main()
