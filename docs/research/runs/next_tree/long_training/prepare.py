"""PLAN.md's small steps, in this order: ``tables`` (the finer card tables, looked at by their sums), ``form CARDS LENGTH "PAGE"`` (the lab's answer, committed),
then on the Mac ``settings PRICE`` (today's Spot price of c4a-highcpu-64, dollars an hour), ``sources``, ``bucket``, and after the run ``result DIR``.
CARDS: k200 or flopturn. LENGTH: two, four or eight. ``plans`` writes the committed plans of all five. Nothing here launches anything. Standard library only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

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


if __name__ == "__main__":
    ALL = {"tables": lambda: finer.build("flopturn"), "plans": plans, "form": form, "settings": settings, "sources": STEPS.sources, "bucket": lambda: fives(STEPS.bucket()),
           "result": lambda d: fives(STEPS.result(d))}
    if len(sys.argv) < 2 or sys.argv[1] not in ALL:
        raise SystemExit(__doc__)
    print(ALL[sys.argv[1]](*sys.argv[2:]))
