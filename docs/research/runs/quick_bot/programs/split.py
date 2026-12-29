"""Where dropping rare moves wins or loses: reads a --split file of the example `stranger` (first arm with the rule, second without).
python3 -I split.py FILE...   bb/100, plus or minus one standard error over the hands."""
import collections
import sys


def kind(a, b):
    """What the bot with the rule does at the first move the two make differently."""
    def up(m):
        return m.startswith(("raise", "bet", "all-in"))
    if up(b) and not up(a):
        return "doesn't bet (checks)" if a == "check" else "doesn't raise a bet (folds or calls)"
    if up(a):
        return "another size" if up(b) else "bets or raises, the other doesn't"
    return "folds, the other calls" if a == "fold" else "calls, the other folds"


for path in sys.argv[1:]:
    first, *lines = open(path).read().splitlines()
    hands = int(first.split()[1])
    sums = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for line in lines:
        street, _, a, b, n, won, squares = line.split(";")
        when = "before the flop" if street == "Preflop" else "after the flop"
        for key in ((when, kind(a, b)), (when, "ALL"), ("everywhere", kind(a, b)), ("everywhere", "ALL"), ("street", street)):
            for i, x in enumerate((int(n), float(won), float(squares))):
                sums[key][i] += x
    print(f"\n{path}, {hands:,} hands\n\n| | | bb/100 | hands |\n|---|---|---:|---:|")
    for (when, what), (n, won, squares) in sorted(sums.items()):
        print(f"| {when} | {what} | {100 * won / hands:+.2f} ± {100 * (squares - won * won / hands) ** 0.5 / hands:.2f} | {n:,} |")
