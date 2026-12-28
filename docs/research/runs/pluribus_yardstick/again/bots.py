"""The bots of PLAN.md by their full names. Standard library only.

    python3 bots.py ours|best|yard|plain-four|plain-five|plain-big       FOUR=, FIVE=, BIG=: the files, each FILE?tables=DIR

Ours and today's best are named by the program of the exam that judges them (../../exam/thinker/kit/kit.py), from that exam's own settings: the same words, and the same
candidate (G or GO). So the two can't differ. The yardstick is YARD of ../programs/match.sh, read out of that file.
KIT=settings.json: another settings file (a try with another candidate)."""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "../../exam/thinker/kit")
OF = {"ours": "FOUR", "best": "FIVE", "plain-four": "FOUR", "plain-five": "FIVE", "yard": "BIG", "plain-big": "BIG"}


def kit():
    spec = importlib.util.spec_from_file_location("yardstick_kit", os.path.join(KIT, "kit.py"))
    k = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(k)
    return k


def settings(k):
    return k.settings(os.environ.get("KIT") or os.path.join(KIT, "settings-FOUR.json"))


def name(which, files):
    """``files``: {"FOUR": (file, card tables), ...}"""
    file, cards = files[OF[which]]
    if which in ("yard", "plain-big"):
        with open(os.path.join(HERE, "../programs/helper.sh"), encoding="utf-8") as f:
            big = re.search(r'BIG="(blueprint:\$BIG_FILE\?tables=\$K&[^"]*)"', f.read())[1].replace("$BIG_FILE", file).replace("$K", cards)
        with open(os.path.join(HERE, "../programs/match.sh"), encoding="utf-8") as f:
            return re.search(r'^YARD="([^"]*)"', f.read(), re.M)[1].replace("$BIG", big) if which == "yard" else big
    k = kit()
    cfg = settings(k)
    if cfg.get("patch"):
        sys.exit("the exam's bots carry a mend now: this job doesn't bring one. Ask before the launch")
    mine, best = cfg["file"], cfg["best"]["file"]
    for n, (f, c) in ((mine, files["FOUR"]), (best, files["FIVE"])):
        cfg["files"][n] = {**cfg["files"][n], "at": f, "cards": c}
    parts = k.parts(cfg)
    part = next(p for p in parts.values() if p["kind"] == "strong" and bool(p.get("best")) == (OF[which] == "FIVE"))
    said = k.command(cfg, part, 0, 1, cfg["practice"], "forks", 1)
    if which.startswith("plain"):
        return said[said.index("--plain") + 1]
    return dict(zip(k.names_of(cfg, part), said[said.index("--arms") + 1].split(",")))["both"]


def split(text):
    file, cards = text.split("?tables=")
    return os.path.abspath(file), os.path.abspath(cards)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in OF:
        sys.exit(__doc__)
    print(name(sys.argv[1], {x: split(os.environ[x]) for x in ("FOUR", "FIVE", "BIG") if x in os.environ}))
