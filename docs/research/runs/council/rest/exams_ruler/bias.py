"""What a third bot that plays on leaves out of a price (../THE_EXAMS_RULER.md). python3 -I bias.py FOLDER, the folder with ../more_dice_real/rows.tar.xz unpacked.
A row: evening, hand, cards on the board, two counts, five moves, five worths over the first, ... The bots: 0 the council without its plan (it plays on), 1 today's (it leads), 4 `deals=2&margin=0.7`."""
import collections
import csv
import glob
import math
import os
import statistics as st
import sys

OLD, NEW, HANDS = 1, 4, 300
evenings = collections.defaultdict(list)
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.csv"))):
    hands = collections.defaultdict(list)
    for r in csv.reader(open(f)):
        hands[int(r[1])].append((int(r[2]), r[5:10], [float(x) for x in r[10:15]]))
    evenings[os.path.basename(f).split("-")[0]].append(hands)
for kind in ("formula", "amateur", "learned", "folk"):
    later = collections.defaultdict(lambda: [0.0, 0.0, 0])      # by street: what the two win over the third in the rest of a hand in which the old one stays
    for hands in evenings[kind]:
        for rows in hands.values():
            for i, (street, move, _) in enumerate(rows):
                if move[OLD] != "f":
                    x = later[street]
                    x[0], x[1], x[2] = x[0] + sum(y[2][NEW] for y in rows[i + 1:]), x[1] + sum(y[2][OLD] for y in rows[i + 1:]), x[2] + 1
    missed, wins, alone = [], [], [0, 0]
    for hands in evenings[kind]:
        new = old = 0.0
        for rows in hands.values():
            for street, move, _ in rows:
                stays = (move[NEW] != "f") - (move[OLD] != "f")
                if stays:
                    alone[stays < 0] += 1
                    new, old = new + stays * later[street][0] / later[street][2], old + stays * later[street][1] / later[street][2]
        missed.append((new / HANDS * 100, (new + old) / 2 / HANDS * 100))
        wins.append(sum(w[NEW] - w[OLD] for rows in hands.values() for _, _, w in rows) / HANDS * 100)
    n = len(wins)
    print(f"{kind:8s} {n} evenings: the new one wins {st.mean(wins):+.1f} ± {st.stdev(wins) / math.sqrt(n):.1f}, an evening swings by {st.stdev(wins):.1f}; missed if the old one leads {st.mean(x[0] for x in missed):.1f}, by the coin "
          f"{st.mean(x[1] for x in missed):.1f}; of 100 hands the new one goes on alone in {alone[0] / n / HANDS * 100:.1f}, the old one in {alone[1] / n / HANDS * 100:.1f}")
