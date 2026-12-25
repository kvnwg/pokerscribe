"""The players with a wrong goal (README.md, step 2): who they are, and the spec their files are trained by.

    python3 goals.py list                                  their names and strengths
    python3 goals.py spec NAME TABLES THREADS [ROUNDS] > SPEC.json   the spec of one, with the folder of the card groups
"""

import json
import random
import sys

# The first training seed, one for each player from there on, and the seed that draws the mixtures.
SEED, DRAWN = 1_318_107, 1_318_155
SLIP = 0.05
ROUNDS = 1_000_000
# Two strengths of each goal by itself: one that shows and one that is hard to miss, set by how such players play (README.md).
ALONE = {
    "curious": (0.15, 0.3),
    "bored": (0.1, 0.25),
    "stubborn": (0.4, 1.0),
    "scared": (0.5, 2.0),
    "proud": (0.5, 1.2),
    "greedy": (0.25, 0.5),
    "blind": (0.3, 0.6),
}
MIXED = 33
MENU = (
    "spec:pre_hu=3x+1l/3x/a pre_mw=3x+1l/3x/a open_sb=~ flop_hu=0.6/a flop_mw=0.6/- "
    "turn_hu=0.7/a turn_mw=0.7/- river_hu=0.8/a river_mw=0.8/-"
)


def everybody():
    """48 players by name: one who counts chips and only thinks little, each goal alone, and mixtures of two or three."""
    players = {"00-chips": {}}
    for goal, strengths in ALONE.items():
        for x in strengths:
            players[f"{len(players):02}-{goal}-{x}"] = {goal: x}
    dice = random.Random(DRAWN)
    for _ in range(MIXED):
        goals = sorted(dice.sample(sorted(ALONE), dice.choice([2, 2, 3])))
        players[f"{len(players):02}-{'-'.join(g[:3] for g in goals)}"] = {g: round(dice.uniform(0.3, 0.8) * ALONE[g][1], 3) for g in goals}
    return players


def spec(name, tables, threads, rounds=ROUNDS):
    number = int(name[:2])
    return {
        "players": 6, "stack_bb": 100, "limp": "limited:all:3", "share": "spr6", "menu": MENU, "abstraction": tables,
        "training": {
            "seed": SEED + number, "threads": threads, "compact_scale": 100.0, "regret_floor": -3100000.0, "dense": {}, "every_hand": True,
            "hands_per_deal": 128, "linear": [rounds // 125, rounds // 3], "goal": {**everybody()[name], "slip": SLIP},
        },
    }


if __name__ == "__main__":
    if sys.argv[1] == "list":
        print("\n".join(f"{name:22} {strengths}" for name, strengths in everybody().items()))
    else:
        print(json.dumps(spec(sys.argv[2], sys.argv[3], *map(int, sys.argv[4:]))))
