"""start.py X(.bps) HOLD.num AGE K HOW OUT.num : starting numbers from a strategy alone and a hold of K rounds; AGE = X's rounds.
HOW: both:C:F   the seed C x X's chances for moves X makes, F x the hold's losses, scaled to X's age, for moves it (almost) never makes
     seed:C     only the seed
     hold:F     the hold's regrets x F x AGE / K, for every move
Sums: X's chances x the hold's visits, scaled to what AGE rounds weigh (0.865 of them after the discounts), and next to nothing where the hold never came."""
import sys, numpy as np
from num import *
X, HOLD, AGE, K, how, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5].split(":"), sys.argv[6]
sh = Shape(sys.argv[7] if len(sys.argv) > 7 else "shape3.csv"); p, hole = play(X, sh); r, s = load(HOLD, sh); n = sh.total(s); T = AGE / K
if how[0] == "hold": R = float(how[1]) * T * r
else:
    C = float(how[1]); R = C * p
    if how[0] == "both":
        rare = p < 0.001
        R = np.where(rare, np.minimum(0, float(how[2]) * T * r), R)
R = np.where(sh.each(hole), T * 0.5 * r, R)      # nothing stored: what the hold found, whatever the way
S = p * sh.each(np.where(hole, 0, 0.865 * T * n + 1e-3))
save(OUT, np.maximum(R, -3.1e6), S)
