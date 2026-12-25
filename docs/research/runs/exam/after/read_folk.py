"""The reader of the tables of single real people (PLAN.md, step 1). Written before the first of them was played::

    python3 docs/research/runs/exam/after/read_folk.py DIR      # DIR: the job's results

bb/100 of our seat; a session is a table of 300 hands. Everybody had the same seat, cards and people, so differences are table by table. One standard error.
**It decides nothing.** B's tables are those of docs/research/runs/council/folk/ON_B.md, B0's were played at $0 (``b0-rows.jsonl``)."""
import glob
import io
import json
import math
import os
import sys
import tarfile
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ON_B = os.path.join(HERE, "..", "..", "council", "folk", "on_b", "results")
OURS = ("best", "file", "average", "r4")                    # as steps.json seats them
B = ("b-alone", "b", "b-average", "b-average-006")    # as on_b/run.sh seats them: B alone comes first there
CALLED = {"best": "**Our best bot: `big-tree` with today's safer council**", "file": "`big-tree` alone", "average": "`big-tree` with the average at 0.24 (not chosen, not safe-tested on this file)",
          "r4": "R4 alone", "b0": "B0, the old rule engine", "b": "The outside bot's file with today's council", "b-alone": "The outside bot's file alone",
          "b-average": "The outside bot's file with the average at 0.24"}
TABLES, BLOCK, CLEAR = 1000, 200, 2.0
Rows = Dict[int, List[float]]


def lines(text: str, names: Tuple[str, ...], out: Dict[str, Dict[int, float]], bad: List[int]) -> None:
    for x in map(json.loads, text.splitlines()):
        if "session" in x:
            assert len(x["bb_per_100"]) == len(names) and x["session"] not in out.setdefault(names[0], {}), "another order of seats, or a table twice"
            bad.append(sum(x.get("illegal", [])))
            for n, v in zip(names, x["bb_per_100"]):
                out.setdefault(n, {})[x["session"]] = v


def load(folder: str, on_b: str = ON_B, b0: str = os.path.join(HERE, "b0-rows.jsonl")) -> Tuple[Dict[str, Dict[int, float]], int]:
    """Everybody's figure by table, and the illegal moves of our own seats."""
    out: Dict[str, Dict[int, float]] = {}
    bad: List[int] = []
    for p in sorted(glob.glob(os.path.join(folder, "after-folk--part-*.jsonl"))):
        with open(p, encoding="utf-8") as f:
            lines(f.read(), OURS, out, bad)
    for p in sorted(glob.glob(os.path.join(on_b, "rows-*.tar.xz"))):
        with tarfile.open(p) as t:
            for m in t:
                if m.isfile() and m.name.endswith(".jsonl"):
                    lines(io.TextIOWrapper(t.extractfile(m), "utf-8").read(), B, out, [])       # type: ignore[arg-type]
    if os.path.exists(b0):
        with open(b0, encoding="utf-8") as f:
            lines(f.read(), ("b0",), out, [])
    return out, sum(bad)


def mean(v: List[float]) -> Tuple[float, float]:
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def show(v: Tuple[float, float]) -> str:
    return f"{v[0]:+.1f} ± {v[1]:.1f}"


def minus(got: Dict[str, Dict[int, float]], a: str, b: str) -> List[float]:
    """Table by table, on the tables that both have, in their order."""
    both = sorted(set(got.get(a, {})) & set(got.get(b, {})))
    return [got[a][s] - got[b][s] for s in both]


def say(d: List[float], ahead: str, behind: str, level: str) -> str:
    """One of three sentences, by two errors either way."""
    m, e = mean(d)
    words = ahead if m >= CLEAR * e else behind if m <= -CLEAR * e else level
    return words.format(d=f"{abs(m):.1f} ± {e:.1f}", low=f"{m - 1.96 * e:+.1f}", high=f"{m + 1.96 * e:+.1f}")


def b0_sentence(d: List[float]) -> str:
    return say(d, "**Our best bot is ahead of the old rule engine at tables of single real people too:** it wins {d} bb/100 more than B0 there. So it is ahead of B0 at every kind of weak player we have.",
               "**The old rule engine is still ahead at tables of single real people:** our best bot wins {d} bb/100 less than B0 there. At the exam's three weak kinds it is ahead. So \"it beats weak players\" may be said of those three only.",
               "**At tables of single real people our best bot and the old rule engine can't be told apart:** the difference lies between {low} and {high} bb/100 with 95% certainty. At the exam's three weak kinds our bot is ahead.")


def b_sentence(d: List[float]) -> str:
    return say(d, "**Our best bot wins clearly more from single real people than the outside bot's file with the same council:** {d} bb/100 more. That speaks for the choice that was made.",
               "**The outside bot's file with the same council wins clearly more from single real people than our best bot:** {d} bb/100 more. That speaks against the choice that was made, so the owner hears it.",
               "**Our best bot and the outside bot's file with the same council can't be told apart at single real people:** the difference lies between {low} and {high} bb/100 with 95% certainty. These tables speak for neither.")


def table(got: Dict[str, Dict[int, float]], rows: List[Tuple[str, List[float]]], first: str) -> List[str]:
    n = max(len(v) for _, v in rows)
    blocks = range(0, n, BLOCK)
    out = [f"| {first} | Tables | All | " + " | ".join(f"{b} to {b + BLOCK - 1}" for b in blocks) + " |", "| --- " * (3 + len(blocks)) + "|"]
    return ["\n".join(out + [f"| {name} | {len(v):,} | {show(mean(v))} | " + " | ".join(show(mean(v[b:b + BLOCK])) if len(v) >= b + BLOCK else "" for b in blocks) + " |" for name, v in rows])]


def page(folder: str, **where) -> List[str]:
    got, illegal = load(folder, **where)
    tables = sorted(got.get("best", {}))
    if tables != list(range(TABLES)):
        return [f"**Not yet:** {len(tables)} of {TABLES:,} tables are there. The answer is read once, over all of them."]
    out = [f"**{illegal} ILLEGAL MOVES of ours: read nothing here before that is understood.**"] if illegal else []
    b0, b = minus(got, "best", "b0"), minus(got, "best", "b")
    out += [b0_sentence(b0)] if len(b0) == TABLES else [f"**B0's own tables are there for {len(b0)} of {TABLES:,}, so there is no answer about B0 yet.**"]
    out += [b_sentence(b) + ("" if len(b) == TABLES else f" (Over {len(b)} tables: B's other ones aren't in the repo yet.)")] if len(b) >= 2 * BLOCK else ["**B's own tables aren't in the repo yet, so there is no answer about B.**"]
    out += table(got, [(CALLED[n], [got[n][s] for s in sorted(got[n])]) for n in CALLED if n in got], "bb/100, ± one error")
    pairs = [("best", "b0", "Our best bot minus B0"), ("best", "b", "Our best bot minus the outside bot's file with the council"), ("best", "file", "What today's council adds to `big-tree`"),
             ("b", "b-alone", "What it adds to the outside bot's file"), ("average", "best", "The average at 0.24 minus today's council, on `big-tree`"), ("file", "r4", "`big-tree` alone minus R4 alone"),
             ("file", "b-alone", "`big-tree` alone minus the outside bot's file alone")]
    out += table(got, [(what, d) for x, y, what in pairs if (d := minus(got, x, y))], "Table by table, on the same cards")
    return out + ["It decides nothing and adopts nothing. No rake. The people are made of single real ones, and they don't adapt."]


if __name__ == "__main__":
    print("\n\n".join(page(os.path.expanduser(sys.argv[1]))))
