"""Shares of the hands by form and price from books/*.csv: accounts worked out for the recorded hands of one council that never paid."""
import csv, sys
import numpy as np
D = "/root/run/planner/two/books/"
def load(kind):
    a = np.genfromtxt(D + kind + ".csv", delimiter=",", skip_header=1)
    return a.reshape(-1, 300, 19)     # session, hand, columns
def play(a, P, c, credit):
    """Shares: FILE2 plays, the council is open; the account as in agent.rs."""
    n = len(a); acc = np.full((n, 5), float(credit)); two = opened = 0
    for h in range(300):
        x = a[:, h]; first, any_ = x[:, 2] > 0, x[:, 3] > 0
        gate, live, booked = x[:, 4::3] > 0, x[:, 5::3] > 0, x[:, 6::3]
        like = (~gate).sum(1, keepdims=True) - (~gate)
        m = 1 + like
        cp, cc = acc >= P * m - 1e-12, acc >= c * m - 1e-12
        o = any_ & (cp | ~live).all(1) & live.any(1); t = first & (cc | ~live).all(1) & live.any(1)
        two += t.sum(); opened += o.sum()
        whole = cp & (gate | (live & o[:, None])); small = ~whole & cc & (gate | (live & t[:, None]))
        acc = np.maximum(0, acc - P * m * whole - c * m * small + booked)
    return two / n / 300, opened / n / 300
if __name__ == "__main__":
    kinds = ["formula", "amateur", "learned", "folk", "gut"]
    import os
    kinds = [k for k in kinds if os.path.exists(D + k + ".csv")]
    data = {k: load(k) for k in kinds}
    for name, P, c, credit in [("V .20/.05", .2, .05, 5), ("T .12/.05", .12, .05, 7.5), ("S .05", 1e3, .05, 5), ("V0 .06", .06, 1e3, 7.5), ("V2 .19", .19, 1e3, 5), ("V2 .12", .12, 1e3, 5), ("V0 .12", .12, 1e3, 7.5)]:
        print(f"{name:10}", " ".join(f"{k} {100*x[0]:3.0f}/{100*x[1]:3.0f}" for k, x in ((k, play(data[k], P, c, credit)) for k in kinds)))
