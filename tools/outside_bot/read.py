"""The reading of our two files against the outside bot, fixed before the run
(``docs/research/runs/outside_bot/full_size/PLAN.md``, "How it is read")::

    python3 -m tools.outside_bot.read --config F DIR        # DIR holds the job's outside-p-*.json

- Every figure is from our side, in bb/100: above 0 is good for us. In the second seating theirs sits
  alone, so our figure there is minus what it wins.
- **Plain**: all-in luck removed. It decides the word. **Luck-corrected** (AIVAT) stands beside it.
- The parts of a match are put together to the figure and the error that one long match would give.
- By position and by street, and one of our files against the other on the same deals: the error is the
  spread between parts.

Standard library only."""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Callable, Dict, List, Optional, Sequence, Tuple

PREFIX = "outside-"
SEATINGS = {"ours-alone": "one of ours among five of theirs", "theirs-alone": "one of theirs among five of ours"}
POSITIONS = ("UTG", "HJ", "CO", "BTN", "SB", "BB")
STREETS = {"preflop": "before the flop", "flop": "on the flop", "turn": "on the turn", "river": "on the river",
           "no-decision": "no decision"}
CLEAR, Z95, CLOSE = 2.5, 1.96, 1.0
TROUBLE = 1e-5          # refused, wrong or illegal answers, as a share of all decisions
Fig = Tuple[float, float]
WORDS = {"ahead": "AHEAD of the outside bot", "level": "LEVEL with the outside bot", "behind": "BEHIND the outside bot",
         "unclear": "UNCLEAR: neither clearly apart nor shown to be close"}


# --- the parts ----------------------------------------------------------------------------------------

def parts(cfg: dict) -> List[dict]:
    """Every part in the order played: the first file's four matches, then the second's."""
    return [{"file": file, "test": t + 1, "seating": s, "seed": test[s], "part": k, "first": k * cfg["part_deals"]}
            for file in cfg["files"] for t, test in enumerate(cfg["tests"]) for s in SEATINGS
            for k in range(cfg["deals"] // cfg["part_deals"])]


def name(p: dict) -> str:
    return f"{PREFIX}p-{p['file']}-{p['test']}-{p['seating']}-{p['part']:03d}.json"


def part(line: dict, seating: str, seed: int, first: int, deals: int) -> None:
    """ValueError unless the program's line is the part that was asked for, with all the reader needs."""
    r = line["report"]
    theirs = [str(s).startswith("outside:") for s in line["strategies"]]
    if (line["seed"], line.get("first_deal", 0), line["deals"], r["deals"]) != (seed, first, deals, deals) \
            or theirs != [seating == "ours-alone", seating != "ours-alone"] \
            or sorted(line["lineup"]) != [0] * 5 + [1] or r["hands"] != 6 * deals:
        raise ValueError("the program played something else than asked")
    for i in (0, 1):
        x = agent(line, i)
        figures = [x["bb_per_100"], x["se"], x["aivat"]["bb_per_100"], x["aivat"]["se"],
                   *(s["bb_per_100"] for s in x["by_seat"])]
        if len(x["by_seat"]) != 6 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in figures) \
                or set(line["by_street"][str(i)]) != set(STREETS):
            raise ValueError("the program's line lacks a figure")
    line["other_seats"][0]["decisions"]


def agent(line: dict, index: int) -> dict:
    return next(x for x in line["report"]["results"] if x["index"] == index)


def troubles(line: dict) -> Dict[str, int]:
    o = line["other_seats"][0]
    return {"refused questions": o["refused"], "bad answers": o["bad_answers"],
            "illegal moves": sum(x["illegal_actions"] for x in line["report"]["results"])}


def trouble(line: dict) -> List[str]:
    return [f"{n} {what}" for what, n in troubles(line).items() if n] + line["other_seats"][0]["examples"][:1] \
        if any(troubles(line).values()) else []


def load(folder: str, cfg: dict) -> Dict[str, dict]:
    out = {}
    for p in parts(cfg):
        path = os.path.join(folder, name(p))
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                line = json.load(f)
            part(line, p["seating"], p["seed"], p["first"], cfg["part_deals"])
            out[name(p)] = line
    return out


# --- figures ------------------------------------------------------------------------------------------

def pool(figs: Sequence[Fig], n: int) -> Fig:
    """Parts of ``n`` deals each, put together: the mean and the error of one match over all the deals."""
    total = n * len(figs)
    mean = sum(m for m, _ in figs) / len(figs)
    squares = sum(se * se * n * (n - 1) + n * (m - mean) ** 2 for m, se in figs)
    return mean, math.sqrt(squares / (total - 1) / total)


def spread(xs: Sequence[float]) -> Optional[Fig]:
    if len(xs) < 2:
        return None
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs))


def average(figs: Sequence[Fig]) -> Fig:
    return sum(m for m, _ in figs) / len(figs), math.sqrt(sum(se * se for _, se in figs)) / len(figs)


def word(tests: Sequence[Sequence[Fig]]) -> str:
    """``tests``: each test's two seatings, from our side."""
    for sign, w in ((1, "ahead"), (-1, "behind")):
        if all(all(sign * m > 0 for m, _ in t) and sign * average(t)[0] >= CLEAR * average(t)[1] for t in tests):
            return w
    m, se = average([average(t) for t in tests])
    return "level" if abs(m) + Z95 * se < CLOSE else "unclear"


def ours(line: dict, seating: str, get: Callable[[dict], float]) -> float:
    """The lone seat's figure from our side."""
    return get(agent(line, 1)) * (1 if seating == "ours-alone" else -1)


def gaps(line: dict, seating: str) -> Dict[str, float]:
    """From the same position, and in hands that ended for a player on the same street: how much more
    ours wins than theirs, in the same match."""
    us, them = (1, 0) if seating == "ours-alone" else (0, 1)
    seats = [{s["position"]: s["bb_per_100"] for s in agent(line, i)["by_seat"]} for i in (us, them)]
    out = {p: seats[0][p] - seats[1][p] for p in POSITIONS}
    for s in STREETS:           # chips a hand at a big blind of 100 are bb/100
        us_, them_ = (line["by_street"][str(i)][s]["chips"] / agent(line, i)["hands"] for i in (us, them))
        out[s] = us_ - them_
    return out


# --- the reading ---------------------------------------------------------------------------------------

def reading(cfg: dict, got: Dict[str, dict]) -> dict:
    n, out = cfg["part_deals"], {"files": {}, "deals": cfg["deals"], "compared": None}
    lone: Dict[Tuple[str, int, str, int], float] = {}
    for file, f in cfg["files"].items():
        mine = [(p, got[name(p)]) for p in parts(cfg) if p["file"] == file and name(p) in got]
        tests, whole = [], True
        for t in range(1, len(cfg["tests"]) + 1):
            row = {}
            for s in SEATINGS:
                lines = [x for p, x in mine if (p["test"], p["seating"]) == (t, s)]
                whole &= len(lines) * n == cfg["deals"]
                sign = 1 if s == "ours-alone" else -1
                row[s] = None if not lines else {
                    "deals": len(lines) * n,
                    "plain": (sign * (x := pool([(agent(y, 1)["bb_per_100"], agent(y, 1)["se"]) for y in lines], n))[0], x[1]),
                    "aivat": (sign * (x := pool([(agent(y, 1)["aivat"]["bb_per_100"], agent(y, 1)["aivat"]["se"])
                                                 for y in lines], n))[0], x[1])}
            tests.append(row)
        for p, x in mine:
            lone[(file, p["test"], p["seating"], p["part"])] = ours(x, p["seating"], lambda a: a["bb_per_100"])
        decisions = sum(x["other_seats"][0]["decisions"] for _, x in mine)
        bad: Dict[str, int] = {}
        for _, x in mine:
            for k, v in troubles(x).items():
                bad[k] = bad.get(k, 0) + v
        ok = sum(bad.values()) <= TROUBLE * decisions
        words = {k: word([[row[s][k] for s in SEATINGS] for row in tests]) if whole and ok else None
                 for k in ("plain", "aivat")}
        # A gap needs both seatings: the same part number of both.
        table = {(p["test"], p["part"], p["seating"]): gaps(x, p["seating"]) for p, x in mine}
        pairs = [(table[(t, k, "ours-alone")], table[(t, k, "theirs-alone")]) for t, k, s in table
                 if s == "ours-alone" and (t, k, "theirs-alone") in table]
        out["files"][file] = {
            "label": f["label"], "tests": tests, "whole": whole, "trouble": bad, "decisions": decisions,
            "too_much_trouble": not ok, "word": words["plain"], "word_luck_corrected": words["aivat"],
            "gaps": {k: spread([(a[k] + b[k]) / 2 for a, b in pairs]) for k in (*POSITIONS, *STREETS)},
            "no_stored_answer": share([x["other_seats"][0]["sources"] for _, x in mine], decisions),
            "off_our_tree": mean([x["off_tree"][0]["off_tree_share"] for _, x in mine])}
    if len(cfg["files"]) == 2:
        a, b = cfg["files"]
        both = [k[1:] for k in lone if k[0] == a and (b, *k[1:]) in lone]
        diff = {k: lone[(a, *k)] - lone[(b, *k)] for k in both}
        out["compared"] = {"files": [a, b], "gap": spread([
            (diff[(t, "ours-alone", k)] + diff[(t, "theirs-alone", k)]) / 2 for t, s, k in both
            if s == "ours-alone" and (t, "theirs-alone", k) in diff])}
    return out


def share(sources: Sequence[Dict[str, int]], decisions: int) -> Optional[float]:
    """How often the outside bot had no stored answer."""
    return sum(v for s in sources for k, v in s.items() if k != "blueprint") / decisions if decisions else None


def mean(xs: Sequence[float]) -> Optional[float]:
    return sum(xs) / len(xs) if xs else None


def text(r: dict) -> str:
    def fig(x: Optional[Fig]) -> str:
        return "      not yet  " if x is None else f"{x[0]:+7.2f} ± {x[1]:.2f}"

    out = ["Our files against the outside bot, bb/100 from our side (above 0 is good for us), ± one standard error",
           "Plain: all-in luck removed; it decides the word. Luck-corrected (AIVAT) stands beside it."]
    for f in r["files"].values():
        out += ["", f["label"], f"  {'':44}{'plain':>14}{'luck-corrected':>18}"]
        for t, row in enumerate(f["tests"], 1):
            for s, called in SEATINGS.items():
                x = row[s]
                note = "" if x is None or x["deals"] == r["deals"] else f"   only {x['deals']:,} deals"
                out.append(f"  test {t}, {called:36}{fig(x and x['plain']):>14}{fig(x and x['aivat']):>18}{note}")
            if all(row.values()):
                out.append(f"  test {t}, the average of the two seatings      " + "".join(
                    f"{fig(average([row[s][k] for s in SEATINGS])):>{w}}" for k, w in (("plain", 14), ("aivat", 18))))
        if all(x for row in f["tests"] for x in row.values()):
            both = {k: average([row[s][k] for row in f["tests"] for s in SEATINGS]) for k in ("plain", "aivat")}
            out.append(f"  {'both tests together':44}{fig(both['plain']):>14}{fig(both['aivat']):>18}")
            m, se = both["plain"]
            out.append(f"  95% range of the plain score: {m - Z95 * se:+.2f} to {m + Z95 * se:+.2f}")
        if not f["whole"]:
            out.append("  THE WORD: NOT FINISHED, so none")
        elif f["too_much_trouble"]:
            out.append("  THE WORD: NOT READ, too many of the outside bot's answers could not be used")
        else:
            out.append(f"  THE WORD: {WORDS[f['word']]}")
            if f["word_luck_corrected"] != f["word"]:
                out.append(f"  The luck-corrected score alone would say: {f['word_luck_corrected']}")
        if any(f["gaps"].values()):
            out.append("  Where: how much more ours wins than theirs in the same match, all matches together, plain")
            rows = [(p, s) for p, s in zip((*POSITIONS,), (*STREETS, None))]
            out.append(f"    {'from this position':32}{'last decision':18}")
            out += [f"    {p:4}{fig(f['gaps'][p]):>16}            " + (f"{STREETS[s]:16}{fig(f['gaps'][s]):>16}" if s else "")
                    for p, s in rows]
            out.append("    The positions average, and the streets add up, to 1.2 times the score.")
        if f["decisions"]:
            out.append(f"  The outside bot decided {f['decisions']:,} times, {100 * f['no_stored_answer']:.1f}% without a stored "
                       f"answer; {', '.join(f'{v} {k}' for k, v in f['trouble'].items())}")
            out.append(f"  Our file could not follow the betting at {100 * f['off_our_tree']:.2f}% of its decisions")
    c = r["compared"]
    if c and c["gap"]:
        a, b = (r["files"][x]["label"] for x in c["files"])
        out += ["", f"On the same deals, {a} minus {b}: {fig(c['gap']).strip()} (an extra, no word belongs to it)"]
    return "\n".join(out + ["", "It is a reading, not a gate: nothing is adopted or refused on it."])


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("dir")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    print(text(reading(cfg, load(a.dir, cfg))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
