"""How long our bot thinks on this computer: python -m tools.play.seconds_a_move [--bot FILE.bps?tables=DIR] [--against both] [--hands 40]

Five of our bots and one weak player play some hands at the play table, and every move of our bots is timed. Nobody sits there, nothing is shown.
--against formula, amateur or learned: our bot alone among five weak players of that kind, as the one who advises there. It plans its later moves only
once it knows them, so give it 150 hands or more.
RAYON_NUM_THREADS=4 in front of it lets it use 4 cores only. The hands are the same every time: seed 1,319,492 (docs/research/seeds.json, "one-bot").
"""
from __future__ import annotations

import argparse
import os
import sys
import time

from app.play import bots

SEED, WEAK = 1_319_492, "learned:1316601/7#0"


def at(times: list, share: float) -> float:
    """The time that this share of the moves doesn't exceed (nearest rank)."""
    times = sorted(times)
    return times[max(0, -(-int(len(times) * share * 1000) // 1000) - 1)] if times else 0.0


def measure(name: str, hands: int, seed: int = SEED, five: int = 5, weak: str = "") -> dict:
    """By street, the seconds of each move of the bot called `name`, and how long opening the table took. `weak`: it sits alone among five players of that kind."""
    import pokerscribe_engine

    start = time.perf_counter()
    table = pokerscribe_engine.PlayTable([f"{weak}:1316601/7#{k}" for k in range(5)] + [name] if weak else [WEAK] + [name] * five, seed)
    ours = {5} if weak else set(range(1, five + 1))
    out = {"opened": time.perf_counter() - start, "preflop": [], "flop": [], "turn": [], "river": []}
    for _ in range(hands):
        table.deal()
        while (place := table.to_act) is not None:
            street = table.seen()["street"] if place in ours else ""
            start = time.perf_counter()
            table.bot_moves()
            if place in ours:
                out[street].append(time.perf_counter() - start)
    return out


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="How long our bot thinks on this computer")
    parser.add_argument("--bot", default="")
    parser.add_argument("--against", choices=["both", "council", "file", *bots.WEAK], default="both")
    parser.add_argument("--hands", type=int, default=40)
    args = parser.parse_args(argv)
    strategy, problem = bots.find(args.bot)
    if strategy is None or not bots.can_sit(args.against, strategy):
        sys.exit(problem or "Only one of our own files can be thought through.")
    name = bots.adviser(args.against, strategy)
    found = measure(name, args.hands, weak=args.against if args.against in bots.WEAK else "")
    cores = os.environ.get("RAYON_NUM_THREADS") or os.cpu_count()
    print(f"{args.against}, {args.hands} hands, {cores} cores, the table opened in {found['opened']:.1f} s")
    print(f"{'':8} {'moves':>6} {'half under':>11} {'95% under':>10} {'99% under':>10} {'longest':>8}   seconds")
    streets = [k for k in found if k != "opened"]
    for street in [*streets, "all"]:
        times = found[street] if street != "all" else [t for k in streets for t in found[k]]
        print(f"{street:8} {len(times):6} " + " ".join(f"{at(times, p):{w}.2f}" for p, w in ((0.5, 11), (0.95, 10), (0.99, 10), (1.0, 8))))


if __name__ == "__main__":
    main()
