"""Route L's x4 split by where the two files part and by who limped (item 9, step 2), $0.

Route L's x4 condition is L4096 (merged limps, 4,096M) against Mark 3's 4,096M file
(M4096: limps from the small blind only) at the seven tuning tables, 120,000 hands a table,
+4.61 +- 0.45 bb/100 (Route L's M4 reading). This script says where that figure comes from:

- from Route L's own limps from UTG and HJ (seats L2 = `limited:co+btn+sb:2` may not limp);
- from its limps from CO, BTN and SB (seats L2 keeps);
- from pots a bot limped first;
- or from hands with no limp but the small blind's (file differences any limp rule shares).

It uses the judged run's diagnosis method (`../../r0_search/DIAGNOSIS.md`): each hand's recorded
figure (the reader's per-hand `resampled`, the replayed-6 luck-adjusted difference) goes, whole,
to the first decision where the two files part. Every split adds up to the recorded total; each
part is bb/100 over all hands, with a cluster SE whose units are the decks (as
`tools/s1b_bp2/read.py`'s cluster(), a deck without a hand in the part counting 0).

Both files are Rust strategies drawing with keyed randomness, so nothing has to be searched for:
the hand is played again exactly as compare.py played it (Mark 3 in the app's seat with Route
L asked as its shadow at every decision), which gives the parting decision; where they part,
the hand is played again with Route L, which gives Route L's move there. Both results must
equal the ones the shard recorded (`base_ok`, `other_ok`); they are checked for every hand
replayed.

Usage (python -I, from anywhere; the script finds the repository from its own path):

    # 0. the tests, no engine and no files needed:
    python3 -I x4_split.py --selftest
    #    and a round trip through compare.py with two rule-engine variants (needs the app's
    #    Python packages, not the strategy files; about a minute):
    python3 -I x4_split.py --selftest-replay

    # 1. replay the shards (resumable: a shard whose rows file is complete is skipped):
    python3 -I x4_split.py replay --strategies DIR --tables K200 --out ROWS --jobs 8 SHARD.json ...
    #    a timing test first: the first 60 hands of one shard
    python3 -I x4_split.py replay --strategies DIR --tables K200 --out /tmp/t --limit 60 ONE.json

    # 2. the summary, from the rows (seconds):
    python3 -I x4_split.py summarize --json x4_split.json --text x4_split.txt ROWS/*.rows.jsonl

Commit `x4_split.json` and `x4_split.txt` (small) to `results/`; the rows stay where they are.

INPUT FORMAT (what to look for)

The shards are compare.py's `--save` files, one table and 600 hands each, written by
tools/s1b_bp2/job.py and stored by the run as

    <results>/s1b-bp2-s4096-x-<table>-<k>.json      k = 000 to 199, 7 tables: 1,400 files

(`.done.json` and `.out` files beside them are ignored; a directory argument is searched for
`*-x-*.json`). Each is JSON:

    {"args": {"other": "blueprint:route-l-4096000000.bps?tables=<k200>&read=never-all-in+near-all-in&map=1",
              "base":  "blueprint:strategy-4096000000.bps?tables=<k200>&read=never-all-in+near-all-in&map=1",
              "hands": 600, "tables": "<table>", "seed": 1302961 + <the table's index>,
              "first_hand": 600 k, "method": "duplicate", "players": 6, "stacks": "even",
              "deep": false, "profiles": false, "sessions": 0, "short_raise": false, ...},
     "tables": {"<table>": {"hand_index": [k per hand], "decks": [...], "base": [...],
                            "other": [...], "diffs": [...], "resampled": [...],
                            "resampled_raw": [...], ...}}}

The tables' order (index 0 to 6): mixed, stations, nits, tags, lags, maniacs, fish247
(route-l.json, `tables_run`). The script checks every field it relies on and stops on a
shard that isn't a duplicate six-max comparison without profiles or sessions.

The strategy files: `--strategies DIR` is a folder holding both under the names the shards
record (`strategy-4096000000.bps`, Mark 3's 4,096M, 5,881,958,700 bytes; and
`route-l-4096000000.bps`, Route L's 4,096M), or give each with `--base-file` and
`--other-file`. `--tables` is the k200 tables' folder (flop.abs, turn.abs, river.abs; their
sha256 are checked against route-l.json's). The files are memory-mapped (`map=1`), so RAM is
used as the hands touch them. The Python code must be the run's: compare.py, simulate.py,
hidden.py, luck.py, advice.py and hands.py are checked against route-l.json's sha256 (all six
match this branch); the engine bindings (`pokerscribe_engine`) must be built from a commit
whose strategy reading is the run's, which the exact-result checks confirm hand by hand.

Hands whose recorded difference, replayed-6 figure and raw replayed figure are all exactly 0
add 0 to every part, so they are not replayed unless `--replay-all` (they still count in every
denominator). A hand that was replayed but whose results don't match the record keeps its
figure under the part "(unverified)", so the parts still add up.

THE SPLIT (fixed here before any row was read)

For a hand that parts at the app's decision j: the preflop actions before j (seat, bot or the
agent, fold/check/call/raise) are the same in both plays. A limp is a call of the big blind
before anyone raised (the small blind's complete is one, the big blind's check is not; lbr6's
`lines.rs`). Route L's own limp is its move at j when that is such a call.

- `part`: what j was.
  - Before the flop with no raise before j:
    - first in: `Route L limps first in (<seat>)`, `Mark 3 limps first in (<seat>), Route L
      doesn't`, or `first in, neither limps`;
    - behind limps (the small blind's complete included): `Route L over-limps behind
      limpers`, `Mark 3 over-limps, Route L doesn't`, or `behind limpers, neither limps`.
  - Before the flop facing a raise: `facing a raise, after a limp` or `facing a raise, no limp
    before`.
  - After the flop: `after the flop, <line>`, the preflop line both plays took (lbr6's lines:
    sb-limped, limped, limp-raised, raised).
- `tree`: the limps through j (those before j, and Route L's own at j): none or the small
  blind's alone: `S's tree` (Mark 3's rule, L2's and M's alike); every limper in CO, BTN or SB
  and at most two: `L2's tree`; otherwise (a limper in UTG or HJ, or three or more):
  `off L2's tree`.
- `group`, the headline: `never parted`; `no limp but the SB's` (tree S); `Route L's own limp
  parts them, on L2's tree`; `... off L2's tree`; `a limp before the parting, on L2's tree`;
  `... off L2's tree`.
- `who`: whose limps they were: nobody, the small blind's only, the bots', Route L's, or both.

L2's share: `kept` is the two L2's-tree groups, `lost` the two off-tree groups, and the share
kept / (kept + lost), its SE by the ratio's linearization over decks. It assumes that L2 would
play like L4096 where its tree has the line and like Mark 3 where it doesn't; both are
approximations (L2 trains its own strategy), so the share is a guide for item 8's expected
value, not a measurement of L2.
"""
from __future__ import annotations

import argparse
import collections
import glob
import hashlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
for p in (ROOT, os.path.join(ROOT, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

ROUTE_L = os.path.join(ROOT, "docs", "research", "runs", "s1b", "blueprint2", "route_l", "route-l.json")
POSITIONS = ["BTN", "SB", "BB", "UTG", "HJ", "CO"]  # simulate.POSITIONS, by seat offset from the button
TABLES_RUN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
HANDS_A_TABLE = 120000  # the x condition's hands a table: 200 shards of 600
X_SEED = 1302961  # the x condition's seed (route-l.json, stage s4096); a table's is X_SEED + its index
L2_SEATS = {"CO", "BTN", "SB"}
L2_MOST = 2
CHECKED_CODE = ("tools/compare.py", "tools/simulate.py", "tools/hidden.py", "tools/luck.py",
                "app/poker/advice.py", "app/poker/hands.py")
GROUPS = ["never parted", "no limp but the SB's",
          "Route L's own limp parts them, on L2's tree", "Route L's own limp parts them, off L2's tree",
          "a limp before the parting, on L2's tree", "a limp before the parting, off L2's tree",
          "zero, not replayed", "(unverified)"]
KEPT = GROUPS[2], GROUPS[4]
LOST = GROUPS[3], GROUPS[5]
EPS = 1e-9


# --- one hand: the actions, the row ------------------------------------------------------------

def actions(rec: dict) -> list:
    """A play's decisions in order, from simulate's stats["last"]: [board cards, seat, "agent"
    or "bot", fold/check/call/raise, the spot's index for the agent's]."""
    n = len(rec["seats"])
    button = (rec["me"] - POSITIONS.index(rec["pos"])) % n
    out = []
    for ev, idx in rec["events"]:
        if ev == "app":
            s = rec["spots"][idx]
            out.append([s["board_len"], s["pos"], "agent", s["move"], idx])
        elif ev == "bot":
            b = rec["bot_decisions"][idx]
            out.append([len(b["board"]), POSITIONS[(b["i"] - button) % n], "bot", b["action"][0], None])
    return out


def preflop_line(acts: list, saw_flop: bool) -> str:
    """lbr6's preflop line (engine/crates/lbr6/src/lines.rs) from a play's actions."""
    limps, raised, limp_raised = [], False, False
    for board, pos, _, kind, _ in acts:
        if board:
            break
        if kind == "raise":
            if not raised and any(p != "SB" for p in limps):
                limp_raised = True
            raised = True
        elif kind == "call" and not raised:
            limps.append(pos)
    if not saw_flop:
        return "no-flop"
    if not raised:
        return "limped" if any(p != "SB" for p in limps) else "sb-limped"
    return "limp-raised" if limp_raised else "raised"


def hand_row(rec_a: dict, rec_b) -> dict:
    """What the split needs from a hand's two plays (rec_b None when they never parted)."""
    acts_a = actions(rec_a)
    line_a = preflop_line(acts_a, len(rec_a["final_board"]) >= 3)
    j = rec_a["diverge_at"]
    row = {"pos": rec_a["pos"], "diverged": j is not None, "line_base": line_a}
    if j is None:
        return row
    cut = next(i for i, a in enumerate(acts_a) if a[4] == j)
    before = acts_a[:cut]
    acts_b = actions(rec_b)
    b, o = rec_a["spots"][j], rec_b["spots"][j]
    row["same_before"] = ([a[:4] for a in acts_b[:cut]] == [a[:4] for a in before]
                          and len(acts_b) > cut and acts_b[cut][4] == j
                          and all(o[x] == b[x] for x in ("street", "pos", "situation")))
    row["split"] = {"street": b["street"], "situation": b["situation"], "facing": b["facing"],
                    "players": b["players"], "pot_bb": round(b["pot_bb"], 4),
                    "to_call_bb": round(b["to_call_bb"], 4),
                    "base": [b["move"], round(b["to_bb"], 4)], "other": [o["move"], round(o["to_bb"], 4)]}
    row["before"] = [a[:4] for a in before if a[0] == 0]
    row["line_other"] = preflop_line(acts_b, len(rec_b["final_board"]) >= 3)
    return row


# --- the split's keys ---------------------------------------------------------------------------

def limps_through(row: dict):
    """The limps (seat, who) before the parting decision and Route L's own at it; whether
    anyone raised before it; whether Route L's move at it is a limp."""
    limps, raised = [], False
    for _, pos, who, kind in row["before"]:
        if kind == "raise":
            raised = True
        elif kind == "call" and not raised:
            limps.append((pos, who))
    sp = row["split"]
    own = sp["street"] == "preflop" and not raised and sp["other"][0] == "call"
    if own:
        limps.append((row["pos"], "agent"))
    return limps, raised, own


def part(row: dict) -> str:
    if not row.get("replayed", True):
        return "zero, not replayed"
    if not row["diverged"]:
        return "never parted"
    sp = row["split"]
    limps, raised, own = limps_through(row)
    prior = limps[:-1] if own else limps
    if sp["street"] == "preflop" and not raised:
        base_limp = sp["base"][0] == "call"
        if not prior:
            if own:
                return f"Route L limps first in ({row['pos']})"
            if base_limp:
                return f"Mark 3 limps first in ({row['pos']}), Route L doesn't"
            return "first in, neither limps"
        if own:
            return "Route L over-limps behind limpers"
        if base_limp:
            return "Mark 3 over-limps, Route L doesn't"
        return "behind limpers, neither limps"
    if sp["street"] == "preflop":
        return "facing a raise, after a limp" if prior else "facing a raise, no limp before"
    return f"after the flop, {row['line_base']}"


def tree(row: dict) -> str:
    if not row.get("replayed", True) or not row["diverged"]:
        return "-"
    seats = [p for p, _ in limps_through(row)[0]]
    if not seats or seats == ["SB"]:
        return "S's tree"
    if all(p in L2_SEATS for p in seats) and len(seats) <= L2_MOST:
        return "L2's tree"
    return "off L2's tree"


def who(row: dict) -> str:
    if not row.get("replayed", True) or not row["diverged"]:
        return "-"
    limps = limps_through(row)[0]
    if not limps:
        return "nobody limped"
    if all(p == "SB" for p, _ in limps):
        return "the SB's complete only"
    agent = any(w == "agent" for _, w in limps)
    bots = any(w == "bot" and p != "SB" for p, w in limps)
    return "Route L's and bots'" if agent and bots else ("Route L's" if agent else "bots'")


def verified(row: dict) -> bool:
    if not row.get("replayed", True):
        return True
    return row["base_ok"] and row["other_ok"] and (not row["diverged"] or row["same_before"])


def group(row: dict) -> str:
    if not verified(row):
        return "(unverified)"
    p = part(row)
    if p in ("zero, not replayed", "never parted"):
        return p
    t = tree(row)
    if t == "S's tree":
        return "no limp but the SB's"
    own = limps_through(row)[2]
    on = t == "L2's tree"
    if own:
        return GROUPS[2] if on else GROUPS[3]
    return GROUPS[4] if on else GROUPS[5]


def key_or_unverified(fn):
    return lambda r: fn(r) if verified(r) else "(unverified)"


# --- figures -------------------------------------------------------------------------------------

def cluster(cells: dict, units: list, n: int) -> tuple:
    """bb/100 over n hands and the cluster SE over `units` (decks), as read.py's cluster()."""
    g = len(units)
    vals = [cells.get(u, 0.0) for u in units]
    m = sum(vals) / n
    per = n / g
    ss = sum((x - per * m) ** 2 for x in vals)
    return 100 * m, 100 * math.sqrt(ss * g / max(1, g - 1)) / n


def ratio(num: dict, den: dict, units: list):
    """sum(num) / sum(den) and its SE by linearization over units."""
    t = sum(den.get(u, 0.0) for u in units)
    if abs(t) < EPS:
        return None, None
    r = sum(num.get(u, 0.0) for u in units) / t
    g = len(units)
    z = [num.get(u, 0.0) - r * den.get(u, 0.0) for u in units]
    zm = sum(z) / g
    return r, math.sqrt(sum((x - zm) ** 2 for x in z) * g / max(1, g - 1)) / abs(t)


def split(rows: list, keyfn, units: list, n: int) -> list:
    cells = collections.defaultdict(lambda: collections.defaultdict(float))
    count = collections.Counter()
    for r in rows:
        k = keyfn(r)
        cells[k][(r["table"], r["deck"])] += r["resampled"]
        count[k] += 1
    out = []
    for k, c in cells.items():
        bb, se = cluster(c, units, n)
        out.append({"part": k, "bb100": round(bb, 3), "se": round(se, 3), "hands": count[k]})
    out.sort(key=lambda x: -abs(x["bb100"]))
    return out


def summarize_rows(rows: list) -> dict:
    """Every figure the summary prints, from the replayed rows."""
    units = sorted({(r["table"], r["deck"]) for r in rows})
    n = len(rows)
    out = {"hands": n, "decks": len(units)}
    per_deck = collections.Counter((r["table"], r["deck"]) for r in rows)
    out["decks_not_six_hands"] = sum(1 for v in per_deck.values() if v != 6)
    rep = [r for r in rows if r.get("replayed", True)]
    out["checks"] = {
        "replayed": len(rep), "not_replayed_zero": n - len(rep),
        "diverged": sum(1 for r in rep if r["diverged"]),
        "base_mismatch": sum(1 for r in rep if not r["base_ok"]),
        "other_mismatch": sum(1 for r in rep if not r["other_ok"]),
        "before_mismatch": sum(1 for r in rep if r["diverged"] and not r["same_before"]),
        "unverified": sum(1 for r in rows if not verified(r))}
    total = collections.defaultdict(float)
    for r in rows:
        total[(r["table"], r["deck"])] += r["resampled"]
    bb, se = cluster(total, units, n)
    out["total"] = {"bb100": round(bb, 3), "se": round(se, 3)}
    out["per_table"] = {}
    for tb in sorted({r["table"] for r in rows}, key=lambda t: TABLES_RUN.index(t) if t in TABLES_RUN else 99):
        tr = [r for r in rows if r["table"] == tb]
        tu = [u for u in units if u[0] == tb]
        c = collections.defaultdict(float)
        for r in tr:
            c[(r["table"], r["deck"])] += r["resampled"]
        b2, s2 = cluster(c, tu, len(tr))
        out["per_table"][tb] = {"bb100": round(b2, 3), "se": round(s2, 3), "hands": len(tr),
                                "by_group": split(tr, group, tu, len(tr))}
    out["by_group"] = split(rows, group, units, n)
    out["by_part"] = split(rows, key_or_unverified(part), units, n)
    out["by_part_and_tree"] = split(rows, key_or_unverified(lambda r: f"{part(r)} | {tree(r)}"), units, n)
    out["by_who"] = split(rows, key_or_unverified(who), units, n)
    out["by_group_and_who"] = split(rows, key_or_unverified(lambda r: f"{group(r)} | {who(r)}"), units, n)
    out["by_position"] = split(rows, key_or_unverified(lambda r: r.get("pos", "-")), units, n)
    out["by_group_and_position"] = split(rows, key_or_unverified(lambda r: f"{group(r)} | {r.get('pos', '-')}"), units, n)
    out["by_line_other"] = split(rows, key_or_unverified(
        lambda r: r.get("line_other", "-") if r.get("replayed", True) and r["diverged"] else "-"), units, n)
    kept, lost, both = (collections.defaultdict(float) for _ in range(3))
    for r in rows:
        g = group(r)
        u = (r["table"], r["deck"])
        if g in KEPT:
            kept[u] += r["resampled"]
            both[u] += r["resampled"]
        elif g in LOST:
            lost[u] += r["resampled"]
            both[u] += r["resampled"]
    share, share_se = ratio(kept, both, units)
    out["l2"] = {"kept": dict(zip(("bb100", "se"), (round(x, 3) for x in cluster(kept, units, n)))),
                 "lost": dict(zip(("bb100", "se"), (round(x, 3) for x in cluster(lost, units, n)))),
                 "limp_parts": dict(zip(("bb100", "se"), (round(x, 3) for x in cluster(both, units, n)))),
                 "share_kept": None if share is None else round(share, 4),
                 "share_kept_se": None if share_se is None else round(share_se, 4)}
    return out


def text_report(s: dict) -> str:
    L = []
    c = s["checks"]
    L.append("Route L's x4 split (L4096 minus Mark 3's 4,096M), bb/100 over all hands, SE over decks")
    L.append("")
    L.append(f"hands {s['hands']:,}, decks {s['decks']:,} (decks without six hands: {s['decks_not_six_hands']})")
    L.append(f"replayed {c['replayed']:,} (zero figure, not replayed {c['not_replayed_zero']:,}); parted "
             f"{c['diverged']:,}")
    L.append(f"checks: base results differ {c['base_mismatch']}, Route L's results differ {c['other_mismatch']}, "
             f"actions before the parting differ {c['before_mismatch']}; unverified hands {c['unverified']}")
    L.append("")
    t = s["total"]
    L.append(f"TOTAL {t['bb100']:+.2f} +- {t['se']:.2f}   (Route L's M4 reading: +4.61 +- 0.45)")
    for tb, v in s["per_table"].items():
        short = "" if v["hands"] == HANDS_A_TABLE else f"   NOT the run's {HANDS_A_TABLE:,} hands"
        L.append(f"  {tb:9s} {v['bb100']:+7.2f} +- {v['se']:5.2f}  ({v['hands']:,} hands){short}")
    missing = [tb for tb in TABLES_RUN if tb not in s["per_table"]]
    if missing:
        L.append(f"  tables missing: {', '.join(missing)}")
    L.append("")

    def block(title, items, width=58):
        L.append(title)
        for x in items:
            L.append(f"  {x['part'][:width]:{width}s} {x['bb100']:+7.2f} +- {x['se']:5.2f}  {x['hands']:>8,}")
        L.append("")

    order = {g: i for i, g in enumerate(GROUPS)}
    block("BY GROUP", sorted(s["by_group"], key=lambda x: order.get(x["part"], 99)))
    l2 = s["l2"]
    L.append("L2 (limited:co+btn+sb:2), on the assumption in the script's notes:")
    L.append(f"  kept (L2's tree)     {l2['kept']['bb100']:+7.2f} +- {l2['kept']['se']:.2f}")
    L.append(f"  lost (off its tree)  {l2['lost']['bb100']:+7.2f} +- {l2['lost']['se']:.2f}")
    L.append(f"  every limp part      {l2['limp_parts']['bb100']:+7.2f} +- {l2['limp_parts']['se']:.2f}")
    if l2["share_kept"] is not None:
        L.append(f"  share kept           {l2['share_kept']:.3f} +- {l2['share_kept_se']:.3f}")
    L.append("")
    block("BY PART (where the files part)", s["by_part"])
    block("BY PART AND TREE", s["by_part_and_tree"], 72)
    block("BY WHO LIMPED (through the parting decision)", s["by_who"])
    block("BY GROUP AND WHO", s["by_group_and_who"], 72)
    block("BY THE APP'S SEAT", s["by_position"])
    block("BY GROUP AND SEAT", s["by_group_and_position"], 72)
    block("BY ROUTE L'S PREFLOP LINE (hands that parted)", s["by_line_other"])
    L.append("BY GROUP AND TABLE")
    for tb, v in s["per_table"].items():
        L.append(f"  {tb}")
        for x in sorted(v["by_group"], key=lambda x: order.get(x["part"], 99)):
            L.append(f"    {x['part'][:56]:56s} {x['bb100']:+7.2f} +- {x['se']:5.2f}  {x['hands']:>7,}")
    return "\n".join(L) + "\n"


# --- the replay ----------------------------------------------------------------------------------

def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def remap(agent: str, file_path, tables) -> str:
    """The shard's agent string with the strategy file and the tables' folder moved."""
    assert agent.startswith("blueprint:"), agent
    body = agent[len("blueprint:"):]
    path, _, query = body.partition("?")
    parts = []
    for kv in query.split("&") if query else []:
        k, _, v = kv.partition("=")
        if k == "tables" and tables:
            v = tables
        parts.append(f"{k}={v}")
    return f"blueprint:{file_path or path}" + ("?" + "&".join(parts) if parts else "")


def shard_paths(args: list) -> list:
    out = []
    for a in args:
        if os.path.isdir(a):
            out += sorted(p for p in glob.glob(os.path.join(a, "*-x-*.json"))
                          if not p.endswith(".done.json"))
        else:
            out += sorted(p for p in glob.glob(a) if not p.endswith(".done.json"))
    return out


def rows_path(out_dir: str, shard: str) -> str:
    return os.path.join(out_dir, os.path.basename(shard)[:-len(".json")] + ".rows.jsonl")


def complete(path: str) -> bool:
    try:
        with open(path) as f:
            last = None
            for line in f:
                last = line
        if last is None:
            return False
        d = json.loads(last)
        return d.get("done") is True and not d.get("limit")  # a timing run (--limit) is never complete
    except (OSError, ValueError):
        return False


def check_args(a: dict, name: str):
    want = {"method": "duplicate", "players": 6, "profiles": False, "sessions": 0}
    bad = [f"{k}={a.get(k)!r}" for k, v in want.items() if a.get(k, v if k == "sessions" else None) != v]
    if bad:
        raise SystemExit(f"{name}: not a duplicate six-max comparison without profiles or sessions ({', '.join(bad)})")


def replay_shard(task):
    """Replay one shard's hands; write its rows file. Returns (shard, counts, seconds)."""
    shard, out_dir, opts = task
    import compare
    import simulate as sim
    assert sim.POSITIONS == POSITIONS
    t0 = time.time()
    with open(shard) as f:
        saved = json.load(f)
    a = saved["args"]
    name = os.path.basename(shard)
    check_args(a, name)
    sim.SHORT_RAISE = bool(a.get("short_raise", False))
    base = sim.parse_variant(remap(a["base"], opts["base_file"], opts["tables"]) if a["base"].startswith("blueprint:")
                             else a["base"])
    other = sim.parse_variant(remap(a["other"], opts["other_file"], opts["tables"]) if a["other"].startswith("blueprint:")
                              else a["other"])
    depth_bb = 500.0 if a.get("deep") else 100.0
    stacks = a.get("stacks", "even")
    counts = collections.Counter()
    tmp = rows_path(out_dir, shard) + ".tmp"
    with open(tmp, "w") as out:
        for table, d in saved["tables"].items():
            # Runs saved before 23 Dec 2026 name no such option: every table had the same cards.
            seed = compare.table_seed(a["seed"], table, a.get("shared_cards", True))
            sa, sb = compare.new_stats(base, other), compare.new_stats(other)
            sa["profiles"] = None
            idx = d["hand_index"]
            limit = opts["limit"] or len(idx)
            for i, k in enumerate(idx[:limit]):
                dk, r = compare.deal(k, "duplicate", 6)
                if dk != d["decks"][i]:
                    raise SystemExit(f"{name}: hand {k}'s deck {dk}, the record's {d['decks'][i]}")
                row = {"table": table, "k": k, "deck": dk, "rot": r, "resampled": d["resampled"][i],
                       "resampled_raw": d["resampled_raw"][i], "diff": d["diffs"][i],
                       "base": d["base"][i], "other": d["other"][i]}
                zero = row["diff"] == 0 and row["resampled"] == 0 and row["resampled_raw"] == 0
                if zero and not opts["replay_all"]:
                    row["replayed"] = False
                    counts["zero"] += 1
                    out.write(json.dumps(row) + "\n")
                    continue
                sim.clear_advice_cache()
                styles, names = sim.seating(table, seed, dk, 6)
                hand_seed = seed * 100003 + dk
                number = k + 1
                net_a = sim.play_hand(styles, dk % 6, hand_seed, 0, depth_bb, sa, stacks, names, None, number,
                                      rotate=r, keyed=True)[0] / sim.BB
                rec_a = sa["last"]
                rec_b = None
                if sa["diverged"]:
                    net_b = sim.play_hand(styles, dk % 6, hand_seed, 0, depth_bb, sb, stacks, names, None, number,
                                          rotate=r, keyed=True)[0] / sim.BB
                    rec_b = sb["last"]
                else:
                    net_b = net_a
                row.update(hand_row(rec_a, rec_b))
                row["replayed"] = True
                row["base_ok"] = abs(net_a - row["base"]) < 1e-9
                row["other_ok"] = abs(net_b - row["other"]) < 1e-9
                counts["replayed"] += 1
                counts["diverged"] += row["diverged"]
                counts["mismatch"] += not (row["base_ok"] and row["other_ok"])
                out.write(json.dumps(row) + "\n")
                if opts["stop_early"] and counts["replayed"] == 20 and counts["mismatch"] >= 10:
                    raise SystemExit(f"{name}: {counts['mismatch']} of the first 20 hands replayed don't match "
                                     "the record: the wrong strategy files, tables or code?")
        out.write(json.dumps({"done": True, "shard": name, "counts": dict(counts), "limit": opts["limit"],
                              "seconds": round(time.time() - t0, 1)}) + "\n")
    os.replace(tmp, rows_path(out_dir, shard))
    return name, dict(counts), time.time() - t0


def check_code():
    with open(ROUTE_L) as f:
        cfg = json.load(f)
    recorded = cfg["sources"]["python"]
    bad = [p for p in CHECKED_CODE if sha256_of(os.path.join(ROOT, p)) != recorded.get(p)]
    return bad, cfg


def cmd_replay(a):
    shards = shard_paths(a.shards)
    if not shards:
        raise SystemExit("no shard files")
    bad, cfg = check_code()
    if bad:
        msg = "these files differ from the run's (route-l.json): " + ", ".join(bad)
        if not a.ignore_code:
            raise SystemExit(msg + " (check out a commit with the run's files, or --ignore-code)")
        print("warning: " + msg, flush=True)
    if a.tables:
        for f, rec in cfg["tables"]["files"].items():
            p = os.path.join(a.tables, f)
            if not os.path.exists(p) or os.path.getsize(p) != rec["bytes"]:
                raise SystemExit(f"{p}: missing or not {rec['bytes']} bytes")
            if not a.no_sha and sha256_of(p) != rec["sha256"]:
                raise SystemExit(f"{p}: sha256 isn't route-l.json's")
    with open(shards[0]) as f:
        a0 = json.load(f)["args"]
    files = {}
    for side, given in (("base", a.base_file), ("other", a.other_file)):
        rec_path = a0[side][len("blueprint:"):].partition("?")[0]
        p = given or (os.path.join(a.strategies, os.path.basename(rec_path)) if a.strategies else rec_path)
        if not os.path.exists(p):
            raise SystemExit(f"{side}: {p} not found (the shards name {rec_path})")
        files[side] = p
        print(f"{side}: {p} ({os.path.getsize(p):,} bytes)", flush=True)
    os.makedirs(a.out, exist_ok=True)
    opts = {"base_file": files["base"], "other_file": files["other"], "tables": a.tables, "limit": a.limit,
            "replay_all": a.replay_all, "stop_early": True}
    todo = [s for s in shards if a.limit or not complete(rows_path(a.out, s))]
    print(f"{len(shards)} shards, {len(shards) - len(todo)} already done, {len(todo)} to replay on {a.jobs} "
          f"processes", flush=True)
    t0, done, hands = time.time(), 0, 0
    tasks = [(s, a.out, opts) for s in todo]
    if a.jobs > 1:
        import multiprocessing as mp
        with mp.get_context("spawn").Pool(a.jobs) as pool:
            results = pool.imap_unordered(replay_shard, tasks)
            for name, counts, secs in results:
                done += 1
                hands += counts.get("replayed", 0) + counts.get("zero", 0)
                el = time.time() - t0
                print(f"[{done}/{len(todo)}] {name}: {counts} in {secs:.0f} s; "
                      f"{hands / el:.1f} hands/s overall, about {el / done * (len(todo) - done) / 60:.0f} min left",
                      flush=True)
    else:
        for t in tasks:
            name, counts, secs = replay_shard(t)
            done += 1
            print(f"[{done}/{len(todo)}] {name}: {counts} in {secs:.0f} s", flush=True)


def load_rows(paths: list) -> list:
    rows = []
    for p in paths:
        for f in sorted(glob.glob(p)) if not os.path.isdir(p) else sorted(glob.glob(os.path.join(p, "*.rows.jsonl"))):
            if not complete(f):
                raise SystemExit(f"{f}: not complete (no done line); replay it again")
            with open(f) as fh:
                rows += [r for r in (json.loads(x) for x in fh) if "done" not in r]
    return rows


def cmd_summarize(a):
    rows = load_rows(a.rows)
    if not rows:
        raise SystemExit("no rows")
    s = summarize_rows(rows)
    s["about"] = ("Route L's x4 (L4096 minus Mark 3's 4,096M) split by where the two files part and by who "
                  "limped; docs/research/runs/s1b/limp_review/design/x4_split.py")
    text = text_report(s)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(s, f, indent=1)
    if a.text:
        with open(a.text, "w") as f:
            f.write(text)
    sys.stdout.write(text)


# --- the tests -----------------------------------------------------------------------------------

def _row(pos, before, street, situation, base, other, val, table="mixed", deck=0, line="raised", **kw):
    r = {"table": table, "k": deck * 6, "deck": deck, "rot": 0, "resampled": val, "resampled_raw": val,
         "diff": val, "base": 0.0, "other": val, "replayed": True, "base_ok": True, "other_ok": True,
         "pos": pos, "diverged": True, "same_before": True, "line_base": line, "line_other": line,
         "before": [[0, p, w, k] for p, w, k in before],
         "split": {"street": street, "situation": situation, "facing": False, "players": 6, "pot_bb": 1.5,
                   "to_call_bb": 1.0, "base": list(base), "other": list(other)}}
    r.update(kw)
    return r


def selftest() -> int:
    F = [("UTG", "bot", "fold"), ("HJ", "bot", "fold"), ("CO", "bot", "fold")]
    cases = [
        # (row, part, tree, group, who)
        (_row("UTG", [], "preflop", "first in", ("fold", 0), ("call", 1), 1.0),
         "Route L limps first in (UTG)", "off L2's tree", GROUPS[3], "Route L's"),
        (_row("BTN", F, "preflop", "first in", ("raise", 2.5), ("call", 1), 2.0),
         "Route L limps first in (BTN)", "L2's tree", GROUPS[2], "Route L's"),
        (_row("CO", [("UTG", "bot", "call"), ("HJ", "bot", "fold")], "preflop", "limpers", ("raise", 4), ("call", 1), 3.0),
         "Route L over-limps behind limpers", "off L2's tree", GROUPS[3], "Route L's and bots'"),
        (_row("BTN", F[:2] + [("CO", "bot", "call")], "preflop", "limpers", ("raise", 5), ("raise", 6), -1.0),
         "behind limpers, neither limps", "L2's tree", GROUPS[4], "bots'"),
        (_row("BTN", [("UTG", "bot", "raise"), ("HJ", "bot", "fold"), ("CO", "bot", "fold"), ("BTN", "agent", "call"),
                      ("SB", "bot", "fold"), ("BB", "bot", "call")], "flop", "checked to", ("check", 0), ("raise", 3), 0.5),
         "after the flop, raised", "S's tree", GROUPS[1], "nobody limped"),
        (_row("BB", F + [("BTN", "bot", "fold"), ("SB", "bot", "call")], "preflop", "limpers", ("check", 0), ("raise", 3), 4.0),
         "behind limpers, neither limps", "S's tree", GROUPS[1], "the SB's complete only"),
        (_row("SB", F[:2] + [("CO", "bot", "call"), ("BTN", "bot", "call")], "preflop", "limpers", ("fold", 0), ("call", 0.5), -2.0),
         "Route L over-limps behind limpers", "off L2's tree", GROUPS[5 - 2], "Route L's and bots'"),
        (_row("HJ", [("UTG", "bot", "call")], "preflop", "limpers", ("call", 1), ("raise", 4), 0.25),
         "Mark 3 over-limps, Route L doesn't", "off L2's tree", GROUPS[5], "bots'"),
        (_row("CO", [("UTG", "bot", "call"), ("HJ", "bot", "raise")], "preflop", "facing a raise", ("fold", 0), ("call", 4), 0.75),
         "facing a raise, after a limp", "off L2's tree", GROUPS[5], "bots'"),
        (_row("CO", [("UTG", "bot", "fold"), ("HJ", "bot", "call")], "flop", "checked to", ("check", 0), ("raise", 2), 1.5,
              line="limped"),
         "after the flop, limped", "off L2's tree", GROUPS[5], "bots'"),
    ]
    fails = 0
    for i, (r, p, t, g, w) in enumerate(cases):
        got = (part(r), tree(r), group(r), who(r))
        if got != (p, t, g, w):
            print(f"case {i}: got {got}, want {(p, t, g, w)}")
            fails += 1
    never = dict(_row("BTN", [], "preflop", "first in", ("fold", 0), ("fold", 0), 0.0, deck=1), diverged=False)
    zero = {k: v for k, v in _row("BTN", [], "preflop", "first in", ("fold", 0), ("fold", 0), 0.0, deck=1).items()
            if k in ("table", "k", "deck", "rot", "resampled", "resampled_raw", "diff", "base", "other")}
    zero["replayed"] = False  # as the replay writes a hand it skips
    bad = dict(_row("BTN", [], "preflop", "first in", ("fold", 0), ("call", 1), 9.0, deck=1), other_ok=False)
    for r, want in ((never, "never parted"), (zero, "zero, not replayed"), (bad, "(unverified)")):
        if group(r) != want:
            print(f"special row: got {group(r)}, want {want}")
            fails += 1
    # hand_row from synthetic plays: BTN with UTG and HJ folding and CO limping
    rec_a = {"seats": [("app", "a")] + [("x", "b")] * 5, "me": 0, "pos": "BTN", "diverge_at": 0,
             "events": [("bot", 0), ("bot", 1), ("bot", 2), ("app", 0), ("bot", 3)],
             "bot_decisions": [{"i": 3, "board": (), "action": ("fold", 0)}, {"i": 4, "board": (), "action": ("fold", 0)},
                               {"i": 5, "board": (), "action": ("call", 2)}, {"i": 1, "board": (), "action": ("fold", 0)}],
             "spots": [{"street": "preflop", "pos": "BTN", "situation": "limpers", "facing": True, "players": 6,
                        "pot_bb": 2.5, "to_call_bb": 1.0, "move": "raise", "to_bb": 5.0, "board_len": 0}],
             "final_board": ()}
    rec_b = json.loads(json.dumps(rec_a))
    rec_b["spots"][0].update(move="call", to_bb=1.0)
    rec_b["final_board"] = ["As", "Kd", "2c"]
    row = hand_row(rec_a, rec_b)
    row.update({"table": "nits", "deck": 2, "resampled": 1.0, "replayed": True, "base_ok": True, "other_ok": True})
    want = ([[0, "UTG", "bot", "fold"], [0, "HJ", "bot", "fold"], [0, "CO", "bot", "call"]],
            "Route L over-limps behind limpers", "L2's tree", "no-flop", "limped", True)
    got = (row["before"], part(row), tree(row), row["line_base"], row["line_other"], row["same_before"])
    if got != want:
        print(f"hand_row: got {got}, want {want}")
        fails += 1
    # the lines
    for acts, saw, want in (([[0, "UTG", "bot", "call"], [0, "BB", "bot", "check"]], True, "limped"),
                            ([[0, "SB", "bot", "call"], [0, "BB", "bot", "check"]], True, "sb-limped"),
                            ([[0, "SB", "bot", "call"], [0, "BB", "bot", "raise"]], True, "raised"),
                            ([[0, "CO", "bot", "call"], [0, "BTN", "bot", "raise"]], True, "limp-raised"),
                            ([[0, "CO", "bot", "raise"]], False, "no-flop")):
        if preflop_line([a + [None] for a in acts], saw) != want:
            print(f"line {acts}: got {preflop_line([a + [None] for a in acts], saw)}, want {want}")
            fails += 1
    # the figures: parts add up to the total, the SE matches a direct computation
    rows = [c[0] for c in cases] + [never, zero, bad]
    for i, r in enumerate(rows):
        r["deck"] = i % 4
        r["table"] = "mixed" if i % 2 else "nits"
    s = summarize_rows(rows)
    total = sum(r["resampled"] for r in rows)
    if abs(s["total"]["bb100"] - round(100 * total / len(rows), 3)) > 1e-6:
        print(f"total {s['total']['bb100']}, want {100 * total / len(rows)}")
        fails += 1
    for key in ("by_group", "by_part", "by_who", "by_position", "by_part_and_tree"):
        add = sum(x["bb100"] for x in s[key])
        if abs(add - s["total"]["bb100"]) > 0.01:
            print(f"{key} adds to {add}, total {s['total']['bb100']}")
            fails += 1
    units = sorted({(r["table"], r["deck"]) for r in rows})
    cells = collections.Counter()
    for r in rows:
        cells[(r["table"], r["deck"])] += r["resampled"]
    g, n = len(units), len(rows)
    mean = sum(cells.values()) / n
    se = 100 * math.sqrt(sum((cells[u] - n / g * mean) ** 2 for u in units) * g / (g - 1)) / n
    if abs(se - s["total"]["se"]) > 1e-3:
        print(f"SE {s['total']['se']}, want {se}")
        fails += 1
    kept = sum(r["resampled"] for r in rows if group(r) in KEPT)
    lost = sum(r["resampled"] for r in rows if group(r) in LOST)
    if abs(s["l2"]["share_kept"] - round(kept / (kept + lost), 4)) > 1e-6:
        print(f"share {s['l2']['share_kept']}, want {kept / (kept + lost)}")
        fails += 1
    if abs(s["l2"]["kept"]["bb100"] + s["l2"]["lost"]["bb100"] - s["l2"]["limp_parts"]["bb100"]) > 0.01:
        print("kept + lost isn't every limp part")
        fails += 1
    # the agent strings
    ag = "blueprint:strategy-4096000000.bps?tables=/opt/x/k200&read=never-all-in+near-all-in&map=1"
    want = "blueprint:/mac/s/strategy-4096000000.bps?tables=/mac/k200&read=never-all-in+near-all-in&map=1"
    if remap(ag, "/mac/s/strategy-4096000000.bps", "/mac/k200") != want:
        print(f"remap: {remap(ag, '/mac/s/strategy-4096000000.bps', '/mac/k200')}")
        fails += 1
    text_report(s)
    print("selftest: " + ("passed" if not fails else f"{fails} failed"))
    return 1 if fails else 0


def selftest_replay() -> int:
    """compare.py with two rule-engine variants on 24 hands, saved; the replay must reproduce
    every recorded result and find the parting decisions. Seed 1,316,323 (this lane's dry-run
    seed; a test, nothing read)."""
    import subprocess
    import tempfile
    work = tempfile.mkdtemp(prefix="x4split-")
    save = os.path.join(work, "t-x-mixed-000.json")
    cmd = [sys.executable, "-I", os.path.join(ROOT, "tools", "compare.py"), '{"stab": 0.0, "bet_size": 0.5}', "24",
           "--base", "{}", "--tables", "mixed", "--seed", "1316323", "--jobs", "1", "--save", save]
    subprocess.run(cmd, check=True, cwd=work, stdout=subprocess.DEVNULL)
    opts = {"base_file": None, "other_file": None, "tables": None, "limit": 0, "replay_all": True,
            "stop_early": False}
    name, counts, _ = replay_shard((save, work, opts))
    rows = load_rows([rows_path(work, save)])
    s = summarize_rows(rows)
    with open(save) as f:
        rec = json.load(f)["tables"]["mixed"]
    fails = 0
    if counts.get("mismatch", 0) or s["checks"]["unverified"]:
        print(f"replay: {counts}, {s['checks']}")
        fails += 1
    missed = sum(1 for r in rows if r["diff"] != 0 and not r["diverged"])
    if missed or not counts.get("diverged"):
        print(f"parted {counts.get('diverged')}; {missed} hands with a nonzero difference didn't part")
        fails += 1
    want = 100 * sum(rec["resampled"]) / len(rec["resampled"])
    if abs(s["total"]["bb100"] - round(want, 3)) > 1e-6:
        print(f"total {s['total']['bb100']}, recorded {want}")
        fails += 1
    print(f"selftest-replay: {counts}; " + ("passed" if not fails else f"{fails} failed"))
    return 1 if fails else 0


def main():
    if "--selftest" in sys.argv[1:]:
        raise SystemExit(selftest())
    if "--selftest-replay" in sys.argv[1:]:
        raise SystemExit(selftest_replay())
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("replay", help="replay the shards' hands; write a rows file a shard")
    r.add_argument("shards", nargs="+", help="shard JSON files, globs or folders")
    r.add_argument("--out", required=True, help="the folder for the rows files")
    r.add_argument("--strategies", help="the folder with both strategy files under their recorded names")
    r.add_argument("--base-file", help="Mark 3's 4,096M file (else from --strategies)")
    r.add_argument("--other-file", help="Route L's 4,096M file (else from --strategies)")
    r.add_argument("--tables", help="the k200 tables' folder (else the path the shards record)")
    r.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    r.add_argument("--limit", type=int, default=0, help="only the first N hands a shard (a timing test)")
    r.add_argument("--replay-all", action="store_true", help="replay the hands with a zero figure too")
    r.add_argument("--no-sha", action="store_true", help="skip the tables' sha256 (their sizes are still checked)")
    r.add_argument("--ignore-code", action="store_true", help="go on if the Python files differ from the run's")
    s = sub.add_parser("summarize", help="the split, from the rows files")
    s.add_argument("rows", nargs="+", help="rows files, globs or folders")
    s.add_argument("--json")
    s.add_argument("--text")
    a = ap.parse_args()
    (cmd_replay if a.cmd == "replay" else cmd_summarize)(a)


if __name__ == "__main__":
    main()
