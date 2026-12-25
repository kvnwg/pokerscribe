"""The rented job council-3, the council with two files (README.md). **Only a plan so far**, so there are two small steps::

    python3 docs/research/runs/council/next_version/council_3/prepare.py lab      # what the lab has said (lab.json), and what is still missing or doesn't fit
    python3 docs/research/runs/council/next_version/council_3/prepare.py price    # the steps, their minutes and what they should cost

Everything that hangs on the lab stands in ``lab.json`` and nowhere else. ``forms`` gives the councils' whole names once that page is whole, and refuses before. Standard library only."""
import json
import math
import os
import re
import sys
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from tools.exam import make_config as MC  # noqa: E402

PAGE = "lab.json"
FIELDS = ("passed", "form", "next council", "practised with", "p", "lab's c", "lab's P", "file", "attackers")
FILE = ("name", "run", "file", "bytes", "sha256")
# Which players come from the makers of a kind of practice partner (two_files/PLAN.md, "The files and the honest tables"). Nobody ever practised with `gut`.
RELATED = {"formula": "G", "amateur": "R", "learned": "TD", "folk": "TD", "gut": ""}
PAIRS = ("GR", "TD")        # whom the second file may practise with: three tables stay honest. Never all four (the manager, 25 December 2026)
BIG_TREE = 16.5e9           # bytes: the same tree and the same cards give the same size
BLINDS = 5 * 0.65           # what an attacker may win at most from five councils for a blind paid to each (two_files/PLAN.md)
ATTACKERS = ("fcpa6", "off6", "trap6")
BR6_OURS = (1.66, 0.44)     # what BR6 wins from five big-tree, bb/100 (exam/after/RESULTS.md)
HIGHEST = 0.15              # above this price for the second file nothing is played
LOWEST_P = {"T": 0.12, "V": 0.20}         # the lab's floors; the job works out both prices anew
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


def least(more: Tuple[float, float], booked: float = 0.0) -> float:
    """The lowest price c that covers one attacker (README.md, "How the prices are made"). ``more``: what it wins more from five of the second file than from five of ours, bb/100 with
    its error. ``booked``: what it is booked more a hand, big blinds. Rounded up to the next 0.005."""
    c = (more[0] + 2 * more[1]) / 100 / BLINDS + max(booked, 0.0) / 5
    return max(math.ceil(round(c / 0.005, 9)), 1) * 0.005


def br6_more(wins: Tuple[float, float]) -> Tuple[float, float]:
    """BR6's win from five of the second file, less its win from five of ours."""
    return wins[0] - BR6_OURS[0], math.hypot(wins[1], BR6_OURS[1])


def floor(page: dict) -> float:
    """What the three attackers ask for before BR6 and the bookings are known. The job's own c is never below it."""
    return max(least(figure(page["attackers"][a])) for a in ATTACKERS)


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
    need(number(page["lab's c"], 0, 1), "lab's c: a price in big blinds")
    need(number(page["lab's P"], 0, 1), "lab's P: a price in big blinds")
    f = page["file"]
    need(re.fullmatch(r"[a-z0-9-]+", f["name"]) is not None and f["name"] not in MC.our_files(), "file, name: small letters, digits and dashes, and not a file we have")
    need(all(re.fullmatch(r"[\w./-]+", f[k]) for k in ("run", "file")), "file, run and file: where it lies, one word each")
    need(re.fullmatch(r"\d+", f["bytes"]) is not None and abs(int(f["bytes"]) / BIG_TREE - 1) < 0.02, "file, bytes: about 16.5 GB, or it isn't our tree with our cards")
    need(re.fullmatch("[0-9a-f]{64}", f["sha256"]) is not None, "file, sha256: the whole one")
    x = page["attackers"]
    need(isinstance(x, dict) and tuple(x) == ATTACKERS and all(re.fullmatch(FIGURE, str(v)) for v in x.values()), f"attackers: what each of {', '.join(ATTACKERS)} wins more, as the training's result says it, like +13.7 ± 1.1")
    return out


def forms(page: dict, second: str = "FILE2") -> Dict[str, str]:
    """The councils' whole names. The new ones' prices are the lowest that they may have: the job works them out on the real files. V2 only plays beside V, in the step
    ``price``. ``second``: where the second file is."""
    wrong = missing(page)
    if wrong:
        raise SystemExit(f"{PAGE}: " + "; ".join(wrong))
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        today = dict(x.split("=", 1) for x in json.load(f)["options"].split("&"))
    v2 = {**today, **dict(x.split("=", 1) for x in page["next council"].split("&"))}
    base, asks = {"T": today, "V": v2}, floor(page)
    chosen = FORMS[page["form"]]
    out = {"V0": today, **({"V2": v2} if "V" in chosen else {}),
           **{n: {**base[n], "pays": f"{LOWEST_P[n]:g}", "second": second, "second-pays": f"{asks:g}"} for n in chosen}}
    return {n: "&".join(f"{k}={v}" for k, v in x.items()) for n, x in out.items()}


def lab() -> str:
    page = load(PAGE)
    wrong = missing(page)
    if wrong:
        return "\n".join([f"NOTHING CAN BE MADE YET. {PAGE}:", *(f"- {x}" for x in wrong)])
    c = floor(page)
    return "\n".join([f"{PAGE} is whole. Honest tables: {', '.join(honest(page['practised with']))}.",
                      f"The three attackers ask for c = {c:g} at least. BR6 and the bookings come in the job." + ("" if c <= HIGHEST else f" **That is above {HIGHEST:g}, so there is nothing to play.**"),
                      *(f"- {n}: {w}" for n, w in forms(page).items())])


def price() -> str:
    x, page = load("steps.json"), load(PAGE)
    dollars, both = x["dollars an hour"] / 60, x["both forms"] if len(FORMS.get(page["form"], ())) > 1 else 0
    minutes = x["start"] + x["end"] + sum(s["minutes"] for s in x["steps"]) + both
    longest = x["start"] + x["end"] + sum(s["limit"] for s in x["steps"])
    return "\n".join([*(f"{s['name']}: about {s['minutes']} minutes, at most {s['limit']}, ${s['minutes'] * dollars:.2f}" for s in x["steps"]),
                      f"together about {minutes} minutes and ${minutes * dollars:.2f}, cap ${x['cap']:.2f}. With every step at its limit {longest} minutes and ${longest * dollars:.2f}"])


if __name__ == "__main__":
    what = {"lab": lab, "price": price}
    if len(sys.argv) != 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]]())
