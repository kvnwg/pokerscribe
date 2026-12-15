"""Writes part 10b's training specs (PREREG.md, sections 3, 4 and 6) from S1b's lab
configuration, `../../p_lab/spec.json` (six-lean, six players, 100bb, the cloud trainer's
settings scaled by 1/16, no pruning, the dense layout with the full average, 4 threads), with
the k10 tables at TABLES:

- X1.json: the spec with training seed 1,308,031, the first exact arm;
- X2.json: the same with training seed 1,308,032, the second exact arm;
- S.json:  the same with training seed 1,308,033 and "share": "spr13" (design B's rule);
- R.json:  S's with training seed 1,308,037 and one thread: C2's run stopped and resumed;
- B.json:  design B for C6, menu "six-bp2-b" and "share": "spr13", training seed 1,308,038.

    python3 specs.py TABLES OUT_DIR [--dry]

With --dry every training seed is the dry run's, 1,308,039 (PREREG.md, section 10). Prints the
sha256 of the source spec and of each written spec as one JSON line. Only the standard library.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "..", "p_lab", "spec.json")
SOURCE_SHA256 = "3c1c7ddbae81f549a9707dc1be5caba3fecf91fcda8b36f5d5298b3ce7dfb5b7"
DRY_SEED = 1308039
ARMS = {
    "X1": {"seed": 1308031},
    "X2": {"seed": 1308032},
    "S": {"seed": 1308033, "share": "spr13"},
    "R": {"seed": 1308037, "share": "spr13", "threads": 1},
    "B": {"seed": 1308038, "share": "spr13", "menu": "six-bp2-b"},
}


def sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main(tables: str, out: str, dry: bool = False) -> None:
    got = sha(SOURCE)
    if got != SOURCE_SHA256:
        raise SystemExit(f"{SOURCE}: sha256 {got}, the pre-registration fixed {SOURCE_SHA256}")
    os.makedirs(out, exist_ok=True)
    report = {"source": SOURCE_SHA256}
    for name, arm in ARMS.items():
        with open(SOURCE) as f:
            spec = json.load(f)
        spec["abstraction"] = os.path.abspath(tables)
        spec["training"]["seed"] = DRY_SEED if dry else arm["seed"]
        if "threads" in arm:
            spec["training"]["threads"] = arm["threads"]
        if "menu" in arm:
            spec["menu"] = arm["menu"]
        if "share" in arm:
            spec["share"] = arm["share"]
        path = os.path.join(out, f"{name}.json")
        with open(path, "w") as f:
            json.dump(spec, f, indent=1)
        report[name] = sha(path)
    print(json.dumps(report))


if __name__ == "__main__":
    args = sys.argv[1:]
    dry = "--dry" in args
    args = [a for a in args if a != "--dry"]
    main(*args, dry=dry)
