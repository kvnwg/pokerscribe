"""Reads the second try of the one bot, once, against the first try's rows on the same sessions.

    python3 -I read.py --first DIR [--spread] ROWS.jsonl|rows.tar.gz [...]

DIR holds the first try's rows/KIND/rows.tar.gz (claude/one-bot-1, e86a5c799): arm 0 is the council alone, arm 1 `full` thinking under it. The second try's
files hold one arm each; their names say which: KIND-ARM-from-N.jsonl (helper.sh) or KIND-ARM-N.jsonl (second.sh). Every session is paired by its number.
--spread prints how far a hand's figure swings and no average, so that it can be used before the rows are opened.

For every arm at every table: the arm minus the council, minus `full`, by street, and what the page's rule says of it.
"""
import io
import json
import math
import re
import sys
import tarfile
from pathlib import Path

STREETS = ["before the flop", "flop", "turn", "river"]
KINDS = ["formula", "amateur", "learned"]


def lines(path):
    """(file name, text) of every rows file in it."""
    if str(path).endswith(".tar.gz"):
        with tarfile.open(path) as t:
            for m in t.getmembers():
                if m.isfile() and m.name.endswith(".jsonl"):
                    yield Path(m.name).name, io.TextIOWrapper(t.extractfile(m)).read()
    elif str(path).endswith(".gz"):
        import gzip
        yield Path(path).name.removesuffix(".gz"), gzip.open(path, "rt").read()
    else:
        yield Path(path).name, Path(path).read_text()


def rows(text):
    return [json.loads(x) for x in text.splitlines() if x.strip()]


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def verdict(x, e):
    if x + 2.5 * e < 0:
        return "LOSES"
    if x - 2.5 * e > 0:
        return "ahead"
    return "not behind (limit 2)" if x - 2.5 * e > -2 else "open"


def main(args):
    spread = "--spread" in args and not args.remove("--spread")
    first = Path(args.pop(args.index("--first") + 1))
    args.remove("--first")
    old = {}
    for kind in KINDS:
        for path in sorted((first / kind).glob("rows.tar.gz")):
            for _, text in lines(path):
                for r in rows(text):
                    assert (kind, r["number"]) not in old, f"{kind}: session {r['number']} twice in the first try"
                    old[kind, r["number"]] = r
    new = {}
    for path in args:
        for name, text in lines(path):
            kind, arm = re.fullmatch(r"(formula|amateur|learned)-(.+?)(?:-from)?-\d+\.jsonl", name).groups()
            for r in rows(text):
                assert len(r["arms"]) == 1, f"{name}: one arm a file"
                at = new.setdefault((arm, kind), {})
                assert r["number"] not in at, f"{name}: session {r['number']} twice"
                at[r["number"]] = r
    for (arm, kind) in sorted(new, key=lambda k: (k[0], KINDS.index(k[1]))):
        at = new[arm, kind]
        both = sorted(n for n in at if (kind, n) in old)
        H, n = at[both[0]]["hands"], len(both)
        assert all(old[kind, k]["hands"] == at[k]["hands"] == H for k in both)
        a = [at[k]["arms"][0] for k in both]
        council, full = ([old[kind, k]["arms"][i] for k in both] for i in (0, 1))
        odd = sum(x["odd"] for x in a)
        seconds = sum(at[k]["seconds"] for k in both) / n / H
        gap = lambda other, get: [(get(x) - get(y)) / H for x, y in zip(a, other)]
        x, e = mean(gap(council, lambda v: v["ways"][2]))
        missing = [k for k in range(max(both) + 1) if k not in at]
        print(f"\n{arm} under the council at {kind}: {n} sessions of {H} hands ({n * H:,} hands), odd {odd}, {seconds:.2f} core s a hand" + (f", missing {missing}" if missing else ""))
        if spread:
            print(f"  spread of a hand {e * math.sqrt(n * H) / 100:.2f} bb, so an error of {e:.2f} bb/100")
            continue
        say = lambda name, v: print(f"  {name:34} {v[0]:+7.2f} ± {v[1]:4.2f}  {v[0] / v[1] if v[1] else 0:+5.1f} errors")
        say("minus the council", (x, e))
        print(f"  {'':34} {verdict(x, e)}")
        say("minus the council, by the chips", mean(gap(council, lambda v: v["chips"])))
        for k, street in enumerate(STREETS):
            say("    " + street, mean(gap(council, lambda v: v["streets"][k])))
        say("minus `full` under the council", mean(gap(full, lambda v: v["ways"][2])))
        say("`full` minus the council, there", mean([(p["ways"][2] - q["ways"][2]) / H for p, q in zip(full, council)]))


if __name__ == "__main__":
    main(sys.argv[1:])
