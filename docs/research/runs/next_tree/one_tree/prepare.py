"""LAUNCH.md's small steps for the one tree's full-size training. Ahead of the reading: ``ahead HIGHCPU STANDARD`` (today's Spot prices of the two machines,
dollars an hour) makes the settings and the config of both trees, each in a folder of its own beside the other settings, and looks whether the two files that
the machine will fetch are there. When the reading is out: ``choose FORM "WHERE THE READING IS"`` makes one of them the launch's, or stops with an error, so
that nothing after it runs. After the training: ``result DIR`` (it says DONE only if the new files are in the bucket). One by one, as before: ``form``,
``settings``, ``sources``, ``bucket``. They are tools/full_size/kit.py's. Standard library only."""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.full_size import kit, one_tree  # noqa: E402

RUN = "one-tree-1"
STEPS = kit.Steps(HERE, one_tree, RUN, "one-tree-full.json", lambda f: (one_tree.AT[-1], "the planned rounds"), look=True)
BOTH = ("five", "wide")         # ``six`` is out (README.md)
DEAREST = {"c4a-highcpu-64": 1.50, "c4a-standard-64": 1.74}     # dollars an hour for the machine: above it the run doesn't fit under its cap


def form(which: str, reading: str) -> str:
    """The lab's trees must be in this checkout, with this kit's sharing and menu."""
    f = {"form": which, "reading": reading}
    one_tree.plan(f)        # refuses a word that it doesn't know
    one_tree.known(f)
    return STEPS.form(f)


class Of:
    """The steps of kit.py for one tree in a folder of its own: its form and plan lie there, not in the repo, so nothing has to be committed first."""

    def __init__(self, which: str, conf: str) -> None:
        self.which, self.folder, self.had = which, os.path.join(conf, f"{RUN}-{which}"), None
        self.old = os.path.join(conf, "cloud-fast64.env")

    def __enter__(self) -> "Of":
        self.had = one_tree.FORM, STEPS.b.OLD, STEPS.b.PLAN
        one_tree.FORM, STEPS.b.OLD, STEPS.b.PLAN = os.path.join(self.folder, "form.json"), self.old, os.path.join(self.folder, "plan.json")
        return self

    def __exit__(self, *_) -> None:
        one_tree.FORM, STEPS.b.OLD, STEPS.b.PLAN = self.had


def dear(env: dict) -> str:
    """What to say if the machine's price is too high for the cap, else nothing."""
    top = DEAREST[env["MACHINE_TYPE"]]
    return f"the machine costs more than ${top:.2f} an hour, so the run doesn't fit under its cap. Ask first" if float(env["SPOT_PRICE_PER_HOUR"]) > top else ""


def ahead(highcpu: str, standard: str, conf: str = "") -> str:
    """Both trees' settings and configs from this checkout, with today's prices if they are higher than the plan's. It launches nothing, and may be run
    again until one is chosen."""
    conf, today = conf or STEPS.b.CONF, {"c4a-highcpu-64": float(highcpu), "c4a-standard-64": float(standard)}
    if not all(0.3 < x < 10 for x in today.values()):
        raise SystemExit("two prices in dollars an hour, first c4a-highcpu-64's, then c4a-standard-64's. Stop")
    if os.path.exists(os.path.join(conf, STEPS.b.SETTINGS)):
        raise SystemExit(f"{STEPS.b.SETTINGS} is there: a tree is chosen already. Stop")
    lines = []
    for which in BOTH:
        with Of(which, conf) as x:
            shutil.rmtree(x.folder, ignore_errors=True)
            os.makedirs(x.folder)
            f = {"form": which, "reading": "nothing yet"}
            one_tree.known(f)
            kit.write(one_tree.FORM, f)
            kit.write(STEPS.b.PLAN, one_tree.plan(f))
            said = [STEPS.settings(x.folder), STEPS.sources(x.folder), STEPS.bucket(x.folder)]
            if not said[0].startswith("ready") or said[1] != "sources match" or not said[2].startswith("the bucket has"):
                raise SystemExit("\n".join([*lines, f"{which}: NOT READY: " + "; ".join(said)]))
            env = STEPS.env(x.folder)
            env["SPOT_PRICE_PER_HOUR"] = max(env["SPOT_PRICE_PER_HOUR"], f"{today[env['MACHINE_TYPE']]:.6f}", key=float)
            path = os.path.join(x.folder, STEPS.b.SETTINGS)
            with open(path, encoding="utf-8") as a:
                text = [f"SPOT_PRICE_PER_HOUR={env['SPOT_PRICE_PER_HOUR']}\n" if line.startswith("SPOT_PRICE_PER_HOUR=") else line for line in a]
            with open(path, "w", encoding="utf-8") as a:
                a.writelines(text)
            lines.append(f"{which}: " + "; ".join([*said, f"reckoned at ${float(env['SPOT_PRICE_PER_HOUR']):.3f} an hour", *(["NO LAUNCH: " + dear(env)] if dear(env) else [])]))
    return "\n".join([*lines, "BOTH READY. Nothing is chosen and nothing is launched"])


def choose(which: str, reading: str, conf: str = "") -> str:
    """The word of the reading. What `ahead` made for that tree becomes the launch's settings, if this checkout is still the one it was made from."""
    conf, reading = conf or STEPS.b.CONF, reading.strip()
    if which not in BOTH or not reading:
        raise SystemExit(f"NOTHING CHOSEN: one of {', '.join(BOTH)}, and the page with the reading that chose it. Stop")
    new = {k: os.path.join(conf, k) for k in (STEPS.b.SETTINGS, STEPS.b.CONFIG)}
    if os.path.exists(new[STEPS.b.SETTINGS]):
        raise SystemExit(f"NOTHING CHOSEN: {STEPS.b.SETTINGS} is there already. Stop")
    with Of(which, conf) as x:
        if not os.path.exists(os.path.join(x.folder, STEPS.b.SETTINGS)):
            raise SystemExit("NOTHING CHOSEN: `ahead` comes first. Stop")
        f = one_tree.form()
        one_tree.known(f)
        if f["form"] != which or STEPS.sources(x.folder) != "sources match":
            raise SystemExit("NOTHING CHOSEN: the code has changed since `ahead`. Run that again, and its checks. Stop")
        env, hangs = STEPS.env(x.folder), one_tree.env(f)
        if float(env["BUDGET_USD"]) > one_tree.cap(f) or env["MACHINE_TYPE"] != hangs["MACHINE_TYPE"] or env["DISK_SIZE_GB"] != hangs["DISK_SIZE_GB"]:
            raise SystemExit(f"NOTHING CHOSEN: the settings have another cap, machine or disk than `{which}` has. Stop")
        if dear(env):
            raise SystemExit(f"NOTHING CHOSEN: {dear(env)}. Stop")
        shutil.copy(os.path.join(x.folder, STEPS.b.CONFIG), new[STEPS.b.CONFIG])
        with open(os.path.join(x.folder, STEPS.b.SETTINGS), encoding="utf-8") as a:
            text = [f"TRAINER_CONFIG={new[STEPS.b.CONFIG]}\n" if line.startswith("TRAINER_CONFIG=") else line for line in a]
        kit.write(os.path.join(x.folder, "chosen.json"), {"form": which, "reading": reading})
        with open(new[STEPS.b.SETTINGS], "x", encoding="utf-8") as a:
            a.writelines(text)
        return f"CHOSEN: {one_tree.say(f)}, cap ${float(env['BUDGET_USD']):.2f}, from {reading}"


def result(folder: str, conf: str = "") -> str:
    """What the training says, for the tree that `choose` took (the repo's form.json is written later, for the record)."""
    conf = conf or STEPS.b.CONF
    for which in BOTH:
        if os.path.exists(os.path.join(conf, f"{RUN}-{which}", "chosen.json")):
            with Of(which, conf):
                return STEPS.result(folder, conf)
    return STEPS.result(folder, conf)


if __name__ == "__main__":
    if sys.argv[1:2] in (["ahead"], ["choose"], ["result"]):
        print({"ahead": ahead, "choose": choose, "result": result}[sys.argv[1]](*sys.argv[2:]))
    else:
        kit.steps_main(STEPS, form, __doc__)
