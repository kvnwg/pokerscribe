"""LAUNCH.md's small steps for the rented job council-3, the council with two files (README.md), and its readings::

    python3 docs/research/runs/council/next_version/council_3/prepare.py lab          # what the lab has said (lab.json), and what is still missing or doesn't fit
    python3 docs/research/runs/council/next_version/council_3/prepare.py price        # the steps, their minutes and what they should cost
    python3 docs/research/runs/council/next_version/council_3/prepare.py known BIN    # plays the known reading here and writes known.json (BIN: the engine's target/release). Again only if V2's words change
    python3 docs/research/runs/council/next_version/council_3/prepare.py settings     # this run's tools/cloud file and the config beside it
    python3 docs/research/runs/council/next_version/council_3/prepare.py sources      # the config was made from exactly this checkout, and which commit it is
    python3 docs/research/runs/council/next_version/council_3/prepare.py files        # every file the run takes from the bucket: name, size
    python3 docs/research/runs/council/next_version/council_3/prepare.py result DIR   # how each step ended, and the readings that are there

**Everything that hangs on the lab and on the second file's training stands in ``lab.json`` and nowhere else.** While that page isn't whole, ``settings`` refuses. The steps: ``steps.json``, their own
program ``kit/play.py``. The small steps are the shared ones (docs/research/runs/exam/after/prepare.py), with this folder's files. Standard library only."""
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
NAME = "council-3"
AFTER = os.path.join(ROOT, "docs", "research", "runs", "exam", "after")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


A = module("council_3_after", os.path.join(AFTER, "prepare.py"))
river = module("council_3_river", os.path.join(ROOT, "docs", "research", "runs", "search_next", "river", "truth", "big_tree_read.py"))
MC, S = A.MC, A.S

PAGE = "lab.json"
FIELDS = ("passed", "form", "next council", "practised with", "p", "lab's c", "lab's P", "file", "attackers")
FILE = ("run", "file", "bytes", "sha256")
SECOND = "practised"        # what the second file is called in the config. `second` is a strong stranger there
# Which players come from the makers of a kind of practice partner (two_files/PLAN.md, "The files and the honest tables"). Nobody ever practised with `gut`.
RELATED = {"formula": "G", "amateur": "R", "learned": "TD", "folk": "TD", "gut": ""}
PAIRS = ("GR", "TD")        # whom the second file may practise with: three tables stay honest. Never all four (the manager, 25 December 2026)
BIG_TREE = 16.5e9           # bytes: the same tree and the same cards give the same size
ATTACKERS = ("fcpa6", "off6", "trap6")
BR6_OURS = (1.66, 0.44)     # what BR6 wins from five big-tree, bb/100 (exam/after/RESULTS.md)
HIGHEST = {"c": 0.15, "P": 0.50}          # above these prices nothing is played. There are no floors any more: as safe as today's bot, not safer (the manager, 25 December 2026, 20:01 UTC)
FORMS = {"T": ("T",), "V": ("V",), "T and V": ("T", "V")}
MAY = {"credit": r"\d+(\.\d+)?", **MC.NEW_COUNCIL_MORE}
FIGURE = r"([+-]?\d+(?:\.\d+)?) ± (\d+(?:\.\d+)?)"


def load(name: str) -> dict:
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def number(text: str, low: float, high: float) -> bool:
    return re.fullmatch(r"\d*\.?\d+", text) is not None and low < float(text) < high


def honest(practised: str) -> List[str]:
    """The tables whose makers the second file never met."""
    return [t for t, makers in RELATED.items() if not set(makers) & set(practised)]


def figure(text: str) -> Tuple[float, float]:
    return tuple(map(float, re.fullmatch(FIGURE, text).groups()))      # type: ignore[union-attr, return-value]


def br6_more(wins: Tuple[float, float]) -> Tuple[float, float]:
    """BR6's win from five of the second file, less its win from five of ours."""
    return wins[0] - BR6_OURS[0], math.hypot(wins[1], BR6_OURS[1])


def missing(page: dict) -> List[str]:
    """What keeps the page from being whole, in words. Nothing: the job may be made."""
    out = []

    def need(ok: bool, what: str) -> None:
        if not ok:
            out.append(what)

    if set(page) != set(FIELDS) or not isinstance(page["file"], dict) or set(page["file"]) != set(FILE):
        return [f"the page has {', '.join(FIELDS)}, and file has {', '.join(FILE)}"]
    need(page["passed"] == "yes", "passed: the lab's second reading hasn't said yes")
    need(page["form"] in FORMS, "form: T, V, or T and V")
    pairs = [x.partition("=")[::2] for x in page["next council"].split("&")]
    need(all(re.fullmatch(MAY.get(k, "(?!)"), v) for k, v in pairs) and len(dict(pairs)) == len(pairs), "next council: V2's words, and only words that a new council may say")
    need(page["practised with"] in PAIRS, f"practised with: {' or '.join(PAIRS)}, the second file's kinds of weak players. With any other choice too few tables are honest")
    need(number(page["p"], 0, 1), "p: how often a weak player sat there, between 0 and 1")
    for x, most in HIGHEST.items():
        need(number(page[f"lab's {x}"], 0, most + 1e-9), f"lab's {x}: a price in big blinds, at most {most:g}")
    f = page["file"]
    need(all(re.fullmatch(r"[\w.-]+", f[k]) for k in ("run", "file")) and f["file"] not in {x["file"] for x in MC.our_files().values()}, "file, run and file: where it lies, one word each, and not a file we have")
    need(re.fullmatch(r"\d+", f["bytes"]) is not None and abs(int(f["bytes"]) / BIG_TREE - 1) < 0.02, "file, bytes: about 16.5 GB, or it isn't our tree with our cards")
    need(re.fullmatch("[0-9a-f]{64}", f["sha256"]) is not None, "file, sha256: the whole one")
    x = page["attackers"]
    need(isinstance(x, dict) and tuple(x) == ATTACKERS and all(re.fullmatch(FIGURE, str(v)) for v in x.values()), f"attackers: what each of {', '.join(ATTACKERS)} wins more, as the training's result says it, like +13.7 ± 1.1")
    return out


def named(chosen: Tuple[str, ...], next_council: str, second: str, whole: str, small: str) -> Dict[str, str]:
    """The councils' whole names. V0 is the frozen page that the exam played, option for option. V2 only stands beside V, in the step ``price``."""
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = dict(x.split("=", 1) for x in json.load(f)["options"].split("&"))
    v2 = {**today, **dict(x.split("=", 1) for x in next_council.split("&"))}
    out = {"V0": today, **({"V2": v2} if "V" in chosen else {}),
           **{n: {**{"T": today, "V": v2}[n], "pays": whole, "second": second, "second-pays": small} for n in chosen}}
    return {n: "&".join(f"{k}={v}" for k, v in x.items()) for n, x in out.items()}


def forms(page: dict, second: str = "{file:%s}" % SECOND) -> Dict[str, str]:
    """The councils of this job. The new ones' prices are the lab's: they stand in until the job has worked out its own on the real files. ``second``: where the second file is."""
    wrong = missing(page)
    if wrong:
        raise SystemExit(f"{PAGE}: " + "; ".join(wrong))
    return named(FORMS[page["form"]], page["next council"], second, page["lab's P"], page["lab's c"])


def lab() -> str:
    page = load(PAGE)
    wrong = missing(page)
    if wrong:
        return "\n".join([f"NOTHING CAN BE MADE YET. {PAGE}:", *(f"- {x}" for x in wrong)])
    return "\n".join([f"{PAGE} is whole. Honest tables: {', '.join(honest(page['practised with']))}.",
                      "The prices below are the lab's. The job works out its own on the full-size files, by today's bot's safety.",
                      *(f"- {n}: {w}" for n, w in forms(page).items())])


def price() -> str:
    x, both = load("steps.json"), len(FORMS.get(load(PAGE)["form"], ())) > 1
    out, minutes, longest = [], x["start"] + A.END, x["start"] + A.END
    for s in x["steps"]:
        m = s["expects"] + (x["both"].get(s["name"], 0) if both else 0)
        minutes, longest = minutes + m, longest + s["limit"]
        out.append(f"{s['name']}: about {m} minutes, at most {s['limit']}, ${m * DOLLARS / 60:.2f}")
    return "\n".join([*out, f"the machine itself: {x['start']} minutes before the first step, {A.END} after the last one, ${(x['start'] + A.END) * DOLLARS / 60:.2f}",
                      f"together about {minutes} minutes and ${minutes * DOLLARS / 60:.2f}, cap ${CAP:.2f}. With every step at its limit {longest} minutes and ${longest * DOLLARS / 60:.2f}"])


# --- the job -----------------------------------------------------------------------------------------------

def steps(page: dict) -> List[dict]:
    """The steps with the forms and the attackers' figures in their commands."""
    put = {"FORMS": [x for n, w in forms(page).items() for x in ("--form", f"{n}={w}")],
           "WON": [x for k, v in page["attackers"].items() for x in ("--won", f"{k}={v.replace(' ', '')}")]}
    out = json.loads(json.dumps(load("steps.json")["steps"]))
    for s in out:
        for r in [*s.get("known", ()), *s["runs"]]:
            r["cmd"] = [y for x in r["cmd"] for y in put.get(x, [x])]
    return out


def agents() -> Dict[str, str]:
    return {f"{n}-file": MC.FILE.removeprefix("blueprint:") % n for n in ("big-tree", "second")}


def rows(councils: Dict[str, str]) -> list:
    """The known reading of these forms: what each played on the same cards has nothing to do with who else was asked."""
    known = load("known.json")["councils"]
    if any(known["forms"].get(n) != unpriced(w) for n, w in councils.items()):
        raise SystemExit("known.json belongs to other words: prepare.py known BIN plays it again")
    return [[y for n in ("plain", *councils) for y in x[n]] for x in known["sessions"]]


def unpriced(words: str) -> str:
    """A form's words without its prices and its file, which the known reading sets itself."""
    x = dict(w.split("=", 1) for w in words.split("&"))
    return "&".join(f"{k}={v}" for k, v in x.items() if "second" not in x or k not in ("pays", "second", "second-pays"))


def config() -> dict:
    """The job's config, made as the one of the job after the third exam."""
    page = load(PAGE)
    councils, played = forms(page), steps(page)
    cfg = _theirs(played, {"councils": {"rows": rows(councils)}})
    return {**cfg, "about": "The council with two files, on the real files (docs/research/runs/council/next_version/council_3/README.md). Written by prepare.py there; never changed once launched."}


def _theirs(played: List[dict], known: dict) -> dict:
    """The shared program reads three pages of this folder; two of them are made here: the second file is lab.json's, and the known reading that of the forms that play."""
    f = load(PAGE)["file"]
    pages = {"known.json": known, "steps.json": {**load("steps.json"), "files": {SECOND: {**f, "bytes": int(f["bytes"] or 0), "cards": "k200"}}}}
    A.load = lambda name, none=None: pages[name]
    return _config(played)


def written(head: dict, sessions: List[dict]) -> str:
    """known.json: a line a session."""
    lines = ",\n".join("  " + json.dumps(x) for x in sessions)
    return json.dumps({"councils": {**head, "sessions": []}}, indent=1).replace('"sessions": []', f'"sessions": [\n{lines}\n  ]') + "\n"


def known(bins: str) -> str:
    """The known reading, played here with two small files by formula, so it needs no strategy file: every form there can be, also those that the lab hasn't chosen."""
    page = load(PAGE)
    councils = named(("T", "V"), page["next council"], "FILE2", "0.1", "0.05")
    cmd = next(k["cmd"] for s in load("steps.json")["steps"] for k in s.get("known", ()))
    fill = {"{kit}/play.py": [os.path.join(HERE, "kit", "play.py")], "{scratch}": [os.environ.get("TMPDIR", "/tmp")], "{threads}": [str(os.cpu_count())], "{program:room}": [os.path.join(bins, "examples", "room")],
            "FORMS": [x for n, w in councils.items() for x in ("--form", f"{n}={w}")], "python3": [sys.executable]}
    got = subprocess.run([y for x in cmd for y in fill.get(x, [x])], capture_output=True, text=True, check=True).stdout
    names, sessions = ["plain", *councils], []
    for x in map(json.loads, got.splitlines()):
        sessions.append({"table": x["table"], **{n: x["bb_per_100"][3 * k:3 * k + 3] for k, n in enumerate(names)}})
    with open(os.path.join(HERE, "known.json"), "w", encoding="utf-8") as f:
        f.write(written({"from": f"a free container ({os.uname().machine}, {os.cpu_count()} cores): two small files by formula, at formula players, the blind kind and single people. By form: chips, the moves priced, the switch priced",
                         "forms": {n: unpriced(w) for n, w in councils.items()}}, sessions))
    return f"{len(sessions)} sessions written. " + ", ".join(f"{b} differs from {a} in {sum(x[a] != x[b] for x in sessions)}" for j, b in enumerate(names) for a in names[:j])


def result(folder: str) -> str:
    folder = os.path.expanduser(folder)
    out = ["# The rented job council-3", ""]
    for s in load("steps.json")["steps"]:
        got = S.read_json(folder, f"{S.PREFIX}{s['name']}.json") or {}
        out += [f"- **{s['name']}:** {A.CALLED.get(got.get('state'), 'not reached yet')}" + (f" after {got['seconds'] / 60:.0f} minutes" if got.get("seconds") else "") + (f". Why: {got['why']}" if got.get("why") else "")]
    got = S.read_json(folder, f"{S.PREFIX}plain-known-councils.json")
    if got:
        other = got.get("different") or []
        out.append("- The known reading: " + (f"{len(got['rows'])} sessions, all the same to the last digit" if got["same"] and not other else
                                              f"**{len(other)} of {len(got['rows'])} sessions came out different** (rows {', '.join(map(str, other))} of known.json, counted from 0)" + (
                                                  ". So many may: everything here is compared inside the job" if got["same"] else ". So nothing of the council's was played")))
    read = module("council_3_read", os.path.join(HERE, "read.py"))
    try:
        more = river.page(folder)       # the two last steps, not the council's
    except Exception as e:      # noqa: BLE001  they never hide the council's answer
        more = f"**THE RIVER'S RESULTS COULDN'T BE READ** ({type(e).__name__}: {e}). Its files are in the bucket."
    return "\n".join([*out, "", read.page(folder, load(PAGE)), "", more])


# The other small steps are the shared ones, on this folder's files.
A.job(HERE)
_config = A.config
A.agents, A.config = agents, config
DOLLARS, CAP = 1.54, float(A.env(os.path.join(HERE, A.EXAMPLE))["BUDGET_USD"])      # an hour with everything, as the third exam's machine cost
sources, stored, settings = A.sources, A.stored, A.settings


if __name__ == "__main__":
    what = {"lab": lab, "price": price, "known": known, "settings": settings, "sources": sources, "files": stored, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
