"""How likely the exam would adopt a new tree's file, from the lab's figures, by simulation (README.md, "What the whole answer costs")::

    python3 docs/research/runs/next_tree/one_tree/chances.py strangers=+1.26±0.11 formula=+0.11±0.15 amateur=-0.36±0.19 learned=+1.13±0.17 [repeats=10000]

The figures are the new file minus today's tree in the lab. Made-up readings around them go to the exam's own reader, with the row, the sizes and the
spreads of the third exam (../../exam/next/chances.py), the file alone against `big-tree`. Two things are guesses, and the table shows what hangs on them:

- how much of a lead is lost on the way to full size, where the cards are finer and the training is longer. **The row that counts for a launch was settled
  before any reading (26 December 2026, 08:32 UTC): a quarter of the lead that is measured with 60 card groups is lost before 200, and this program has to
  say 0.50 or more there.** Nothing lost and half lost stand beside it, for the owner;
- a loss at a weak kind doesn't shrink there.

The lab's errors, and 0.2 for the luck of one training, are drawn anew each time. The attackers' limits are far away for these trees (the lab: none wins
more) and are drawn as such. The exam's checks on itself are taken as passed. Standard library only."""
import importlib.util
import os
import random
import sys
from collections import Counter
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("exam_next_chances", os.path.join(HERE, *[".."] * 2, "exam", "next", "chances.py"))
N = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(N)                     # type: ignore[union-attr]

KINDS = ("formula", "amateur", "learned")
LEFT = (1.0, 0.75, 0.5, 0.25, 0.0)
COUNTS, BAR = 0.75, 0.50        # the row and the chance that condition 5 of README.md asks for
LUCK = 0.2      # one training's, as the lab's rules count it
# `big-tree` over the fixed file, table by table, from the third exam's outright figures (../../exam/next/RESULTS.md). At its own table nobody has measured it: the mean.
BIG_TREE = {"ours": 1.38, "stranger": 1.14, "bot": 0.96, "second": 1.36, "formula": 3.70, "amateur": 5.89, "learned": -0.06, "turned": -1.38}


def figures(words: List[str]) -> Dict[str, Tuple[float, float]]:
    out = {}
    for w in words:
        k, v = w.split("=")
        a, b = v.split("±")
        out[k] = float(a), float(b)
    if set(out) != {"strangers", *KINDS}:
        raise SystemExit(f"strangers and {', '.join(KINDS)}, each as +1.26±0.11: stop")
    return out


def truth(figs: Dict[str, Tuple[float, float]], left: float, rng: random.Random) -> dict:
    """One guess at what the full-size file truly wins more than `big-tree`, table by table."""
    strong = left * rng.gauss(*figs["strangers"]) + rng.gauss(0, LUCK)
    weak = {k: x if x < 0 else left * x for k in KINDS for x in [rng.gauss(*figs[k])]}
    return {**{k: strong for k in ("ours", "stranger", "bot", "second")}, **weak, "turned": -strong, "fcpa6": 0.0, "wide-t": -15.0}


def chance(figs: Dict[str, Tuple[float, float]], left: float, repeats: int, rng: random.Random) -> Counter:
    N.R4 = BIG_TREE         # the best of today, over the fixed file
    cfg, said = N.config(), Counter()
    row = N.R.row_config(cfg, N.P.names(cfg)[0])
    for _ in range(repeats):
        plain, _council = N.drawn(cfg, truth(figs, left, rng), 0.0, 0.0, rng)
        j = N.R.judge(row, plain)
        said.update([j["verdict"], *(f"fails {c}" for c in N.R.failed(j))])
    return Counter({k: v / repeats for k, v in said.items()})


def main() -> None:
    words = [w for w in sys.argv[1:] if not w.startswith("repeats=")]
    repeats = next((int(w.split("=")[1]) for w in sys.argv[1:] if w.startswith("repeats=")), 10000)
    figs, rng = figures(words), random.Random(1)
    print("| Of the lead, this is lost before full size | The exam adopts the file | What stops it |\n| --- | --- | --- |")
    for left in LEFT:
        c = chance(figs, left, repeats, rng)
        stops = ", ".join(f"{k[6:]} {v:.2f}" for k, v in c.most_common() if k.startswith("fails ") and v >= 0.005) or "no limit"
        name = {1.0: "Nothing", 0.0: "All of it"}.get(left, f"{1 - left:.0%}")
        if left == COUNTS:
            name, verdict = f"**{name}: the row that counts**", c["adopt"]
        print(f"| {name} | **{c['adopt']:.2f}** | {stops} |")
    print(f"\nCondition 5: {verdict:.2f}, {BAR:.2f} is asked for: {'HOLDS' if verdict >= BAR else 'FAILS'}. It means something only with the lead at 60 card groups.")


if __name__ == "__main__":
    main()
