"""What the check for holes says in words, for ../../../exam/after/prepare.py --job. BR6 plays one seat after the other. The bar is the exam's own, at most 5 bb/100 more than from R+,
and it is held against the mean of the six seats. While a seat is missing there is no answer, only how fast it goes."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R_PLUS = (1.18, 0.46)       # what BR6 wins from R+ in R+'s own tree, from the third exam (../../../exam/next/RESULTS.md)
FIVE = (5.55, 0.54)         # and from `five`, our best bot's file, in its own (../../../exam/fourth/RESULTS.md): beside it, no bar
FIVES_SEATS = (29.7, -13.2, -30.5, 11.3, 15.7, 20.2)
SEATS = ("the button", "the small blind", "the big blind", "first to act", "second", "third")
MOST = 5.0


def rows(folder: str) -> dict:
    """The seats that are there, each from its own step's file."""
    out = {}
    for k in range(6):
        at = os.path.join(folder, f"after-br6-{k}--answer.jsonl")
        if os.path.exists(at):
            with open(at, encoding="utf-8") as f:
                out[k] = json.loads(f.read().strip().splitlines()[-1])
            assert out[k]["seat"] == k, f"{at} is another seat's"
    assert len({(x["strategy"].rsplit("/", 1)[-1], x["iterations"], x["seed"]) for x in out.values()}) <= 1, "the seats didn't play the same file with the same rounds and seed"
    return out


def planned() -> dict:
    """The steps in their order: {seat: minutes}."""
    with open(os.path.join(HERE, "steps.json"), encoding="utf-8") as f:
        return {int(s["name"].rsplit("-", 1)[-1]): s["expects"] for s in json.load(f)["steps"]}


def speed(got: dict, plan: dict) -> str:
    """After the first seat already: how fast it goes, and when it should be through."""
    took = {k: (x["train_seconds"] + x["prepare_seconds"]) / 60 for k, x in got.items()}
    times, rest = sum(took.values()) / sum(plan[k] for k in got), [k for k in plan if k not in got]
    return (f"**How fast it goes:** {len(got)} of 6 seats took {sum(took.values()):.0f} minutes, {times:.2f} times what was planned. "
            + (f"The other {len(rest)} should take about {math.ceil(times * sum(plan[k] for k in rest))} minutes more." if rest else "All six are through."))


def together(folder: str) -> list:
    got, plan = rows(folder), planned()
    missing = [SEATS[k] for k in plan if k not in got]
    if missing:
        return [f"**NO ANSWER YET: BR6 hasn't played {', '.join(missing)}.** The rule is about the mean of all six seats, and the seats are far apart, so the ones that are there say nothing by themselves.", speed(got, plan)]
    won, se = sum(x["value"]["bb_per_100"] for x in got.values()) / 6, math.sqrt(sum(x["value"]["std_err"] ** 2 for x in got.values())) / 6
    more = won - R_PLUS[0]
    out = [f"**No hole: BR6 wins {more:+.2f} more from the new file than from R+, and {MOST:g} are allowed.**" if more <= MOST else
           f"**A HOLE: BR6 wins {more:+.2f} more from the new file than from R+, and only {MOST:g} are allowed.** The owner hears it at once. The file doesn't become ours without their word.",
           f"The mean of the six seats: BR6 wins {won:+.2f} ± {se:.2f} from the new file in its own tree, a copy for every line, {R_PLUS[0]:+.2f} ± {R_PLUS[1]:.2f} from R+ in R+'s and {FIVE[0]:+.2f} ± {FIVE[1]:.2f} from `five` in its own "
           f"(bb/100 of play money, {sum(x['iterations'] for x in got.values()):,} iterations, {max(x.get('peak_resident_bytes') or 0 for x in got.values()) / 1e9:.0f} GB at most). The bar is on the figures as they are, errors not counted, as in every exam."]
    if won + 2 * se < 0:
        out.append("**But BR6 loses to it, and whoever plays the file's own moves against the file wins 0.** So BR6 has learned too little here, or something is wrong, and `No hole` can't be believed yet. The manager looks first.")
    return [*out, speed(got, plan)]


def seat(k: int):
    def read(folder: str) -> list:
        got = rows(folder)
        x = got[k]
        last = [n for n in planned() if n in got][-1]
        return [f"BR6 in this seat wins {x['value']['bb_per_100']:+.2f} ± {x['value']['std_err']:.2f} from the new file, and won {FIVES_SEATS[k]:+.1f} from `five` ({x['iterations']:,} iterations, {x['train_seconds'] / 60:.0f} minutes).",
                *(["### The six seats together", *together(folder)] if k == last else [])]
    return read


READERS = {f"br6-{k}": seat(k) for k in range(6)}
