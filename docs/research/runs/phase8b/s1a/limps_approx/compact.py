"""The per-hand rows of approx_tables.py's runs, kept small enough for the repository.

    python compact.py RUN.json [RUN.json ...] --out DIR

Each RUN.json (50 to 60 MB) becomes DIR/<name>.rows.json.gz (about 0.9 MB). It is the same
schema as the run, so analyze.py and report.py read it after gunzip. It keeps:
- every table's summary;
- the per-hand "replayed 6 times" values (`resampled`, to 4 decimals of a big blind) and the
  decks;
- the tags analyze.py reads (the class, the routing scopes, B's cells): `limpers`, `replaced`,
  `saw_flop`, `raised_pre`, `flop_live`, `first_unraised`, `pos` and `me_cards`.
It drops the single-play values (`diffs`), the other tags and the tags of the hands the bots
alone played (`other_tags`). The audit's own file (measurement A) is not compacted: its summary
is `results/a_audit_summary.json`.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os

KEEP = ("limpers", "replaced", "saw_flop", "raised_pre", "flop_live", "first_unraised", "pos", "me_cards")


def compact(run):
    for t in run["tables"].values():
        ph = t["per_hand"]
        t["per_hand"] = {
            "resampled": [round(x, 4) for x in ph["resampled"]],
            "decks": ph["decks"],
            "tags": [{k: tag.get(k) for k in KEEP} for tag in ph["tags"]],
        }
    run["compacted"] = "compact.py: per-hand resampled (4 decimals), decks and the tags " + ", ".join(KEEP)
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for path in a.runs:
        with open(path) as f:
            run = compact(json.load(f))
        name = os.path.basename(path)[: -len(".json")]
        out = os.path.join(a.out, f"{name}.rows.json.gz")
        with gzip.open(out, "wt", compresslevel=9) as f:
            json.dump(run, f, separators=(",", ":"))
        print(f"{out}: {os.path.getsize(out) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
