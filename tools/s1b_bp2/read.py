"""The frozen reader of S1b's second blueprint runs (``docs/research/runs/s1b/blueprint2/PLAN.md``):
Route L's readings at each stage (section 7: M2, M4, D1 to D3), A0 (section 6) and the final
reading (section 7), from the shards ``tools/s1b_bp2/job.py`` keeps::

    python3 -m tools.s1b_bp2.read --config CONFIG --results DIR [--stage LABEL]

DIR holds the job's ``s1b-bp2-*`` files (the machine's run folder, or a download of it). Prints
one JSON object: every stage whose shards are all done, its figures and its rule's outcome. The
job reads each stage with these functions once, on the training machine, and keeps the result
(``s1b-bp2-reading-<stage>.json``); a download can be read again here and must agree.

Frozen before the launch: its sha256 is in the run's config and the launch brief, and the job
refuses to start if this file is not that one. Every rule the plan states is here; nothing is
chosen after the data is in.

**The layout** (``layout``): a stage (``s2048`` for Route L's file at 2,048M iterations; ``r``
for a run that only reads, A0 or the final reading) has conditions, each one kind:
- ``compare``: ``tools/compare.py OTHER HANDS --base BASE`` at the seven tuning tables, table i
  (in the config's ``tables`` order) on ``seed + i``, in shards of ``shard_hands`` (whole decks):
  shard ``<stage>-<cond>-<table>-<k>`` plays hands ``k x shard_hands`` onwards;
- ``lbr6``: the ``lbr6`` program (``--settings fcpa6`` or ``wide-t``) against one agent at every
  other seat, shards of ``shard_deals`` deals (``--first-deal``), with every deal's row;
  fcpa6's own preflop is the config's ``play`` agent (R+) against every target, so that De
  compares one exploiter (as tools/s1b_launch);
- ``arena``: ``blueprint table-match``, the agent at one seat among five of the field, shards of
  ``shard_deals`` deals, every hand's row.

A condition with ``reuse`` ({label, cond}) was played by another run under that stage and
condition name (Route L's M4 reads A0's exploiter rows against R+, section 7 (c), which
REUSE_ARTIFACTS puts in the run folder); its shards are checked as any other's.

**The figures.** A table comparison is compare.py's "replayed 6 times" value of each hand, other
minus base, in bb/100, each deck of each table one unit (compare.py's cluster SE); pooled over
the tables. A paired difference of two comparisons on the same decks (g0, g_k, A0's g) is taken
deck by deck. An exploiter's De is what LBR6 wins against the target minus against the
reference, all-in equity, deal by deal on the same deals (paired; both sides' reports must agree
on the seed and the exploiter, ``PAIRED_KEYS``); the doublings' change
De(s) - De(s/2) is the same on the rows against s and against s/2 (the reference's rows cancel).
The arena is the table-match's all-in equity figure (tools/shards.py), reported. The off-tree
share by street is compare.py's ``off_tree`` count (decisions where a table blueprint has no
decision point and checks or calls), summed over the shards.

**The rules** (``rules`` in the config, written there before launch):
- ``m2`` (2,048M): d(2,048) = L2048 minus R+ is recorded; no decision (training goes on).
- ``m4`` (4,096M): continue iff x4 - z SE > no_worse (L4096 minus Mark 3's 4,096M, Kevin's no-worse
  form), x4 - z' SE > above (the config's ``x4_gain``; Kevin's answer to the review's S3, 15 Dec
  2026: x4 > 0, z' = 0), De + z95 SE < Te for both exploiters (L4096 against R+), and ratio x g0
  >= per_dollar x C(D1) with g0 = d(4,096) - d(2,048) paired. With the per-dollar part waived
  (Kevin's decision 4, section 5), the last condition reads g0 > 0 ("while each doubling gains"). Otherwise stop:
  L4096 is the result, BR6 is not run. x4 is reported "ahead" if x4 >= z SE, else "no clear
  difference".
- ``doubling`` (8,192M, 16,384M; ``last`` at 32,768M): g_k = d(s) - d(s/2) paired; continue iff
  ratio x g_k >= per_dollar x C_next (waived: g_k > 0) and De(s) - De(s/2) + z95 SE < Te for both
  exploiters. Else stop: the result is s if g_k > 0 and the exploiter condition holds, else
  s/2; BR6 runs on it. The last stage always stops. Each doubling also reports De(s) against R+
  (the stage's exploiter rows paired with those M4 read against R+), never a rule.
- ``a0``: 4,096M is the base candidate if d4 >= z SE, d4' >= z SE (the repeat) and De + z95 SE < Te
  for both exploiters; otherwise 2,048M if d2 >= z SE and its exploiter conditions hold (a
  candidate pending a repeat); otherwise neither. d4 in (0, z SE) is "not shown stronger", to
  Kevin.
- ``final``: F is S1b's base candidate if y >= z SE, y' >= z SE and De + z95 SE < Te for both
  exploiters; otherwise it is reported and the current base stays.

A stage is read only when every one of its shards (and, for m4 and the doublings, the previous
stage's) is done and is the file its done record names (sha256); anything missing is an error
naming it. Standard library only, and tools/shards.py.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Dict, List, Optional, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import shards as S  # noqa: E402  (tools/shards.py)

PREFIX = "s1b-bp2-"
DECK = 6                         # hands a deck (compare.py's duplicate deals, six seats)
KINDS = ("compare", "lbr6", "arena")
LBR6_SETTINGS = ("fcpa6", "wide-t")
RULES = ("m2", "m4", "doubling", "last", "a0", "final")
STREETS = ("preflop", "flop", "turn", "river")


class ReadError(ValueError):
    pass


# --- the layout ------------------------------------------------------------------------------

def agent_file(cfg: dict, key: str) -> str:
    """The strategy file an agent key names, in the run folder."""
    return cfg["agents"][key]


def compare_agent(cfg: dict, key: str) -> str:
    """An agent as compare.py names it: the file with R+'s read, the k200 tables, mapped."""
    return (f"blueprint:{agent_file(cfg, key)}?tables={cfg['tables']['dir']}&read={cfg['read']}"
            f"&map=1")


def lbr6_agent(cfg: dict, key: str) -> str:
    """An agent as the lbr6 program names it (the tables are its --tables)."""
    return f"blueprint:{agent_file(cfg, key)}?read={cfg['read']}"


def arena_agent(cfg: dict, key: str) -> str:
    """An agent as ``blueprint table-match`` names it (the tables are its --tables)."""
    return f"{agent_file(cfg, key)}?read={cfg['read']}"


def stages(cfg: dict) -> List[dict]:
    """The run's stages in order, each {label, iterations (None for a reading run), rule,
    conditions}."""
    if cfg["kind"] == "readings":
        return [{"label": "r", "iterations": None, "rule": cfg["rule"],
                 "conditions": cfg["conditions"]}]
    return [{"label": st["label"], "iterations": st["iterations"], "rule": st["rule"],
             "conditions": st["conditions"]} for st in cfg["stages"]]


def stage_of(cfg: dict, label: str) -> dict:
    for st in stages(cfg):
        if st["label"] == label:
            return st
    raise ReadError(f"no stage {label}")


def previous(cfg: dict, label: str) -> Optional[dict]:
    got = stages(cfg)
    i = [st["label"] for st in got].index(label)
    return got[i - 1] if i > 0 else None


def shard_count(c: dict) -> int:
    if c["kind"] == "compare":
        return c["hands"] // c["shard_hands"]
    return c["deals"] // c["shard_deals"]


def owner(label: str, cond: str, c: dict) -> Tuple[str, str]:
    """The stage and condition whose name a condition's shards carry: its own, or for a
    reused condition (``reuse``: {label, cond}) the run's that played them (Route L's M4 reads
    A0's exploiter rows against R+, PLAN.md section 7 (c), put in D by REUSE_ARTIFACTS)."""
    r = c.get("reuse")
    return (r["label"], r["cond"]) if r else (label, cond)


def shard_name(label: str, cond: str, c: dict, k: int, table: Optional[str] = None) -> str:
    lb, cd = owner(label, cond, c)
    return f"{lb}-{cd}-{table}-{k:03d}" if table is not None else f"{lb}-{cd}-{k:03d}"


def shard_names(cfg: dict, label: str, cond: str, c: dict) -> List[str]:
    """A condition's shards: by index, then table (compare), so a prefix of the indices covers
    every table alike."""
    n = shard_count(c)
    if c["kind"] == "compare":
        return [shard_name(label, cond, c, k, tb) for k in range(n) for tb in cfg["tables_run"]]
    return [shard_name(label, cond, c, k) for k in range(n)]


def played(c: dict) -> bool:
    """Whether this run plays the condition (a reused one was played by another run)."""
    return not c.get("reuse")


def all_shards(cfg: dict, label: str) -> List[str]:
    st = stage_of(cfg, label)
    out = []
    for cond, c in st["conditions"].items():
        out += shard_names(cfg, label, cond, c)
    return out


def table_seed(cfg: dict, c: dict, table: str) -> int:
    return c["seed"] + cfg["tables_run"].index(table)


# --- the shards' files -----------------------------------------------------------------------

def sha256_of(path: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def shard_file(results: str, name: str, ext: str) -> str:
    """A done shard's file, checked against the sha256 its done record names."""
    p = os.path.join(results, f"{PREFIX}{name}.{ext}")
    done_p = os.path.join(results, f"{PREFIX}{name}.done.json")
    if not os.path.exists(done_p) or not os.path.exists(p):
        raise ReadError(f"shard {name} isn't done ({os.path.basename(p)})")
    want = (load(done_p).get("files") or {}).get(os.path.basename(p))
    if want is None or sha256_of(p) != want:
        raise ReadError(f"{os.path.basename(p)} isn't the file its shard kept (sha256)")
    return p


def compare_decks(cfg: dict, results: str, label: str, cond: str, c: dict) -> dict:
    """Per table: {deck: [sum of its hands' replayed values, hands]}; the counts (the Rust
    strategy's decisions, unreplayable hands, problems) and the off-tree counts."""
    n = c["shard_hands"]
    out: Dict[str, dict] = {}
    off: dict = {}
    for tb in cfg["tables_run"]:
        decks: Dict[int, list] = {}
        counts: Dict[str, Dict[str, int]] = {}
        for k in range(shard_count(c)):
            name = shard_name(label, cond, c, k, tb)
            r = load(shard_file(results, name, "json"))
            a = r["args"]
            want = {"other": compare_agent(cfg, c["other"]), "base": compare_agent(cfg, c["base"]),
                    "seed": table_seed(cfg, c, tb), "first_hand": k * n, "hands": n,
                    "tables": tb}
            bad = [x for x, v in want.items() if a.get(x) != v]
            if bad:
                raise ReadError(f"{name}: {', '.join(bad)} not the config's")
            d = r["tables"][tb]
            vals, units = d["resampled"], d["decks"]
            if len(vals) != n or len(units) != n:
                raise ReadError(f"{name}: {len(vals)} replayed values, {n} hands")
            lo, hi = k * n // DECK, (k + 1) * n // DECK
            for v, u in zip(vals, units):
                if not lo <= u < hi:
                    raise ReadError(f"{name}: deck {u} outside {lo} to {hi - 1}")
                cell = decks.setdefault(u, [0.0, 0])
                cell[0] += v
                cell[1] += 1
            for group in ("agent", "problems", "other_problems"):
                for key, v in (d.get(group) or {}).items():
                    counts.setdefault(group, {})
                    counts[group][key] = counts[group].get(key, 0) + v
            for agent, streets in (d.get("off_tree") or {}).items():
                for street, (m, o) in streets.items():
                    cell = off.setdefault(agent, {}).setdefault(street, [0, 0])
                    cell[0] += m
                    cell[1] += o
        if any(h != DECK for _, h in decks.values()):
            raise ReadError(f"{label}-{cond} at {tb}: a deck without {DECK} hands")
        out[tb] = {"decks": decks, "counts": counts}
    return {"tables": out, "off_tree": off}


# What both sides of a paired LBR6 figure share, report by report (tools/s1b_launch/read.py's
# PAIRED_KEYS): the deals come from the seed and the deal numbers, the rest is the exploiter.
PAIRED_KEYS = ("seed", "settings", "plays", "players", "stack_bb", "rake", "replays_per_deal")


def illegal_count(rep: dict, key: str, name: str) -> int:
    """A report's count of illegal actions; a report without it can't be checked."""
    v = rep.get(key)
    if not isinstance(v, int) or isinstance(v, bool) or v < 0:
        raise ReadError(f"{name}: no count of illegal actions ({key}) in its report")
    return v


def lbr6_rows(cfg: dict, results: str, label: str, cond: str,
              c: dict) -> Tuple[List[dict], str, dict]:
    """A condition's deal rows, deal 0 on, after its reports are checked to be the config's;
    the exploiter's signature (PAIRED_KEYS, the same in every shard); and the illegal actions
    its reports count (LBR6's and its opponents', summed over the shards)."""
    rows, sigs = [], set()
    illegal = {"lbr6": 0, "opponents": 0}
    for k in range(shard_count(c)):
        name = shard_name(label, cond, c, k)
        rep = load(shard_file(results, name, "json"))
        illegal["lbr6"] += illegal_count(rep, "illegal_lbr6", name)
        illegal["opponents"] += illegal_count(rep, "illegal_opponents", name)
        got = {"settings": (rep.get("settings") or {}).get("name"), "seed": rep.get("seed"),
               "deals": rep.get("deals"), "first_deal": rep.get("first_deal", 0),
               "players": rep.get("players")}
        want = {"settings": c["settings"], "seed": c["seed"], "deals": c["shard_deals"],
                "first_deal": k * c["shard_deals"], "players": 6}
        bad = [x for x, v in want.items() if got[x] != v]
        if bad:
            raise ReadError(f"{name}: {', '.join(bad)} not the config's")
        sigs.add(json.dumps([rep.get(x) for x in PAIRED_KEYS], sort_keys=True))
        rows.append(shard_file(results, name, "csv"))
    if len(sigs) != 1:
        raise ReadError(f"{label}-{cond}: its shards differ in seed or exploiter")
    return S.read_lbr6_rows(rows), sigs.pop(), illegal


def arena_rows(cfg: dict, results: str, label: str, cond: str, c: dict) -> Tuple[dict, dict]:
    """The arena's figures, and the illegal actions its reports count for each agent (the
    match reports' results, summed over the shards)."""
    names = [shard_name(label, cond, c, k) for k in range(shard_count(c))]
    illegal: Dict[str, int] = {}
    for name in names:
        rep = load(shard_file(results, name, "json"))
        res = rep.get("results")
        if not isinstance(res, list) or not res:
            raise ReadError(f"{name}: no results in its match report")
        for r in res:
            a = str(r.get("agent"))
            illegal[a] = illegal.get(a, 0) + illegal_count(r, "illegal_actions", name)
    return S.merge_arena([shard_file(results, n, "rows") for n in names]), illegal


# --- figures ---------------------------------------------------------------------------------

def cluster(cells: List[Tuple[float, int]]) -> dict:
    """The mean a hand and its cluster SE over units (decks), in bb/100."""
    n = sum(h for _, h in cells)
    g = len(cells)
    if n == 0:
        return {"bb100": None, "se": None, "hands": 0, "decks": 0}
    m = sum(x for x, _ in cells) / n
    ss = sum((x - h * m) ** 2 for x, h in cells)
    return {"bb100": 100 * m, "se": 100 * math.sqrt(ss * g / max(1, g - 1)) / n, "hands": n,
            "decks": g}


def single(got: dict) -> dict:
    per, pooled = {}, []
    for tb, d in got["tables"].items():
        cells = [tuple(v) for _, v in sorted(d["decks"].items())]
        per[tb] = cluster(cells)
        pooled += cells
    return {"pooled": cluster(pooled), "per_table": per}


def paired(a: dict, b: dict) -> dict:
    """a minus b deck by deck (the same decks: the same seeds and hands)."""
    per, pooled = {}, []
    for tb in a["tables"]:
        da, db = a["tables"][tb]["decks"], b["tables"][tb]["decks"]
        if set(da) != set(db):
            raise ReadError(f"{tb}: the two comparisons didn't play the same decks")
        cells = [(da[u][0] - db[u][0], DECK) for u in sorted(da)]
        per[tb] = cluster(cells)
        pooled += cells
    return {"pooled": cluster(pooled), "per_table": per}


def de(a: dict, b: dict) -> dict:
    """What LBR6 wins against a's target minus against b's, all-in equity, deal by deal, in
    bb/100 (a and b: two lbr6 conditions' figures, the same exploiter on the same deals)."""
    rows_a, rows_b = a["_rows"], b["_rows"]
    if a["_sig"] != b["_sig"]:
        raise ReadError("the two exploiter runs differ in seed or exploiter (PAIRED_KEYS)")
    if len(rows_a) != len(rows_b) or any(x["hands"] != y["hands"]
                                         for x, y in zip(rows_a, rows_b)):
        raise ReadError("the two exploiter runs didn't play the same deals")
    per = [x["all_in_equity"] / max(x["hands"], 1) - y["all_in_equity"] / max(y["hands"], 1)
           for x, y in zip(rows_a, rows_b)]
    f = S.figure(per)
    f["deals"] = len(per)
    return f


def exploiter(rows: List[dict]) -> dict:
    out = S.lbr6_figures(rows)
    return {"all_in_equity": out["all_in_equity"], "deals": out["deals"], "hands": out["hands"]}


def off_tree_shares(off: dict) -> dict:
    """{agent: {street: share}} and the counts."""
    out = {}
    for agent, streets in off.items():
        out[agent] = {st: {"decisions": n, "off": o, "share": (o / n if n else None)}
                      for st, (n, o) in sorted(streets.items())}
    return out


def counts_of(got: dict) -> dict:
    total: Dict[str, Dict[str, int]] = {}
    for d in got["tables"].values():
        for group, kv in d["counts"].items():
            for k, v in kv.items():
                total.setdefault(group, {})
                total[group][k] = total[group].get(k, 0) + v
    return total


def figures(cfg: dict, results: str, label: str) -> dict:
    """Every condition of a stage: its figure, and what the rules need (decks, rows)."""
    st = stage_of(cfg, label)
    out = {}
    for cond, c in st["conditions"].items():
        if c["kind"] == "compare":
            got = compare_decks(cfg, results, label, cond, c)
            f = single(got)
            f.update(kind="compare", other=c["other"], base=c["base"], counts=counts_of(got),
                     off_tree=off_tree_shares(got["off_tree"]), _got=got)
        elif c["kind"] == "lbr6":
            rows, sig, illegal = lbr6_rows(cfg, results, label, cond, c)
            f = exploiter(rows)
            f.update(kind="lbr6", settings=c["settings"], against=c["against"],
                     reused=c.get("reuse"), illegal=illegal, _rows=rows, _sig=sig)
        else:
            m, illegal = arena_rows(cfg, results, label, cond, c)
            f = {"kind": "arena", "agent": c["agent"], "field": c["field"], "arena": m,
                 "illegal": illegal}
        out[cond] = f
    # An illegal action in an exploiter's or the arena's play (each replaced by a check or a
    # fold) makes the figure something else than the plan's: the reading stops, as for a stage
    # it can't read (the job exits 2; a relaunch is the owner's).
    bad = {cond: f["illegal"] for cond, f in out.items()
           if f.get("illegal") and any(f["illegal"].values())}
    if bad:
        raise ReadError(f"{label}: illegal actions {json.dumps(bad, sort_keys=True)}")
    return out


def public(f: dict) -> dict:
    return {cond: {k: v for k, v in x.items() if not k.startswith("_")} for cond, x in f.items()}


# --- the rules -------------------------------------------------------------------------------

def lower(f: dict, z: float) -> float:
    return f["bb100"] - z * f["se"]


def upper(f: dict, z: float) -> float:
    return f["bb100"] + z * f["se"]


def exploiter_conditions(r: dict, des: Dict[str, dict], what: str) -> List[dict]:
    out = []
    for settings in LBR6_SETTINGS:
        f = des[settings]
        te = r["te"][settings]
        out.append({"name": f"{what} {settings}: De + {r['z95']} SE < {te}",
                    "value": upper(f, r["z95"]), "bar": te, "holds": upper(f, r["z95"]) < te,
                    "figure": f})
    return out


def find(conds: dict, kind: str, **match) -> str:
    """The one condition of a kind whose fields match."""
    got = [k for k, c in conds.items()
           if c["kind"] == kind and all(c.get(x) == v for x, v in match.items())]
    if len(got) != 1:
        raise ReadError(f"{len(got)} {kind} conditions with {match}")
    return got[0]


def rule_m4(cfg: dict, st: dict, now: dict, prev_st: dict, prev: dict) -> dict:
    r = cfg["rules"]
    conds = st["conditions"]
    me, ref, m3 = st["agent"], cfg["reference"], cfg["matched"]
    d = now[find(conds, "compare", other=me, base=ref)]
    x = now[find(conds, "compare", other=me, base=m3)]
    d_prev = prev[find(prev_st["conditions"], "compare", other=prev_st["agent"], base=ref)]
    g0 = paired(d["_got"], d_prev["_got"])["pooled"]
    des = {s: de(now[find(conds, "lbr6", settings=s, against=me)],
                 now[find(conds, "lbr6", settings=s, against=ref)])
           for s in LBR6_SETTINGS}
    x4 = x["pooled"]
    waived = bool(r.get("per_dollar_waived"))
    bar = r["per_dollar"] * r["next_cost"][st["label"]] / r["ratio"]
    out = [{"name": f"x4 - {r['z']} SE > {r['no_worse']} (not shown worse than Mark 3's "
                    f"4,096M)", "value": lower(x4, r["z"]), "bar": r["no_worse"],
            "holds": lower(x4, r["z"]) > r["no_worse"], "figure": x4}]
    gain = r.get("x4_gain")
    if gain is not None:        # Kevin, 15 Dec 2026 (the review's S3): merged limps must gain
        what = f"x4 > {gain['above']}" if gain["z"] == 0 \
            else f"x4 - {gain['z']} SE > {gain['above']}"
        out.append({"name": f"{what} (merged limps ahead of Mark 3's 4,096M; Kevin, 15 Dec)",
                    "value": lower(x4, gain["z"]), "bar": gain["above"],
                    "holds": lower(x4, gain["z"]) > gain["above"], "figure": x4})
    out += exploiter_conditions(r, des, "against R+")
    if waived:
        out.append({"name": "g0 > 0 (per-dollar part waived)", "value": g0["bb100"], "bar": 0.0,
                    "holds": g0["bb100"] > 0, "figure": g0})
    else:
        out.append({"name": f"{r['ratio']} g0 >= {r['per_dollar']} x "
                            f"${r['next_cost'][st['label']]}", "value": g0["bb100"], "bar": bar,
                    "holds": r["ratio"] * g0["bb100"] >= r["per_dollar"]
                    * r["next_cost"][st["label"]], "figure": g0})
    go = all(c["holds"] for c in out)
    return {"rule": "m4", "conditions": out, "decision": "continue" if go else "stop",
            "result": None if go else me, "br6": False if not go else None,
            "x4": x4, "x4_reading": "ahead" if x4["bb100"] >= r["z"] * x4["se"]
            else "no clear difference", "g0": g0, "d": d["pooled"], "de": des}


def rule_doubling(cfg: dict, st: dict, now: dict, prev_st: dict, prev: dict, last: bool) -> dict:
    r = cfg["rules"]
    conds, pconds = st["conditions"], prev_st["conditions"]
    me, half, ref = st["agent"], prev_st["agent"], cfg["reference"]
    d = now[find(conds, "compare", other=me, base=ref)]
    d_prev = prev[find(pconds, "compare", other=half, base=ref)]
    g = paired(d["_got"], d_prev["_got"])["pooled"]
    dde = {s: de(now[find(conds, "lbr6", settings=s, against=me)],
                 prev[find(pconds, "lbr6", settings=s, against=half)])
           for s in LBR6_SETTINGS}
    exploiters = exploiter_conditions(r, dde, f"{me} minus {half}")
    held = all(c["holds"] for c in exploiters)
    waived = bool(r.get("per_dollar_waived"))
    out = list(exploiters)
    if last:
        gain = None
    elif waived:
        gain = {"name": "g > 0 (per-dollar part waived)", "value": g["bb100"], "bar": 0.0,
                "holds": g["bb100"] > 0, "figure": g}
    else:
        cost = r["next_cost"][st["label"]]
        gain = {"name": f"{r['ratio']} g >= {r['per_dollar']} x ${cost}", "value": g["bb100"],
                "bar": r["per_dollar"] * cost / r["ratio"],
                "holds": r["ratio"] * g["bb100"] >= r["per_dollar"] * cost, "figure": g}
    if gain is not None:
        out.append(gain)
    go = not last and gain["holds"] and held
    result = None if go else (me if g["bb100"] > 0 and held else half)
    return {"rule": "last" if last else "doubling", "conditions": out,
            "decision": "continue" if go else "stop", "result": result,
            "br6": None if go else True, "g": g, "d": d["pooled"], "de_change": dde,
            "last_stage": last}


def against_reference(cfg: dict, results: str, st: dict, now: dict) -> dict:
    """De(s) against R+ at a doubling, a report and never a rule: each doubling bounds only its
    own change, De(s) - De(s/2), so this shows what they add up to (review M6). The stage's
    exploiter rows are paired with those against R+ that M4 read (A0's fr and wr: the same
    deals), so nothing is played for it. A figure it can't make is reported as an error and
    leaves the reading as it is."""
    m4 = [x for x in stages(cfg) if x["rule"] == "m4"]
    if len(m4) != 1:
        return {"error": f"{len(m4)} stages with rule m4"}
    try:
        at = figures(cfg, results, m4[0]["label"])
        return {s: de(now[find(st["conditions"], "lbr6", settings=s, against=st["agent"])],
                      at[find(m4[0]["conditions"], "lbr6", settings=s,
                              against=cfg["reference"])])
                for s in LBR6_SETTINGS}
    except ReadError as e:
        return {"error": str(e)}


def rule_a0(cfg: dict, st: dict, now: dict) -> dict:
    r = cfg["rules"]
    conds = st["conditions"]
    ref, m4, m2 = cfg["reference"], cfg["candidates"][0], cfg["candidates"][1]
    first, repeat = [k for k, c in conds.items() if c["kind"] == "compare" and c["other"] == m4
                     and c["base"] == ref]
    if conds[first]["seed"] > conds[repeat]["seed"]:
        first, repeat = repeat, first
    d4, d4r = now[first], now[repeat]
    d2 = now[find(conds, "compare", other=m2, base=ref)]
    g = paired(d4["_got"], d2["_got"])["pooled"]
    de4 = {s: de(now[find(conds, "lbr6", settings=s, against=m4)],
                 now[find(conds, "lbr6", settings=s, against=ref)])
           for s in LBR6_SETTINGS}
    de2 = {s: de(now[find(conds, "lbr6", settings=s, against=m2)],
                 now[find(conds, "lbr6", settings=s, against=ref)])
           for s in LBR6_SETTINGS}
    z = r["z"]
    c4 = [{"name": f"d4 >= {z} SE", "value": d4["pooled"]["bb100"],
           "bar": z * d4["pooled"]["se"], "holds": lower(d4["pooled"], z) >= 0},
          {"name": f"d4' >= {z} SE (the repeat)", "value": d4r["pooled"]["bb100"],
           "bar": z * d4r["pooled"]["se"], "holds": lower(d4r["pooled"], z) >= 0}]
    c4 += exploiter_conditions(r, de4, "against 4,096M")
    c2 = [{"name": f"d2 >= {z} SE", "value": d2["pooled"]["bb100"],
           "bar": z * d2["pooled"]["se"], "holds": lower(d2["pooled"], z) >= 0}]
    c2 += exploiter_conditions(r, de2, "against 2,048M")
    if all(c["holds"] for c in c4):
        base = {"candidate": m4, "note": "4,096M is the base candidate"}
    elif all(c["holds"] for c in c2):
        base = {"candidate": m2, "note": "2,048M: a candidate pending a repeat"}
    else:
        base = {"candidate": None, "note": "neither: R+ stays the comparator"}
    d4p = d4["pooled"]
    return {"rule": "a0", "conditions_4096": c4, "conditions_2048": c2, "base": base,
            "d4": d4p, "d4_repeat": d4r["pooled"], "d2": d2["pooled"], "g": g, "de_4096": de4,
            "de_2048": de2,
            "not_shown_stronger": bool(0 < d4p["bb100"] < z * d4p["se"]),
            "to_kevin": bool(0 < d4p["bb100"] < z * d4p["se"])}


def rule_final(cfg: dict, st: dict, now: dict) -> dict:
    r = cfg["rules"]
    conds = st["conditions"]
    f_key, base = cfg["candidates"][0], cfg["reference"]
    first, repeat = [k for k, c in conds.items() if c["kind"] == "compare" and c["other"] == f_key
                     and c["base"] == base]
    if conds[first]["seed"] > conds[repeat]["seed"]:
        first, repeat = repeat, first
    y, y2 = now[first]["pooled"], now[repeat]["pooled"]
    des = {s: de(now[find(conds, "lbr6", settings=s, against=f_key)],
                 now[find(conds, "lbr6", settings=s, against=base)])
           for s in LBR6_SETTINGS}
    z = r["z"]
    out = [{"name": f"y >= {z} SE", "value": y["bb100"], "bar": z * y["se"],
            "holds": lower(y, z) >= 0},
           {"name": f"y' >= {z} SE (the repeat)", "value": y2["bb100"], "bar": z * y2["se"],
            "holds": lower(y2, z) >= 0}]
    out += exploiter_conditions(r, des, "against the base")
    ok = all(c["holds"] for c in out)
    return {"rule": "final", "conditions": out, "y": y, "y_repeat": y2, "de": des,
            "base_candidate": f_key if ok else None,
            "note": "F is S1b's base candidate" if ok else "reported; the current base stays"}


def read_stage(cfg: dict, results: str, label: str) -> dict:
    """A stage's figures and its rule's outcome (the job keeps it; never read twice there)."""
    st = dict(stage_of(cfg, label))
    st["agent"] = (cfg.get("stage_agents") or {}).get(label)
    now = figures(cfg, results, label)
    out = {"format": "s1b-bp2-reading/1", "stage": label, "iterations": st["iterations"],
           "rule": st["rule"], "figures": public(now)}
    p = previous(cfg, label)
    if st["rule"] in ("m4", "doubling", "last"):
        p = dict(p)
        p["agent"] = cfg["stage_agents"][p["label"]]
        prev = figures(cfg, results, p["label"])
    if st["rule"] == "m2":
        out["outcome"] = {"rule": "m2", "decision": "continue", "result": None, "br6": None}
    elif st["rule"] == "m4":
        out["outcome"] = rule_m4(cfg, st, now, p, prev)
    elif st["rule"] in ("doubling", "last"):
        out["outcome"] = rule_doubling(cfg, st, now, p, prev, st["rule"] == "last")
        out["outcome"]["de_against_reference"] = against_reference(cfg, results, st, now)
    elif st["rule"] == "a0":
        out["outcome"] = rule_a0(cfg, st, now)
    elif st["rule"] == "final":
        out["outcome"] = rule_final(cfg, st, now)
    else:
        raise ReadError(f"rule {st['rule']}")
    out["unreplayable"] = {cond: (f.get("counts") or {}).get("agent", {}).get("unreplayable", 0)
                           for cond, f in now.items() if f["kind"] == "compare"}
    return out


def complete(results: str, cfg: dict, label: str) -> bool:
    return all(os.path.exists(os.path.join(results, f"{PREFIX}{n}.done.json"))
               for n in all_shards(cfg, label))


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.s1b_bp2.read",
                                 description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--results", required=True, help="the s1b-bp2-* files")
    ap.add_argument("--stage", help="one stage's label (default: every complete stage)")
    a = ap.parse_args(argv)
    cfg = load(a.config)
    labels = [a.stage] if a.stage else [st["label"] for st in stages(cfg)
                                        if complete(a.results, cfg, st["label"])]
    out = {"stages": {}}
    for label in labels:
        out["stages"][label] = read_stage(cfg, a.results, label)
        if out["stages"][label]["outcome"].get("decision") == "stop":
            break
    json.dump(out, sys.stdout, indent=1, sort_keys=True, default=str)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
