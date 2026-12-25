"""The rented job council-3, the council with two files (README.md). **Only a plan so far**, so there are two small steps::

    python3 docs/research/runs/council/next_version/council_3/prepare.py lab      # what the lab has said (lab.json), and what is still missing or doesn't fit
    python3 docs/research/runs/council/next_version/council_3/prepare.py price    # the steps, their minutes and what they should cost

Everything that hangs on the lab stands in ``lab.json`` and nowhere else. ``forms`` gives the councils' whole names once that page is whole, and refuses before. Standard library only."""
import json
import math
import os
import re
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from tools.exam import make_config as MC  # noqa: E402

PAGE = "lab.json"
FIELDS = ("passed", "form", "next council", "practised with", "p", "lab's c", "lab's P", "file", "br6", "dearer")
FILE = ("name", "run", "file", "bytes", "sha256")
# Which players come from the makers of a kind of practice partner (two_files/PLAN.md, "The files and the honest tables"). Nobody ever practised with `gut`.
RELATED = {"formula": "G", "amateur": "R", "learned": "TD", "folk": "TD", "gut": ""}
HONEST = 3                  # so many tables have to be honest, or nobody can say whether the second file is better
BIG_TREE = 16.5e9           # bytes: the same tree and the same cards give the same size
BLINDS = 0.65               # what an attacker may win at most for a blind paid (two_files/PLAN.md)
LOWEST_P = {"S": None, "T": 0.12, "V": 0.19}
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


def br6(page: dict) -> Dict[str, tuple]:
    """BR6's wins, bb/100 with their errors, from five of the second file and from five of ours. Nothing while the page says "later"."""
    x = page["br6"]
    return {k: tuple(map(float, re.fullmatch(FIGURE, x[k]).groups())) for k in ("file2", "big-tree")} if isinstance(x, dict) else {}      # type: ignore[union-attr]


def br6_asks(page: dict) -> float:
    """The lowest price c that covers BR6: what it wins more a hand from five of the second file, two errors on top, divided by 5 x 0.65. 0 without its numbers."""
    got = br6(page)
    if not got:
        return 0.0
    (a, da), (b, db) = got["file2"], got["big-tree"]
    return math.ceil(round((a - b + 2 * math.hypot(da, db)) / 100 / (5 * BLINDS) / 0.005, 9)) * 0.005


def missing(page: dict) -> List[str]:
    """What keeps the page from being whole, in words. Nothing: the job may be made."""
    out = []

    def need(ok: bool, what: str) -> None:
        if not ok:
            out.append(what)

    if set(page) != set(FIELDS) or not isinstance(page["file"], dict) or set(page["file"]) != set(FILE):
        return [f"the page has {', '.join(FIELDS)}, and file has {', '.join(FILE)}"]
    need(page["passed"] == "yes", "passed: the lab's second reading hasn't said yes")
    need(page["form"] in LOWEST_P, "form: S, T or V")
    pairs = [x.partition("=")[::2] for x in page["next council"].split("&")]
    need(all(re.fullmatch(MAY.get(k, "(?!)"), v) for k, v in pairs) and len(dict(pairs)) == len(pairs), "next council: V2's words, and only words that a new council may say")
    with_whom = page["practised with"]
    need(re.fullmatch("[GTDR]+", with_whom) is not None and len(set(with_whom)) == len(with_whom), "practised with: the second file's kinds of weak players, letters out of GTDR")
    if with_whom:
        need(len(honest(with_whom)) >= HONEST, f"practised with: only {' and '.join(honest(with_whom))} would be honest, and {HONEST} tables have to be. The manager decides, this kit doesn't")
    need(number(page["p"], 0, 1), "p: how often a weak player sat there, between 0 and 1")
    need(number(page["lab's c"], 0, 1), "lab's c: a price in big blinds")
    need(page["form"] == "S" or number(page["lab's P"], 0, 1), "lab's P: a price in big blinds")
    f = page["file"]
    need(re.fullmatch(r"[a-z0-9-]+", f["name"]) is not None and f["name"] not in MC.our_files(), "file, name: small letters, digits and dashes, and not a file we have")
    need(all(re.fullmatch(r"[\w./-]+", f[k]) for k in ("run", "file")), "file, run and file: where it lies, one word each")
    need(re.fullmatch(r"\d+", f["bytes"]) is not None and abs(int(f["bytes"]) / BIG_TREE - 1) < 0.02, "file, bytes: about 16.5 GB, or it isn't our tree with our cards")
    need(re.fullmatch("[0-9a-f]{64}", f["sha256"]) is not None, "file, sha256: the whole one")
    x = page["br6"]
    need(x == "later" or isinstance(x, dict) and set(x) == {"file2", "big-tree"} and all(re.fullmatch(FIGURE, str(v)) for v in x.values()),
         'br6: {"file2": "+12.3 ± 0.5", "big-tree": "+1.66 ± 0.44"}, or "later", and then the answer can\'t be an exam')
    x = page["dearer"]
    need(x == "no" or isinstance(x, dict) and set(x) == {"c", "P"} and all(number(str(v), 0, 1) for v in x.values()), 'dearer: no, or one pair {"c": "0.08", "P": "0.25"}')
    return out


def forms(page: dict, second: str = "FILE2") -> Dict[str, str]:
    """The councils' whole names. The new ones' prices are the lowest that they may have: the job works them out on the real files. ``second``: where the second file is."""
    wrong = missing(page)
    if wrong:
        raise SystemExit(f"{PAGE}: " + "; ".join(wrong))
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = dict(x.split("=", 1) for x in json.load(f)["options"].split("&"))
    v2 = {**today, **dict(x.split("=", 1) for x in page["next council"].split("&"))}
    switch = {"second": second, "second-pays": f"{max(br6_asks(page), 0.005):g}"}
    form = page["form"]
    w = {"S": {**{k: v for k, v in v2.items() if k != "pays"}, "moves": "off"}, "T": today, "V": v2}[form]
    if LOWEST_P[form]:
        w = {**w, "pays": f"{LOWEST_P[form]:g}"}
    out = {"V0": today, "V2": v2, "W": {**w, **switch}}
    if page["dearer"] != "no":
        out["W-dearer"] = {**w, **({"pays": page["dearer"]["P"]} if form != "S" else {}), **switch, "second-pays": page["dearer"]["c"]}
    return {n: "&".join(f"{k}={v}" for k, v in x.items()) for n, x in out.items()}


def lab() -> str:
    page = load(PAGE)
    wrong = missing(page)
    if wrong:
        return "\n".join([f"NOTHING CAN BE MADE YET. {PAGE}:", *(f"- {x}" for x in wrong)])
    asks = br6_asks(page)
    return "\n".join([f"{PAGE} is whole. Honest tables: {', '.join(honest(page['practised with']))}.",
                      f"BR6 asks for c = {asks:g} at least." if asks else "BR6 comes later, so the answer can't be an exam yet.",
                      *(f"- {n}: {w}" for n, w in forms(page).items())])


def price() -> str:
    x, page = load("steps.json"), load(PAGE)
    dollars, extra = x["dollars an hour"] / 60, x["dearer"] if page["dearer"] != "no" else 0
    minutes = x["start"] + x["end"] + sum(s["minutes"] for s in x["steps"]) + extra
    longest = x["start"] + x["end"] + sum(s["limit"] for s in x["steps"])
    return "\n".join([*(f"{s['name']}: about {s['minutes']} minutes, at most {s['limit']}, ${s['minutes'] * dollars:.2f}" for s in x["steps"]),
                      f"together about {minutes} minutes and ${minutes * dollars:.2f}, cap ${x['cap']:.2f}. With every step at its limit {longest} minutes and ${longest * dollars:.2f}"])


if __name__ == "__main__":
    what = {"lab": lab, "price": price}
    if len(sys.argv) != 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]]())
