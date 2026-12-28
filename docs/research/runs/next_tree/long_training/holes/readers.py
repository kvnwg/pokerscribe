"""What the check for holes says in words, for ../../../exam/after/prepare.py --job. BR6 plays one seat after the other. The bar is the exam's own, at most 5 bb/100 more than from R+,
and it is held against the mean of the six seats. While a seat is missing there is no answer, only how fast it goes. A later run may play only the missing seats: its results go
into the folder of the first run's, and the six are read together."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R_PLUS = (1.18, 0.46)       # what BR6 wins from R+ in R+'s own tree, from the third exam (../../../exam/next/RESULTS.md). It stays, whatever a later exam reads
FIVE = (5.55, 0.54)         # and from `five`, our best bot's file, in its own (../../../exam/fourth/RESULTS.md): beside it, no bar
FIVES_SEATS = (29.7, -13.2, -30.5, 11.3, 15.7, 20.2)
SEATS = ("the button", "the small blind", "the big blind", "first to act", "second", "third")
MOST = 5.0


def steps() -> dict:
    with open(os.path.join(HERE, "steps.json"), encoding="utf-8") as f:
        return json.load(f)


def asked() -> tuple:
    """What every seat had to play: the file's name, the rounds, their discounts, the seed and the hands."""
    job, all_ = steps(), set()
    for s in job["steps"]:
        cmd = s["runs"][0]["cmd"]
        at = {x: cmd[cmd.index(x) + 1] for x in ("--strategy", "--iterations", "--linear", "--seed", "--value-hands")}
        file = job["files"][at.pop("--strategy")[len("{file:"):-1]]["file"]
        all_.add((file, *at.values()))
    one, = all_
    return one


def rows(folder: str) -> dict:
    """The seats that are there, each from its own step's file, and each one as steps.json asked for it."""
    out, want = {}, asked()
    for k in range(6):
        at = os.path.join(folder, f"after-br6-{k}--answer.jsonl")
        if os.path.exists(at):
            with open(at, encoding="utf-8") as f:
                out[k] = json.loads(f.read().strip().splitlines()[-1])
            x = out[k]
            assert x["seat"] == k, f"{os.path.basename(at)} is another seat's"
            played = (x["strategy"].rsplit("/", 1)[-1], *(str(y) for y in (x["iterations"], ",".join(map(str, x["linear"])), x["seed"], x["value"]["hands"])))
            assert played == want, f"{SEATS[k]} didn't play what steps.json asks: {played} instead of {want}"
    return out


def planned() -> dict:
    """The seats that this run plays, in their order: {seat: minutes}. All six in the first run, only the missing ones in a later one."""
    return {int(s["name"].rsplit("-", 1)[-1]): s["expects"] for s in steps()["steps"] if s["on"] != "no"}


def speed(got: dict, plan: dict) -> str:
    """After the first seat already: how fast it goes, and when it should be through."""
    took = {k: (x["train_seconds"] + x["prepare_seconds"]) / 60 for k, x in got.items() if k in plan}
    times, rest = sum(took.values()) / sum(plan[k] for k in took), [k for k in plan if k not in got]
    return (f"**How fast it goes:** {len(took)} of {len(plan)} seats took {sum(took.values()):.0f} minutes, {times:.2f} times what was planned. "
            + (f"The other {len(rest)} should take about {math.ceil(times * sum(plan[k] for k in rest))} minutes more." if rest else "All are through."))


def together(folder: str) -> list:
    got, plan = rows(folder), planned()
    missing = [k for k in (*plan, *(k for k in range(6) if k not in plan)) if k not in got]       # all six, also where this run plays fewer
    if missing:
        return [f"**NO ANSWER YET: BR6 hasn't played {', '.join(SEATS[k] for k in missing)}.** The rule is about the mean of all six seats, and the seats are far apart, so the ones that are there say nothing by themselves."
                + ("" if set(missing) <= set(plan) else " The results of the first run have to lie in this folder too."), speed(got, plan)]
    won, se = sum(x["value"]["bb_per_100"] for x in got.values()) / 6, math.sqrt(sum(x["value"]["std_err"] ** 2 for x in got.values())) / 6
    more = won - R_PLUS[0]
    out = [f"**No hole: BR6 wins {more:+.2f} more from the new file than from R+, and {MOST:g} are allowed.**" if more <= MOST else
           f"**A HOLE: BR6 wins {more:+.2f} more from the new file than from R+, and only {MOST:g} are allowed.** The owner hears it at once. The file doesn't become ours without their word.",
           f"The mean of the six seats: BR6 wins {won:+.2f} ± {se:.2f} from the new file in its own tree, a copy for every line, {R_PLUS[0]:+.2f} ± {R_PLUS[1]:.2f} from R+ in R+'s and {FIVE[0]:+.2f} ± {FIVE[1]:.2f} from `five` in its own "
           f"(bb/100 of play money, {sum(x['iterations'] for x in got.values()):,} iterations, {max(x.get('peak_resident_bytes') or 0 for x in got.values()) / 1e9:.0f} GB at most). The bar is on the figures as they are, errors not counted, as in every exam."]
    if won + 2 * se < 0:        # beside the word, so that nobody reads the one without the other
        out[0] += (" **BUT DON'T BELIEVE IT YET: BR6 loses to the file,** and whoever plays the file's own moves against the file wins 0. So BR6 has learned too little here, or something is wrong. "
                   "The manager looks first.")
    before = [f"{SEATS[k]} {x['value']['bb_per_100']:+.2f}" for k, x in got.items() if k not in plan]
    if before:
        out.append("From an earlier run: " + ", ".join(before) + ".")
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
