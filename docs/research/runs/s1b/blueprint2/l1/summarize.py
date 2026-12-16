"""L1's summary: every figure, condition, flag and the verdict of PREREG.md, from results/.

    python summarize.py [RESULTS_DIR] > RESULTS_DIR/summary.txt   (writes summary.json there too)

Reads what run.sh leaves in RESULTS_DIR: train.jsonl, mem.jsonl and, for each read (64M,
256M), a directory with tables-<pair>-<table>.json (reduce_tables.py's) and .out (compare.py's;
pair S-E1, S-E2, S-E1-fresh, S-E2-fresh), lbr6-<set>-<file>-<deals>.json with .csv.gz (set
fcpa6 or wide-t; file E1, E2, S; deals main or fresh), br6-<file>.json, arena-<arm>.json (S or
E2 at one seat among five E1) and offtree.json. Only the standard library.

The judged conditions (PREREG.md section 5), for each deal set and read:
- T: max(x_1 - 2.5 SE_1, x_2 - 2.5 SE_2) > -2.0, x_i = S minus E_i at the tables, pooled over
  the seven, each deck of each table one unit (compare.py's cluster SE), 150,000 hands a table.
- F, W: with H the exact file LBR6 wins more against (all-in equity), LBR6 against S minus
  against H, paired by deal, fails at >= 2.5 of its SE.
L1 passes when all 12 pass. Reported: BR6 and its flag, the plan's tables rule on the first
60,000 hands a table (T-plan), the arena, the off-tree audit, training.
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

BIG_BLIND = 100.0
TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
FILES = ["E1", "E2", "S"]
DEALS = ["main", "fresh"]
READS = ["64M", "256M"]  # the dry run's single read is "1M": summarize.py reads what is there
PLAN_DECKS = 10_000  # 60,000 hands a table, six a deck: the plan's size (T-plan)


def load(path: str) -> Optional[dict]:
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def mean_se(xs: List[float]) -> Tuple[float, float]:
    n = len(xs)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(v / n)


def fmt(x: float, se: float) -> str:
    return f"{x:+.2f} ± {se:.2f}"


def zs(x: float, se: float) -> str:
    return f"{x / se:+.2f}" if se > 0 else "n/a"


def rows(path: str) -> Dict[str, List[float]]:
    """Per-deal bb/100 (all-in equity and A6) from lbr6's --deal-rows, in deal order."""
    opener = gzip.open if path.endswith(".gz") else open
    eq, a6, deals = [], [], []
    with opener(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            scale = 100.0 / (float(r["hands"]) * BIG_BLIND)
            deals.append(int(r["deal"]))
            eq.append(float(r["all_in_equity"]) * scale)
            a6.append(float(r["a6"]) * scale)
    if deals != list(range(len(deals))):
        raise SystemExit(f"{path}: deal numbers are not 0, 1, 2, ...")
    return {"equity": eq, "a6": a6}


def cluster(deck_sums: List[float], hands: int) -> Tuple[float, float]:
    """compare.py's summary(): mean a hand and its cluster SE over decks, in bb/100."""
    g = len(deck_sums)
    m = sum(deck_sums) / hands
    per = hands / g
    ss = sum((s - per * m) ** 2 for s in deck_sums)
    return 100 * m, 100 * math.sqrt(ss * g / (g - 1)) / hands


class Summary:
    def __init__(self, res: str):
        self.res = res
        self.out: List[str] = []
        self.js: dict = {"reads": {}, "integrity": [], "flags": [], "missing": []}

    def p(self, line: str = "") -> None:
        self.out.append(line)

    def bad(self, what: str) -> None:
        self.js["integrity"].append(what)

    # --- the tables ---
    def tables(self, rd: str, pair: str, decks: Optional[int] = None) -> Optional[dict]:
        """Per table and pooled, S minus the base; with decks, only the first `decks` decks of
        each table (the plan's 60,000 hands)."""
        per, sums, hands = {}, [], 0
        for t in TABLES:
            red = load(os.path.join(self.res, rd, f"tables-{pair}-{t}.json"))
            if not red:
                return None
            tt = red["tables"][t]
            if tt["hands_per_deck"] != [6]:
                self.bad(f"{rd} tables-{pair}-{t}: hands a deck {tt['hands_per_deck']}")
            ds = tt["deck_sums"] if decks is None else tt["deck_sums"][:decks]
            n = tt["hands"] if decks is None else 6 * len(ds)
            if decks is None:
                self.check_out(rd, pair, t, cluster(ds, n)[0])
            per[t] = cluster(ds, n) + (tt["replayed"] if decks is None else None, n)
            sums += ds
            hands += n
        x, se = cluster(sums, hands)
        return {"per_table": per, "pooled": (x, se), "hands_a_table": hands // len(TABLES)}

    def check_out(self, rd: str, pair: str, t: str, x: float) -> None:
        o = os.path.join(self.res, rd, f"tables-{pair}-{t}.out")
        if not os.path.exists(o):
            self.bad(f"{rd} tables-{pair}-{t}: no .out")
            return
        text = open(o).read()
        m = re.search(r"(\d+) the engine could not replay", text)
        if m and int(m.group(1)):
            self.bad(f"{rd} tables-{pair}-{t}: {m.group(1)} decisions not replayed")
        m = re.search(r"replayed 6 times from where they part: luck-adjusted\s+([+-][\d.]+)", text)
        if m and abs(float(m.group(1)) - x) > 0.051:
            self.bad(f"{rd} tables-{pair}-{t}: compare.py {m.group(1)}, rebuilt {x:+.2f}")
        m = re.search(r"problems (\{[^}]*\}|none)", text)
        if m and m.group(1) != "none":
            self.js.setdefault("compare_problems", {})[f"{rd} {pair} {t}"] = m.group(1)[:300]

    # --- LBR6 ---
    def lbr(self, rd: str, s: str, d: str) -> Optional[dict]:
        reps, rws = {}, {}
        for f in FILES:
            base = os.path.join(self.res, rd, f"lbr6-{s}-{f}-{d}")
            r = load(base + ".json")
            if not r or not os.path.exists(base + ".csv.gz"):
                return None
            reps[f], rws[f] = r, rows(base + ".csv.gz")
            got = sum(rws[f]["equity"]) / len(rws[f]["equity"])
            want = r["all_in_equity"]["bb_per_100"]
            if abs(got - want) > 1e-6 * max(1.0, abs(want)):
                self.bad(f"{rd} lbr6-{s}-{f}-{d}: rows {got:.6f}, report {want:.6f}")
            for k in ("illegal_lbr6", "illegal_opponents"):
                if r.get(k):
                    self.bad(f"{rd} lbr6-{s}-{f}-{d}: {k} {r[k]}")
            if r.get("stats", {}).get("unexplained"):
                self.bad(f"{rd} lbr6-{s}-{f}-{d}: unexplained {r['stats']['unexplained']}")
        seeds = {reps[f]["seed"] for f in FILES}
        deals = {reps[f]["deals"] for f in FILES}
        if len(seeds) != 1 or len(deals) != 1:
            self.bad(f"{rd} lbr6-{s}-{d}: seeds {seeds}, deals {deals}")

        def diff(a: str, b: str, fig: str) -> Tuple[float, float]:
            return mean_se([u - v for u, v in zip(rws[a][fig], rws[b][fig])])

        own = {f: {"equity": (reps[f]["all_in_equity"]["bb_per_100"], reps[f]["all_in_equity"]["se"]),
                   "a6": (reps[f]["a6"]["bb_per_100"], reps[f]["a6"]["se"])} for f in FILES}
        out = {"seed": seeds.pop(), "deals": deals.pop(), "own": own, "pairs": {}}
        for fig in ("equity", "a6"):
            for a, b in (("S", "E1"), ("S", "E2"), ("E2", "E1")):
                out["pairs"][f"{a}-{b} {fig}"] = diff(a, b, fig)
            mean_e = [(u + v) / 2 for u, v in zip(rws["E1"][fig], rws["E2"][fig])]
            out["pairs"][f"S-mean {fig}"] = mean_se([u - v for u, v in zip(rws["S"][fig], mean_e)])
        h = "E1" if own["E1"]["equity"][0] >= own["E2"]["equity"][0] else "E2"
        x, se = out["pairs"][f"S-{h} equity"]
        out["H"] = h
        out["judged"] = (x, se)
        out["fails"] = x >= 2.5 * se
        return out

    def run(self) -> None:
        p = self.p
        p("# L1, the cost of forgetting: summary (generated by summarize.py)")
        p()
        self.training()
        verdict_readings = []
        br6_flags = []
        reads = READS if any(os.path.isdir(os.path.join(self.res, r)) for r in READS) else sorted(
            (d for d in os.listdir(self.res) if re.fullmatch(r"\d+M", d)), key=lambda d: int(d[:-1]))
        self.js["expected_readings"] = 6 * len(reads)
        for rd in reads:
            if not os.path.isdir(os.path.join(self.res, rd)):
                self.js["missing"].append(rd)
                continue
            js = self.js["reads"][rd] = {}
            p(f"## The {rd} files")
            p()
            # T
            p("### T, the tables (judged): S against E1 and against E2, pooled over the seven")
            p()
            p("| Deals | S - E1 | S - E2 | max(x - 2.5 SE) | T | T-plan (S - E1, 60,000 hands a table; reported) |")
            p("| --- | ---: | ---: | ---: | --- | --- |")
            js["T"] = {}
            for d in DEALS:
                sfx = "" if d == "main" else "-fresh"
                t1, t2 = self.tables(rd, "S-E1" + sfx), self.tables(rd, "S-E2" + sfx)
                if not (t1 and t2):
                    p(f"| {d} | not there yet | | | | |")
                    self.js["missing"].append(f"{rd} T {d}")
                    continue
                (x1, s1), (x2, s2) = t1["pooled"], t2["pooled"]
                best = max(x1 - 2.5 * s1, x2 - 2.5 * s2)
                ok = best > -2.0
                plan = self.tables(rd, "S-E1" + sfx, PLAN_DECKS)
                px, ps = plan["pooled"]
                plan_ok = px - 2.5 * ps > -2.0
                p(f"| {d} | {fmt(x1, s1)} | {fmt(x2, s2)} | {best:+.2f} | {'passes' if ok else 'FAILS'} | "
                  f"{fmt(px, ps)}, x - 2.5 SE {px - 2.5 * ps:+.2f}: {'passes' if plan_ok else 'fails'} |")
                verdict_readings.append((f"{rd} T {d}", ok))
                js["T"][d] = {"S-E1": t1, "S-E2": t2, "best": best, "passes": ok,
                              "plan": {"pooled": plan["pooled"], "passes": plan_ok}}
                if t1["hands_a_table"] != t2["hands_a_table"]:
                    self.bad(f"{rd} T {d}: hands a table {t1['hands_a_table']} and {t2['hands_a_table']}")
            p()
            if js["T"]:
                p("Per table (x ± SE, hands that differ):")
                p()
                p("| Table | " + " | ".join(f"{pr} {d}" for d in js["T"] for pr in ("S - E1", "S - E2")) + " |")
                p("| --- |" + " ---: |" * (2 * len(js["T"])))
                for t in TABLES:
                    cells = []
                    for d in js["T"]:
                        for pr in ("S-E1", "S-E2"):
                            x, se, rep, n = js["T"][d][pr]["per_table"][t]
                            cells.append(f"{fmt(x, se)} ({rep:,})")
                    p(f"| {t} | " + " | ".join(cells) + " |")
                    for d in js["T"]:
                        a = js["T"][d]["S-E1"]["per_table"][t]
                        b = js["T"][d]["S-E2"]["per_table"][t]
                        if a[1] > 0 and b[1] > 0 and a[0] / a[1] < -2.5 and b[0] / b[1] < -2.5:
                            self.js["flags"].append(f"{rd} {d} {t}: S loses to both exact runs below z -2.5")
                p()
            # F and W
            js["lbr6"] = {}
            for s, key in (("fcpa6", "F"), ("wide-t", "W")):
                p(f"### {key}, LBR6 {s} (judged): paired by deal, all-in equity deciding, A6 beside")
                p()
                p("| Deals | LBR6 against E1 | E2 | S | H | S - H | z | " + key + " | S - E1 | S - E2 | E2 - E1 | S - mean(E1, E2) | S - H, A6 |")
                p("| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |")
                js["lbr6"][s] = {}
                for d in DEALS:
                    r = self.lbr(rd, s, d)
                    if not r:
                        p(f"| {d} | not there yet |" + " |" * 11)
                        self.js["missing"].append(f"{rd} {key} {d}")
                        continue
                    o, pr = r["own"], r["pairs"]
                    x, se = r["judged"]
                    p(f"| {d} ({r['deals']:,}, seed {r['seed']}) | {fmt(*o['E1']['equity'])} | {fmt(*o['E2']['equity'])} | "
                      f"{fmt(*o['S']['equity'])} | {r['H']} | {fmt(x, se)} | {zs(x, se)} | "
                      f"{'FAILS' if r['fails'] else 'passes'} | {fmt(*pr['S-E1 equity'])} | {fmt(*pr['S-E2 equity'])} | "
                      f"{fmt(*pr['E2-E1 equity'])} | {fmt(*pr['S-mean equity'])} | {fmt(*pr['S-' + r['H'] + ' a6'])} |")
                    verdict_readings.append((f"{rd} {key} {d}", not r["fails"]))
                    js["lbr6"][s][d] = r
                    if x > 0 and pr["S-E1 equity"][0] > 0 and pr["S-E2 equity"][0] > 0:
                        js["lbr6"][s].setdefault("above_both", []).append(d)
                p()
            # BR6
            p("### BR6 (reported; flag at 2.5 combined SE above the higher exact run)")
            p()
            br = {f: load(os.path.join(self.res, rd, f"br6-{f}.json")) for f in FILES}
            if all(br.values()):
                v = {f: (br[f]["value"]["bb_per_100"], br[f]["value"]["std_err"]) for f in FILES}
                h = "E1" if v["E1"][0] >= v["E2"][0] else "E2"
                d = v["S"][0] - v[h][0]
                se = math.hypot(v["S"][1], v[h][1])
                flag = d > 2.5 * se
                p(f"- BR6 against E1 {fmt(*v['E1'])}, E2 {fmt(*v['E2'])}, S {fmt(*v['S'])} bb/100 "
                  f"({br['S']['value']['hands']:,} hands; S's response on {br['S'].get('info_sets', 0):,} information sets)")
                p(f"- S minus {h} (the higher exact run) {fmt(d, se)}, bar {2.5 * se:.2f}: "
                  f"**BR6 flag {'RAISED' if flag else 'not raised'}**")
                js["br6"] = {"values": v, "H": h, "diff": (d, se), "flag": flag}
                if flag:
                    br6_flags.append(rd)
            else:
                p("- not there yet")
                self.js["missing"].append(f"{rd} BR6")
            p()
            # the arena
            p("### The arena (reported): one seat among five E1, plain figure (all-in equity), AIVAT beside")
            p()
            js["arena"] = {}
            for arm in ("S", "E2"):
                a = load(os.path.join(self.res, rd, f"arena-{arm}.json"))
                if not a:
                    p(f"- {arm}: not there yet")
                    continue
                r = next(x for x in a["results"] if x["index"] == 1)
                for x in a["results"]:
                    if x.get("illegal_actions"):
                        self.bad(f"{rd} arena-{arm}: agent {x['index']} illegal actions {x['illegal_actions']}")
                x, se = r["bb_per_100"], r["se"]
                av = r.get("aivat") or {}
                p(f"- {arm} among five E1 ({a['deals']:,} deals): {fmt(x, se)} (AIVAT "
                  f"{fmt(av.get('bb_per_100', float('nan')), av.get('se', float('nan')))}); x - 2.5 SE "
                  f"{x - 2.5 * se:+.2f} against -2.0")
                js["arena"][arm] = {"x": x, "se": se, "aivat": av.get("bb_per_100")}
            p()
            # off-tree
            p("### Off-tree shares by street (reported; S against E1 at the seven tables)")
            p()
            ot = load(os.path.join(self.res, rd, "offtree.json"))
            if ot:
                p(f"{ot['hands_a_table']:,} hands a table, seed {ot['seed']}; errors {ot['errors'] or 'none'}.")
                p()
                p("| File | Decisions | All | Preflop | Flop | Turn | River |")
                p("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
                for w, lab in (("base", "E1"), ("cand", "S")):
                    c = ot["files"].get(w, {})
                    cell = lambda k: f"{c[k]['share']:.2%} ({c[k]['off_tree']:,})" if k in c else "n/a"
                    p(f"| {lab} | {c.get('all', {}).get('decisions', 0):,} | {cell('all')} | {cell('preflop')} | "
                      f"{cell('flop')} | {cell('turn')} | {cell('river')} |")
                js["offtree"] = ot["files"]
            else:
                p("- not there yet")
            p()
        # the verdict
        p("## The verdict (PREREG.md section 5)")
        p()
        complete = len(verdict_readings) == self.js["expected_readings"] == 12
        failed = [k for k, ok in verdict_readings if not ok]
        if not complete:
            verdict = (f"not complete: {len(verdict_readings)} of 12 judged readings"
                       + ("" if self.js["expected_readings"] == 12 else " (not L1's two reads: a dry run)"))
        elif failed:
            verdict = "FAILS: " + ", ".join(failed)
        else:
            verdict = "PASSES"
        if br6_flags:
            verdict += f" (BR6 flag raised at {', '.join(br6_flags)})"
        p(f"**L1 {verdict}.**")
        p()
        for k, ok in verdict_readings:
            p(f"- {k}: {'passes' if ok else 'FAILS'}")
        p()
        p("Integrity: " + ("; ".join(self.js["integrity"]) if self.js["integrity"] else
                           "nothing found (no illegal action, no unexplained LBR6 action, every "
                           "LBR6 file's rows give its report's figure, every table rebuilt to "
                           "compare.py's figure, nothing left unreplayed)."))
        p()
        p("Systematic signs: " + ("; ".join(self.js["flags"]) if self.js["flags"] else "none flagged."))
        self.js["verdict"] = verdict
        self.js["readings"] = verdict_readings

    def training(self) -> None:
        p = self.p
        lines = []
        path = os.path.join(self.res, "train.jsonl")
        if os.path.exists(path):
            lines = [json.loads(x) for x in open(path) if x.strip()]
        p("## Training")
        p()
        if not lines:
            p("- not there yet")
            p()
            return
        peak: Dict[str, int] = {}
        mpath = os.path.join(self.res, "mem.jsonl")
        if os.path.exists(mpath):
            for x in open(mpath):
                m = json.loads(x)
                peak[m["arm"]] = max(peak.get(m["arm"], 0), m["hwm_kib"])
        p("| Arm | Until | Iterations a second | Visited | Information sets | Groups | Peak resident (trainer) | sha256 |")
        p("| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
        for ln in lines:
            ses = ln.get("session", {})
            ips = ses.get("iterations_per_second") or (
                (ses.get("to", 0) - ses.get("from", 0)) / ses["seconds"] if ses.get("seconds") else 0)
            g = (ln.get("groups") or {}).get("count", "")
            p(f"| {ln['arm']} | {ln['until']:,} | {ips:,.0f} | {ln.get('visited', 0):,} | "
              f"{ln.get('info_sets', 0):,} | {g if g == '' else f'{g:,}'} | "
              f"{ln.get('peak_resident_bytes', 0) / 1e9:.2f} GB | {ln['sha256'][:16]} |")
        p()
        if peak:
            p("Peak resident over every stage (read every 30 s): " +
              ", ".join(f"{a} {k / 1048576:.2f} GiB" for a, k in sorted(peak.items())) + ".")
            p()
        self.js["training"] = lines


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    res = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "results")
    s = Summary(res)
    s.run()
    print("\n".join(s.out))
    with open(os.path.join(res, "summary.json"), "w") as f:
        json.dump(s.js, f, indent=1, default=str)


if __name__ == "__main__":
    main()
