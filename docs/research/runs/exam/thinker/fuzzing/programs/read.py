"""Reads the rows of play.sh: python3 read.py FOLDER AGAINST [--errors] [--top N]

What each habit wins more than our own file in the same chair, in bb/100 with one standard error; the unit is a table number. With --errors only the errors, the time and what
must be zero, for a practice in which nobody may look at who wins. With --top N the N best by the figure less one error."""

import glob
import gzip
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def habits():
    """The drawn ones, the known ones beside them, and those of round 2 that are put together."""
    paths = [os.path.join(HERE, x) for x in ("habits.txt", "known.txt", "together.txt")]
    return {n: (rule, text) for path in paths if os.path.exists(path) for n, rule, text in (line.rstrip("\n").split("\t") for line in open(path, encoding="utf-8"))}


def read(folder, against, way=2):
    """By habit: the figure, its error, forks in a hundred hands, by street, and how many table numbers; and what must be zero, and the seconds."""
    rows, odd, seconds = {}, 0, 0.0
    for path in sorted(glob.glob(f"{folder}/{against}-*.jsonl")) or sorted(glob.glob(f"{folder}/{against}-*.jsonl.gz")):
        lines = [json.loads(line) for line in (gzip.open if path.endswith(".gz") else open)(path, "rt", encoding="utf-8")]
        head, lines = lines[0], [x for x in lines[1:] if "detail" not in x]
        assert head["against"] == against
        for line in lines:
            assert line["hands"] == head["hands"] and len(line["arms"]) == len(head["habits"])
            seconds += line["seconds"]
            for n, arm in zip(head["habits"], line["arms"]):
                odd += arm["odd"]
                at = rows.setdefault(n, {})
                key = (head["seed"], line["number"])
                assert key not in at, f"{path}: number {key} of habit {n} is there twice"
                at[key] = [arm["ways"][way] / line["hands"], 100 * arm["forks"] / line["hands"]] + [x / line["hands"] for x in arm["streets"]]
    out = {}
    for n, at in rows.items():
        x = list(at.values())
        k = len(x)
        mean = [sum(y[i] for y in x) / k for i in range(len(x[0]))]
        spread = math.sqrt(sum((y[0] - mean[0]) ** 2 for y in x) / (k - 1))
        out[n] = {"x": mean[0], "se": spread / math.sqrt(k), "forks": mean[1], "streets": mean[2:], "numbers": k}
    return out, odd, seconds


def main():
    args = sys.argv[1:]
    top = int(args[args.index("--top") + 1]) if "--top" in args else None
    out, odd, seconds = read(args[0], args[1])
    print(f"{args[1]}: {len(out)} habits, {min(x['numbers'] for x in out.values())} table numbers or more, {seconds:.0f} thread seconds, answers that don't agree with themselves: {odd}")
    if "--errors" in args:
        errors = sorted(x["se"] for x in out.values())
        print("errors, from the smallest to the largest: " + " ".join(f"{errors[int(q * (len(errors) - 1))]:.2f}" for q in (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1)))
        print("forks in a hundred hands: " + " ".join(f"{y:.1f}" for y in sorted(x["forks"] for x in out.values())[:: max(1, len(out) // 12)]))
        return
    text = habits()
    order = sorted((n for n in out if top is None or n.isdigit()), key=lambda n: out[n]["se"] - out[n]["x"])
    for n in order[:top]:
        x = out[n]
        z = x["x"] / x["se"] if x["se"] else 0.0
        print(f"{n}  {x['x']:+7.2f} ± {x['se']:.2f}  z {z:+5.1f}  {x['forks']:5.1f} forks/100  streets {' '.join(f'{y:+.2f}' for y in x['streets'])}  {text[n][0]}: {text[n][1]}")


if __name__ == "__main__":
    main()
