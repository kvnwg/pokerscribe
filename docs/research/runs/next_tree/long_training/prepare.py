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
FIVE = 77.4                 # minutes that `five`'s check took from its first command to its answer (../../exam/fourth/results/br6/after-br6.json)
SLOWER = 1.1                # and this file's a round: 23.3 billion numbers are further apart in memory than 12.1 (holes/PLAN.md, "Time")
START, HOUR = 17, 2.33      # minutes until the first command, and dollars an hour with the disk and the address


def one_tree():
    spec = importlib.util.spec_from_file_location("one_tree_prepare", os.path.join(HERE, "..", "one_tree", "prepare.py"))
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


def holes(folder: str, passed: str = "") -> str:
    """The steps of the check for holes. Name, bytes and sha256 come from the training's own record, and have to be the file that sat the exam; the card tables from the row
    in form.json; the seed is that exam's own for its attackers. Then the command is ``five``'s, for a file with more numbers (../one_tree/prepare.py)."""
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
    numbers = finer.count(of.EXACT_BY_STREET, own["groups"])
    longer_by = numbers / (finer.count(of.EXACT_BY_STREET, [200, 200, 200]))
    job.update({"about": f"Written by ../prepare.py holes from the training's own record, after the exam's yes: {passed.strip()}. BR6 against the new file in that file's own tree, "
                         "a job of ../../../exam/after/prepare.py (PLAN.md).", "start": START, "an hour": HOUR})
    job["files"][name]["run"] = RUN
    expects = math.ceil(FIVE * longer_by * SLOWER)
    job["steps"][0].update({"expects": expects, "minutes": expects + 10})
    kit.write(HOLES, job)
    return f"wrote {os.path.relpath(HOLES, kit.ROOT)}: {name}, {file['file']}, {file['bytes']:,} bytes, {own['folder']}, {job['steps'][0]['runs'][0]['cmd'][9]} rounds for {numbers:,} numbers, seed {cfg['seeds']['attack']}"


if __name__ == "__main__":
    ALL = {"tables": lambda: finer.build("flopturn"), "plans": plans, "form": form, "settings": settings, "sources": STEPS.sources, "bucket": lambda: fives(STEPS.bucket()),
           "result": lambda d: fives(STEPS.result(d)), "holes": holes}
    if len(sys.argv) < 2 or sys.argv[1] not in ALL:
        raise SystemExit(__doc__)
    print(ALL[sys.argv[1]](*sys.argv[2:]))
