"""Can the known figure of today's best over R+ be added? python3 known.py
1. At the tables: does adding it ever change the answer of the limits? 2. fcpa6: his figure of 25 December was read at an early look (25% of the deals), and early looks stop when he
looks harmless. How much too friendly is such a figure, and how often does a bot from which he truly wins 10 more than from R+ (the limit) get through the kit's judge? Normal noise."""
import math
import numpy as np
rng = np.random.default_rng(1319417); R = 400_000
LOOKS = ((.03, 3.62), (.10, 3.19), (.25, 2.80), (.50, 2.48), (1.0, 2.06)); LIMIT, FULL = 10.0, 2.88 * .5     # his error was 2.88 at 25%, so 1.44 at 100%
def early(mu):
    """The figure and error that the page would show, and whether it said holds."""
    w = np.zeros(R); last = 0.0; est = np.zeros(R); se = np.zeros(R); open_ = np.ones(R, bool); ok = np.zeros(R, bool); at = np.zeros(R, int)
    for i, (share, bar) in enumerate(LOOKS):
        w += rng.normal(size=R) * math.sqrt(share - last); last = share; e = FULL / math.sqrt(share); x = mu + FULL * w / share; z = (LIMIT - x) / e
        stop = open_ & ((abs(z) >= bar) | (share == 1.0)); est[stop] = x[stop]; se[stop] = e; ok[stop] = z[stop] >= bar; at[stop] = i; open_ &= ~stop
    return est, se, ok, at
print("1. the limits at the tables, today's figure over R+ added (kit/settings.json): lowest the bot may read against today's best to hold against R+ too, beside the limit itself")
for n, lim, m, s, e in (("formula", -2, 17.41, .88, .58), ("amateur", -2, 19.84, 1.02, .59), ("learned", -2, 10.61, .91, .47), ("strong", -.75, 1.43, .13, .158), ("strangers", -.75, 1.22, .15, .168)):
    print(f"   {n}: against today's best {lim + 1.96 * e:+.2f}, against R+ {lim - m + 1.96 * math.hypot(s, e):+.2f}")
print("2. fcpa6 truly wins this much more from today's best than from R+ | the page's figure is off by, all that held / those that stopped at 25% | with search on top, truly 10 in all: gets through")
for mu in (-3, 0, 3, 5, 7, 8):
    est, se, ok, at = early(mu); x = (10 - mu) + 2.1 * rng.normal(size=R); total = est + x; go = ok & (LIMIT - total >= 2.06 * np.hypot(se, 2.1)); a = ok & (at == 2)
    print(f"   {mu:+d} | {est[ok].mean() - mu:+.1f} / {est[a].mean() - mu:+.1f} | {100 * go.sum() / ok.sum():.1f} of 100, {100 * go[a].mean():.1f} of those at 25%")
