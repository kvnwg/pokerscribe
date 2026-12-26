"""Is it the finer cards that take from the bigger tree's lead, or the fewer rounds that each card group gets with more of them? (PLAN.md, "The answer with 60
card groups".) No rule; written after the reading. python3 equal_training.py OUT36 OUT60 [OUT36 OUT60 ...], a pair of folders for each machine.
The lead of both files after 160 minutes with 60 groups stands beside the one with 36 groups at the same number of today's tree's rounds a card group,
read off the curve of 40, 80 and 160 minutes in a straight line over doublings. bb/100 among strangers, the curve's deals, ± the cards' error."""
import importlib.util, json, math, os, sys

where = importlib.util.spec_from_file_location("look", os.path.join(os.path.dirname(os.path.abspath(__file__)), "read.py"))
look = importlib.util.module_from_spec(where); where.loader.exec_module(look)


def curve(out, groups):
    """For the files after 40, 80 and 160 minutes: doublings of today's tree's rounds a card group (millions), and the bigger tree's lead."""
    r = [json.loads(line)["rounds"] / 1e6 / groups for line in open(f"{out}/train-mwi.jsonl")]
    return [(math.log2(x), look.gap(out, look.BOTH, ("curve-wide", m), ("curve-mwi", m))) for x, m in zip(r, look.MINUTES)]


def at(line, x):
    """The lead at x doublings, straight between the two files around it."""
    i = 0 if x <= line[1][0] else 1
    (p, a), (q, b) = line[i], line[i + 1]
    w = (x - p) / (q - p)
    return [a[0] * (1 - w) + b[0] * w, math.hypot(a[1] * (1 - w), b[1] * w)]


if __name__ == "__main__":
    less, outs = [], sys.argv[1:]
    print("| Machine | Rounds a card group, million | 60 groups | 36 groups with as many | 60 less 36 |\n| --- | --- | --- | --- | --- |")
    for n, (a, b) in enumerate(zip(outs[::2], outs[1::2]), 1):
        coarse, (x, fine) = curve(a, 36), curve(b, 60)[-1]
        other = at(coarse, x)
        less.append(fine[0] - other[0])
        print(f"| Pair {n} | {2 ** x:.2f} | {look.show(fine)} | {look.show(other)} | {less[-1]:+.2f} |")
        print(f"| its lead after 40, 80, 160 minutes | | {', '.join(f'{g[0]:+.2f}' for _, g in curve(b, 60))} | {', '.join(f'{g[0]:+.2f}' for _, g in coarse)} | |")
    print(f"\nTogether: {sum(less) / len(less):+.2f} from finer cards at equal training per card group.")
