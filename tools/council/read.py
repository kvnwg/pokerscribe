"""The reading of the council at full size, fixed before the run (``PLAN.md``, "The reading")::

    python3 -m tools.council.read --config F DIR        # DIR holds the job's council-t-*.json

How a figure is made. Each table is played in two halves on different seeds, each half in blocks,
each block a process of the audit's program with its own seed.

- **Played**: the version's result minus the file's on the same deals. The program gives each
  block's error with the session as the unit; blocks are independent, so they are pooled by hands.
- **Priced**: every changed move priced against the true players. The program prints its error by
  hand only. A session's hands hang together, so the error here is the spread between blocks
  (whole groups of sessions), or the program's own if that is larger.
- The two versions meet the same deals, so their difference is taken block by block.

Standard library only."""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys
from typing import Dict, List, Optional, Sequence, Tuple

GROUPS = ("weak", "strong", "change")
SINGLES = ("doubles-small", "doubles-big")      # the tables of single real people
VERSIONS = ("council", "plain")
CALLED = {"council": "the council", "plain": "without memory and gate"}
Z_LOST, PRICED_ABOVE, LOWER_ABOVE, Z95, MIN_HANDS, Z_AGREE = -2.0, 4.0, -3.0, 1.96, 20000, 2.5
Fig = Tuple[float, float]


def block(lines: List[dict], arm: str) -> dict:
    """One version's figures of one process; ValueError if any is missing or not a number."""
    mine = [x for x in lines if x.get("council") == arm]
    main = [x for x in mine if "gain" in x]
    ses = [x for x in mine if "sessions" in x]
    if len(main) != 1 or len(ses) != 1:
        raise ValueError(f"{arm}: the program's lines are not there")
    m, s = main[0], ses[0]
    out = {"hands": m["hands"], "file": m["file"], "priced": m["priced"], "played": s["by session"],
           "sessions": s["sessions"], "changed": m["moves changed"]}
    if s["bait"]:
        parts = {x["part"]: x["by session"] for x in mine if "part" in x}
        out["before"], out["after"] = parts["before the change"], parts["after the change"]
    for k, v in out.items():
        if not all(math.isfinite(x) for x in (v if isinstance(v, list) else [v])):
            raise ValueError(f"{arm}: {k} is not a number (too few sessions?)")
    return out


def pooled(bs: Sequence[dict], key: str) -> Fig:
    n = sum(b["hands"] for b in bs)
    return (sum(b["hands"] * b[key][0] for b in bs) / n,
            math.sqrt(sum((b["hands"] * b[key][1]) ** 2 for b in bs)) / n)


def spread(ns: Sequence[int], xs: Sequence[float]) -> Fig:
    """The mean by hands, with the blocks as the unit."""
    n, k = sum(ns), len(xs)
    mean = sum(a * x for a, x in zip(ns, xs)) / n
    if k < 2:
        return mean, math.inf
    return mean, math.sqrt(sum((a * (x - mean)) ** 2 for a, x in zip(ns, xs)) * k / (k - 1)) / n


def z(f: Fig) -> float:
    return 0.0 if f[0] == 0 else f[0] / f[1] if f[1] > 0 else math.copysign(math.inf, f[0])


def figures(bs: Sequence[dict], priced: bool) -> dict:
    out = {"hands": sum(b["hands"] for b in bs), "sessions": sum(b["sessions"] for b in bs),
           "file": pooled(bs, "file"), "played": pooled(bs, "played"),
           "changed": sum(b["hands"] * b["changed"] for b in bs) / sum(b["hands"] for b in bs)}
    if priced:
        by_block = spread([b["hands"] for b in bs], [b["priced"][0] for b in bs])
        out["priced"] = (by_block[0], max(by_block[1], pooled(bs, "priced")[1]))
    for k in ("before", "after"):
        if k in bs[0]:
            out[k] = pooled(bs, k)
    return out


def load_results(folder: str) -> Dict[Tuple[int, str], dict]:
    out = {}
    for p in glob.glob(os.path.join(folder, "council-t-*.json")):
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
        out[(r["half"], r["table"])] = r
    return out


def any_result(folder: str, table: str) -> bool:
    return any(k[1].startswith(table) for k in load_results(folder))


def table_reading(t: dict, halves: Dict[int, dict]) -> dict:
    """Every figure of a table that is there: whole, and by half."""
    out = {"group": t["group"], "priced?": t["priced"], "halves": sorted(halves)}
    blocks = {}
    for v in VERSIONS:
        if t[v]:
            blocks[v] = {h: [block(b["lines"], t[v]) for b in r["blocks"]] for h, r in halves.items()}
            out[v] = figures([b for h in sorted(halves) for b in blocks[v][h]], t["priced"])
            out[v]["by half"] = {h: figures(blocks[v][h], t["priced"]) for h in sorted(halves)}
    if t["plain"]:
        # council minus the other, on the same deals; priced where the table is, else played
        key = "priced" if t["priced"] else "played"

        def diff(hs):
            a, b = ([x for h in hs for x in blocks[v][h]] for v in VERSIONS)
            return spread([x["hands"] for x in a], [x[key][0] - y[key][0] for x, y in zip(a, b)])
        out["ahead"] = {"by": key, "all": diff(sorted(halves)),
                        "by half": {h: diff([h]) for h in sorted(halves)}}
    return out


def lost(f: dict) -> bool:
    return any(z(f[k]) < Z_LOST for k in ("played", "priced") if k in f)


def agree(f: dict, key: str) -> bool:
    a, b = (f["by half"][h][key] for h in (1, 2))
    return abs(a[0] - b[0]) <= Z_AGREE * math.hypot(a[1], b[1]) or a[0] == b[0]


def judge(tables: Dict[str, dict], v: str) -> dict:
    """The conditions for one version, on both halves together."""
    fails, twice, apart = [], [], []
    for name, t in tables.items():
        if v not in t:
            continue
        f = t[v]
        apart += [f"{name} ({k})" for k in ("played", "priced") if k in f and not agree(f, k)]
        if t["group"] == "weak":
            if lost(f):
                fails.append(f"{name} is clearly lost")
            if all(lost(f["by half"][h]) for h in (1, 2)):
                twice.append(name)
        elif t["group"] == "strong":
            low = f["played"][0] - Z95 * f["played"][1]
            if not low > LOWER_ABOVE:
                fails.append(f"{name}: the lower bound is {low:+.1f}, not above {LOWER_ABOVE:.0f}")
        elif not max(0.0, -f["after"][0]) < max(f["before"][0], 1e-9):
            fails.append(f"{name}: the loss after the change isn't smaller than the gain before it")
    singles = sum(tables[s][v]["priced"][0] for s in SINGLES) / len(SINGLES)
    se = math.hypot(*(tables[s][v]["priced"][1] for s in SINGLES)) / len(SINGLES)
    if not singles > PRICED_ABOVE:
        fails.append(f"single real people: priced {singles:+.1f}, not above {PRICED_ABOVE:+.0f}")
    return {"passes": not fails and not twice, "fails": fails, "lost twice": twice,
            "single real people": (singles, se), "halves differ": apart}


def within(tables: Dict[str, dict]) -> Tuple[bool, List[str], Fig]:
    """Is the version without memory within 2 SE of the council? At single real people (both
    tables together), and at no weaker table behind by more than 2 SE in both halves."""
    d = [tables[s]["ahead"]["all"] for s in SINGLES]
    mean = (sum(x[0] for x in d) / len(d), math.hypot(*(x[1] for x in d)) / len(d))
    behind = [n for n, t in tables.items() if t["group"] == "weak"
              and all(z(t["ahead"]["by half"][h]) > 2 for h in (1, 2))]
    return z(mean) <= 2 and not behind, behind, mean


def reading(cfg: dict, results: Dict[Tuple[int, str], dict]) -> dict:
    tables = {}
    for name, t in cfg["tables"].items():
        halves = {h: results[(h, name)] for h in (1, 2) if (h, name) in results}
        if halves:
            tables[name] = table_reading(t, halves)
    missing = [f"{n} (half {h})" for h in (1, 2) for n in cfg["tables"] if (h, n) not in results]
    least = cfg.get("min_hands", MIN_HANDS)
    short = [n for n, t in tables.items() if t["council"]["hands"] < least]
    out = {"tables": tables, "missing": missing, "too few hands": short}
    if missing or short:
        out["verdict"] = "NOT READ"
        return out
    out["versions"] = vs = {v: judge(tables, v) for v in VERSIONS}
    near, behind, d = within(tables)
    out["council ahead of the other at single real people"] = d
    out["council ahead twice at"] = behind
    if vs["plain"]["passes"] and (near or not vs["council"]["passes"]):
        out["verdict"], out["build"] = "GO", "plain"
    elif vs["council"]["passes"]:
        out["verdict"], out["build"] = "GO", "council"
    elif all(vs[v]["lost twice"] for v in VERSIONS):
        out["verdict"] = "STOP"
    else:
        out["verdict"] = "NOT YET"
    return out


def show(f: Optional[Fig]) -> str:
    return "not priced" if f is None else f"{f[0]:+.1f} ± {f[1]:.1f}"


def text(r: dict) -> str:
    out = ["bb/100 over the file, one standard error after the ±. Played: the session is the unit. "
           "Priced: blocks of sessions."]
    row = "{:<21}{:<9}{:>9}{:>9}{:>16}{:>15}{:>15}{:>17}{:>17}{:>9}"
    for g, title in (("weak", "The 13 tables"), ("strong", "Strong opponents"),
                     ("change", "Players who change after 150 hands")):
        if not any(t["group"] == g for t in r["tables"].values()):
            continue
        out += ["", title, row.format("table", "version", "hands", "sessions", "the file itself", "played",
                                      "priced", "played, halves", "priced, halves", "changed")]
        for name, t in r["tables"].items():
            for v in VERSIONS:
                if t["group"] != g or v not in t:
                    continue
                f = t[v]
                hs = [f["by half"][h] for h in t["halves"]]
                ph = " / ".join(f"{h['priced'][0]:+.1f}" for h in hs) if "priced" in f else ""
                out.append(row.format(
                    name if v == "council" else "", "council" if v == "council" else "without",
                    f["hands"], f["sessions"], show(f["file"]), show(f["played"]), show(f.get("priced")),
                    " / ".join(f"{h['played'][0]:+.1f}" for h in hs), ph, f"{100 * f['changed']:.1f}%"))
                if "before" in f:
                    out.append(f"    before the change {show(f['before'])}, after it {show(f['after'])}")
    if r["verdict"] == "NOT READ":
        out += ["", "NOT READ: the run isn't complete."]
        if r["missing"]:
            out.append("  missing: " + ", ".join(r["missing"]))
        if r["too few hands"]:
            out.append("  too few hands: " + ", ".join(r["too few hands"]))
        return "\n".join(out)
    for v in VERSIONS:
        j = r["versions"][v]
        out += ["", f"{CALLED[v][0].upper()}{CALLED[v][1:]}: {'passes' if j['passes'] else 'does not pass'}",
                f"  single real people, priced: {show(j['single real people'])} (must be above +4)"]
        out += [f"  {x}" for x in j["fails"]]
        if j["lost twice"]:
            out.append("  clearly lost in both halves: " + ", ".join(j["lost twice"]))
        out.append("  the halves agree everywhere" if not j["halves differ"] else
                   "  the halves differ at: " + ", ".join(j["halves differ"]))
    d = r["council ahead of the other at single real people"]
    out += ["", f"The council minus the other at single real people, priced: {show(d)}"]
    if r["council ahead twice at"]:
        out.append("  the council is ahead by over 2 errors in both halves at: "
                   + ", ".join(r["council ahead twice at"]))
    out += ["", {"GO": f"GO ON. Build: {CALLED[r.get('build', 'plain')]}.",
                 "STOP": "STOP: a kind of table is clearly lost on both sets of seeds.",
                 "NOT YET": "NOT YET: neither version passes, and it isn't the stop rule either. "
                            "The owner decides."}[r["verdict"]]]
    return "\n".join(out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.council.read")
    p.add_argument("--config", required=True)
    p.add_argument("dir")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    print(text(reading(cfg, load_results(os.path.expanduser(a.dir)))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
