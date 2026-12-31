"""Who plays what (README.md): python3 -I share.py MACHINE/N "bot=1,2,3 second=3,4,5 small=5,6,7 big-tree=7,8" [practice] prints this machine's evenings, one a line, in the order in which it plays them.

    TABLE:KIND:WEAK:STRANGER:PEOPLE:CARDS:NUMBER        mixed-formula-2-bot:formula:2:bot:1316651:1322882:0        five-folk:folk:5:-:1317853:1322888:12

Every evening goes to one machine: the mixed tables to those that hold the stranger's file, then the tables of five weak ones to whoever has least to do. The mixed tables come first."""
import sys

KINDS, STRANGERS = ("formula", "amateur", "learned"), ("big-tree", "small", "second", "bot")
CELLS = [(k, w, s) for k in KINDS for w in (2, 3) for s in STRANGERS]
FIVE = KINDS + ("folk",)
MIXED, WEAK = 8, 48                                     # evenings a cell, evenings a kind
PEOPLE = {"formula": 1316651, "amateur": 1316651, "learned": 1316651, "folk": 1317853}
CARDS = {"formula": 1322882, "amateur": 1322883, "learned": 1322884, "five": 1322885}      # five: 1,322,885 to 888, a kind each
PRACTICE = 1322881
MINUTES = {"mixed": 16, "five": 26}                     # of one core, an evening at all three questions

def evenings(practice=False, mixed=MIXED, weak=WEAK):
    """Every evening, in the order of the rounds."""
    out = []
    for r in range(mixed):
        for i, (kind, many, stranger) in enumerate(CELLS):
            out.append((f"mixed-{kind}-{many}-{stranger}", kind, many, stranger, PEOPLE[kind], CARDS[kind], 1000 * (i % 8) + r))
    for r in range(weak):
        for i, kind in enumerate(FIVE):
            out.append((f"five-{kind}", kind, 5, "-", PEOPLE[kind], CARDS["five"] + i, r))
    return [x[:5] + (PRACTICE, 20000 + i) if practice else x for i, x in enumerate(out)]

def shares(n, where, all_):
    """For each of `n` machines what it plays. `where`: by stranger the machines that hold the file; nothing said: all of them do."""
    lists, busy = [[] for _ in range(n)], [0] * n
    for x in all_:
        able = [m - 1 for m in where.get(x[3], range(1, n + 1)) if m <= n]
        if not able:
            sys.exit(f"nobody holds {x[3]}")
        m = min(able, key=lambda m: (busy[m], m))
        lists[m].append(x)
        busy[m] += MINUTES[x[0].split("-")[0]]
    return lists

def held(text):
    return {a: [int(x) for x in b.split(",")] for a, b in (w.split("=") for w in text.split())}

if __name__ == "__main__":
    k, n = map(int, sys.argv[1].split("/"))
    try_ = [int(x) for x in sys.argv[4:6]] if sys.argv[3:4] == ["practice"] else []
    for x in shares(n, held(sys.argv[2]), evenings(bool(sys.argv[3:]), *try_))[k - 1]:
        print(":".join(map(str, x)))
