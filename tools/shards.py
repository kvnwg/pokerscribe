"""Put a run played in shards back together, and recompute its figures from the rows.

    python tools/shards.py tables P-0.json P-1.json ...
    python tools/shards.py lbr6 --rows E-0.csv E-1.csv ... [--reports E-0.json ...] [--minus R.csv ...]
    python tools/shards.py arena --rows A-0.rows A-1.rows ... [--lines A-0.json ...]

A long run on a machine that restarts is played in shards, each on the run's own seed:
`compare.py --first-hand H` (whole decks), `search lbr6 --first-deal K` and `search table-match
--first-deal K` (or `arena --first-deal K`). Every hand of a shard is the hand the whole run
plays there, so the shards' rows put end to end are the whole run's rows, and the figures below
are the whole run's (up to the order of a sum: the last bits).

- tables: compare.py's `--save` files, any number of tables. Per table and pooled as compare.py
  prints them: the difference, luck-adjusted, and replayed K times (raw beside it), each deck
  one unit; ALL with each deck of each table one unit. Also the hands that differ, the Rust
  strategy's decisions and problems where the files keep them, and the CPU seconds.
- lbr6: `--deal-rows` CSV files. actual, all-in equity, A6 and A6 minus all-in equity in bb/100
  with their SEs, as lbr6's report computes them (each deal one sample: its sum over its hands
  divided by its hands). `--minus` gives another arm's rows on the same deals (for S1b's De:
  against S, minus against R) and adds the same figures for the difference, deal by deal.
  `--reports`: the shards' `--out` reports, whose `search6` counts are summed.
- arena: `--rows` files (the measured agent's hands). The main figure (all-in equity), the real
  chips and AIVAT in bb/100 with their SEs, and plain play's SE, as the arena's report computes
  them. `--lines`: the
  shards' `table-match` JSON lines, whose `other_seats` counts are summed.

Every file must be the same run (seed and settings), and the shards together must hold deals
(hands) 0 to N-1 each exactly once; anything else is an error naming the files. Prints one JSON
object. Only the standard library (and tools/compare.py for its summary).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import struct
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BIG_BLIND = 100  # lbr6's blinds are 50/100


class ShardError(ValueError):
    pass


def _contiguous(spans, what):
    """spans: (first, count, name). Sorted, they must run 0, count, ... with no gap or overlap."""
    spans = sorted(spans)
    at = 0
    for first, count, name in spans:
        if first != at:
            kind = "missing" if first > at else "played twice"
            raise ShardError(f"{what} {min(at, first)} to {max(at, first) - 1} {kind} (at {name})")
        at = first + count
    return spans, at


# --- compare.py ---------------------------------------------------------------------------

# compare.py's per-hand lists, joined in hand order.
HAND_LISTS = ("diffs", "adjusted", "checked_down", "x", "decks", "resampled", "resampled_raw", "base", "other",
              "base_adjusted", "other_adjusted", "hidden", "eligible", "hand_over")
# compare.py's counts (the base's problems, the other's, the Rust strategy's decisions), added up.
COUNTS = ("problems", "other_problems", "agent")
# Arguments a shard may change (the seed may differ between tables, not within one).
SHARD_ARGS = {"hands", "first_hand", "jobs", "save", "other", "base", "tables", "seed"}


def merge_tables(paths):
    from compare import summary  # the same SE as compare.py's lines

    runs = []
    for p in paths:
        with open(p) as f:
            runs.append((p, json.load(f)))
        # Runs from before --shared-cards dealt every table the same cards.
        runs[-1][1]["args"].setdefault("shared_cards", True)
    args0 = {k: v for k, v in runs[0][1]["args"].items() if k not in SHARD_ARGS}
    for p, r in runs:
        args = {k: v for k, v in r["args"].items() if k not in SHARD_ARGS}
        if args != args0:
            diff = sorted(k for k in set(args) | set(args0) if args.get(k) != args0.get(k))
            raise ShardError(f"{p}: not the same run as {runs[0][0]} ({', '.join(diff)} differ)")
        for k in ("other", "base"):
            if r["args"][k] != runs[0][1]["args"][k]:
                raise ShardError(f"{p}: {k} is {r['args'][k]!r}, not {runs[0][1]['args'][k]!r}")
    by_table, seeds = defaultdict(list), {}
    for p, r in runs:
        first = r["args"].get("first_hand", 0)
        for t, data in r["tables"].items():
            by_table[t].append((first, len(data["diffs"]), p, data))
            seed = r["args"]["seed"]
            if seeds.setdefault(t, (seed, p))[0] != seed:
                raise ShardError(f"{p}: {t} on seed {seed}, {seeds[t][1]} on seed {seeds[t][0]}")
    out = {"args": args0, "other": runs[0][1]["args"]["other"], "base": runs[0][1]["args"]["base"],
           "tables": {}}
    all_res, all_diffs, all_adj, all_units = [], [], [], []
    for t in sorted(by_table):
        parts = sorted(by_table[t], key=lambda x: x[0])
        _, hands = _contiguous([(f, n, p) for f, n, p, _ in parts], f"{t}: hands")
        joined = {k: [] for k in HAND_LISTS}
        replayed, cpu, seconds = 0, 0.0, 0.0
        counts = {k: defaultdict(int) for k in COUNTS}
        for _, _, _, d in parts:
            for k in HAND_LISTS:
                joined[k] += d.get(k) or []
            replayed += d["replayed"]
            cpu = None if cpu is None or d.get("cpu_seconds") is None else cpu + d["cpu_seconds"]
            seconds += d.get("seconds", 0.0)
            for c in COUNTS:
                for k, v in (d.get(c) or {}).items():
                    counts[c][k] += v
        units = joined["decks"]
        row = {"seed": seeds[t][0], "hands": hands, "differ": replayed, "cpu_seconds": cpu, "seconds": seconds}
        for name, key in (("difference", "diffs"), ("luck_adjusted", "adjusted"),
                          ("checked_down", "checked_down"), ("replayed", "resampled"),
                          ("replayed_raw", "resampled_raw"), ("base", "base"), ("other", "other")):
            if joined[key]:
                m, se = summary(joined[key], units)
                row[name] = {"bb100": m, "se": se}
        for c in COUNTS:
            if all(d.get(c) is not None for _, _, _, d in parts):
                row[c] = dict(counts[c])
        out["tables"][t] = row
        tagged = [(t, u) for u in units]
        all_units += tagged
        all_diffs += joined["diffs"]
        all_adj += joined["adjusted"]
        all_res += joined["resampled"]
    total = {"hands": len(all_diffs)}
    for name, values in (("difference", all_diffs), ("luck_adjusted", all_adj), ("replayed", all_res)):
        if values:
            m, se = summary(values, all_units)
            total[name] = {"bb100": m, "se": se}
    out["all"] = total
    if args0["shared_cards"] and len({s for s, _ in seeds.values()}) < len(seeds):
        # Tables on one seed share their cards: each deck across them is one unit.
        by_deck = [(seeds[t][0], u) for t, u in all_units]
        out["all_by_deck"] = {"hands": len(all_diffs)}
        for name, values in (("difference", all_diffs), ("luck_adjusted", all_adj), ("replayed", all_res)):
            if values:
                m, se = summary(values, by_deck)
                out["all_by_deck"][name] = {"bb100": m, "se": se}
    return out


# --- lbr6 ---------------------------------------------------------------------------------

LBR6_FIELDS = ("hands", "actual", "all_in_equity", "a6", "averaged")


def read_lbr6_rows(paths):
    deals = {}
    spans = []
    for p in paths:
        with open(p) as f:
            rows = list(csv.DictReader(f))
        if not rows:
            raise ShardError(f"{p}: no deals")
        numbers = [int(r["deal"]) for r in rows]
        if numbers != list(range(numbers[0], numbers[0] + len(numbers))):
            raise ShardError(f"{p}: its deals don't run in order")
        spans.append((numbers[0], len(numbers), p))
        for r in rows:
            deals[int(r["deal"])] = {k: float(r[k]) for k in LBR6_FIELDS}
    _, n = _contiguous(spans, "deals")
    return [deals[d] for d in range(n)]


def figure(per_deal, big_blind=BIG_BLIND):
    """lbr6's Figure::of: the mean and SE over deals of per-deal values in chips, in bb/100."""
    n = len(per_deal)
    scale = 100.0 / big_blind
    mean = sum(per_deal) / max(n, 1)
    se = None
    if n >= 2:
        var = sum((x - mean) ** 2 for x in per_deal) / (n - 1)
        se = math.sqrt(var / n) * scale
    return {"bb100": mean * scale, "se": se}


def lbr6_figures(deals):
    per = lambda k: [d[k] / max(d["hands"], 1) for d in deals]  # noqa: E731
    out = {"deals": len(deals), "hands": int(sum(d["hands"] for d in deals)),
           "a6_hands": int(sum(d["averaged"] for d in deals))}
    for k in ("actual", "all_in_equity", "a6"):
        out[k] = figure(per(k))
    out["a6_minus_all_in_equity"] = figure([a - b for a, b in zip(per("a6"), per("all_in_equity"))])
    return out


# The searcher's settings in its counts: the same in every shard, kept as they are.
COUNT_SETTINGS = ("threads", "clock_ms", "label")


def sum_counts(dicts):
    """The searcher's counts (search::seat6::report) of several runs as one: counts added,
    the heaviest work the largest, Mark 3's off-tree share weighted by its decisions, lists
    (`search lbr6`'s preflop_solve_ms, a time a solve) joined in the runs' order, the settings
    (COUNT_SETTINGS) as they are (the same in every run)."""
    out = {}
    decisions = sum(d.get("blueprint_decisions", 0) or 0 for d in dicts)
    for d in dicts:
        for k, v in d.items():
            if k in COUNT_SETTINGS:
                if out.setdefault(k, v) != v:
                    raise ShardError(f"the searcher's {k} differs between shards ({out[k]} and {v})")
            elif k == "heaviest_work":
                out[k] = max(out.get(k) or 0, v or 0)
            elif k == "blueprint_off_tree_share":
                continue
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                out[k] = out.get(k, 0) + v
            elif isinstance(v, list):
                out[k] = out.get(k, []) + v
            else:
                out.setdefault(k, v)
    if any("blueprint_off_tree_share" in d for d in dicts):
        out["blueprint_off_tree_share"] = (
            sum((d.get("blueprint_off_tree_share") or 0) * (d.get("blueprint_decisions") or 0) for d in dicts)
            / decisions if decisions else 0.0)
    return out


def merge_lbr6(rows, reports=(), minus=()):
    deals = read_lbr6_rows(rows)
    out = lbr6_figures(deals)
    if minus:
        other = read_lbr6_rows(minus)
        if len(other) != len(deals):
            raise ShardError(f"--minus has {len(other)} deals, the rows {len(deals)}")
        if any(a["hands"] != b["hands"] for a, b in zip(deals, other)):
            raise ShardError("--minus: a deal with another number of hands (not the same deals)")
        diff = {}
        for k in ("actual", "all_in_equity", "a6"):
            diff[k] = figure([a[k] / max(a["hands"], 1) - b[k] / max(b["hands"], 1)
                              for a, b in zip(deals, other)])
        out["minus"] = diff
    if reports:
        loaded = []
        for p in reports:
            with open(p) as f:
                loaded.append((p, json.load(f)))
        keys = ("settings", "against", "players", "seed", "stack_bb", "rake")
        for p, r in loaded[1:]:
            for k in keys:
                if r.get(k) != loaded[0][1].get(k):
                    raise ShardError(f"{p}: {k} differs from {loaded[0][0]}")
        _contiguous([(r.get("first_deal", 0), r["deals"], p) for p, r in loaded], "report deals")
        out["illegal_lbr6"] = sum(r["illegal_lbr6"] for _, r in loaded)
        out["illegal_opponents"] = sum(r["illegal_opponents"] for _, r in loaded)
        out["seconds"] = sum(r["seconds"] for _, r in loaded)
        names = sorted({n for _, r in loaded for n in (r.get("search6") or {})})
        if names:
            out["search6"] = {n: sum_counts([r["search6"][n] for _, r in loaded if n in (r.get("search6") or {})])
                              for n in names}
    return out


# --- the arena's rows ---------------------------------------------------------------------

def read_arena_rows(path):
    """The header and the rows (field name to value) of `--rows` (arena::save_rows)."""
    with open(path, "rb") as f:
        header = json.loads(f.readline())
        body = f.read()
    fields = header["fields"]
    width = len(fields) * 8
    if len(body) != header["rows"] * width:
        raise ShardError(f"{path}: {len(body)} bytes for {header['rows']} rows of {len(fields)} fields")
    rows = []
    for i in range(header["rows"]):
        values = struct.unpack_from(f"<{len(fields)}d", body, i * width)
        rows.append(dict(zip(fields, values)))
    return header, rows


def replays(config):
    """arena's MatchConfig::replays."""
    if not config.get("duplicate", True):
        return 1
    lineup = config["lineup"]
    n = len(lineup)
    for p in range(1, n + 1):
        if all(lineup[j] == lineup[(j + p) % n] for j in range(n)):
            return p
    return n


class Tally:
    """arena's Tally: n, sum and sum of squares, merged block by block as the arena does."""

    def __init__(self):
        self.n, self.sum, self.sum_sq = 0, 0.0, 0.0

    def add(self, x):
        self.n += 1
        self.sum += x
        self.sum_sq += x * x

    def merge(self, o):
        self.n += o.n
        self.sum += o.sum
        self.sum_sq += o.sum_sq

    def mean(self):
        return self.sum / self.n if self.n else 0.0

    def se(self):
        if self.n < 2:
            return None
        n = float(self.n)
        variance = max((self.sum_sq - self.sum * self.sum / n) / (n - 1.0), 0.0)
        return math.sqrt(variance / n)


def merge_arena(rows, lines=()):
    shards = [(p, *read_arena_rows(p)) for p in rows]
    h0 = shards[0][1]
    keep = ("lineup", "seed", "duplicate", "all_in_equity", "max_runouts", "shared_randomness", "aivat", "stack",
            "small_blind", "big_blind", "ante", "rake", "stacks", "block")
    for p, h, _ in shards[1:]:
        if h["agent"] != h0["agent"] or h["agents"] != h0["agents"]:
            raise ShardError(f"{p}: another agent or agents than {shards[0][0]}")
        for k in keep:
            if h["config"].get(k) != h0["config"].get(k):
                raise ShardError(f"{p}: config {k} differs from {shards[0][0]}")
    config = h0["config"]
    spans = [(h["config"].get("first_deal", 0), h["config"]["deals"], p) for p, h, _ in shards]
    _, n_deals = _contiguous(spans, "deals")
    by_deal = defaultdict(list)
    for p, h, rs in shards:
        first, count = h["config"].get("first_deal", 0), h["config"]["deals"]
        for r in rs:
            d = int(r["deal"])
            if not first <= d < first + count:
                raise ShardError(f"{p}: deal {d} outside its shard {first} to {first + count - 1}")
            by_deal[d].append(r)
    places = config["lineup"].count(h0["agent"])
    per = replays(config)
    hands = places * per
    if any(len(by_deal[d]) != per for d in range(n_deals)):
        raise ShardError(f"a deal without its {per} hands")
    block = config.get("block", 32)
    totals = {k: Tally() for k in ("main", "actual", "aivat")}
    per_hand = Tally()  # plain play's SE: real chips, each hand its own sample
    # The arena adds each block of deals in order, then the blocks in order.
    for start in range(0, n_deals, block):
        part = {k: Tally() for k in totals}
        part_hand = Tally()
        for d in range(start, min(start + block, n_deals)):
            for k in part:
                part[k].add(sum(r[k] for r in by_deal[d]) / hands)
            for r in sorted(by_deal[d], key=lambda r: r["rotation"]):
                part_hand.add(r["actual"] / places)
        for k in totals:
            totals[k].merge(part[k])
        per_hand.merge(part_hand)
    per_100 = 100.0 / config["big_blind"]
    out = {"agent": h0["agents"][h0["agent"]], "deals": n_deals, "hands": n_deals * per * places}
    for name, k in (("main", "main"), ("actual", "actual"), ("aivat", "aivat")):
        se = totals[k].se()
        out[name] = {"bb100": totals[k].mean() * per_100, "se": None if se is None else se * per_100}
    se = per_hand.se()
    out["plain_se"] = None if se is None else se * per_100
    if lines:
        loaded = []
        for p in lines:
            with open(p) as f:
                loaded.append((p, json.loads(f.read().strip().splitlines()[-1])))
        _contiguous([(r.get("first_deal", 0), r["deals"], p) for p, r in loaded], "line deals")
        illegal = defaultdict(int)
        for _, r in loaded:
            for res in r["report"]["results"]:
                illegal[res["agent"]] += res["illegal_actions"]
        out["illegal_actions"] = dict(illegal)
        names = sorted({o["name"] for _, r in loaded for o in r.get("other_seats", [])})
        out["other_seats"] = {
            n: sum_counts([{k: v for k, v in o.items() if k != "name"}
                           for _, r in loaded for o in r.get("other_seats", []) if o["name"] == n])
            for n in names}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="kind", required=True)
    t = sub.add_parser("tables", help="compare.py --save files")
    t.add_argument("files", nargs="+")
    lb = sub.add_parser("lbr6", help="lbr6 --deal-rows files")
    lb.add_argument("--rows", nargs="+", required=True)
    lb.add_argument("--reports", nargs="*", default=())
    lb.add_argument("--minus", nargs="*", default=())
    ar = sub.add_parser("arena", help="--rows files of table-match or arena")
    ar.add_argument("--rows", nargs="+", required=True)
    ar.add_argument("--lines", nargs="*", default=())
    a = ap.parse_args(argv)
    try:
        if a.kind == "tables":
            out = merge_tables(a.files)
        elif a.kind == "lbr6":
            out = merge_lbr6(a.rows, a.reports, a.minus)
        else:
            out = merge_arena(a.rows, a.lines)
    except ShardError as e:
        ap.exit(2, f"shards.py: {e}\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
