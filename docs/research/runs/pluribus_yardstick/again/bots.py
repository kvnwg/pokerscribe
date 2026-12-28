"""The bots of PLAN.md by their full names. Standard library only.

    python3 bots.py ours|yard|plain-four|plain-big       FOUR=, BIG=: the files, each FILE?tables=DIR
    python3 bots.py write       ours.json anew from the exam's settings (after the exam has closed its candidate's word, G or GO)
    python3 bots.py same        before a launch (plan.json, "must hold"): ends badly if ours.json isn't the exam's candidate, or if that word is still open

Ours is named by the program of the exam that judges it (../../exam/thinker/kit/kit.py), from that exam's own settings. The settings themselves name the exam's judging seeds and
stay at home, so the name goes along in ours.json. The yardstick is YARD of ../programs/match.sh, read out of that file.
KIT=settings.json: another settings file (a try with another candidate)."""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "../../exam/thinker/kit")
PAGE = os.path.join(HERE, "ours.json")
OF = {"ours": "FOUR", "plain-four": "FOUR", "yard": "BIG", "plain-big": "BIG"}


def kit():
    spec = importlib.util.spec_from_file_location("yardstick_kit", os.path.join(KIT, "kit.py"))
    k = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(k)
    return k


def from_the_exam():
    """Our bot by the exam's own program and settings, with {file} and {cards} where they go, and how its card tables are made. No seed of the exam's comes along."""
    k = kit()
    cfg = k.settings(os.environ.get("KIT") or os.path.join(KIT, "settings-FOUR.json"))
    if cfg.get("patch"):
        sys.exit("the exam's bots carry a mend now: this job doesn't bring one. Ask before the launch")
    cfg["files"][cfg["file"]] = {**cfg["files"][cfg["file"]], "at": "/{file}", "cards": "/{cards}"}
    part = next(p for p in k.parts(cfg).values() if p["kind"] == "strong" and not p.get("best"))
    said = k.command(cfg, part, 0, 1, cfg["practice"], "forks", 1)
    ours = dict(zip(k.names_of(cfg, part), said[said.index("--arms") + 1].split(",")))["both"]
    sha = cfg["files"][cfg["file"]]
    return {"about": "Written by bots.py write from the exam's settings, never by hand. bots.py same holds it against them before a launch", "candidate": cfg["candidate"], "sha256": sha["sha256"],
            "ours": plain_words(ours), "plain-four": plain_words(said[said.index("--plain") + 1]), "cards": {c: cfg["cards"][c] for c in ("k200", "k200-flopturn")}}, cfg.get("open")


def plain_words(text):
    return re.sub(r"tables=[^&]*\{cards\}", "tables={cards}", text.replace("/{file}", "{file}"))


def page():
    with open(PAGE, encoding="utf-8") as f:
        return json.load(f)


def same():
    """Before a launch: is our bot still the exam's candidate, and is that word chosen for good?"""
    want, still_open = from_the_exam()
    if still_open:
        sys.exit(f"the exam isn't closed: {', '.join(still_open)}. Launch after deal_four.py close")
    if page() != want:
        sys.exit(f"ours.json isn't the exam's candidate {want['candidate']}: python3 {os.path.relpath(__file__)} write, then commit")
    return f"our bot is the exam's candidate, {want['candidate']}"


def name(which, files):
    """``files``: {"FOUR": (file, card tables), ...}"""
    file, cards = files[OF[which]]
    if which in ("ours", "plain-four"):
        return page()[which].replace("{file}", file).replace("{cards}", cards)
    with open(os.path.join(HERE, "../programs/helper.sh"), encoding="utf-8") as f:
        big = re.search(r'BIG="(blueprint:\$BIG_FILE\?tables=\$K&[^"]*)"', f.read())[1].replace("$BIG_FILE", file).replace("$K", cards)
    with open(os.path.join(HERE, "../programs/match.sh"), encoding="utf-8") as f:
        return re.search(r'^YARD="([^"]*)"', f.read(), re.M)[1].replace("$BIG", big) if which == "yard" else big


def split(text):
    file, cards = text.split("?tables=")
    return os.path.abspath(file), os.path.abspath(cards)


if __name__ == "__main__":
    if sys.argv[1:] == ["write"]:
        with open(PAGE, "w", encoding="utf-8") as f:
            f.write(json.dumps(from_the_exam()[0], indent=1) + "\n")
        sys.exit()
    if sys.argv[1:] == ["same"]:
        print(same())
        sys.exit()
    if len(sys.argv) != 2 or sys.argv[1] not in OF:
        sys.exit(__doc__)
    print(name(sys.argv[1], {x: split(os.environ[x]) for x in ("FOUR", "BIG") if x in os.environ}))
