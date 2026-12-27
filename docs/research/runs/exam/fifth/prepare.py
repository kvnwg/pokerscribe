"""LAUNCH.md's small steps for the fifth exam: a new file of ours, alone and with today's council, against `five` alone and with it (PLAN.md)::

    python3 docs/research/runs/exam/fifth/prepare.py page DIR ["WORDS"]   # new_file.json from the training's own record (DIR: its small results), nothing typed.
                                                                          # WORDS: the manager's, if the training's reader wants somebody to look first
    python3 docs/research/runs/exam/fifth/prepare.py settings             # this run's tools/cloud file, with the account lines of an earlier run's, and the config
    python3 docs/research/runs/exam/fifth/prepare.py sources              # the config was made from exactly this checkout, and which commit that is
    python3 docs/research/runs/exam/fifth/prepare.py files                # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/fifth/prepare.py result DIR           # the scorecards, then the answer in words

All but ``page`` are the fourth exam's steps (../fourth/prepare.py), with today's best file, this folder's pages and this exam's seeds. Standard library only."""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def load(name: str, *path: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


from tools.exam import make_config as MC  # noqa: E402

kit = load("exam_fifth_kit", "..", "fourth", "prepare.py")      # a copy of its own: the fourth exam's kit keeps its day
kit.MC, kit.HERE = MC, HERE
kit.EXAMPLE, kit.SETTINGS, kit.CONFIG = "cloud-exam-fifth.env.example", "cloud-exam-fifth.env", "exam-fifth.json"
J, R, CONF = kit.J, kit.R, kit.CONF
config, settings, sources, files, outcome = kit.config, kit.settings, kit.sources, kit.files, kit.outcome
WHO = ("**\"Our best bot\" on this page is `five` with today's council, as it sat here:** without the thinking and without the mend for very big raises that it has at a real table. "
       "The new file sat without them too.")


def training():
    """The kit of the training that this exam waits for."""
    return load("long_training_prepare", "..", "..", "next_tree", "long_training", "prepare.py")


def page(folder: str, seen: str = "", conf: str = "") -> str:
    """The file's name, bytes, sha256 and card tables come from the training's record and from the plan that was launched. ``seen``: the manager's words."""
    T, conf = training(), conf or CONF
    with open(MC.NEW_FILE, encoding="utf-8") as f:
        if json.load(f)["sits"] != MC.OUT:
            raise SystemExit(f"{MC.NEW_FILE} already holds a file: stop")
    said, form = T.fives(T.STEPS.result(folder, conf)), T.longer.form()
    if "DONE. For the exam:" not in said:
        raise SystemExit(said + "\nNOTHING WRITTEN: the training isn't done. Stop")
    if T.STEPS.WAIT in said and not seen.strip():
        raise SystemExit(said + "\nNOTHING WRITTEN: the manager looks at that first. With their yes: the same command with their words behind it")
    with open(os.path.join(conf, T.STEPS.b.CONFIG), encoding="utf-8") as f:
        if not T.longer.same_plan(json.load(f), T.longer.plan(form)):
            raise SystemExit("NOTHING WRITTEN: the training that ran isn't the one in long_training/form.json. Stop")
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
        file = json.load(f)["training"]["files"][-1]
    with open(MC.NEW_COUNCIL, encoding="utf-8") as f:
        words = json.load(f)["owner on memory"]         # the same council on top as in the last exams, so the same words of the owner's
    x = {"sits": "yes", "name": f"{form['length']}-{form['cards']}", "file": file["file"], "bytes": str(file["bytes"]), "sha256": file["sha256"], "run": T.RUN, "owner on memory": words}
    if form["cards"] != "k200":
        x["cards"] = T.finer.ROWS[form["cards"]]["folder"]
    J.check_config(json.loads(json.dumps(MC.two_councils(file=x))))     # refuses a page that isn't whole
    with open(MC.NEW_FILE, "w", encoding="utf-8") as f:
        json.dump(x, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return f"wrote {os.path.relpath(MC.NEW_FILE, ROOT)}: {x['name']}, {x['file']}, {file['bytes']:,} bytes, card tables {x.get('cards', 'k200')}"


def whole_page(cfg: dict, got: dict) -> str:
    said = kit.whole_page(cfg, got)
    return said.replace("# The answer, by the plan's own rule\n", f"# The answer, by the plan's own rule\n\n{WHO}\n", 1)


def result(folder: str, conf: str = CONF) -> str:
    with open(os.path.join(conf, kit.CONFIG), encoding="utf-8") as f:
        cfg = json.load(f)
    return whole_page(cfg, R.load(os.path.expanduser(folder)))


if __name__ == "__main__":
    what = {"page": page, "settings": settings, "sources": sources, "files": files, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
