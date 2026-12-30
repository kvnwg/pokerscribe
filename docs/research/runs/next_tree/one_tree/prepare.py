"""LAUNCH.md's small steps for the one tree's full-size training. Ahead of the reading: ``ahead HIGHCPU STANDARD`` (today's Spot prices of the two machines,
dollars an hour) makes the settings and the config of both trees, each in a folder of its own beside the other settings, and looks whether the two files that
the machine will fetch are there. When the reading is out: ``choose FORM "WHERE THE READING IS"`` makes one of them the launch's, or stops with an error, so
that nothing after it runs. After the training: ``result DIR`` (it says DONE only if the new files are in the bucket), then ``pages DIR``: the exam's page and
the page of the check for holes, both from the training's own record, so that no name and no checksum is typed. One by one, as before: ``form``,
``settings``, ``sources``, ``bucket``. They are tools/full_size/kit.py's.

With ``--cards flop``, ``flopturn``, ``flopriver`` or ``turn`` behind it (tools/full_size/finer.py), ``ahead`` and ``choose`` do the same for `five` with finer card groups, in a
folder of its own; ``tables ROW`` builds those card tables first and looks at their sha256. Without the word it is k200, 200 groups on every street, as ever.
Standard library only."""
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.exam import job as exam  # noqa: E402
from tools.exam import make_config  # noqa: E402
from tools.full_size import finer, kit, one_tree  # noqa: E402

exams = make_config.as_of("fourth")     # this training was for the fourth exam, whose page and seeds it writes
RUN = "one-tree-1"
STEPS = kit.Steps(HERE, one_tree, RUN, "one-tree-full.json", lambda f: (one_tree.AT[-1], "the planned rounds"), look=True)
FINER = kit.Steps(HERE, finer, RUN, "one-tree-full.json", STEPS.whole, look=True)
FINER.ABOUT = STEPS.ABOUT.replace("and all the files sort cards the same way", "and strong files are only a part of the exam")
BOTH = ("five", "wide")         # ``six`` is out (README.md)
DEAREST = {"c4a-highcpu-64": 1.50, "c4a-standard-64": 1.74}     # dollars an hour for the machine: above it the run doesn't fit under its cap


HOLES = os.path.join(HERE, "holes", "steps.json")       # the check for holes, a job of ../../exam/after/prepare.py
# Every action of `five`'s game with a copy for every line, as BR6 trains it (counts.txt, exact_places of `five`). `wide` shares nothing: there the file's size says it.
EXACT = {"five": 60949741}
EXACT_BY_STREET = (1747305, 6657984, 16702424, 35842028)        # the same: before the flop, on the flop, the turn and the river


def form(which: str, reading: str) -> str:
    """The lab's trees must be in this checkout, with this kit's sharing and menu."""
    f = {"form": which, "reading": reading}
    one_tree.plan(f)        # refuses a word that it doesn't know
    one_tree.known(f)
    return STEPS.form(f)


class Of:
    """The steps of kit.py for one tree in a folder of its own: its form and plan lie there, not in the repo, so nothing has to be committed first.
    ``cards``: k200, or a row of finer ones, with a folder and a config maker of its own."""

    def __init__(self, which: str, conf: str, cards: str = "k200") -> None:
        self.which, self.folder, self.had = which, os.path.join(conf, f"{RUN}-{which}" + ("" if cards == "k200" else f"-{cards}")), None
        self.old, self.steps, self.kit = os.path.join(conf, "cloud-fast64.env"), *((STEPS, one_tree) if cards == "k200" else (FINER, finer))
        self.more = {} if cards == "k200" else {"cards": cards}

    def __enter__(self) -> "Of":
        b = self.steps.b
        self.had = one_tree.FORM, b.OLD, b.PLAN
        one_tree.FORM, b.OLD, b.PLAN = os.path.join(self.folder, "form.json"), self.old, os.path.join(self.folder, "plan.json")
        return self

    def __exit__(self, *_) -> None:
        one_tree.FORM, self.steps.b.OLD, self.steps.b.PLAN = self.had


def dear(env: dict) -> str:
    """What to say if the machine's price is too high for the cap, else nothing."""
    top = DEAREST[env["MACHINE_TYPE"]]
    return f"the machine costs more than ${top:.2f} an hour, so the run doesn't fit under its cap. Ask first" if float(env["SPOT_PRICE_PER_HOUR"]) > top else ""


def ahead(highcpu: str, standard: str, conf: str = "", cards: str = "k200") -> str:
    """Both trees' settings and configs from this checkout, with today's prices if they are higher than the plan's. It launches nothing, and may be run
    again until one is chosen. With finer ``cards`` it makes those of `five` with them, and leaves the two others alone."""
    conf, today = conf or STEPS.b.CONF, {"c4a-highcpu-64": float(highcpu), "c4a-standard-64": float(standard)}
    if not all(0.3 < x < 10 for x in today.values()):
        raise SystemExit("two prices in dollars an hour, first c4a-highcpu-64's, then c4a-standard-64's. Stop")
    if os.path.exists(os.path.join(conf, STEPS.b.SETTINGS)):
        raise SystemExit(f"{STEPS.b.SETTINGS} is there: a tree is chosen already. Stop")
    lines = []
    for which in BOTH if cards == "k200" else ("five",):
        with Of(which, conf, cards) as x:
            steps = x.steps
            shutil.rmtree(x.folder, ignore_errors=True)
            os.makedirs(x.folder)
            f = {"form": which, "reading": "nothing yet", **x.more}
            one_tree.known(f)
            kit.write(one_tree.FORM, f)
            kit.write(steps.b.PLAN, x.kit.plan(f))
            said = [steps.settings(x.folder), steps.sources(x.folder), steps.bucket(x.folder)]
            if not said[0].startswith("ready") or said[1] != "sources match" or not said[2].startswith("the bucket has"):
                raise SystemExit("\n".join([*lines, f"{which}: NOT READY: " + "; ".join(said)]))
            env = steps.env(x.folder)
            env["SPOT_PRICE_PER_HOUR"] = max(env["SPOT_PRICE_PER_HOUR"], f"{today[env['MACHINE_TYPE']]:.6f}", key=float)
            path = os.path.join(x.folder, STEPS.b.SETTINGS)
            with open(path, encoding="utf-8") as a:
                text = [f"SPOT_PRICE_PER_HOUR={env['SPOT_PRICE_PER_HOUR']}\n" if line.startswith("SPOT_PRICE_PER_HOUR=") else line for line in a]
            with open(path, "w", encoding="utf-8") as a:
                a.writelines(text)
            lines.append(f"{which}: " + "; ".join([*said, f"reckoned at ${float(env['SPOT_PRICE_PER_HOUR']):.3f} an hour", *(["NO LAUNCH: " + dear(env)] if dear(env) else [])]))
    return "\n".join([*lines, f"{'BOTH' if cards == 'k200' else f'five WITH {cards}'} READY. Nothing is chosen and nothing is launched"])


def choose(which: str, reading: str, conf: str = "", cards: str = "k200") -> str:
    """The word of the reading. What `ahead` made for that tree becomes the launch's settings, if this checkout is still the one it was made from."""
    conf, reading = conf or STEPS.b.CONF, reading.strip()
    if which not in BOTH or not reading:
        raise SystemExit(f"NOTHING CHOSEN: one of {', '.join(BOTH)}, and the page with the reading that chose it. Stop")
    new = {k: os.path.join(conf, k) for k in (STEPS.b.SETTINGS, STEPS.b.CONFIG)}
    if os.path.exists(new[STEPS.b.SETTINGS]):
        raise SystemExit(f"NOTHING CHOSEN: {STEPS.b.SETTINGS} is there already. Stop")
    if cards != "k200" and which != "five":
        raise SystemExit("NOTHING CHOSEN: finer cards were tried for `five` only. Stop")
    with Of(which, conf, cards) as x:
        steps = x.steps
        if not os.path.exists(os.path.join(x.folder, STEPS.b.SETTINGS)):
            raise SystemExit("NOTHING CHOSEN: `ahead` comes first. Stop")
        f = one_tree.form()
        one_tree.known(f)
        if f["form"] != which or f.get("cards", "k200") != cards or steps.sources(x.folder) != "sources match":
            raise SystemExit("NOTHING CHOSEN: the code has changed since `ahead`. Run that again, and its checks. Stop")
        env, hangs = steps.env(x.folder), x.kit.env(f)
        if float(env["BUDGET_USD"]) > x.kit.cap(f) or env["MACHINE_TYPE"] != hangs["MACHINE_TYPE"] or env["DISK_SIZE_GB"] != hangs["DISK_SIZE_GB"]:
            raise SystemExit(f"NOTHING CHOSEN: the settings have another cap, machine or disk than `{which}` has. Stop")
        if dear(env):
            raise SystemExit(f"NOTHING CHOSEN: {dear(env)}. Stop")
        shutil.copy(os.path.join(x.folder, STEPS.b.CONFIG), new[STEPS.b.CONFIG])
        with open(os.path.join(x.folder, STEPS.b.SETTINGS), encoding="utf-8") as a:
            text = [f"TRAINER_CONFIG={new[STEPS.b.CONFIG]}\n" if line.startswith("TRAINER_CONFIG=") else line for line in a]
        kit.write(os.path.join(x.folder, "chosen.json"), {"form": which, "reading": reading, **x.more})
        with open(new[STEPS.b.SETTINGS], "x", encoding="utf-8") as a:
            a.writelines(text)
        return f"CHOSEN: {x.kit.say(f)}, cap ${float(env['BUDGET_USD']):.2f}, from {reading}"


def chosen(conf: str) -> tuple:
    """The tree that `choose` took and its cards, or nothing."""
    return next(((x, c) for x in BOTH for c in ("k200", *finer.ROWS) if os.path.exists(os.path.join(Of(x, conf, c).folder, "chosen.json"))), ())


def result(folder: str, conf: str = "") -> str:
    """What the training says, for the tree that `choose` took (the repo's form.json is written later, for the record)."""
    conf = conf or STEPS.b.CONF
    if not chosen(conf):
        return STEPS.result(folder, conf)
    which, cards = chosen(conf)
    with Of(which, conf, cards) as x:
        return x.steps.result(folder, conf)


def holes(name: str, file: dict, seed: int, cards: str = "k200") -> dict:
    """The check for holes in the new file's own tree, asked exactly as the exam would ask it on a machine that is large enough (tools/exam/job.py, ``own_tree``).
    With finer cards BR6 has more numbers to learn, so it gets as many more rounds, and more time and memory."""
    own = None if cards == "k200" else finer.ROWS[cards]
    size = max(file["bytes"], 2 * finer.count(EXACT_BY_STREET, own["groups"]) if own else 2 * 200 * EXACT.get(name, 0))
    longer = size / (2 * 200 * EXACT["five"]) if own else 1
    b, times = exams.BR6, max(1.0, size / exams.STRONG[exams.FIXED]["bytes"])
    cmd = ["{program:blueprint}", "respond", "--strategy", "{file:%s}" % name, "--tables", "{cards:%s}" % name, "--out", "{scratch}/answer.bps",
           "--iterations", str(round(b["iterations"] * times)), "--linear", ",".join(str(round(int(x) * times)) for x in b["linear"].split(",")), "--threads", "{threads}",
           "--seed", str(seed), "--value-hands", str(b["value_hands"]), "--value-seed", str(seed)]
    return {"about": "Written by ../prepare.py pages from the training's own record. The check for holes: BR6 against the new file in that file's own tree, a job of ../../../exam/after/prepare.py (LAUNCH.md, part E).",
            "start": 17, "an hour": 2.32 if own else 1.75, "files": {name: {"run": RUN, **{k: file[k] for k in ("file", "bytes", "sha256")}, "cards": own["folder"] if own else "k200"}},
            "steps": [{"name": "br6", "about": f"BR6 against {name} in its own tree, exactly as the exam would have done it. It needs the machine alone", "on": "yes", "expects": math.ceil(73 * longer), "minutes": math.ceil(90 * longer),
                       "limit": math.ceil(122 * longer), "needs": [name], "build": [["blueprint", "bin", "blueprint"]], "gb": round(exam.OWN_TREE["gb"] + exam.OWN_TREE["times"] * size / 1e9, 1), "whole": True,
                       "runs": [{"to": "answer.jsonl", "cmd": cmd}]}]}


# The machine for the check for holes in a file with finer cards: BR6 needs over 230 GB there. Prices as in the cloud settings of the runs that had it.
LARGER = {"MACHINE_TYPE": "c4a-highmem-64", "SPOT_PRICE_PER_HOUR": "2.2508", "STANDARD_PRICE_PER_HOUR": "3.77216"}


def larger(job: dict) -> None:
    """The settings example of the check for holes gets the larger machine. Its cap stays: a higher one is the owner's word (LAUNCH.md, part F)."""
    path = os.path.join(os.path.dirname(HOLES), "cloud-one-tree-holes.env.example")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for k, v in {**LARGER, "TRAINER_MEMORY_GB": str(math.ceil(job["steps"][0]["gb"]) + 1), "ARTIFACTS_GB": "60"}.items():
        text, n = re.subn(rf"^{k}=.*$", f"{k}={v}", text, flags=re.M)
        if n != 1:
            raise SystemExit(f"{path} has {n} lines {k}=, not one. Stop")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def pages(folder: str, seen: str = "", conf: str = "") -> str:
    """The new file goes into the exam's page (../../exam/fourth/new_file.json) and into the check for holes. ``seen``: the manager's words, if `result` said that the
    manager has to see something first."""
    conf = conf or STEPS.b.CONF
    which, cards = chosen(conf) or ("", "")
    said = result(folder, conf)
    if not which or "DONE. For the exam:" not in said:
        raise SystemExit("NOTHING WRITTEN: the training isn't done, or no tree was chosen here. Stop")
    if STEPS.WAIT in said and not seen.strip():
        raise SystemExit(said + "\nNOTHING WRITTEN: the manager looks at that first. With their yes: the same command with their words behind it")
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
        file = json.load(f)["training"]["files"][-1]
    with open(exams.NEW_COUNCIL, encoding="utf-8") as f:
        words = json.load(f)["owner on memory"]         # the same council on top as in the last exams, so the same words of the owner's
    page = {"sits": "yes", "name": which, "file": file["file"], "bytes": str(file["bytes"]), "sha256": file["sha256"], "run": RUN, "owner on memory": words}
    if cards != "k200":
        page["cards"] = finer.ROWS[cards]["folder"]
    cfg = exams.two_councils(file=page)     # refuses a page that isn't whole
    exam.check_config(cfg)
    kit.write(exams.NEW_FILE, page)
    job = holes(which, file, cfg["seeds"]["attack"], cards)
    kit.write(HOLES, job)
    if cards != "k200":
        larger(job)
    return f"wrote {os.path.relpath(exams.NEW_FILE, kit.ROOT)} and {os.path.relpath(HOLES, kit.ROOT)}: {which}, {file['file']}, {file['bytes']:,} bytes"


if __name__ == "__main__":
    ALL = {"ahead": ahead, "choose": choose, "result": result, "pages": pages, "tables": finer.build}
    said, row = finer.words(sys.argv[1:])
    if said[:1] in (["ahead"], ["choose"]):
        print(ALL[said[0]](*said[1:], cards=row))
    elif said[:1] and said[0] in ALL:
        if row != "k200":
            raise SystemExit("--cards goes with `ahead` and `choose` only. Stop")
        print(ALL[said[0]](*said[1:]))
    else:
        kit.steps_main(STEPS, form, __doc__)
