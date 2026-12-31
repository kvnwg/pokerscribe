"""Reads strong_map's rows. README.md here.

    python3 read.py [--bot] [--by KEY[,KEY...]] FILE.jsonl [FILE.jsonl...]      several tables count the same each; --bot: what is left by the thinking bot's moves instead of the file's

bb/100. `own`: the move that these others' draws pick, paid by other draws of theirs. `adviser N`: the move that the N-th helper picks, paid by them. Each leaves the mix only if its move is ahead by more than
one error on the draws that pick. `at most`: the best move paid by the draws that picked it."""
import json, sys
from collections import defaultdict
from math import sqrt

SEATS = ["button", "small blind", "big blind", "first", "second", "cutoff"]


def kind(move, line):
    if move == "f":
        return "fold"
    if move == "x":
        return "check"
    if move == "c":
        return "limp" if line["street"] == 0 and line["raises"] == 0 else "call"
    return "all in" if float(move[1:]) >= 9999 or line["behind"] * 100 <= float(move[1:]) else "raise" if line["call"] > 0 or line["street"] == 0 else "bet"


def swap(a, b, line):
    x, y = kind(a, line), kind(b, line)
    if x == y and x in ("raise", "bet"):
        return f"{x} {'bigger' if float(b[1:]) > float(a[1:]) else 'smaller'}"
    return f"{y} instead of {x}"


def pot_share(line):
    return line["call"] / max(line["pot"] - line["call"], 0.01)


KEYS = {
    "all": lambda x: "all",
    "street": lambda x: ["before the flop", "flop", "turn", "river"][x["street"]],
    "seat": lambda x: SEATS[x["at"]],
    "facing": lambda x: ("nothing" if x["raises"] == 0 else "a raise" if x["raises"] == 1 else "a second raise" if x["raises"] == 2 else "a third or later") if x["street"] == 0 else
        ("nothing yet" if x["raises"] == 0 else "a bet" if x["raises"] == 1 else "a raise" if x["raises"] == 2 else "a third raise or later") if x["call"] > 0 or x["raises"] else "nothing yet",
    "limps": lambda x: f"{x['calls']} called" if x["street"] == 0 else "after the flop",
    "size": lambda x: ("nothing to call" if x["call"] <= 0 else f"to call, blinds: {'1 or less' if x['call'] <= 1 else '1 to 3' if x['call'] <= 3 else '3 to 8' if x['call'] <= 8 else '8 to 20' if x['call'] <= 20 else 'over 20'}") if x["street"] == 0 else "nothing to call" if x["call"] <= 0 else "under a third" if pot_share(x) < 0.34 else "up to two thirds" if pot_share(x) < 0.67 else "up to the pot" if pot_share(x) <= 1.01 else "more than the pot",
    "pot": lambda x: "under 5" if x["pot"] < 5 else "5 to 10" if x["pot"] < 10 else "10 to 20" if x["pot"] < 20 else "20 to 40" if x["pot"] < 40 else "40 and more",
    "left": lambda x: f"{x['left']} still in",
    "first": lambda x: "our first move" if x["mine"] == 0 else "we have moved before",
}


class Table:
    def __init__(self, path, bot):
        self.lines, self.n = [], 0
        for line in open(path):
            x = json.loads(line)
            if x.get("done"):
                self.n = x["hands"]
                self.end = x
                continue
            b = x["bot" if bot else "file"]
            # Every adviser's gain: (worth, error, move), nothing where it stays with the mix.
            gains = [(*v, m) if v and s[0] > s[1] else (0.0, 0.0, None) for v, s, m in zip([b["own"], *b["cross"]], [b["seen"], *b["helped"]], [x["x"], *x["y"]])]
            self.lines.append((x, x.get("k", 1), gains, b["seen"][0], x["b" if bot else "p"]))
        assert self.n, f"{path} isn't whole"

    def sums(self, pick):
        """bb/100 and its error, for a function of a line that gives (worth, its error)"""
        by = defaultdict(float)
        noise = 0.0
        for i, l in enumerate(self.lines):
            v, e = pick(l)
            x, k = l[0], l[1]
            if "hand" in x:
                by[x["hand"]] += v
            else:
                by[i] = v * k
                noise += (k * e) ** 2 + (1 - x["came"] / k) * (v * k) ** 2 * (x["came"] < k)
        total = sum(by.values())
        if self.lines and "hand" in self.lines[0][0]:
            noise = sum(v * v for v in by.values()) - total ** 2 / self.n
        return 100 * total / self.n, 100 * sqrt(max(noise, 0)) / self.n


def together(tables, pick):
    x = [t.sums(pick) for t in tables]
    return sum(v for v, _ in x) / len(x), sqrt(sum(e * e for _, e in x)) / len(x)


def main(args):
    bot = "--bot" in args
    keys = "all,street,seat,facing,limps,size,pot,left".split(",")
    if "--by" in args:
        keys = args.pop(args.index("--by") + 1).split(",")
    tables = [Table(f, bot) for f in args if not f.startswith("--")]
    who = ["own", *(f"adviser {i + 1}" for i in range(len(tables[0].lines[0][2]) - 1))]
    show = lambda x: "{:+.2f} ± {:.2f}".format(*x)
    print("| what | decisions in 100 hands | " + " | ".join(who) + " | at most |\n| --- |" + " ---: |" * (len(who) + 2))
    for key in keys:
        names = sorted({KEYS[key](l[0]) for t in tables for l in t.lines})
        rows = []
        for name in names:
            its = lambda i: lambda l: l[2][i][:2] if KEYS[key](l[0]) == name else (0.0, 0.0)
            most = together(tables, lambda l: (l[3], 0.0) if KEYS[key](l[0]) == name else (0.0, 0.0))[0]
            often = sum(100 * sum(l[1] for l in t.lines if KEYS[key](l[0]) == name) / t.n for t in tables) / len(tables)
            rows.append(f"| {key}: {name} | {often:.2f} | " + " | ".join(show(together(tables, its(i))) for i in range(len(who))) + f" | {most:+.2f} |")
        print("\n".join(rows))
    print("\n| the better move | " + " | ".join(who) + " |\n| --- |" + " ---: |" * len(who))
    swaps = [defaultdict(lambda: [0.0] * len(who)) for _ in tables]
    for t, by in zip(tables, swaps):
        for x, k, gains, _, mix in t.lines:
            for i, (won, _, pick) in enumerate(gains):
                if won:
                    for m, p in enumerate(mix):
                        if p > 0 and m != pick and x["v"][m] is not None:
                            name = swap(x["moves"][m], x["moves"][pick], x)
                            by[name if x["street"] == 0 else ["", "flop", "turn", "river"][x["street"]] + ": " + name][i] += 100 * k * p * (x["v"][pick] - x["v"][m]) / t.n
    mean = {n: [sum(by[n][i] for by in swaps) / len(tables) for i in range(len(who))] for by in swaps for n in list(by)}
    for name, x in sorted(mean.items(), key=lambda x: -x[1][0])[:18]:
        print(f"| {name} | " + " | ".join(f"{v:+.2f}" for v in x) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
