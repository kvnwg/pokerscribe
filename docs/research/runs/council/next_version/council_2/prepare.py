"""LAUNCH.md's small steps for the rented job council-2, and its readings::

    python3 docs/research/runs/council/next_version/council_2/prepare.py price        # the steps, and what they should cost
    python3 docs/research/runs/council/next_version/council_2/prepare.py v2 BIN V2=WORDS [V2P=WORDS]      # **what V2 is,** and V2P if there is one (`none` in their place: V1b goes alone): writes v2.json, and plays the known reading again. `open` at the end: these words are still under test
    python3 docs/research/runs/council/next_version/council_2/prepare.py known BIN    # plays the known reading of the councils here and writes known.json (BIN: the engine's target/release)
    python3 docs/research/runs/council/next_version/council_2/prepare.py settings     # this run's tools/cloud file and the config beside it
    python3 docs/research/runs/council/next_version/council_2/prepare.py sources      # the config was made from exactly this checkout, and which commit it is
    python3 docs/research/runs/council/next_version/council_2/prepare.py files        # every file the run takes from the bucket: name, size
    python3 docs/research/runs/council/next_version/council_2/prepare.py result DIR   # how each step ended, and the readings that are there

The steps: ``steps.json``. **The words of V2 and V2P: ``v2.json``, the only place.** While that page says "final": "no" its words are still open, and ``settings`` refuses. The steps' own program: ``kit/play.py``. The small steps are the shared ones (docs/research/runs/exam/after/prepare.py), with
this folder's files. Standard library only."""
import importlib.util
import json
import os
import re
import subprocess
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
NAME = "council-2"
AFTER = os.path.join(ROOT, "docs", "research", "runs", "exam", "after")
for x in (HERE, ROOT):
    if x not in sys.path:
        sys.path.insert(0, x)
_spec = importlib.util.spec_from_file_location("council_2_after", os.path.join(AFTER, "prepare.py"))
A = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(A)                     # type: ignore[union-attr]
_theirs = A.config
_spec = importlib.util.spec_from_file_location("big_tree_read", os.path.join(ROOT, "docs", "research", "runs", "search_next", "river", "truth", "big_tree_read.py"))
river = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(river)                     # type: ignore[union-attr]

import read  # noqa: E402

MC, S = A.MC, A.S
TODAY = "V0"
FORMS = {TODAY: {}, "V1b": {"agree": "off", "bluffs": "agree"}}       # V2 comes from its own page, and V2P
V2, NEW = "v2.json", ("V2", "V2P")
MAY = {"credit": r"\d+(\.\d+)?", **MC.NEW_COUNCIL_MORE}      # what V2 may say: the credit, and what the exam's page lets a new council say. Its price isn't among them, the job works it out


def load(name: str) -> dict:
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def v2_words(words: str) -> Dict[str, str]:
    pairs = [x.partition("=")[::2] for x in words.split("&")]
    wrong = [f"{k}={v}" for k, v in pairs if not re.fullmatch(MAY.get(k, "(?!)"), v)]
    if wrong or len(dict(pairs)) != len(pairs):
        raise SystemExit(f"{V2}: {', '.join(wrong) or 'a word named twice'} isn't allowed here")
    return dict(pairs)


def forms() -> Dict[str, str]:
    """By name: all its words, the price at today's 0.06, where its strikes are measured. V0 is the frozen page that the exam played, option for option."""
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = json.load(f)["options"]
    new = load(V2)["forms"]
    if list(new) != [n for n in NEW if n in new]:
        raise SystemExit(f"{V2}: only {' and '.join(NEW)}, in this order")
    out = {n: read.sums.with_words(today, more) for n, more in {**FORMS, **{n: v2_words(w) for n, w in new.items()}}.items()}
    if len({tuple(sorted(w.split("&"))) for w in out.values()}) != len(out):
        raise SystemExit(f"{V2}: one of its forms is another one, word for word")
    return out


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
    return {**cfg, "about": "The next version of the council on the real file (docs/research/runs/council/next_version/council_2/README.md). Written by prepare.py there; never changed once launched."}


def v2(bins: str, *words: str) -> str:
    """What V2 is, and V2P, and the known reading that belongs to them. Before the launch it may be said again: V2P comes later than V2. ``open`` at the end: everything is
    ready with these words, but their own tests aren't read yet, so nothing can be launched."""
    final = words[-1:] != ("open",)
    words = words if final else words[:-1]
    old, new = load(V2), {} if words == ("none",) else dict(x.split("=", 1) for x in words)
    if not words or any(not w for w in new.values()):
        raise SystemExit("V2=WORDS, perhaps V2P=WORDS too, or none; and open behind them while they are under test")
    page = {"final": "yes" if final else "no", "forms": {n: w.strip("&") for n, w in new.items()}}

    def write(x: dict) -> None:
        with open(os.path.join(HERE, V2), "w", encoding="utf-8") as f:
            json.dump(x, f, indent=1)
            f.write("\n")
    write(page)
    try:
        forms()
    except SystemExit:
        write(old)
        raise
    was = f"It was: {old['forms'] or 'V1b alone'}. " if old["final"] == "yes" else ""
    return was + (". ".join(f"{n} is {w}" for n, w in page["forms"].items()) or "There is no V2, V1b goes alone") + ". " + ("" if final else "Still open, so nothing can be launched. ") + known(bins)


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
    out = ["# The rented job council-2", ""]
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
    try:
        more = river.page(folder)       # the two last steps, not the council's
    except Exception as e:      # noqa: BLE001  they never hide the council's answer
        more = f"**THE RIVER'S RESULTS COULDN'T BE READ** ({type(e).__name__}: {e}). Its files are in the bucket."
    return "\n".join([*out, "", read.page(folder), "", more])


# The other small steps are the shared ones, on this folder's files.
A.job(HERE)
A.agents, A.config = agents, config
price, sources, stored = A.price, A.sources, A.stored


def settings(conf: str = A.CONF) -> str:
    if load(V2)["final"] != "yes":
        raise SystemExit(f"{V2} says that its words are still open, so there is nothing to launch")
    return A.settings(conf)


if __name__ == "__main__":
    what = {"price": price, "v2": v2, "known": known, "settings": settings, "sources": sources, "files": stored, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
