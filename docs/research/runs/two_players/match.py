"""A heads-up match of two named bots, in pieces, so that it goes on after a stop.

    python3 match.py --out ROWS/NAME --a BOT --b BOT --deals N --seed S [--threads 4] [--piece 0] [--stack-bb 100] [--shared]

BOT: any name the arena takes (`blueprint:FILE?...`, `over:THINKING@blueprint:FILE?...`, `call`, `tag`). Each deal is played twice with the chairs swapped, hands that are all in early are scored by their
equity, and AIVAT stands beside it. --shared: a chair has the same luck for its choices in both plays of a deal, so a deal where
the two bots do the same cancels out. A piece is NAME.FIRST-COUNT.json; nothing is printed of what is in it. Needs the engine's Python binding (engine/crates/py).
"""
import argparse
import glob
import os

import pokerscribe_engine as engine


def main():
    p = argparse.ArgumentParser()
    for name in ("--out", "--a", "--b"):
        p.add_argument(name, required=True)
    p.add_argument("--deals", type=int, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--piece", type=int, default=0)
    p.add_argument("--stack-bb", type=int, default=100)
    p.add_argument("--shared", action="store_true")
    a = p.parse_args()
    piece = min(a.piece or a.deals, a.deals)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    for first in range(0, a.deals, piece):
        count = min(piece, a.deals - first)
        to = f"{a.out}.{first}-{count}.json"
        if os.path.exists(to):
            continue
        report = engine.run_match([a.a, a.b], count, a.seed, players=2, stack=a.stack_bb * 100, threads=a.threads, first_deal=first, shared_randomness=a.shared)
        report.save(to + ".part")
        os.replace(to + ".part", to)
    print(len(glob.glob(glob.escape(a.out) + ".*.json")), "pieces of", os.path.basename(a.out))


if __name__ == "__main__":
    main()
