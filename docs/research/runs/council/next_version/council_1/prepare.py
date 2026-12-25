"""LAUNCH.md's small steps for the rented job council-1, and its readings::

    python3 docs/research/runs/council/next_version/council_1/prepare.py price        # the steps, and what they should cost
    python3 docs/research/runs/council/next_version/council_1/prepare.py known BIN    # plays the known reading of the councils here and writes known.json (BIN: the engine's target/release)
    python3 docs/research/runs/council/next_version/council_1/prepare.py settings     # this run's tools/cloud file and the config beside it
    python3 docs/research/runs/council/next_version/council_1/prepare.py sources      # the config was made from exactly this checkout, and which commit it is
    python3 docs/research/runs/council/next_version/council_1/prepare.py files        # every file the run takes from the bucket: name, size
    python3 docs/research/runs/council/next_version/council_1/prepare.py result DIR   # how each step ended, and the readings that are there

The steps and the forms: ``steps.json``. The steps' own program: ``kit/play.py``. The small steps are those of the job after the third exam (docs/research/runs/exam/after/prepare.py), with
this folder's files. Standard library only."""
import importlib.util
import json
import os
import subprocess
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
NAME = "council-1"
AFTER = os.path.join(ROOT, "docs", "research", "runs", "exam", "after")
for x in (HERE, ROOT):
    if x not in sys.path:
        sys.path.insert(0, x)
_spec = importlib.util.spec_from_file_location("council_1_after", os.path.join(AFTER, "prepare.py"))
A = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(A)                     # type: ignore[union-attr]
_theirs = A.config

import read  # noqa: E402

MC, S = A.MC, A.S
TODAY = "V0"


def load(name: str) -> dict:
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def forms() -> Dict[str, str]:
    """By name: all its words, the price at today's 0.06, where its strikes are measured. V0 is the frozen page that the exam played, option for option."""
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = json.load(f)["options"]
    more = load("steps.json")["forms"]
    if list(more)[0] != TODAY or more[TODAY]:
        raise SystemExit("steps.json: the first form is V0, today's council as it is")
    return {n: today + words for n, words in more.items()}


def words() -> List[str]:
    return [x for n, w in forms().items() for x in ("--form", f"{n}={w}")]


def steps() -> List[dict]:
    """The steps with the forms in their commands."""
    out = load("steps.json")["steps"]
    for s in out:
        for r in [*s.get("known", ()), *s["runs"]]:
            r["cmd"] = [y for x in r["cmd"] for y in (words() if x == "FORMS" else [x])]
    return out


def agents() -> Dict[str, str]:
    return {f"{n}-file": MC.FILE.removeprefix("blueprint:") % n for n in ("big-tree", "second")}


def config() -> dict:
    """The job's config, made as the one of the job after the third exam."""
    known = load("known.json")
    if known["councils"]["forms"] != forms():
        raise SystemExit("known.json belongs to other forms: prepare.py known BIN plays it again")
    cfg = _theirs(steps())
    return {**cfg, "name": NAME, "about": "The next version of the council on the real file (docs/research/runs/council/next_version/council_1/README.md). Written by prepare.py there; never changed once launched."}


def known(bins: str) -> str:
    """The councils' known reading, played here: a file by formula, so it needs no strategy file."""
    s = next(s for s in steps() if s["name"] == "price")
    cmd = next(k["cmd"] for k in s["known"] if k["name"] == "councils")
    fill = {"{kit}/play.py": os.path.join(HERE, "kit", "play.py"), "{scratch}": os.environ.get("TMPDIR", "/tmp"), "{threads}": str(os.cpu_count()), "{program:room}": os.path.join(bins, "examples", "room")}
    got = subprocess.run([sys.executable if x == "python3" else fill.get(x, x) for x in cmd], capture_output=True, text=True, check=True).stdout
    rows = [x["bb_per_100"] for x in map(json.loads, got.splitlines())]
    with open(os.path.join(AFTER, "known.json"), encoding="utf-8") as f:
        people = json.load(f)["people"]
    out = {"people": people, "councils": {"from": f"a free container ({os.uname().machine}, {os.cpu_count()} cores): the forms and the plain file with a small file by formula, at formula players and at the blind kind, chips and priced",
                                          "forms": forms(), "rows": rows}}
    with open(os.path.join(HERE, "known.json"), "w", encoding="utf-8") as f:
        text = json.dumps(out, indent=1)
        f.write(text + "\n")
    names = list(forms())       # a row holds the plain file and then the forms, each played and priced
    return f"{len(rows)} sessions written. " + ", ".join(f"{b} differs from {a} in {sum(r[2 * i + 2:2 * i + 4] != r[2 * j + 2:2 * j + 4] for r in rows)}" for j, b in enumerate(names) for i, a in enumerate(names[:j]))


def result(folder: str) -> str:
    folder = os.path.expanduser(folder)
    out = ["# The rented job council-1", ""]
    for s in load("steps.json")["steps"]:
        got = S.read_json(folder, f"{S.PREFIX}{s['name']}.json") or {}
        out += [f"- **{s['name']}:** {A.CALLED.get(got.get('state'), 'not reached yet')}" + (f" after {got['seconds'] / 60:.0f} minutes" if got.get("seconds") else "") + (f". Why: {got['why']}" if got.get("why") else "")]
    for name in ("people", "councils"):
        got = S.read_json(folder, f"{S.PREFIX}price-known-{name}.json")
        if got:
            other = got.get("different") or []
            out.append(f"- The known reading `{name}`: " + (f"{len(got['rows'])} sessions, all the same to the last digit" if got["same"] and not other else
                                                            f"**{len(other)} of {len(got['rows'])} sessions came out different** (rows {', '.join(map(str, other))} of known.json, counted from 0)" + (
                                                                ". So many may: everything here is compared inside the job" if got["same"] else ". That ended the job")))
    return "\n".join([*out, "", read.page(folder)])


# The other small steps are that job's, on this folder's files.
A.HERE, A.OLD, A.EXAMPLE, A.SETTINGS, A.CONFIG = HERE, "cloud-s1b-bp2-a0.env", f"cloud-{NAME}.env.example", f"cloud-{NAME}.env", f"{NAME}.json"
A.agents, A.config = agents, config
price, settings, sources, stored = A.price, A.settings, A.sources, A.stored


if __name__ == "__main__":
    what = {"price": price, "known": known, "settings": settings, "sources": sources, "files": stored, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
