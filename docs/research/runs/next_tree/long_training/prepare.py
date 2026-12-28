"""PLAN.md's small steps, in this order: ``tables`` (the finer card tables, looked at by their sums), ``form CARDS LENGTH "PAGE"`` (the lab's answer, committed),
then on the Mac ``settings PRICE`` (today's Spot price of c4a-highcpu-64, dollars an hour), ``sources``, ``bucket``, and after the run ``result DIR``.
After a passed exam ``holes DIR "WORDS"``: the check for holes gets its steps (holes/PLAN.md). DIR: the training's small results. WORDS: where the exam's yes stands.
CARDS: k200 or flopturn. LENGTH: four or eight. ``plans`` writes the committed plans of all four. Nothing here launches anything. Standard library only."""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.exam import make_config as exams  # noqa: E402
from tools.full_size import finer, kit, longer  # noqa: E402

RUN, DEAREST = "long-tree-1", 1.50      # dollars an hour for the machine: above it the run doesn't fit under its cap
STEPS = kit.Steps(HERE, longer, RUN, "long-training.json", lambda f: (longer.AT[f["length"]][-1], "the planned rounds"), look=True)
STEPS.b.OLD = "cloud-fast64.env"


def fives(text: str) -> str:
    """The kit's words are about `big-tree`. Here the file beside the new one is `five`."""
    return text.replace("(big-tree: 227,144)", "(five: 157,291)").replace("big-tree", "five")


def plans() -> str:
    for length, cards in longer.LIMITS:
        kit.write(os.path.join(HERE, "plans", f"{length}-{cards}.json"), longer.plan({"form": "five", "cards": cards, "length": length, "reading": ""}))
    return "wrote plans/"


def form(cards: str, length: str, reading: str) -> str:
    f = {"form": "five", "cards": cards, "length": length, "reading": reading}
    longer.limits(f)
    return STEPS.form(f)


def settings(price: str) -> str:
    f, conf = longer.form(), STEPS.b.CONF
    if not 0.3 < float(price) <= DEAREST:
        return f"NO LAUNCH: the machine costs ${float(price):.2f} an hour, ${DEAREST:.2f} is the most that fits under the cap. Ask first"
    with open(os.path.join(HERE, STEPS.b.SETTINGS + ".example"), encoding="utf-8") as x:
        most = next(float(line.split("=")[1]) for line in x if line.startswith("BUDGET_USD="))
    if most < longer.cap(f):
        return f"STOP: the example's cap is ${most:.2f}, this run needs ${longer.cap(f):.2f}. That is the owner's word, and then a commit"
    said, path = STEPS.settings(), os.path.join(conf, STEPS.b.SETTINGS)
    if said.startswith("ready"):
        with open(path, encoding="utf-8") as x:
            lines = [f"SPOT_PRICE_PER_HOUR={max(line.strip().split('=')[1], price, key=float)}\n" if line.startswith("SPOT_PRICE_PER_HOUR=") else line for line in x]
        with open(path, "w", encoding="utf-8") as x:
            x.writelines(lines)
    return said


# --- after a passed exam: the check for holes (holes/PLAN.md) ------------------------------------------------------

HOLES = os.path.join(HERE, "holes", "steps.json")
SEATS = ("the button", "the small blind", "the big blind", "first to act", "second", "third")       # as `--seat` counts them
ORDER = (2, 1, 3, 4, 5, 0)                              # the two longest first, so that what is left under the cap at the end still holds a short one
SHARE = (0.72, 1.70, 1.38, 0.75, 0.74, 0.71)            # of the time, by seat: between the lab's small tree and phase 8's full-size files (holes/PLAN.md, "Time")
FIVE = 4574.8 / 60                                      # minutes that BR6 trained against `five`, all six seats (../../exam/fourth/results/br6/)
EACH = 2.3                                              # minutes a seat for loading the file and for its answer
PLANNED, SURE = 1.3, 1.5                                # what finer cards cost a round: expected (the training itself: 1.28 to 1.35), and at least there before a seat starts
LIMIT = 100                                             # minutes, the same for every seat: it only ends one that hangs. The cap guards the money
START, HOUR, HANDS = 17, 1.79, 4000000                  # minutes until the first command, dollars an hour with the disk and the address, hands that value a seat
PLACES = (808508, 3075824, 7895630, 16948770)           # `five`'s decision points by street, a copy for every line (../one_tree/counts.txt)


def one_tree():
    spec = importlib.util.spec_from_file_location("one_tree_prepare", os.path.join(HERE, "..", "one_tree", "prepare.py"))
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


def most_gb(size: int, numbers: int, places: int) -> float:
    """More than one seat can ever have in memory (holes/PLAN.md, "Memory"): the file twice, the card tables, the whole answer with a weight for each place, and what BR6 keeps of
    the places that it met, here a fortieth of them all at 65 bytes each."""
    return (2 * size + 0.16e9 + 2 * numbers + 8 * places + 65 * places / 40) / 1e9


def seat(whole: dict, k: int, longer_by: float, gb: float) -> dict:
    """The one step of `five`'s check, asked in one seat: a sixth of the rounds, and the discounts at the same share of them."""
    cmd = list(whole["runs"][0]["cmd"])
    at = {x: cmd.index(x) + 1 for x in ("--iterations", "--linear", "--value-hands")}
    every, until = (int(x) for x in cmd[at["--linear"]].split(","))
    # 15 discounts, as R+ and `five` had. The end is a whole number of them: rounded by itself it can fall one round short of the last.
    cmd[at["--iterations"]], cmd[at["--linear"]], cmd[at["--value-hands"]] = str(round(int(cmd[at["--iterations"]]) / 6)), f"{round(every / 6)},{round(until / every) * round(every / 6)}", str(HANDS)
    cmd[cmd.index("--iterations"):cmd.index("--iterations")] = ["--seat", str(k)]
    takes = [math.ceil(FIVE * longer_by * slower * SHARE[k] / 6 + EACH) for slower in (PLANNED, SURE)]
    return {**whole, "name": f"br6-{k}", "about": f"BR6 in one seat, {SEATS[k]}, against the new file in the other five, in the file's own tree. It needs the machine alone",
            **dict(zip(("expects", "minutes", "limit"), (*takes, LIMIT))), "gb": gb, "runs": [{"to": "answer.jsonl", "cmd": cmd}]}


def holes(folder: str, passed: str = "") -> str:
    """The steps of the check for holes, one for each seat. Name, bytes and sha256 come from the training's own record, and have to be the file that sat the exam; the card
    tables from the row in form.json; the seed is that exam's own for its attackers. Then the command is ``five``'s, for a file with more numbers (../one_tree/prepare.py)."""
    if not passed.strip():
        raise SystemExit("NOTHING WRITTEN: this check comes after a passed exam only. The words say where its yes stands. Stop")
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
        file = json.load(f)["training"]["files"][-1]
    row = longer.form()
    name, own, cfg = f"{row['length']}-{row['cards']}", finer.ROWS[row["cards"]], exams.two_councils()
    sat = cfg["files"].get(name, {})
    if any(sat.get(k) != v for k, v in {**{k: file[k] for k in ("file", "bytes", "sha256")}, "cards": own["folder"]}.items()):
        raise SystemExit(f"NOTHING WRITTEN: {file['file']} in that record isn't the file `{name}` on the exam's page ({os.path.relpath(exams.NEW_FILE, kit.ROOT)}). Stop")
    of = one_tree()
    job = of.holes(name, file, cfg["seeds"]["attack"], row["cards"])
    numbers, places, fives = finer.count(of.EXACT_BY_STREET, own["groups"]), finer.count(PLACES, own["groups"]), finer.count(of.EXACT_BY_STREET, (200, 200, 200))
    job.update({"about": f"Written by ../prepare.py holes from the training's own record, after the exam's yes: {passed.strip()}. BR6 against the new file in that file's own tree, "
                         "seat by seat, a job of ../../../exam/after/prepare.py (PLAN.md).", "start": START, "an hour": HOUR})
    job["files"][name]["run"] = RUN
    whole, = job["steps"]
    rounds, gb = whole["runs"][0]["cmd"][9], math.ceil(most_gb(file["bytes"], numbers, places))
    job["steps"] = [seat(whole, k, numbers / fives, gb) for k in ORDER]
    kit.write(HOLES, job)
    return (f"wrote {os.path.relpath(HOLES, kit.ROOT)}: {name}, {file['file']}, {file['bytes']:,} bytes, {own['folder']}, {rounds} rounds for {numbers:,} numbers, a sixth in each of six seats, "
            f"seed {cfg['seeds']['attack']}")


if __name__ == "__main__":
    ALL = {"tables": lambda: finer.build("flopturn"), "plans": plans, "form": form, "settings": settings, "sources": STEPS.sources, "bucket": lambda: fives(STEPS.bucket()),
           "result": lambda d: fives(STEPS.result(d)), "holes": holes}
    if len(sys.argv) < 2 or sys.argv[1] not in ALL:
        raise SystemExit(__doc__)
    print(ALL[sys.argv[1]](*sys.argv[2:]))
