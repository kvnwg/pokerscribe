"""Writes L1's three training specs (PREREG.md, "The arms") from S1b's lab configuration,
`../../p_lab/spec.json` (six-lean, six players, 100bb, the cloud trainer's settings scaled by
1/16, no pruning, the dense layout with the full average, 4 threads), with the k10 tables at
TABLES:

- E1.json: the spec as it is (training seed 1), the first exact arm;
- E2.json: the same with training seed 1,308,001, the second exact arm;
- S.json:  the same with training seed 1,308,002 and "share": "spr13" (postflop storage shared
  by class and the 13 stack-to-pot bands, design B's rule, INTERFACES.md part 2).

    python specs.py TABLES OUT_DIR

Prints the sha256 of the source spec and of each written spec. Only the standard library.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "..", "p_lab", "spec.json")
SOURCE_SHA256 = "3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7"
ARMS = {
    "E1": {"seed": 1, "share": None},
    "E2": {"seed": 1308001, "share": None},
    "S": {"seed": 1308002, "share": "spr13"},
}


def sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(tables: str, out: str) -> None:
    got = sha(SOURCE)
    if got != SOURCE_SHA256:
        raise SystemExit(f"{SOURCE}: sha256 {got}, the pre-registration fixed {SOURCE_SHA256}")
    os.makedirs(out, exist_ok=True)
    report = {"source": SOURCE_SHA256}
    for name, arm in ARMS.items():
        spec = json.load(open(SOURCE))
        spec["abstraction"] = os.path.abspath(tables)
        spec["training"]["seed"] = arm["seed"]
        if arm["share"]:
            spec["share"] = arm["share"]
        path = os.path.join(out, f"{name}.json")
        with open(path, "w") as f:
            json.dump(spec, f, indent=1)
        report[name] = sha(path)
    print(json.dumps(report))


if __name__ == "__main__":
    main(*sys.argv[1:])
