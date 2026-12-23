"""The exam's reader: every rule that decides about a version is here, and nowhere else::

    python3 -m tools.exam.read --config F DIR       # DIR holds the job's exam-*.json

The rules (approved on 23 December 2026, ``engine/crates/exam/README.md``, "The rule"). A version
is adopted if it clearly wins question 1 or question 2 and fails nothing.

1. **Does it beat strong players?** One seat among five copies of each strong file, against today's
   best in the same seat on the same cards. Clearly: 2.5 standard errors in test 1 and 2.5 again in
   test 2, on other seeds. The win must also show against **strangers** (files that sort cards
   differently), both tests together: z at least 2.
2. **Does it beat weaker players?** The same at three kinds of weak tables, new players every session.
3. **Is it hard to beat?** What two attackers (LBR6 fcpa6 and wide-T) win from it, minus what they win from
   one fixed file, on the same deals: under 10 and 20 bb/100 at the bar of the look that stops them.
   For a plain file of an unchanged game also BR6: under 5.

It fails something if the lower 97.5% bound, both tests together, isn't above -2 at every single kind
of weak player and above -0.75 among strong files (-3 and -3 for a searcher), against today's best and
against the fixed file; or if an attacker's bar isn't met.

**The verdicts.** "adopt"; "don't adopt" (it fails something, or it was measured at full size and has
no clear win); "not yet" (something is missing or was measured with too few hands to say, or the exam
itself is at fault: the known reading didn't repeat, a known bad version got through, somebody
played an illegal move).

A test counts as full size when its standard error is no larger than planned (``KINDS``), an attacker when it
has its planned deals (``DEALS``). With fewer, a condition can still fail if even its upper bound is past the limit.

The unit is the session of 300 hands, or the attackers' deal. Standard library only."""
from __future__ import annotations

import argparse
import csv
import glob
import io
import json
import math
import os
import sys
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

WIN, STRANGER, Z95 = 2.5, 2.0, 1.96
KINDS = {"file": {"weak": -2.0, "strong": -0.75, "se": 0.22}, "searcher": {"weak": -3.0, "strong": -3.0, "se": 1.25}}
LIMITS = {"fcpa6": 10.0, "wide-t": 20.0}
BR6 = 5.0
# The attackers' looks: a share of the deals, and the z of "under the limit" that ends the reading there.
LOOKS = ((0.03, 3.62), (0.10, 3.19), (0.25, 2.80), (0.50, 2.48), (1.00, 2.06))
DEALS = {"fcpa6": 100000, "wide-t": 22000}      # the attackers' planned deals
RECORD = 0.25       # an attacker that stopped earlier still plays this share, for the record
RANGES = {"tuning": (1316601, 1316700), "judging": (1316701, 1316800), "sealed": (1316801, 1316900)}
PREFIX = "exam-"
WEAK = ("formula", "amateur", "learned")
CHECKS = ("strong", "strangers", "weak", "fcpa6", "wide-t", "br6")      # what can catch a bad version


class Fig(NamedTuple):
    """bb/100 and its standard error."""
    mean: float
    se: float

    @property
    def z(self) -> float:
        return self.mean / self.se if self.se > 0 else 0.0 if self.mean == 0 else math.copysign(math.inf, self.mean)

    @property
    def low(self) -> float:
        return self.mean - Z95 * self.se

    @property
    def high(self) -> float:
        return self.mean + Z95 * self.se


def figure(n: int, total: float, squares: float) -> Fig:
    if n < 2:
        return Fig(total / max(n, 1), math.inf)
    mean = total / n
    return Fig(mean, math.sqrt(max(squares - n * mean * mean, 0.0) / (n - 1) / n))


def average(figs: Sequence[Fig]) -> Fig:
    """The average of independent figures, each table counting the same."""
    return Fig(sum(f.mean for f in figs) / len(figs), math.sqrt(sum(f.se ** 2 for f in figs)) / len(figs))


def minus(line: dict, a: str, b: str) -> Fig:
    """Agent a minus agent b in one played table (a line of ``exam play``, with the arms' names)."""
    names, n = line["names"], line["sessions"]
    if a == b:
        return Fig(0.0, 0.0)
    i, j = names.index(a), names.index(b)
    got = next(m["sums"] for m in line["minus"] if (m["a"], m["b"]) == (min(i, j), max(i, j)))
    f = figure(n, *got)
    return f if i < j else Fig(-f.mean, f.se)


# --- what was measured ---------------------------------------------------------------------------

def play_name(group: str, test: int, table: str) -> str:
    return f"{PREFIX}play-{group}-{test}-{table}.json"


def attack_name(setting: str, agent: str, look: int, known: bool = False) -> str:
    return f"{PREFIX}{'known' if known else 'attack'}-{setting}-{agent}-{look}.json"


def br6_name(agent: str) -> str:
    return f"{PREFIX}br6-{agent}.json"


def load(folder: str) -> Dict[str, dict]:
    """Every result file of the job, by its name."""
    out = {}
    for p in glob.glob(os.path.join(folder, PREFIX + "*.json")):
        with open(p, encoding="utf-8") as f:
            out[os.path.basename(p)] = json.load(f)
    return out


def excess(cfg: dict, got: Dict[str, dict], setting: str, agent: str, fixed: str, looks: int,
           known: bool = False) -> Optional[Fig]:
    """What an attacker wins from ``agent`` minus from ``fixed``, deal by deal, over the first looks."""
    xs: List[float] = []
    for k in range(looks):
        a, b = (got.get(attack_name(setting, who, k, known)) for who in (agent, fixed))
        if a is None or b is None or len(a["deals"]) != len(b["deals"]):
            return None
        xs += [x - y for x, y in zip(a["deals"], b["deals"])]
    return figure(len(xs), sum(xs), sum(x * x for x in xs))


def stopped(figs: Sequence[Fig], limit: float) -> Tuple[str, Optional[dict]]:
    """The attackers' early stop: ``figs`` is the reading at each look so far. The first bar passed
    decides (holds or fails); at the last look it is decided either way; before that it is open."""
    for f, (share, bar) in zip(figs, LOOKS):
        z = Fig(limit - f.mean, f.se).z
        if abs(z) >= bar or share == LOOKS[-1][0]:
            return "holds" if z >= bar else "fails", {"look": share, "figure": f, "z": z, "bar": bar}
    return "open", None


def attack(cfg: dict, got: Dict[str, dict], setting: str, agent: str, fixed: str) -> dict:
    """An attacker's reading: where it stopped, what that decided, and the figure for the record."""
    limit, figs = LIMITS[setting], []
    if agent == fixed:
        nothing = Fig(0.0, 0.0)
        return {"limit": limit, "state": "holds", "stop": {"look": 0.0, "figure": nothing, "z": math.inf, "bar": 0.0},
                "record": nothing, "looks": 0, "done": True}
    for k in range(len(LOOKS)):
        f = excess(cfg, got, setting, agent, fixed, k + 1)
        if f is None:
            break
        figs.append(f)
    state, stop = stopped(figs, limit)
    done = len(figs) == len(LOOKS) or (state != "open" and LOOKS[len(figs) - 1][0] >= RECORD)
    if state == "fails" and stop["z"] > -stop["bar"] and cfg["attack"][setting] < DEALS[setting]:
        state = "open"          # not shown to be under the limit, with too few deals to show it
    return {"limit": limit, "state": state, "stop": stop, "record": figs[-1] if figs else None, "looks": len(figs), "done": done}


def row_config(cfg: dict, name: str) -> dict:
    """A version's row with the exam's defaults filled in."""
    return {**{"kind": "file", "best": cfg["best"], "fixed": cfg["fixed"], "pool": cfg["pool"], "weak": list(WEAK),
               "bad": None, "group": name}, **cfg["rows"][name], "name": name}


def measured(cfg: dict, got: Dict[str, dict], name: str) -> dict:
    """Every figure of a version that is there."""
    r = row_config(cfg, name)
    out: dict = {"tables": {}, "attacks": {}, "br6": None, "illegal": 0, "missing": []}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"])):
        for t in tables:
            cell = {}
            for test in (1, 2):
                line = got.get(play_name(r["group"], test, t))
                if line is None or r["agent"] not in line["names"]:
                    out["missing"].append(f"{t}, test {test}")
                    continue
                cell[test] = {who: minus(line, r["agent"], r[who]) for who in ("best", "fixed")}
                cell[test]["hands"] = line["sessions"] * line["hands"]
                out["illegal"] += sum(line["illegal"])
            out["tables"][t] = {"part": part, "stranger": t in cfg["strangers"], "tests": cell}
    for s in LIMITS:
        if r["attack"] is True:
            out["attacks"][s] = attack(cfg, got, s, r["agent"], r["fixed"])
    if r["br6"] is True:
        a, b = got.get(br6_name(r["agent"])), got.get(br6_name(r["fixed"]))
        if r["agent"] == r["fixed"]:
            out["br6"] = Fig(0.0, 0.0)
        elif a and b:
            out["br6"] = Fig(a["value"] - b["value"], math.hypot(a["se"], b["se"]))
    return out


# --- the rule --------------------------------------------------------------------------------------

def pooled(m: dict, part: str, who: str, tests: Sequence[int], strangers: Optional[bool] = None) -> Optional[Fig]:
    """The average over a part's tables; None if one is missing. ``strangers``: only them, or only the others."""
    tables = [t for t in m["tables"].values() if t["part"] == part and strangers in (None, t["stranger"])]
    if not tables or any(k not in t["tests"] for t in tables for k in tests):
        return None
    return average([average([t["tests"][k][who] for k in tests]) for t in tables])


def no_loss(f: Optional[Fig], limit: float, full: bool) -> str:
    if f is None:
        return "open"
    if f.low > limit:
        return "holds"
    return "fails" if full or f.high < limit else "open"


def judge(r: dict, m: dict) -> dict:
    """The rule for one version: every condition with its state (holds, fails or open), and the verdict."""
    limits, conds = KINDS[r["kind"]], []

    def cond(check: str, text: str, state: str, fig: Optional[Fig] = None, bar: Optional[float] = None) -> str:
        conds.append({"check": check, "text": text, "state": state, "figure": fig, "bar": bar})
        return state

    # The two questions it can win. The tables of a question are full size when both tests are.
    full, won = {}, {}
    for part in ("strong", "weak"):
        tests = [pooled(m, part, "best", [k]) for k in (1, 2)]
        there = all(f is not None for f in tests)
        full[part] = there and all(f.se <= limits["se"] for f in tests)
        if there and all(f.z >= WIN for f in tests):
            won[part] = "holds"
        else:
            sat = any(t["part"] == part for t in m["tables"].values())
            won[part] = "fails" if full[part] or not sat else "open"        # nobody wins what they don't sit
    s = pooled(m, "strong", "best", (1, 2), strangers=True)
    kin = pooled(m, "strong", "best", (1, 2), strangers=False)
    if s is not None and s.z >= STRANGER:
        strange = "holds"
    elif s is not None and (full["strong"] or (kin and Fig(kin.mean - s.mean, math.hypot(kin.se, s.se)).z >= WIN)):
        strange = "fails"       # measured well enough, or clearly less than it wins from its own kind
    else:
        strange = "open"
    first = "fails" if "fails" in (won["strong"], strange) else "open" if "open" in (won["strong"], strange) else "holds"

    # What it may not fail.
    others = ("best", "fixed") if r["best"] != r["fixed"] else ("best",)
    called = {"best": "today's best", "fixed": "the fixed file"}
    for who in others:
        for t, cell in m["tables"].items():
            if cell["part"] == "weak":
                f = average([cell["tests"][k][who] for k in (1, 2)]) if len(cell["tests"]) == 2 else None
                cond("weak", f"{t} against {called[who]}", no_loss(f, limits["weak"], full["weak"]), f, limits["weak"])
        if r["pool"]:
            f = pooled(m, "strong", who, (1, 2))
            cond("strong", f"strong files against {called[who]}", no_loss(f, limits["strong"], full["strong"]), f, limits["strong"])
    for name, limit in LIMITS.items():
        if r["attack"] is True:
            a = m["attacks"][name]
            cond(name, f"attacker {name}", a["state"], a["stop"] and a["stop"]["figure"], limit)
        elif not r["bad"]:
            cond(name, f"attacker {name} can't read it: {r['attack']}", "open")
    if r["br6"] is True:
        f = m["br6"]
        cond("br6", "attacker BR6", "open" if f is None else "holds" if f.mean < BR6 else "fails", f, BR6)

    states = [c["state"] for c in conds]
    if "fails" in states:
        verdict = "don't adopt"
    elif "holds" in (first, won["weak"]):
        verdict = "not yet" if "open" in states else "adopt"
    else:
        verdict = "not yet" if "open" in (first, won["weak"]) else "don't adopt"
    reasons = [c["text"] + ": " + ("over the limit" if c["check"] in (*LIMITS, "br6") else "not shown to be above the limit")
               for c in conds if c["state"] == "fails"]
    reasons += [c["text"] + ("" if "can't read" in c["text"] else ": not enough yet") for c in conds if c["state"] == "open"]
    if "holds" not in (first, won["weak"]):
        reasons.append("no clear win: " + "; ".join((
            {"fails": "it beats its own kind but not strangers" if won["strong"] == "holds" else "not among strong files",
             "open": "strong files not settled"}[first],
            {"fails": "not at the weak tables", "open": "weak tables not settled"}[won["weak"]])))
    return {"verdict": verdict, "reasons": reasons, "conditions": conds, "fails": states.count("fails"), "won": {"strong": first, "weak": won["weak"]},
            "kin": won["strong"], "own": kin, "strangers": strange, "strangers figure": s, "full": full}


def played(r: dict, m: dict) -> bool:
    """Whether a version has sat everything its row asks for."""
    return not (m["missing"] or any(not a["done"] for a in m["attacks"].values()) or (r["br6"] is True and m["br6"] is None))


def caught(r: dict, m: dict, j: dict) -> bool:
    """Whether a known bad version was refused for the reason it is known for."""
    if r["bad"] == "strangers":     # it does win from its own kind, and that isn't taken for strength
        return j["verdict"] != "adopt" and j["own"] is not None and j["own"].z >= WIN and j["strangers"] == "fails"
    return j["verdict"] == "don't adopt" and any(c["check"] == r["bad"] and c["state"] == "fails" for c in j["conditions"])


def known_reading(cfg: dict, got: Dict[str, dict]) -> Optional[dict]:
    """The first row: a reading made before, again on the same seeds. It must come out the same to the
    last digit written down."""
    k = cfg["known"]
    f = excess(cfg, got, k["setting"], k["agent"], k["fixed"], 1, known=True)
    if f is None:
        return None
    digits = len(k["mean"].partition(".")[2])
    now = [f"{f.mean:+.{digits}f}".replace("-0." + "0" * digits, "+0." + "0" * digits), f"{f.se:.{digits}f}"]
    return {"figure": f, "now": now, "then": [k["mean"], k["se"]], "same": now == [k["mean"], k["se"]]}


def reading(cfg: dict, got: Dict[str, dict]) -> dict:
    """The whole exam: each version's figures and verdict, and whether the exam itself is sound."""
    rows, faults = {}, []
    known = known_reading(cfg, got)
    if known is None:
        faults.append("the known reading hasn't been played")
    elif not known["same"]:
        faults.append(f"the known reading didn't repeat: {' ± '.join(known['now'])}, written down {' ± '.join(known['then'])}")
    for name in cfg["rows"]:
        r = row_config(cfg, name)
        m = measured(cfg, got, name)
        rows[name] = {"config": r, "measured": m, "judged": judge(r, m)}
        if m["illegal"]:
            faults.append(f"{name}: {m['illegal']} illegal moves at its tables")
        if r["bad"]:
            rows[name]["caught"] = caught(r, m, rows[name]["judged"])
            if not rows[name]["caught"]:
                faults.append(f"the known bad version {name} " + (f"was not caught by {r['bad']}" if played(r, m) else "hasn't been played"))
    if not any(row["config"]["bad"] for row in rows.values()):
        faults.append("no known bad version was played")
    for row in rows.values():       # an unsound exam adopts nobody and refuses nobody
        j = row["judged"]
        row["verdict"] = j["verdict"] if row["config"]["bad"] or not faults else "not yet"
        row["reasons"] = j["reasons"] if row["config"]["bad"] else ["the exam: " + x for x in faults] + j["reasons"]
    where = next(k for k, (a, b) in RANGES.items() if a <= cfg["seeds"]["test"][0] <= b)
    return {"name": cfg["name"], "range": where, "rows": rows, "faults": faults, "known": known, "seeds": cfg["seeds"]}


# --- the page and the ledger ---------------------------------------------------------------------

ASKED = {"holds": "yes", "fails": "no", "open": "not settled"}
CALLED = {"holds": "holds", "fails": "**fails**", "open": "not settled"}


def show(f: Optional[Fig], digits: int = 2) -> str:
    return "" if f is None else f"{f.mean:+.{digits}f} ± {f.se:.{digits}f}"


def flag(f: Optional[Fig]) -> str:
    return "" if f is None else "**behind**" if f.z < -2 else "ahead" if f.z > 2 else ""


def tables_of(m: dict, part: str, title: str, more: Sequence[Tuple[str, Optional[bool]]]) -> List[str]:
    """A question's table: every opponent by itself, then the averages (each opponent counts the same)."""
    out = [f"| {title} | Hands | Test 1 | Test 2 | Both | Over the fixed file, both | |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, t in m["tables"].items():
        if t["part"] != part:
            continue
        x = t["tests"]
        both, fixed = (average([x[k][w] for k in (1, 2)]) if len(x) == 2 else None for w in ("best", "fixed"))
        hands = sum(c["hands"] for c in x.values())
        out.append(f"| {name}{' (stranger)' if t['stranger'] else ''} | {hands:,} | {show(x[1]['best'] if 1 in x else None)} | "
                   f"{show(x[2]['best'] if 2 in x else None)} | {show(both)} | {show(fixed)} | {flag(both)} |")
    for title, strangers in more:
        f = [pooled(m, part, "best", t, strangers) for t in ((1,), (2,), (1, 2))]
        if any(f):
            out.append(f"| **{title}** | | {' | '.join(show(x) for x in f)} | {show(pooled(m, part, 'fixed', (1, 2), strangers))} | |")
    return out


def card(got: dict, name: str) -> str:
    """One version's page."""
    row = got["rows"][name]
    r, m, j = row["config"], row["measured"], row["judged"]
    out = [f"# {name}: {row['verdict']}", ""]
    if r["bad"]:
        out += [f"A known bad version. It must be refused by: {r['bad']}. "
                f"{'It was.' if row['caught'] else '**It was not, or not yet: this exam can not be trusted.**'}", ""]
    out += ["Why:", ""] + [f"- {x}" for x in row["reasons"] or ["a clear win, and it fails nothing"]]
    out += ["", f"Fails: {j['fails'] or 'nothing'}. bb/100 over today's best ({r['best']}) in the same seat on the same cards, "
            "one standard error after the ±. The fixed file is " + r["fixed"] + ".", ""]
    if r["pool"]:
        out += [f"## 1. Does it beat strong players? {ASKED[j['won']['strong']]}", ""]
        out += tables_of(m, "strong", "Five copies of", (("All strong files", None), ("Strangers only", True)))
        out += ["", f"A clear win is z {WIN} in each test: {ASKED[j['kin']]}. Also against strangers, z {STRANGER:.0f} over both: "
                f"{ASKED[j['strangers']]}.", ""]
    if r["weak"]:
        out += [f"## 2. Does it beat weaker players? {ASKED[j['won']['weak']]}", ""]
        out += tables_of(m, "weak", "New players every session", (("All weak tables", None),))
        out.append("")
    out += ["## 3. Does it fail anything?", "", "| Check | Figure | Bar | |", "| --- | --- | --- | --- |"]
    for c in j["conditions"]:
        under = c["check"] in (*LIMITS, "br6")
        bar = "" if c["bar"] is None else f"{'under' if under else 'lower bound above'} {c['bar']:g}"
        out.append(f"| {c['text']} | {show(c['figure'])} | {bar} | {CALLED[c['state']]} |")
    for s, a in m["attacks"].items():
        if a["stop"] and a["looks"]:
            out += ["", f"{s}: decided at {100 * a['stop']['look']:.0f}% of its deals (z {a['stop']['z']:.2f}, bar {a['stop']['bar']}). "
                    f"For the record, at {100 * LOOKS[a['looks'] - 1][0]:.0f}%: {show(a['record'])}."]
    if m["missing"]:
        out += ["", "Not played: " + "; ".join(m["missing"]) + "."]
    return "\n".join(out) + "\n"


def page(got: dict) -> str:
    """The scorecards, the versions first, after a few lines on the exam itself."""
    k = got["known"]
    out = [f"# The exam: {got['name']}", ""]
    if got["range"] == "tuning":
        out += ["**Practice, on tuning seeds. It decides nothing.**", ""]
    out += ["| Version | Verdict | Fails | Strong players | Weaker players |", "| --- | --- | --- | --- | --- |"]
    for name, row in got["rows"].items():
        j = row["judged"]
        won = [ASKED[j["won"][k]] if row["config"][t] else "not asked" for k, t in (("strong", "pool"), ("weak", "weak"))]
        out.append(f"| {name}{' (known bad)' if row['config']['bad'] else ''} | {row['verdict']} | {j['fails'] or 'nothing'} | "
                   f"{won[0]} | {won[1]} |")
    out += ["", "**The exam itself.** " + ("It is sound." if not got["faults"] else "It can't be trusted yet: " + "; ".join(got["faults"]) + ".")]
    if k:
        out += ["", f"The known reading: {' ± '.join(k['now'])}, written down {' ± '.join(k['then'])}: {'the same' if k['same'] else '**not the same**'}."]
    s = got["seeds"]
    out += ["", f"Seeds ({got['range']}): tests {s['test'][0]} and {s['test'][1]}, attackers {s['attack']}.", ""]
    order = sorted(got["rows"], key=lambda n: bool(got["rows"][n]["config"]["bad"]))
    return "\n".join(out) + "\n" + "\n".join(card(got, n) for n in order)


LEDGER = ("exam", "seeds", "version", "verdict", "fails", "strong", "strong_se", "strangers", "strangers_se", "weak", "weak_se",
          "worst_weak_table", "worst_weak", "fcpa6", "fcpa6_se", "wide_t", "wide_t_se", "br6", "sound", "why")


def ledger(got: dict) -> str:
    """One line for each version (known bad ones aren't versions), under a header."""
    def two(f: Optional[Fig]) -> List[str]:
        return ["", ""] if f is None else [f"{f.mean:.2f}", f"{f.se:.2f}"]

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(LEDGER)
    for name, row in got["rows"].items():
        m, j = row["measured"], row["judged"]
        if row["config"]["bad"]:
            continue
        weak = {t: average([c["tests"][k]["best"] for k in (1, 2)]) for t, c in m["tables"].items()
                if c["part"] == "weak" and len(c["tests"]) == 2}
        worst = min(weak, key=lambda t: weak[t].mean, default=None)
        a = [m["attacks"].get(x, {}).get("record") for x in LIMITS]
        w.writerow([got["name"], got["range"], name, row["verdict"], j["fails"], *two(pooled(m, "strong", "best", (1, 2))),
                    *two(j["strangers figure"]), *two(pooled(m, "weak", "best", (1, 2))), worst or "",
                    f"{weak[worst].mean:.2f}" if worst else "", *two(a[0]), *two(a[1]), two(m["br6"])[0],
                    "no" if got["faults"] else "yes", "; ".join(row["reasons"])])
    return buf.getvalue()


def plain(x):
    """The reading as JSON can hold it."""
    if isinstance(x, Fig):
        return {"mean": x.mean, "se": x.se if math.isfinite(x.se) else None}
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return None if isinstance(x, float) and not math.isfinite(x) else x


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.exam.read")
    p.add_argument("--config", required=True)
    p.add_argument("--ledger", help="add each version's line to this file (docs/research/exam_ledger.csv)")
    p.add_argument("dir")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    got = reading(cfg, load(os.path.expanduser(a.dir)))
    if a.ledger:
        lines = ledger(got).splitlines(keepends=True)
        new = not os.path.exists(a.ledger)
        with open(a.ledger, "a", encoding="utf-8") as f:
            f.writelines(lines if new else lines[1:])
    print(page(got))
    return 0


if __name__ == "__main__":
    sys.exit(main())
