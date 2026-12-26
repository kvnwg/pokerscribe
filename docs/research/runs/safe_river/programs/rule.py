#!/usr/bin/env python3
"""The written rule (README.md, section 6) read from the rows: rule.py ROWS_FOLDER SEED NAME... (the forms, in the order they were run after today's search)."""
import gzip, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../strong_guess/programs"))
import read

read_open = open
read.open = lambda f: gzip.open(f, "rt") if f.endswith(".gz") else read_open(f)


def main(folder, seed, *forms):
    names = ["file", "known=0.01", "truth", "today", *forms]
    for t in ["B", "formula", "amateur", "learned", "same", "attack-B"]:
        path = next((p for p in (f"{folder}/{t}-{seed}.jsonl", f"{folder}/{t}-{seed}.jsonl.gz", f"{folder}/{t}.jsonl.gz") if os.path.exists(p) and os.path.getsize(p)), None)
        if path is None:
            print(f"{t}: not there yet")
            continue
        tables = read.rows([path])
        want = 150 if t == "attack-B" else 300
        if len(tables) < want:
            print(f"{t}: {len(tables)} of {want} numbers, not read before it is whole")
            continue
        assert all(len(x["values"]) == len(names) for r in tables for x in r["rivers"]), "other forms than these were played"
        print(f"{t}: {len(tables)} numbers, {sum(r['hands'] for r in tables)} hands, {sum(len(r['rivers']) for r in tables)} rivers")
        for w, name in enumerate(names):
            if w == 1:
                continue
            if t == "attack-B":
                m, se = read.mean([sum(x["attack"][w][0] - x["attack"][1][0] for x in r["rivers"]) / r["hands"] for r in tables])
                ok = m < 2 * se
            else:
                m, se = read.edge(tables, w)
                ok = m > 2.5 * se if t == "B" else m > -2 * se
            print("  %-26s %+7.3f ± %.3f  %+5.2f errors  %s" % (name, m, se, m / se, "" if w < 4 else "passes" if ok else "FAILS"))


if __name__ == "__main__":
    main(*sys.argv[1:])
