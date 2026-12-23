"""The searcher check's reader and its rule (``docs/research/runs/s1b/searcher_check/PLAN.md``,
"The rule"), fixed before the paid run: the run's config pins this file's sha256::

    python3 -m tools.s1b_sc.read --config F --results DIR [--json OUT]

DIR holds the job's ``s1b-sc-*`` files. Prints one JSON object. Figures are in bb/100.

**Units.** The tables: a deck (six hands), its "replayed 6 times" values summed, as
tools/s1b_r0s/read.py. The arena and the exploiters: a deal, all-in equity, the mean over its
hands. Every difference is taken unit by unit on the units both sides have; its SE is the units'
spread over the root of their number. A condition is read on its prefix of shards: indices from
0 to the first one not there at every table, without the indices that failed twice (named).

**The judged run's shards** (the config's ``judged``: the archive in the repository, its sha256
and its config) give S - R+ and R+ - B0 on the same decks. They are used only if this run's
replays of S (condition ``e``) equal the judged shards value by value: the engine and the machine
then play S as the judged run did. If any differs, no figure that needs them is given.

**The rule** (``rule``). Da is S_fix minus S_off in the arena; A and T are an arm minus R+ in the
arena and at the tables. Winnings from the bots never outweigh a loss among copies.
1. X = S_fix if Da and S_fix's own A both have z >= 2.5; otherwise X = S_off. (S_fix doesn't play the
   tables in the paid run; a Dt, where there is one, is reported and decides nothing.)
2. S_off ``loses`` if A or T has z <= -2. Else it ``gains`` if A has z >= 2.5, or if T has z >= 2.5
   and A's estimate is at least 0. Else ``no gain shown``. S_fix gains by step 1.
3. The exploiters, on S_off (De: what LBR6 wins from S_off minus from R+), wide-T (Te 20) and
   fcpa6 (Te 10), are a screen for a collapse: one ``passes`` if De + 1.96 SE < Te, ``fails`` if
   De >= Te and De - 1.96 SE > 0, and is ``open`` otherwise. One that is missing or whose SE is
   above its Te is ``not read``.
4. Outcome: X goes forward if it gains, both exploiters are read and neither fails; S1b's gate, at
   its own sizes, decides robustness (the outcome names an open one). With X = S_fix it says that
   S_fix's own table and exploiter readings are owed. Everything else is reported.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tarfile
import tempfile
from typing import Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import shards as S  # noqa: E402  (tools/shards.py)
from tools.s1b_r0s import read as R0R  # noqa: E402
from tools.s1b_sc import job as J  # noqa: E402

FORMAT = "s1b-sc-read/1"
SAME = ("resampled", "diffs", "decks")       # what a replayed shard must repeat
PAIRED = ("seed", "settings", "plays", "players", "stack_bb", "rake", "replays_per_deal")


class ReadError(ValueError):
    pass


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# --- the shards ------------------------------------------------------------------------------

def shard_file(results: str, name: str, ext: str) -> str:
    """A done shard's file, checked against its done record's sha256."""
    p = os.path.join(results, f"{J.PREFIX}{name}.{ext}")
    want = load(os.path.join(results, f"{J.PREFIX}{name}.done.json"))["files"]
    if J.sha256_of(p) != want.get(os.path.basename(p)):
        raise ReadError(f"{os.path.basename(p)} isn't the file its shard kept")
    return p


def prefix(cfg: dict, results: str, cond: str) -> dict:
    """The shard indices read, the failed ones left out, and the planned count."""
    c = cfg["conditions"][cond]
    by: Dict[int, List[str]] = {}
    for n in J.shard_names(cfg, cond):
        by.setdefault(int(n.rsplit("-", 1)[1]), []).append(n)

    def there(n: str, what: str) -> bool:
        return os.path.exists(os.path.join(results, f"{J.PREFIX}{n}.{what}.json"))

    read, failed = [], []
    for k in sorted(by):
        if any(there(n, "failed") for n in by[k]):
            failed.append(k)
        elif all(there(n, "done") for n in by[k]):
            read.append(k)
        else:
            break
    return {"read": read, "failed_left_out": failed, "planned": J.count_of(c)}


def compare_units(cfg: dict, results: str, cond: str, idx: List[int]) -> Dict[str, dict]:
    """{table: {deck: the sum of its six hands' replayed values, bb}}."""
    c = cfg["conditions"][cond]
    n = c["shard_hands"]
    out = {}
    for tb in cfg["tables_run"]:
        decks: Dict[int, float] = {}
        for k in idx:
            name = f"{cond}-{tb}-{k:03d}"
            r = load(shard_file(results, name, "json"))
            want = {"other": cfg["agents"][c["agent"]], "base": cfg["agents"][c["base"]],
                    "seed": J.table_seed(cfg, c, tb), "first_hand": k * n, "hands": n,
                    "tables": tb}
            bad = [x for x, v in want.items() if r["args"].get(x) != v]
            d = r["tables"][tb]
            if bad or len(d["resampled"]) != n or len(d["decks"]) != n:
                raise ReadError(f"{name}: {', '.join(bad) or 'its hands'} not the config's")
            if (d.get("agent") or {}).get("unreplayable"):
                raise ReadError(f"{name}: unreplayable hands")
            for v, u in zip(d["resampled"], d["decks"]):
                decks[u] = decks.get(u, 0.0) + v
        out[tb] = decks
    return out


def arena_units(cfg: dict, results: str, cond: str, idx: List[int]) -> Dict[int, float]:
    """{deal: agent 1's all-in equity, bb/100, the mean over its hands}."""
    c = cfg["conditions"][cond]
    out: Dict[int, List[float]] = {}
    for k in idx:
        name = f"{cond}-{k:03d}"
        header, rows = S.read_arena_rows(shard_file(results, name, "rows"))
        m = header["config"]
        got = (m.get("first_deal", 0), m["deals"], m["seed"], header["agent"],
               m["lineup"].count(header["agent"]))
        if got != (k * c["shard_deals"], c["shard_deals"], c["seed"], 1, 1):
            raise ReadError(f"{name}: its rows are not the config's ({got})")
        for r in load(shard_file(results, name, "json"))["results"]:
            if r["illegal_actions"]:
                raise ReadError(f"{name}: illegal actions")
        for r in rows:
            out.setdefault(int(r["deal"]), []).append(100.0 * r["main"] / m["big_blind"])
    if any(len(v) != 6 for v in out.values()):
        raise ReadError(f"{cond}: a deal without its six hands")
    return {d: sum(v) / 6 for d, v in out.items()}


def lbr6_units(cfg: dict, results: str, cond: str, idx: List[int]):
    """{deal: what LBR6 wins, all-in equity, bb/100}, and the exploiter's signature."""
    c = cfg["conditions"][cond]
    out, sigs = {}, set()
    for k in idx:
        name = f"{cond}-{k:03d}"
        rep = load(shard_file(results, name, "json"))
        got = (rep.get("first_deal", 0), rep["deals"], rep["seed"], rep["settings"]["name"])
        if got != (k * c["shard_deals"], c["shard_deals"], c["seed"], c["settings"]):
            raise ReadError(f"{name}: its report is not the config's ({got})")
        if rep["illegal_lbr6"] or rep["illegal_opponents"]:
            raise ReadError(f"{name}: illegal actions")
        sigs.add(json.dumps([rep.get(x) for x in PAIRED], sort_keys=True))
        with open(shard_file(results, name, "csv"), encoding="utf-8") as f:
            for r in S.csv.DictReader(f):
                out[int(r["deal"])] = (100.0 / S.BIG_BLIND * float(r["all_in_equity"])
                                       / max(float(r["hands"]), 1.0))
    if len(sigs) > 1:
        raise ReadError(f"{cond}: its shards differ in seed or exploiter")
    return out, (sigs.pop() if sigs else None)


def searcher_counts(cfg: dict, results: str, cond: str, idx: List[int]) -> Optional[dict]:
    got = []
    for k in idx:
        with open(shard_file(results, f"{cond}-{k:03d}", "line.json"), encoding="utf-8") as f:
            line = json.loads(f.read().strip().splitlines()[-1])
        for o in line.get("other_seats") or []:
            got.append({x: v for x, v in (o.get("report") or o).items() if x != "name"})
    return S.sum_counts(got) if got else None


# --- figures ---------------------------------------------------------------------------------

def figure(xs: List[float], scale: float = 1.0) -> dict:
    n = len(xs)
    if n < 2:
        return {"bb100": None, "se": None, "z": None, "units": n}
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    se = sd / math.sqrt(n)
    return {"bb100": m * scale, "se": se * scale, "z": m / se if se else None, "units": n,
            "sd": sd * scale, "ci95": [(m - 1.96 * se) * scale, (m + 1.96 * se) * scale]}


def flat(t: Dict[str, dict]) -> dict:
    return {(tb, u): v for tb, d in t.items() for u, v in d.items()}


def minus(a: dict, b: Optional[dict], sign: float = -1.0) -> List[float]:
    return [a[u] + sign * b[u] for u in a if u in b] if b is not None else list(a.values())


PER_HAND = 100.0 / 6                      # a deck's six hands, in bb, to bb/100


def judged_units(cfg: dict, results: str, reads: dict):
    """The judged run's S - R+ and R+ - B0 by deck, and whether this run's replays of S repeat
    its shards."""
    j = cfg["judged"]
    archive = os.path.join(ROOT, j["archive"])
    if J.sha256_of(archive) != j["sha256"]:
        raise ReadError("the judged run's archive is not the config's (sha256)")
    jc = load(os.path.join(ROOT, j["config"]))
    if jc["agents"]["S"] != cfg["agents"]["S"] or jc["agents"]["R"] != cfg["agents"]["R"]:
        raise ReadError("the judged run's S or R+ is not this run's")
    comps = {c["name"]: c for c in jc["comparisons"]}
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(archive) as tar:
            for m in tar:
                base = os.path.basename(m.name)
                if m.isfile() and base.startswith(("s1b-r0s-t-", "s1b-r0s-b-")) \
                        and base.endswith(".json"):
                    with open(os.path.join(tmp, base), "wb") as f:
                        f.write(tar.extractfile(m).read())
        differ, same = [], 0
        c = cfg["conditions"]["e"]
        if c["shard_hands"] != comps["t"]["shard_hands"]:
            raise ReadError("the replays' shards are not the judged run's size")
        for tb in cfg["tables_run"]:
            for k in reads["e"]["read"]:
                mine = load(shard_file(results, f"e-{tb}-{k:03d}", "json"))["tables"][tb]
                old = load(os.path.join(tmp, f"s1b-r0s-t-{tb}-{k:02d}.json"))["tables"][tb]
                if all(mine[x] == old[x] for x in SAME):
                    same += 1
                else:
                    differ.append(f"{tb}-{k:03d}")
        out = {}
        for name in ("t", "b"):
            read, _, _ = R0R.chosen(jc, tmp, comps[name])
            got = R0R.deck_sums(jc, tmp, comps[name], read)
            out[name] = {tb: {u: v[0] for u, v in got[tb]["decks"].items()} for tb in got}
    return out, {"same": same, "differ": differ, "passes": same > 0 and not differ}


def rule(f: dict, r: dict) -> dict:
    """PLAN.md's rule on the figures (module docstring)."""
    need = ("Da = S_fix - S_off, arena", "S_fix - R+, arena", "S_off - R+, arena",
            "S_off - R+, tables")
    missing = [k for k in need if (f.get(k) or {}).get("z") is None]
    if missing:
        return {"outcome": "not read", "why": f"missing: {', '.join(missing)}"}
    da, fix_a, off_a, off_t = (f[k]["z"] for k in need)
    fix = da >= r["z"] and fix_a >= r["z"]
    x = "S_fix" if fix else "S_off"
    if not fix and min(off_a, off_t) <= r["z_loss"]:
        gain = "loses"
    elif fix or off_a >= r["z"] or (off_t >= r["z"] and off_a >= 0):
        gain = "gains"
    else:
        gain = "no gain shown"
    ex = {}
    for s, te in r["te"].items():
        d = f.get(f"De {s} on S_off") or {}
        se = d.get("se")
        if se is None or se > te:                    # missing, or too coarse to screen with
            ex[s] = {"top": None, "te": te, "state": "not read"}
            continue
        top = d["bb100"] + r["z95"] * se
        ex[s] = {"top": top, "te": te, "state": "passes" if top < te else
                 "fails" if d["bb100"] >= max(te, r["z95"] * se) else "open"}
    named = {k: " and ".join(s for s, v in ex.items() if v["state"] == k)
             for k in ("fails", "not read", "open")}
    if gain != "gains":
        outcome = f"{x}: {gain}; no searcher goes forward"
    elif named["fails"]:
        outcome = f"{x} gains, but LBR6 ({named['fails']}) wins more from S_off; none goes forward"
    elif named["not read"]:
        outcome = f"{x} gains; it goes forward only once {named['not read']} on S_off is read"
    else:
        outcome = f"{x} goes forward to S1b's gate, which decides robustness"
        outcome += f"; open here: {named['open']}" if named["open"] else ""
        outcome += "; its own table and exploiter readings are owed" if fix else ""
    return {"setting": x, "gain": gain, "exploiters": ex, "outcome": outcome}


# The three answers, reported apart and never added up (PLAN.md, "The three answers").
ANSWERS = {
    "winnings at the seven bot tables": (
        "S_off - R+, tables", "S_fix - R+, tables", "Dt = S_fix - S_off, tables",
        "judged S - R+, tables", "S_off - judged S, tables", "S_fix - judged S, tables",
        "S_off - B0, tables", "S_fix - B0, tables"),
    "general strength, one seat among five R+": (
        "S_off - R+, arena", "S_fix - R+, arena", "Da = S_fix - S_off, arena"),
    "robustness, what LBR6 wins from S_off": (
        "wide-t against S_off", "fcpa6 against S_off", "De wide-t on S_off",
        "De fcpa6 on S_off", "wide-t against R", "fcpa6 against R"),
}


def read(cfg: dict, results: str) -> dict:
    conds = cfg["conditions"]
    reads = {k: prefix(cfg, results, k) for k in conds}
    f: Dict[str, dict] = {}
    out = {"format": FORMAT, "phase": cfg["phase"], "shards": reads, "figures": f,
           "per_table": {}, "counts": {}, "speed": {}}
    # The tables.
    t = {}
    for key, c in conds.items():
        if c["kind"] == "compare" and key != "e":
            t[c["agent"]] = compare_units(cfg, results, key, reads[key]["read"])

    def tables(label: str, a: dict, b: Optional[dict], sign: float = -1.0) -> None:
        f[label] = figure(minus(flat(a), flat(b) if b is not None else None, sign), PER_HAND)
        out["per_table"][label] = {
            tb: figure(minus(a[tb], b[tb] if b is not None else None, sign), PER_HAND) for tb in a}

    for x in t:
        tables(f"{x} - R+, tables", t[x], None)
    if "S_fix" in t and "S_off" in t:
        tables("Dt = S_fix - S_off, tables", t["S_fix"], t["S_off"])
    for x in t:
        if "S" in t and x != "S":               # the free check plays S itself at the tables
            tables(f"{x} - S, tables", t[x], t["S"])
    if cfg.get("judged"):
        j, check = judged_units(cfg, results, reads)
        out["replays_of_the_judged_S"] = check
        if check["passes"]:
            tables("judged S - R+, tables", j["t"], None)
            for x in t:
                tables(f"{x} - judged S, tables", t[x], j["t"])
                tables(f"{x} - B0, tables", t[x], j["b"], 1.0)
    # The arena.
    a = {c["agent"]: arena_units(cfg, results, k, reads[k]["read"])
         for k, c in conds.items() if c["kind"] == "arena"}
    for x in a:
        f[f"{x} among R+, arena"] = figure(list(a[x].values()))
        if x != "R" and "R" in a:
            f[f"{x} - R+, arena"] = figure(minus(a[x], a["R"]))
    for label, x, y in (("Da = S_fix - S_off, arena", "S_fix", "S_off"),
                        ("S_off - S, arena", "S_off", "S"), ("S_fix - S, arena", "S_fix", "S")):
        if x in a and y in a:
            f[label] = figure(minus(a[x], a[y]))
    for k, c in conds.items():
        if c["kind"] == "arena" and c["agent"] != "R":
            n = out["counts"][c["agent"]] = searcher_counts(cfg, results, k, reads[k]["read"])
            if n and a[c["agent"]]:                # the arm plays every seat of a deal once
                n["multiway_per_1000_hands"] = round(1000 * n["multiway"] / (6 * len(a[c["agent"]])), 1)
        if c["kind"] == "speed" and reads[k]["read"]:
            g = load(shard_file(results, f"{k}-000", "json"))["groups"]
            out["speed"][c["agent"]] = {
                x: {y: v.get(y) for y in ("n", "median_ms", "p95_ms", "p99_ms", "max_ms",
                                          "fallbacks", "deadline_violations")}
                for x, v in g.items() if x in ("all", "pot:multiway", "pot:two-player")}
    # The exploiters.
    e = {(c["settings"], c["agent"]): lbr6_units(cfg, results, k, reads[k]["read"])
         for k, c in conds.items() if c["kind"] == "lbr6"}
    for (s, x), (units, sig) in e.items():
        f[f"{s} against {x}"] = figure(list(units.values()))
        base = e.get((s, "R"))
        if x != "R" and base:
            if sig != base[1]:
                raise ReadError(f"{s}: the two sides' exploiters differ")
            f[f"De {s} on {x}"] = figure(minus(units, base[0]))
    out["answers"] = {k: [x for x in v if x in f] for k, v in ANSWERS.items()}
    out["rule"] = rule(f, cfg["rules"])
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--results", required=True)
    p.add_argument("--json", help="also write the object there")
    a = p.parse_args(argv)
    try:
        got = read(load(a.config), a.results)
    except (ReadError, R0R.ReadError, S.ShardError) as err:
        print(f"not read: {err}", file=sys.stderr)
        return 2
    text = json.dumps(got, indent=1)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
