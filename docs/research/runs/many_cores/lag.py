"""python3 lag.py FOLDER: reads lag.sh's matches beside strength.sh's: what 64 threads lose to today's way, by how often their run could change
the busiest rows' strategies, and what is left of that in the full-size run if the loss falls as 1 / changes or only as 1 / their root."""
import math
import sys

from strength import edge, mean

ROUNDS, THREADS, FULL = 5_000_000, 64, 155_000 * 7200 / (64 * 64)

if __name__ == "__main__":
    today = mean([edge(sys.argv[1], f"stranger-today-{i}") for i in (1, 2)])
    print(f"today's way over the stranger {today[0]:+.2f} ± {today[1]:.2f}")
    for every in (1024, 256, 64):
        changes, x = ROUNDS / (THREADS * every), edge(sys.argv[1], f"stranger-lag-{every}")
        loss = today[0] - x[0]
        print(f"merging every {every:5,}: {changes:6,.0f} changes, {x[0]:+.2f} ± {x[1]:.2f}, loses {loss:+.2f} ± {math.hypot(today[1], x[1]):.2f}; "
              f"at {FULL:,.0f} changes {loss * changes / FULL:.4f} to {loss * math.sqrt(changes / FULL):.3f}")
