"""Part 10b's summary: every figure, rule, flag and the verdict of PREREG.md, from results/.

    python3 summarize.py [RESULTS_DIR] > RESULTS_DIR/summary.txt   (writes summary.json there too)

Reads what run.sh leaves in RESULTS_DIR: c1/*.json and .log (C1), c2.json (C2(b)), c6/ (C6:
a.json and a.log, open.json, decision.json, train.out, train.json, train.mem.jsonl, info.json),
train.jsonl and mem-*.jsonl (the arms' training), br6-{X1,X2,S}.json (C3) and
lbr6-wide-t-{X1,X2,S}.json with .csv.gz (C4). Missing steps are listed, never guessed.

The rules (PREREG.md):
- C1: every listed test file exits 0 with no test failed and at least one passed; a run on
  built tables that only said its tables are not set counts as not run.
- C2: part 3's tests pass (in C1) and same_run.py's "same" is true.
- C3: H the exact arm with the larger BR6; passes when BR6(S) - BR6(H) <= 2.5 sqrt(SE_S^2 + SE_H^2).
- C4: H the exact arm LBR6-wide-T wins more against (all-in equity, mean over the 6,000 deals);
  d = S minus H by deal; fails when mean(d) >= 2.5 SE(d).
- C6: completes when (a) passes and the training reaches its iterations, saves and writes a
  strategy file that `blueprint info` loads; blocked when the guard stopped it.
Only the standard library.
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import os
import sys
from typing import Dict, List, Optional, Tuple

ARMS = ["X1", "X2", "S"]
EXACT = ["X1", "X2"]
C1_TESTS = [
    "p0_groups", "p3_dense", "p4_file", "p5_play", "p5_lbr6", "p6_leaf", "p6_job", "p7_read",
    "p9_stream", "golden_blueprint", "golden_search", "p3_dense_built", "p9_stream_built",
    "p7_read_built",
]
PART3_TESTS = [
    "a_shared_dense_run_stopped_and_resumed_is_the_run_in_one_session",
    "a_map_changed_between_stop_and_resume_is_refused",
    "a_run_is_resumed_only_with_its_spec_s_share",
    "a_fresh_run_s_record_follows_its_game",
    "the_trainer_records_and_checks_the_groups_on_built_tables",
]
INTERFACES_DEALS = 3000  # PREREG.md section 5: INTERFACES' size, read on the first 3,000 deals
GB = 1e9
ARRAYS = 9.25 * GB  # PREREG.md 6(b)


def load(path: str) -> Optional[dict]:
    if not os.path.exists(path):
        return None
    with open(path) as f:
        text = f.read().strip()
    if not text:
        return None
    try:  # one JSON document (lbr6's --out is pretty-printed)
        return json.loads(text)
    except json.JSONDecodeError:  # JSON lines: the last one
        return json.loads(text.splitlines()[-1])


def lines(path: str) -> List[dict]:
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def mean_se(xs: List[float]) -> Tuple[float, float]:
    n = len(xs)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(v / n)


def rows(path: str) -> Dict[str, List[float]]:
    """Per-deal bb/100 (all-in equity, A6, actual chips) from lbr6's --deal-rows."""
    opener = gzip.open if path.endswith(".gz") else open
    out: Dict[str, List[float]] = {"equity": [], "a6": [], "actual": []}
    deals = []
    with opener(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            per = 1.0 / float(r["hands"])  # chips a hand, over 100 chips a big blind, x 100
            deals.append(int(r["deal"]))
            out["equity"].append(float(r["all_in_equity"]) * per)
            out["a6"].append(float(r["a6"]) * per)
            out["actual"].append(float(r["actual"]) * per)
    if deals != list(range(len(deals))):
        raise SystemExit(f"{path}: deal numbers are not 0, 1, 2, ...")
    return out


def pm(x: float, se: float) -> str:
    return f"{x:+.2f} ± {se:.2f}"


class Summary:
    def __init__(self, res: str):
        self.res = res
        self.out: List[str] = []
        self.js: dict = {"missing": [], "flags": []}

    def p(self, line: str = "") -> None:
        self.out.append(line)

    def miss(self, what: str) -> None:
        self.js["missing"].append(what)

    # --- C1 ----------------------------------------------------------------------------------
    def c1(self) -> Optional[bool]:
        self.p("C1, strategy equivalence (exact)")
        ok, seen = True, 0
        res = {}
        for name in C1_TESTS:
            r = load(os.path.join(self.res, "c1", f"{name}.json"))
            if r is None:
                self.miss(f"c1/{name}")
                continue
            seen += 1
            log = open(os.path.join(self.res, "c1", f"{name}.log")).read()
            not_set = "is not set: nothing to check" in log
            passed = r["exit"] == 0 and r["failed"] == 0 and r["passed"] >= 1 and not not_set
            res[name] = dict(r, not_set=not_set, ok=passed)
            ok = ok and passed
            self.p(f"  {name:18s} {'pass' if passed else 'FAIL'}: {r['passed']} passed, "
                   f"{r['failed']} failed, {r['ignored']} ignored, exit {r['exit']}, {r['seconds']} s"
                   + (" (tables not set: not run)" if not_set else ""))
        self.js["c1"] = {"tests": res, "pass": ok if seen == len(C1_TESTS) else None}
        part3 = {}
        for t in PART3_TESTS:
            found = False
            for name in ("p3_dense", "p3_dense_built"):
                path = os.path.join(self.res, "c1", f"{name}.log")
                if os.path.exists(path) and f"{t} ... ok" in open(path).read():
                    found = True
            part3[t] = found
        self.js["c2_part3"] = part3
        if seen < len(C1_TESTS):
            self.p(f"  incomplete: {len(C1_TESTS) - seen} of {len(C1_TESTS)} not run yet")
            return None
        return ok

    # --- C2 ----------------------------------------------------------------------------------
    def c2(self) -> Optional[bool]:
        self.p("C2, checkpoint recovery (exact)")
        part3 = self.js.get("c2_part3", {})
        for t, found in part3.items():
            self.p(f"  part 3: {t}: {'ok' if found else 'NOT SEEN'}")
        r = load(os.path.join(self.res, "c2.json"))
        if r is None:
            self.miss("c2.json")
            return None
        stops = [l for l in lines(os.path.join(self.res, "c2", "stopped-log.jsonl"))]
        self.p(f"  lab run, one thread, to {r['iterations']:,}: the stopped run's sessions "
               + ", ".join(f"{s['from']:,} to {s['to']:,}{' (SIGTERM)' if s.get('stopped') else ''}"
                           for s in stops))
        self.p(f"  checkpoint {r.get('checkpoint.ckpt')}; groups.json {r.get('groups.json')}")
        self.p(f"  strategy: probabilities the same {r['strategy']['same_probabilities']}, header "
               f"fields differing {r['strategy']['header_fields_differing']}")
        sigterm = any(s.get("stopped") for s in stops)
        if not sigterm:
            self.js["flags"].append("C2(b): no session was stopped by SIGTERM")
        ok = bool(r["same"]) and all(part3.values()) and len(stops) == 3 and sigterm
        self.p(f"  C2: {'pass' if ok else 'FAIL'}")
        self.js["c2"] = {"lab": r, "sessions": stops, "pass": ok}
        return ok

    # --- C6 ----------------------------------------------------------------------------------
    def c6(self) -> Optional[str]:
        self.p("C6, representative scale (measured)")
        d = os.path.join(self.res, "c6")
        a = load(os.path.join(d, "a.json"))
        a_ok = None
        if a is not None:
            a_ok = a["exit"] == 0 and a["failed"] == 0 and a["passed"] >= 1
            log = open(os.path.join(d, "a.log")).read()
            if "BP2_FULL_B is not set" in log:
                a_ok = False
            a_peak = [l for l in lines(os.path.join(d, "a.mem.jsonl")) if l.get("event") == "exited"]
            self.p(f"  (a) design B's groups (part 2's pins): {'pass' if a_ok else 'FAIL'}"
                   + (f", peak {a_peak[-1]['peak_resident_bytes'] / GB:.2f} GB" if a_peak else ""))
        else:
            self.miss("c6/a.json")
        opened = load(os.path.join(d, "open.json"))
        dec = load(os.path.join(d, "decision.json"))
        if opened:
            self.p(f"  (c) opened: {opened['seconds']:.0f} s, resident {opened['resident_bytes'] / GB:.2f} GB, "
                   f"peak {opened['peak_resident_bytes'] / GB:.2f} GB; groups {opened['groups']}, "
                   f"information sets {opened['info_sets']:,}, slots {opened['slots']:,}")
        if dec:
            proj = ", ".join(f"T={t}: {v / GB:.2f}" for t, v in dec["projection_bytes"].items())
            self.p(f"  (d) base {dec['base_bytes'] / GB:.2f} GB + arrays {dec['arrays_bytes'] / GB:.2f} GB: "
                   f"projection {proj} GB against L {dec['limit_bytes'] / GB:.2f} GB; "
                   f"threads {dec['threads']}, huge pages {'on' if dec['huge_pages'] else 'off'}")
        tr = load(os.path.join(d, "train.json"))
        steps = {l.get("step"): l for l in lines(os.path.join(d, "train.out"))}
        mem = lines(os.path.join(d, "train.mem.jsonl"))
        guard = [l for l in mem if l.get("event") == "guard"]
        exited = [l for l in mem if l.get("event") == "exited"]
        if tr is None:
            self.miss("c6/train.json")
            self.js["c6"] = {"a": a_ok, "open": opened, "decision": dec}
            return None
        trained, exported = steps.get("trained"), steps.get("exported")
        peak = exited[-1]["peak_resident_bytes"] if exited else None
        if trained:
            s = trained["session"]
            self.p(f"  (e) trained {s['from']:,} to {s['to']:,} on {s['threads']} threads in "
                   f"{s['seconds']:.0f} s: {s['iterations_per_second']:,.0f} iterations a second; "
                   f"resident {trained['resident_bytes'] / GB:.2f} GB, peak {trained['peak_resident_bytes'] / GB:.2f} GB; "
                   f"checkpoint {trained['checkpoint_bytes'] / GB:.2f} GB, save {s['longest_save_seconds']:.0f} s")
        if exported:
            self.p(f"      exported in {exported['seconds']:.0f} s: {exported['strategy_bytes'] / GB:.2f} GB, "
                   f"{exported['visited']:,} of {exported['info_sets']:,} information sets visited; "
                   f"peak {exported['peak_resident_bytes'] / GB:.2f} GB")
        if guard:
            self.p(f"      guard: {', '.join(g['signal'] + ' at ' + format(g['vmrss_bytes'] / GB, '.2f') + ' GB' for g in guard)}")
        if peak:
            self.p(f"      the process's peak (kernel): {peak / GB:.2f} GB")
        done = (tr["exit"] == 0 and trained is not None and exported is not None
                and tr["info_exit"] == 0 and not guard)
        if guard or (tr["exit"] != 0 and exported is None):
            state = "blocked"
        else:
            state = "completes" if done and a_ok else "FAIL"
        if dec and dec["huge_pages"] and trained and peak and peak > (dec["base_bytes"] + ARRAYS) * 1.10:
            self.js["flags"].append("C6: the training's peak exceeds the model (base + arrays) by more than 10%")
        self.p(f"  C6: {state}")
        self.js["c6"] = {"a": a_ok, "open": opened, "decision": dec, "trained": trained,
                         "exported": exported, "guard": guard, "peak_bytes": peak, "train": tr,
                         "state": state}
        return state

    # --- training ----------------------------------------------------------------------------
    def training(self) -> None:
        self.p("The arms' training (64M, 4 threads)")
        out = {}
        for l in lines(os.path.join(self.res, "train.jsonl")):
            s = l["session"]
            mem = [m for m in lines(os.path.join(self.res, f"mem-{l['arm']}.jsonl")) if m.get("event") == "exited"]
            out[l["arm"]] = {"sha256": l["sha256"], "iterations_per_second": s["iterations_per_second"],
                             "seconds": s["seconds"], "visited": l["visited"], "info_sets": l["info_sets"],
                             "peak_resident_bytes": mem[-1]["peak_resident_bytes"] if mem else l.get("peak_resident_bytes"),
                             "groups": l.get("groups")}
            self.p(f"  {l['arm']:2s}: {s['iterations_per_second']:,.0f} iterations a second (last session), "
                   f"{l['visited']:,} of {l['info_sets']:,} information sets visited, peak "
                   f"{out[l['arm']]['peak_resident_bytes'] / GB:.2f} GB, sha256 {l['sha256'][:16]}...")
        self.js["training"] = out

    # --- C3 ----------------------------------------------------------------------------------
    def c3(self) -> Optional[bool]:
        self.p("C3, BR6 (256M iterations, valued on 1M hands)")
        br = {a: load(os.path.join(self.res, f"br6-{a}.json")) for a in ARMS}
        for a, r in br.items():
            if r is None:
                self.miss(f"br6-{a}.json")
        if any(r is None for r in br.values()):
            return None
        v = {a: (br[a]["value"]["bb_per_100"], br[a]["value"]["std_err"]) for a in ARMS}
        for a in ARMS:
            self.p(f"  {a:2s}: {pm(*v[a])} bb/100 (responder {br[a]['info_sets']:,} information sets)")
        h = max(EXACT, key=lambda a: v[a][0])

        def diff(x: str, y: str) -> Tuple[float, float]:
            return v[x][0] - v[y][0], 2.5 * math.sqrt(v[x][1] ** 2 + v[y][1] ** 2)

        x, bar = diff("S", h)
        ok = x <= bar
        pairs = {f"{p}-{q}": diff(p, q) for p, q in (("S", "X1"), ("S", "X2"), ("X1", "X2"))}
        for k, (d, b) in pairs.items():
            self.p(f"  {k}: {d:+.2f} (bar ±{b:.2f})")
        two_sided = abs(pairs["S-X1"][0]) <= pairs["S-X1"][1] and abs(pairs["S-X2"][0]) <= pairs["S-X2"][1]
        if abs(pairs["X1-X2"][0]) > pairs["X1-X2"][1]:
            self.js["flags"].append("C3: the exact pair's BR6 differ beyond their bar")
        self.p(f"  rule: S minus H ({h}) {x:+.2f} against the bar {bar:.2f}: {'pass' if ok else 'FAIL'}"
               f" (the full-average check's two-sided form: {'within' if two_sided else 'outside'})")
        self.js["c3"] = {"values": v, "H": h, "S_minus_H": x, "bar": bar, "pairs": pairs,
                         "two_sided_within": two_sided, "pass": ok}
        return ok

    # --- C4 ----------------------------------------------------------------------------------
    def c4(self) -> Optional[bool]:
        self.p("C4, LBR6-wide-T (paired by deal; all-in equity decides)")
        rep, rw = {}, {}
        for a in ARMS:
            base = os.path.join(self.res, f"lbr6-wide-t-{a}")
            r = load(base + ".json")
            if r is None or not os.path.exists(base + ".csv.gz"):
                self.miss(f"lbr6-wide-t-{a}")
                continue
            rep[a], rw[a] = r, rows(base + ".csv.gz")
            if r.get("illegal_lbr6") or r.get("illegal_opponents"):
                self.js["flags"].append(f"C4: illegal actions against {a}")
        if len(rw) < 3:
            return None
        n = len(rw["S"]["equity"])
        if any(len(rw[a]["equity"]) != n for a in ARMS):
            raise SystemExit("C4: the three files were not read on the same number of deals")
        res: dict = {"deals": n}
        verdict = None
        for label, k in (("all", n), ("first 3,000 (INTERFACES' size)", min(INTERFACES_DEALS, n))):
            part: dict = {}
            for metric in ("equity", "a6", "actual"):
                own = {a: mean_se(rw[a][metric][:k]) for a in ARMS}
                h = max(EXACT, key=lambda a: own[a][0])
                d = [s - e for s, e in zip(rw["S"][metric][:k], rw[h][metric][:k])]
                x, se = mean_se(d)
                pairs = {}
                for p_, q_ in (("S", "X1"), ("S", "X2"), ("X1", "X2")):
                    pairs[f"{p_}-{q_}"] = mean_se([a - b for a, b in zip(rw[p_][metric][:k], rw[q_][metric][:k])])
                part[metric] = {"own": own, "H": h, "S_minus_H": (x, se), "z": x / se,
                                "fails": x >= 2.5 * se, "pairs": pairs}
            res[label] = part
            self.p(f"  {label} ({k:,} deals):")
            for metric in ("equity", "a6", "actual"):
                q = part[metric]
                own = ", ".join(f"{a} {pm(*q['own'][a])}" for a in ARMS)
                prs = ", ".join(f"{kk} {pm(*vv)}" for kk, vv in q["pairs"].items())
                self.p(f"    {metric:7s}: {own}; S minus H ({q['H']}) {pm(*q['S_minus_H'])}, z {q['z']:+.2f}"
                       f" -> {'fails' if q['fails'] else 'passes'}; {prs}")
            if label == "all":
                verdict = not part["equity"]["fails"]
        self.p(f"  C4 (all-in equity, {n:,} deals): {'pass' if verdict else 'FAIL'}")
        res["pass"] = verdict
        self.js["c4"] = res
        return verdict

    def run(self) -> None:
        r1 = self.c1()
        self.p()
        r2 = self.c2()
        self.p()
        r6 = self.c6()
        self.p()
        self.training()
        self.p()
        r3 = self.c3()
        self.p()
        r4 = self.c4()
        self.p()
        parts = {"C1": r1, "C2": r2, "C3": r3, "C4": r4, "C6": r6}
        if any(v is None for v in parts.values()):
            verdict = "incomplete"
        elif all(parts[c] is True for c in ("C1", "C2", "C3", "C4")) and r6 == "completes":
            verdict = "pass"
        elif all(parts[c] is True for c in ("C1", "C2", "C3", "C4")) and r6 == "blocked":
            verdict = "pass on C1 to C4, C6 blocked"
        else:
            verdict = "fail: " + ", ".join(c for c, v in parts.items() if v is False or v == "FAIL")
        self.js["parts"] = parts
        self.js["verdict"] = verdict
        self.p(f"Verdict (C5 is L1's, cited): {verdict}")
        if self.js["flags"]:
            self.p("Flags: " + "; ".join(self.js["flags"]))
        if self.js["missing"]:
            self.p("Missing: " + ", ".join(self.js["missing"]))
        print("\n".join(self.out))
        with open(os.path.join(self.res, "summary.json"), "w") as f:
            json.dump(self.js, f, indent=1, default=str)


if __name__ == "__main__":
    Summary(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")).run()
