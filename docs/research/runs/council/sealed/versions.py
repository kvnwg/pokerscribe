#!/usr/bin/env python3
"""The names that the sealed people meet (README.md here): python3 versions.py CHOSEN OTHER|- OUT.json

CHOSEN and OTHER are names of ../alone/forms.txt. The files lie at one fixed place on every machine, so that every block says the same names."""
import json
import os
import sys

HERE, AT = os.path.dirname(os.path.abspath(__file__)), "/tmp/sealed-one"
FILE, MEND = f"{AT}/five.bps?tables={AT}/k200&read=never-all-in+near-all-in+tiny-first&map=1", f"{AT}/mend.patch?from=1.6"
TODAY = "salt=1&home=seat&pays=0.06&credit=7.5"


def council(words):
    rest = words.removeprefix("salt=1&home=seat&")
    if rest == words:
        sys.exit(f"not a form of forms.txt: {words}")
    return f"council:{FILE}&patch={MEND}&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&{rest}"


def main(chosen, other, out):
    with open(os.path.join(HERE, "..", "alone", "forms.txt"), encoding="utf-8") as f:
        forms = dict(x.rstrip("\n").split("\t") for x in f if "\t" in x)
    versions = {"today": council(TODAY), "chosen": council(forms[chosen]), "plain": f"patched:blueprint:{FILE}|{MEND}", "other": None if other == "-" else council(forms[other])}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(versions, f, indent=1)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
