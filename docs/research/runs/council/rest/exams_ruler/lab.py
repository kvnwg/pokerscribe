"""What the ruler misses, measured in the lab with both ways played on (../THE_EXAMS_RULER.md). python3 -I lab.py FOLDER, the folder with lab.tar.xz unpacked.
The rows are more_price's with `1+4` (../more_planning/more_price.rs, `write`): 0 the council without its plan (it plays on), 1 today's bot (it leads), 2 `deals=2&margin=0.7`.
Evenings 10 to 17 at three tables, 300 hands each; the unit is the evening."""
import collections
import csv
import math
import os
import statistics as st
import sys

N, OLD, NEW, HANDS, NUMBERS = 3, 1, 2, 300, range(10, 18)
KINDS = ("formula", "amateur", "learned")


def evening(path):
    """The new bot's win over the old one in bb/100: with the old one leading, each on its own way, and what it misses by bias.py's estimate if the old one leads and by the coin."""
    led = own = 0.0
    hands = collections.defaultdict(list)
    for r in csv.reader(open(path)):
        w, at = [float(x) for x in r[5 + N:5 + 2 * N]], int(r[6 + 4 * N + NEW])
        if r[6 + 5 * N] == "1":
            led += w[NEW] - w[OLD]
            own += (w[NEW] - w[OLD]) * (at != 0)
            hands[int(r[1])].append((int(r[2]), r[5:5 + N], w))
        else:
            own += (w[NEW] if at > 0 else -w[OLD] if at < 0 else 0.0) / int(r[7 + 5 * N])
    return led * 100 / HANDS, own * 100 / HANDS, hands


def estimate(evenings):
    """bias.py's way: a hand that only one of them plays on is worth as much later as the hands that the old one plays on."""
    later = collections.defaultdict(lambda: [0.0, 0.0, 0])
    for hands in evenings:
        for rows in hands.values():
            for i, (street, move, _) in enumerate(rows):
                if move[OLD] != "f":
                    x = later[street]
                    x[0], x[1], x[2] = x[0] + sum(y[2][NEW] for y in rows[i + 1:]), x[1] + sum(y[2][OLD] for y in rows[i + 1:]), x[2] + 1
    new = old = 0.0
    for hands in evenings:
        for rows in hands.values():
            for street, move, _ in rows:
                stays = (move[NEW] != "f") - (move[OLD] != "f")
                if stays:
                    new, old = new + stays * later[street][0] / later[street][2], old + stays * later[street][1] / later[street][2]
    k = 100 / HANDS / len(evenings)
    return new * k, (new + old) / 2 * k


def mean(x):
    return st.mean(x), st.stdev(x) / math.sqrt(len(x))


if __name__ == "__main__":
    say, all_ = lambda x: "%+5.1f ± %3.1f" % x, []
    for kind in KINDS:
        got = [evening(os.path.join(sys.argv[1], f"{kind}-{n}.csv")) for n in NUMBERS]
        led, own, miss = mean([x[0] for x in got]), mean([x[1] for x in got]), mean([x[1] - x[0] for x in got])
        guess = estimate([x[2] for x in got])
        all_.append((led, own, miss, guess))
        print(f"{kind:8s} {len(got)} evenings: the old one leads {say(led)}, each on its own way {say(own)}, missed {say(miss)}; the estimate says {guess[0]:+.1f}, by the coin {guess[1]:+.1f}")
    three = [(sum(x[i][0] for x in all_) / 3, math.sqrt(sum(x[i][1] ** 2 for x in all_)) / 3) for i in range(3)]
    print(f"together: the old one leads {say(three[0])}, each on its own way {say(three[1])}, missed {say(three[2])}; the estimate says {sum(x[3][0] for x in all_) / 3:+.1f}, by the coin {sum(x[3][1] for x in all_) / 3:+.1f}")
