"""LAUNCH.md's small steps for a rented job with a short list of steps (PLAN.md), and its readings::

    python3 docs/research/runs/exam/after/prepare.py price          # which steps are on, and what they should cost
    python3 docs/research/runs/exam/after/prepare.py settings       # this run's tools/cloud file, with the account lines of an earlier
                                                                    # run's, and the config beside it
    python3 docs/research/runs/exam/after/prepare.py sources        # the config was made from exactly this checkout, and which commit it is
    python3 docs/research/runs/exam/after/prepare.py files          # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/after/prepare.py result DIR     # how each step ended, and the readings that are there

Another job: ``prepare.py --job FOLDER price``, and so on. FOLDER holds that job's own ``steps.json`` and ``cloud-NAME.env.example`` (its ``RUN_NAME`` is NAME, and so are the
settings and the config on the Mac), and if it needs them ``known.json`` and ``readers.py`` with ``READERS = {step: function(results folder) -> paragraphs}``. Without --job it is
the job in this folder, after-1.

``steps.json``: the ``steps``, their switches and their commands (tools/exam/steps.py). If a job needs more than ``files()`` and ``agents()`` here know, also ``files`` ({name: ``run``,
``file``, ``bytes``, ``sha256``, ``cards``}; or, for a training whose small results are on the Mac, ``run``, ``cards``, ``record`` and ``at``, the place in the record's list of files) and
``agents`` ({name: the agent with its files as {name}}). ``start``: the minutes before the first step can play. ``an hour``: dollars, for another machine than the third exam's.
Standard library only."""
import importlib.util
import json
import os
import re
import subprocess
import sys
from typing import Dict, List, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
OLD = "cloud-s1b-bp2-a0.env"
for x in (ROOT, HERE):
    if x not in sys.path:
        sys.path.insert(0, x)

import read_folk  # noqa: E402

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import steps as S  # noqa: E402

# The run that keeps each file in the bucket.
RUNS = {"r-plus": "six-lean-1", "r4": "six-lean-1", "big-tree": "hands-file-2", "five": "one-tree-1", "second": "stranger2", "stranger": "exam-trial-1"}
START = 14          # minutes, if steps.json names none, until the first step can play: the machine, the files, the build (the third exam: 15 with 6 more GB)
END = 3             # and from the last step until the machine is gone
PRICE = 1.53        # dollars an hour, as the third exam's machine cost with everything
AVERAGE = ("pays=0.06", "pays=0.24")        # the average's own safe price (docs/research/runs/council/room_safety/)


def job(folder: str) -> None:
    """The job of that folder from here on."""
    global JOB, NAME, EXAMPLE, SETTINGS, CONFIG
    JOB = os.path.abspath(folder)
    found = [m[1] for f in sorted(os.listdir(JOB)) if (m := re.fullmatch(r"cloud-([a-z0-9-]+)\.env\.example", f))]
    if len(found) != 1 or env(os.path.join(JOB, f"cloud-{found[0]}.env.example")).get("RUN_NAME") != found[0]:
        raise SystemExit("the job's folder needs one cloud-NAME.env.example with RUN_NAME=NAME")
    NAME, EXAMPLE, SETTINGS, CONFIG = found[0], f"cloud-{found[0]}.env.example", f"cloud-{found[0]}.env", f"{found[0]}.json"


def load(name: str, none=None) -> dict:
    at = os.path.join(JOB, name)
    if none is not None and not os.path.exists(at):
        return none
    with open(at, encoding="utf-8") as f:
        return json.load(f)


def agents() -> Dict[str, str]:
    """Everybody who may sit somewhere. The council is the frozen page that the exam played, option for option; the average is the same council with ``agree=off``
    and its own price, as at B's tables (docs/research/runs/council/folk/on_b/run.sh)."""
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = json.load(f)["options"]
    assert AVERAGE[0] in today.split("&")
    safe, not_safe = today.replace(*AVERAGE) + "&agree=off", today + "&agree=off"
    big, b = MC.FILE % "big-tree", "plcp:{b}"
    return {**load("steps.json").get("agents", {}), **{n: MC.FILE % n for n in ("r-plus", "r4", "second", "stranger")}, "big-tree": big, "big-tree-council": MC.council_on(big, today), "big-tree-average": MC.council_on(big, safe),
            "b": b, "b-council": MC.council_on(b, today), "b-average": MC.council_on(b, safe), "b-average-006": MC.council_on(b, not_safe)}


def files(more=()) -> Dict[str, dict]:
    """Our own strategy files, and those of the job's steps.json that are named in ``more``."""
    with open(MC.SECOND, encoding="utf-8") as f:
        second = json.load(f)
    ours = {**MC.our_files(), "second": {**{k: second[k] for k in ("file", "bytes", "sha256")}, "cards": "second", "read": MC.READ}}
    named = {n: {**(recorded(n, x, ours) if "record" in x else {k: x[k] for k in ("file", "bytes", "sha256")}), "cards": x["cards"], "read": MC.READ}
             for n, x in load("steps.json").get("files", {}).items() if n in more}
    return {**named, **{n: f for n, f in ours.items() if n not in named}}       # a file that the job names itself is the one on its own page


def recorded(name: str, x: dict, ours: Dict[str, dict]) -> dict:
    """A file of a training, by that training's own record on the Mac, so that no checksum is typed. The record's last file must be the one that is known here."""
    at = os.path.expanduser(x["record"])
    if not os.path.exists(at):
        raise SystemExit(f"{name}: {x['record']} isn't there. It is a small file of the run {x['run']}: LAUNCH.md says how to get it")
    with open(at, encoding="utf-8") as f:
        made = json.load(f)["training"]["files"]
    last = {k: made[-1][k] for k in ("file", "bytes", "sha256")}
    known = [(RUNS.get(n), f) for n, f in ours.items()] + [(f["run"], f) for f in load("steps.json").get("files", {}).values() if "sha256" in f]     # or the job's own page has it typed
    if not any(run == x["run"] and last == {k: f[k] for k in last} for run, f in known) or made[x["at"]]["file"] != x["file"]:
        raise SystemExit(f"{name}: {x['record']} is another training's record, or its list of files is another one")
    return {k: made[x["at"]][k] for k in ("file", "bytes", "sha256")}


def config(steps: List[dict] = None) -> dict:  # type: ignore[assignment]
    """The job's config: only the files, card tables and agents that a step with its switch on needs."""
    steps = json.loads(json.dumps(load("steps.json")["steps"] if steps is None else steps))
    known, on = load("known.json", {}), [s for s in steps if s["on"] == "yes"]
    needs = {n for s in on for n in S.wants(s)}
    # Only a file that is needed is looked up: a switched-off step asks for no record.
    extra = load("steps.json").get("files", {})
    have = {n: f for n, f in files({n for n in extra if n in needs}).items() if n in needs}
    with open(MC.SECOND, encoding="utf-8") as f:
        cards = {"k200": {"dir": MC.FILES + "/k200", "files": MC.K200}, "second": {"dir": MC.FILES + "/k200-second", "files": json.load(f)["cards"]}}
    for c in {f["cards"] for f in have.values()} - set(cards):      # a new file with card tables of its own
        cards[c] = MC.own_cards(c)
    for s in steps:
        for k in s.get("known", ()):
            k["rows"] = known[k["name"]]["rows"]
        if s.get("kit") and s["on"] == "yes":
            top = os.path.join(ROOT, s["kit"])
            s["kit"] = {"dir": f"{MC.FILES}/{os.path.basename(s['kit'])}", "files": {f: MC.sha256_of(os.path.join(top, f)) for f in sorted(os.listdir(top)) if f.endswith((".py", ".sh"))}}
    exam = MC.base(NAME, "", 1316601)
    cfg = {"format": S.FORMAT, "name": NAME, "about": f"A rented job of its own steps ({os.path.relpath(JOB, ROOT)}/PLAN.md). Written by docs/research/runs/exam/after/prepare.py; never changed once launched.",
           "engine": exam["engine"], "python": {p: MC.sha256_of(os.path.join(ROOT, p)) for p in S.PYTHON_FILES}, "cargo": exam["cargo"], "threads": 0, "files": have,
           "cards": {k: v for k, v in cards.items() if any(f["cards"] == k for f in have.values())}, "fetched": ["b"] if "b" in needs else [], "processed": {},
           "trained": {"stranger": {**MC.trained(10, 1), **MC.kept()["stranger"]}} if "stranger" in needs else {},
           "agents": {n: a for n, a in agents().items() if set(re.findall(r"{([^}.]*)}", a)) <= needs}, "steps": steps,
           **({"repo": repo} if (repo := load("steps.json").get("repo")) else {})}
    try:
        S.check_config(cfg)
    except S.Refused as e:
        raise SystemExit(f"refused: {e}") from None
    return cfg


def reuse(cfg: dict) -> List[str]:
    runs = {**RUNS, **{n: x["run"] for n, x in load("steps.json").get("files", {}).items()}}
    return [f"{runs[n]}:{f['file']}" for n, f in cfg["files"].items()] + [f"{runs[n]}:{S.R.PREFIX}{n}.bps" for n in cfg["trained"]]


def price() -> str:
    start, hour = load("steps.json").get("start", START), load("steps.json").get("an hour", PRICE)
    lines, minutes = [], start + END
    for s in load("steps.json")["steps"]:
        minutes += s["expects"] if s["on"] == "yes" else 0
        lines.append(f"{s['name']}: " + (f"on, about {s['expects']} minutes, ${s['expects'] * hour / 60:.2f}" if s["on"] == "yes" else f"off, {s['why off']}"))
    return "\n".join([*lines, f"the machine itself: {start} minutes before the first step, {END} after the last one, ${(start + END) * hour / 60:.2f}",
                      f"together about {minutes} minutes and ${minutes * hour / 60:.2f}, cap ${float(env(os.path.join(JOB, EXAMPLE))['BUDGET_USD']):.2f}"])


def env(path: str) -> Dict[str, str]:
    with open(path, encoding="utf-8") as f:
        return dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))


def settings(conf: str = CONF, more: Dict[str, str] = {}, bring: Sequence[str] = ()) -> str:
    """``more``: other lines of the example with a value of their own. ``bring``: more folders for the machine."""
    new, path = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, path):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    made, old = config(), env(os.path.join(conf, OLD))
    kits = list(dict.fromkeys(s["kit"] for s in load("steps.json")["steps"] if s["on"] == "yes" and s.get("kit")))
    change = {**{k: old[k] for k in ACCOUNT}, "TRAINER_CONFIG": path, "REUSE_ARTIFACTS": ",".join(reuse(made)),
              "TRAINER_FILES": ",".join(["~/abstraction/" + {"second": "k200-second"}.get(c, c) for c in made["cards"]] + kits + list(bring)), **more}
    with open(os.path.join(JOB, EXAMPLE), encoding="utf-8") as f:
        text = "".join(f"{k}={change[k]}\n" if (k := line.split("=", 1)[0]) in change else line for line in f)
    for at, what in ((path, json.dumps(made, indent=1) + "\n"), (new, text)):
        with open(at, "x", encoding="utf-8") as f:
            f.write(what)
    return "ready: " + ", ".join(s["name"] for s in made["steps"] if s["on"] == "yes")


def sources(conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)

    def git(*x: str) -> str:
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    if git("status", "--porcelain", "--", "engine", "tools", os.path.relpath(HERE, ROOT), os.path.relpath(JOB, ROOT), *load("steps.json").get("repo", {}).get("files", ())) or got != json.loads(json.dumps(config())):
        return "SOURCES DIFFER: stop"
    return f"sources match: commit {git('log', '-1', '--format=%h')}. On: " + ", ".join(s["name"] for s in got["steps"] if s["on"] == "yes")


def stored(conf: str = CONF) -> str:
    """Only names and sizes are printed, never where they are. An error's own words would name the bucket, so they aren't."""
    e = env(os.path.join(conf, SETTINGS))
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        planned = {x["file"]: x["bytes"] for x in json.load(f)["files"].values()}
    lines, bad = [], 0
    for run, name in (x.split(":", 1) for x in e["REUSE_ARTIFACTS"].split(",")):
        got = subprocess.run(["gcloud", "storage", "ls", "-l", f"gs://{e['BUCKET']}/runs/{run}/artifacts/{name}"], capture_output=True, text=True)
        size = next((int(w[0]) for x in got.stdout.splitlines() if (w := x.split()) and w[0].isdigit()), None) if got.returncode == 0 else None
        wrong = "NOT THERE" if size is None else f"WRONG SIZE, planned {planned[name]:,}" if planned.get(name, size) != size else ""
        bad += bool(wrong)
        lines.append(f"{name}: " + (wrong if size is None else f"{size:,} bytes" + (f", {wrong}" if wrong else "")))
    return "\n".join(lines + [f"{bad} WRONG: stop" if bad else f"all {len(lines)} files are there"])


# --- the readings ----------------------------------------------------------------------------------------

R_PLUS = (1.18, 0.46)       # what BR6 wins from R+ in R+'s own tree, from the third exam (../next/RESULTS.md)
MOST = 5.0                  # and how much more it may win from the new file in its own (../next/PLAN.md)


def br6(folder: str) -> List[str]:
    with open(os.path.join(folder, "after-br6--answer.jsonl"), encoding="utf-8") as f:
        x = json.loads(f.read().strip().splitlines()[-1])
    won, se = x["value"]["bb_per_100"], x["value"]["std_err"]
    more = won - R_PLUS[0]
    said = (f"**No hole: BR6 wins {more:+.2f} more from big-tree than from R+, and {MOST:g} are allowed.** The check that the exam missed is made, and our best bot stays." if more <= MOST else
            f"**A HOLE: BR6 wins {more:+.2f} more from big-tree than from R+, and only {MOST:g} are allowed.** The owner hears it at once, and the switch is up for decision again.")
    return [said, f"BR6 wins {won:+.2f} ± {se:.2f} from big-tree in its own tree, and {R_PLUS[0]:+.2f} ± {R_PLUS[1]:.2f} from R+ in R+'s (bb/100 of play money, {x['iterations']:,} iterations, "
            f"{x['train_seconds'] / 60:.0f} minutes, {(x.get('peak_resident_bytes') or 0) / 1e9:.0f} GB at most). The bar is on the figures as they are, errors not counted, as in every exam."]


def small(folder: str) -> List[str]:
    """The step is done only if the check found every number the same."""
    with open(os.path.join(folder, "after-small--check.json"), encoding="utf-8") as f:
        c = json.loads(f.read().strip().splitlines()[-1])
    with open(os.path.join(folder, "after-small--make.json"), encoding="utf-8") as f:
        m = json.loads(f.read().strip().splitlines()[-1])
    assert c["the_same"] is True and c["different"] == 0
    return [f"**The small file holds all {c['numbers']:,} numbers of the old one, none is different.** {m['old_bytes'] / 1e9:.1f} GB became {m['small_bytes'] / 1e9:.2f}, {m['times_smaller']:.1f} times smaller. "
            f"It is in the bucket as `{S.PREFIX}big-tree-small.bps`."]


def where(folder: str) -> List[str]:
    """That step's own reader has read already, on the machine (docs/research/runs/outside_bot/where/read.py)."""
    out = []
    for name in ("reading.txt", "reading-places.txt", "reading-after.txt"):
        with open(os.path.join(folder, f"{S.PREFIX}where--{name}"), encoding="utf-8") as f:
            out.append(f.read().strip())
    return out


def longer(folder: str) -> List[str]:
    """The nine tables' own program has read them, on the machine, by the rule on its page (docs/research/runs/trainer_hands/full_size/LONGER.md)."""
    with open(os.path.join(folder, "after-longer--answer.txt"), encoding="utf-8") as f:
        return [f.read().strip()]


READERS = {"folk": read_folk.page, "br6": br6, "small": small, "where": where, "longer": longer}
CALLED = {"done": "done", "off": "switched off", "failed": "**FAILED**", "no time": "**not started**", "stopped": "stopped, and goes on", "started": "playing", "left out": "**left out**", "refused": "**REFUSED, and the job stopped**"}


def result(folder: str) -> str:
    folder, readers = os.path.expanduser(folder), dict(READERS)
    if os.path.exists(os.path.join(JOB, "readers.py")):
        spec = importlib.util.spec_from_file_location("readers_" + NAME.replace("-", "_"), os.path.join(JOB, "readers.py"))
        its = importlib.util.module_from_spec(spec)     # type: ignore[arg-type]
        spec.loader.exec_module(its)                    # type: ignore[union-attr]
        readers.update(its.READERS)
    out = [f"# The rented job {NAME}", ""]
    for s in load("steps.json")["steps"]:
        got = S.read_json(folder, f"{S.PREFIX}{s['name']}.json") or {}
        called = "**stopped**" if got.get("state") == "stopped" and got.get("why") else CALLED.get(got.get("state"), "not reached yet")
        out += [f"## {s['name']}: {called}" + (f" after {got['seconds'] / 60:.0f} minutes" if got.get("seconds") else ""), "", s["about"] + ".", ""]
        out += [f"Why: {got['why']}", ""] if got.get("why") else []
        if got.get("state") == "done" and s["name"] in readers:
            try:
                out += [*(y for x in readers[s["name"]](folder) for y in (x, "")), ""]
            except Exception as e:      # noqa: BLE001  one step's files never hide another step's answer
                out += [f"**ITS RESULTS COULDN'T BE READ** ({type(e).__name__}: {e}). Its files are in the bucket.", ""]
    return "\n".join(out)


job(HERE)

if __name__ == "__main__":
    if sys.argv[1:2] == ["--job"] and len(sys.argv) > 3:
        job(sys.argv[2])
        del sys.argv[1:3]
    what = {"price": price, "settings": settings, "sources": sources, "files": stored, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
