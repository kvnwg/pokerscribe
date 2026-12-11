"""L3's N1-6 (FC-M, docs/research/runs/l3/DESIGN.md 11, PREREG_FC.md): do the confident notes in
X's books agree with an oracle's, the model after a long run of the same bot?

Two steps, both local, on our own simulator's bots (rule 4), never on a held-out table:

  oracle   A book that has watched a table's bots for --hands hands (200,000 in the free check)
           from the app's seat, played by a cheap agent (--hero, the blueprint): X only
           observes (Strategy.observe_models: the models alone, no rounds, no ledgers). X's
           name gives the oracle's model constants (l3=, no forgetting:
           docs/research/runs/l3/l3_oracle.json).
  compare  Each stream book of a run (compare.py --sessions --save-books) read against the
           oracle book of its table: for each confident note on a bot (class and image notes;
           change notes left out), whether the oracle's posterior mean there has the note's
           sign (precision, the judged reading of F2's N1), whether the oracle has a note
           there in that direction (strict), and the share of the oracle's confident notes
           the book also has (recall). By bot and pooled.

  python tools/l3_notes.py oracle --x 'search6:F?adapt=on&l3=.../l3_oracle.json' \\
      --hero 'blueprint:F' --table stations --hands 200000 --seed 1311251 --out stations.psbook
  python tools/l3_notes.py compare --x 'search6:F?adapt=on' --oracle-x 'search6:F?adapt=on&l3=...' \\
      --oracles DIR --books DIR --out n1.json

A book file is named <table>.psbook (an oracle) or <table>-s<q>-r<r>.psbook (a stream's, as
compare.py saves them).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import compare  # noqa: E402
import simulate as sim  # noqa: E402

STREAM_BOOK = re.compile(r"^(?P<table>[a-z0-9]+)-s(?P<session>\d+)-r(?P<rotation>\d+)\.psbook$")


def note_key(note: dict):
    """A note's key as a hashable tuple: ("class", node, feature), ("image", image, feature) or
    ("change", at), from Strategy.notes's {"key": {"Class": {...}}} form."""
    (kind, fields), = note["key"].items()
    if kind == "Class":
        return ("class", fields["node"], fields["feature"])
    if kind == "Image":
        return ("image", fields["image"], fields["feature"])
    return ("change", fields["at"])


def oracle_mean(means: dict, key) -> float:
    """The oracle's posterior mean at a class or image key (0 where it has no such node)."""
    kind, a, f = key
    rows = means["dense"] if kind == "class" else means["image"]
    return rows[a][f] if a < len(rows) else 0.0


def agreement(notes, oracle_notes, oracle_means) -> dict:
    """One book's notes on a bot against the oracle's (F2's N1): counts of its confident class and
    image notes, those whose sign the oracle's mean shares, those the oracle also notes in that
    direction, its notes with some evidence, and the share of the oracle's confident notes it also
    has, confident and in the same direction (None when the oracle has none)."""
    oracle_dir = {note_key(n): n["direction"] for n in oracle_notes if note_key(n)[0] != "change"}
    oracle_confident = {(note_key(n), n["direction"]) for n in oracle_notes
                        if note_key(n)[0] != "change" and n["confidence"] == "Confident"}
    out = {"confident": 0, "agree_sign": 0, "agree_strict": 0, "some_evidence": 0, "found": 0}
    for n in notes:
        key = note_key(n)
        if key[0] == "change":
            continue
        if n["confidence"] != "Confident":
            out["some_evidence"] += 1
            continue
        out["confident"] += 1
        if oracle_mean(oracle_means, key) * n["direction"] > 0:
            out["agree_sign"] += 1
        if oracle_dir.get(key) == n["direction"]:
            out["agree_strict"] += 1
        if (key, n["direction"]) in oracle_confident:
            out["found"] += 1
    out["recall"] = out["found"] / len(oracle_confident) if oracle_confident else None
    return out


def pooled(rows) -> dict:
    """Precision (sign and strict) over the confident notes of several agreements, and the mean
    recall of those with one."""
    c = sum(r["confident"] for r in rows)
    recalls = [r["recall"] for r in rows if r["recall"] is not None]
    return {"books": len(rows), "confident": c,
            "precision_sign": sum(r["agree_sign"] for r in rows) / c if c else None,
            "precision_strict": sum(r["agree_strict"] for r in rows) / c if c else None,
            "some_evidence": sum(r["some_evidence"] for r in rows),
            "recall": sum(recalls) / len(recalls) if recalls else None}


def check_table(table: str) -> None:
    """A table of the training set only (never HELD_OUT_TABLES, rule 6 of the free check)."""
    if table not in sim.TABLES:
        raise SystemExit(f"unknown table {table!r}")
    if table in sim.HELD_OUT_TABLES:
        raise SystemExit(f"{table} is a held-out table: never used here")


def build_oracle(x_name: str, hero: str, table: str, hands: int, seed: int, out: str) -> dict:
    """The oracle book of `table`: `hands` hands, the app's seat played by `hero`, watched by X."""
    check_table(table)
    if not sim.is_x(x_name):
        raise SystemExit("--x must be an adapt=on name (L3's X)")
    if sim.is_x(hero):
        raise SystemExit("--hero plays the app's seat: a cheap agent such as blueprint:F, not X")
    x = sim.strategy(x_name)
    x.new_stream()
    stats = compare.new_stats({"agent": hero})
    learned = unfollowed = 0
    for d in range(hands):
        styles, names = sim.seating(table, seed, d)
        ids = sim.sim_ids(names, styles.index("app"))
        x.set_ids(ids)
        sim.play_hand(styles, d % len(styles), seed * 100003 + d, 0, 100.0, stats, "even", names, None, d + 1,
                      keyed=True, final_state=True)
        final = stats["last"].pop("final_state", None)
        if final is None:
            unfollowed += 1
            continue
        x.observe_models(final, ids)
        learned += 1
    x.save_book(out)
    return {"table": table, "hands": hands, "learned": learned, "unfollowed": unfollowed, "out": out}


def compare_books(x_name: str, oracle_x_name: str, oracles: str, books: str) -> dict:
    """Every stream book in `books` against its table's oracle in `oracles`, by bot and pooled."""
    x, ox = sim.strategy(x_name), sim.strategy(oracle_x_name)
    by_bot, per_table, missing = defaultdict(list), defaultdict(list), []
    oracle_cache: dict = {}
    for fname in sorted(os.listdir(books)):
        m = STREAM_BOOK.match(fname)
        if not m:
            continue
        table = m["table"]
        check_table(table)
        if table not in oracle_cache:
            path = os.path.join(oracles, f"{table}.psbook")
            if not os.path.exists(path):
                missing.append(table)
                oracle_cache[table] = None
                continue
            ox.load_book(path)
            oracle_cache[table] = {pid: (ox.notes(pid), ox.posterior_means(pid)) for pid in ox.ledger()}
        oracle = oracle_cache[table]
        if oracle is None:
            continue
        x.load_book(os.path.join(books, fname))
        for pid in x.ledger():
            if pid not in oracle or oracle[pid][0] is None:
                continue
            row = agreement(x.notes(pid), *oracle[pid])
            by_bot[pid].append(row)
            per_table[table].append(row)
    every = [r for rows in by_bot.values() for r in rows]
    return {"bots": {pid: pooled(rows) for pid, rows in sorted(by_bot.items())},
            "tables": {t: pooled(rows) for t, rows in sorted(per_table.items())},
            "pooled": pooled(every), "tables_without_an_oracle": sorted(set(missing))}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("oracle")
    o.add_argument("--x", required=True)
    o.add_argument("--hero", required=True)
    o.add_argument("--table", required=True)
    o.add_argument("--hands", type=int, default=200_000)
    o.add_argument("--seed", type=int, required=True)
    o.add_argument("--out", required=True)
    c = sub.add_parser("compare")
    c.add_argument("--x", required=True)
    c.add_argument("--oracle-x", required=True)
    c.add_argument("--oracles", required=True)
    c.add_argument("--books", required=True)
    c.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "oracle":
        result = build_oracle(a.x, a.hero, a.table, a.hands, a.seed, a.out)
        print(json.dumps(result))
        return
    result = compare_books(a.x, a.oracle_x, a.oracles, a.books)
    with open(a.out, "w") as f:
        json.dump(result, f, indent=1)
    p = result["pooled"]
    fmt = lambda v: "n/a" if v is None else f"{v:.3f}"  # noqa: E731
    print(f"N1-6: {p['confident']} confident notes in {p['books']} books' bots: precision {fmt(p['precision_sign'])} "
          f"(sign), {fmt(p['precision_strict'])} (strict); recall {fmt(p['recall'])}")
    for pid, r in result["bots"].items():
        print(f"  {pid}: {r['confident']} confident, {fmt(r['precision_sign'])} / {fmt(r['precision_strict'])}, "
              f"recall {fmt(r['recall'])}")


if __name__ == "__main__":
    main()
