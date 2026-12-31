"""After the fact, not in the plan (../README.md, section 6): what acting on the likeliest family would win over a session of 300 hands.

    python3 -I worth.py families-a.jsonl families-b.jsonl

Each player is judged from hand to hand by the kinds of his moves up to the hand before. The family that is ahead of BOTH others by a bar gives the idea; if ours is, or nobody, our bot plays its own move. What each idea wins is part 2's figure at that table (form `mean`, picked there on both halves), taken as the same for every player: that is a guess, not a measurement."""
import sys
from math import log

from tell import OURS, SIB, WRONG, course, players

WINS = {"A": {SIB: 17.69, WRONG: 8.52}, "B": {SIB: 19.86, WRONG: 2.21}}

print("| table | in the library | bar | hands 1 to 50 | 51 to 150 | 151 to 300 | whole session |\n| --- | --- | ---: | ---: | ---: | ---: | ---: |")
for name, path in zip("AB", sys.argv[1:]):
    said = players(path)[0]
    for library, models in (("sibling, wrong sibling, ours", (SIB, WRONG, OURS)), ("wrong sibling, ours", (WRONG, OURS))):
        for bar in (0.0, 1.0, log(99)):
            won = [0.0] * 300
            for hands in said.values():
                for h, at in enumerate(course(hands, "by kind")[:-1]):
                    order = sorted(models, key=lambda m: -at[m])
                    if at[order[0]] - at[order[1]] > bar:
                        won[h + 1] += WINS[name].get(order[0], 0.0) / len(said)
            cells = [sum(won[a:b]) / (b - a) for a, b in ((0, 50), (50, 150), (150, 300), (0, 300))]
            print(f"| {name} | {library} | {bar:.1f} | " + " | ".join(f"{c:+.1f}" for c in cells) + " |")
