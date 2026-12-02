"""The Phase 7 checks run and Slumbot run, read on the Mac by the rules pre-registered in
experiments.md ("Phase 7: the Slumbot match and the bundled checks, the plan (29 Nov 2026)")
and set in checks.json and slumbot.json, next to this file.

    python3 docs/research/runs/phase7_slumbot/slumbot_gate.py --checks CHECKS [--slumbot SLUMBOT]

CHECKS and SLUMBOT hold each run's results, downloaded from the bucket (README.md, "The runs,
step by step"). The job decided each check and the match on the machine; this works every
decision out again from the raw files, with the job's own definitions (tools/slumbot/job.py
and luck.py), and says where they differ:

- the config: its fingerprint against the job's (the files here must be the ones launched);
- the reproduction: match-reproduce.json against Phase 7's match-01.json in the repo, by the
  rule checks.json names (``no_harm_rule``: the same play, or exact), and whether it is bit for
  bit the same; then the preflop chunk against it;
- PR #60's Part A (the layout slot): bench.json and match-pilot.json against Phase 7's
  bench.json and pilot.json (in --phase7), with the reproduction, by the same rule and to the
  last digit, and the times beside Phase 7's;
- preflop LBR: the paired comparisons pooled with equal weights, z against preflop.pass_z, on
  the first seeds and then the fresh ones; and, reported, the gate agent's LBR runs on seeds
  7401 to 7410 beside Phase 7's own;
- PR #60's Part B (the f16 slot): the size from the pilot, the match and its repeat pooled (H's
  own figures, on AIVAT unless a decision is unexplained) against the margin, LBR against H
  minus against the gate agent by setting, and H's bench and chunk against the blueprint;
- each no-worse check (``no_worse.NAME``, Part B's design for other options) the same way, its
  bench against what its options must make it say (``bench.expect``), its files named after it;
- what the Slumbot run plays (decision.json's slumbot_agent, and slumbot_slots, the slots
  whose tables and prepare it needs), from the passes;
- the Slumbot pilot and match from every hand of the logs: the measures, the pilot's choice,
  the match's reading on it against Kevin's bar (not behind Slumbot: z above -2.5), with
  "ahead" (z at least 2.5) beside it, the edge it could detect (2.5 SE), and each decision's
  draw against the action the log says was taken.

It writes summary.md and summary.json in the last folder named, and exits 1 if a decision of
the job doesn't match the rules (or a draw doesn't match its action).
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, REPO)

from tools.slumbot import luck  # noqa: E402
from tools.slumbot.bots import draw  # noqa: E402
from tools.slumbot.job import (STREETS, expected_fields, f16_lbr_reading,  # noqa: E402
                               f16_passes, f16_reading, f16_size, layout_reading,
                               pool_compares, same_play)
from tools.slumbot.session import hands_in, read_log  # noqa: E402

PHASE7 = os.path.join(REPO, "docs", "research", "runs", "phase7", "results")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def maybe(folder, name):
    path = os.path.join(folder, name)
    return load(path) if os.path.exists(path) else None


def fingerprint(path) -> str:
    with open(path, encoding="utf-8") as f:
        return hashlib.sha256(f.read().encode()).hexdigest()[:16]


def fmt(x, nd=2):
    return "n/a" if x is None else f"{x:+.{nd}f}"


class Reader:
    def __init__(self, configs=HERE, reference=None, phase7=PHASE7):
        self.configs = configs
        self.reference = reference or os.path.join(phase7, "match-01.json")
        self.phase7 = phase7
        self.differs = []
        self.md = []
        self.out = {}

    def differ(self, what):
        self.differs.append(what)

    def checks(self, folder):
        cfg = load(os.path.join(self.configs, "checks.json"))
        dec = maybe(folder, "decision.json")
        if dec is None:
            self.differ("checks: no decision.json")
            return
        if dec.get("fingerprint") != fingerprint(os.path.join(self.configs, "checks.json")):
            self.differ("checks: decision.json's fingerprint is not this checks.json's: read "
                        "with the files that were launched")
        out = {"fingerprint": dec.get("fingerprint")}
        md = self.md
        md += ["# Phase 7: the bundled checks", ""]
        rule = cfg.get("no_harm_rule", "same_play")
        exact = rule == "exact"
        if dec.get("no_harm_rule", "same_play") != rule:
            self.differ(f"no_harm_rule: checks.json says {rule}, the job used "
                        f"{dec.get('no_harm_rule')}")
        out["no_harm_rule"] = rule
        rep = maybe(folder, "match-reproduce.json")
        ref = load(self.reference)
        diffs = same_play(ref, rep, exact) if rep else ["no match-reproduce.json"]
        bits = rep is not None and not same_play(ref, rep, exact=True)
        out["reproduced"] = not diffs
        out["reproduced_bit_for_bit"] = bits
        if out["reproduced"] != dec.get("reproduced"):
            self.differ(f"reproduce: the rule says {out['reproduced']}, the job "
                        f"{dec.get('reproduced')}")
        md += [f"- **Reproduce** (seed {cfg['reproduce']['seed']}, "
               f"{cfg['reproduce']['deals']} deals): "
               + ("the same play as Phase 7's match-01.json" if not diffs else
                  f"differs: {'; '.join(diffs[:5])}")
               + f" ({'bit for bit' if bits else 'not bit for bit'}; rule: {rule})",
               ""]
        agent = list(cfg["agent"])
        slots = {}
        go_on = not diffs
        if go_on and cfg.get("layout"):
            lay = self.layout(folder, rule, ref, rep, dec)
            out["layout"] = lay
            go_on = lay is not None and lay["passes"]
        elif not cfg.get("layout"):
            md.append("- **Layout (PR #60, Part A)**: slot empty, skipped")
        if not go_on:
            if dec.get("slumbot_agent") is not None:
                self.differ(f"slumbot_agent: the rules give none (no Slumbot match), the job "
                            f"{dec.get('slumbot_agent')}")
            out["slumbot_agent"] = None
        else:
            s = cfg.get("preflop")
            if not s:
                md.append("- **Preflop**: slot empty, skipped")
            else:
                r = maybe(folder, "match-preflop.json")
                d = same_play(rep, r, exact) if r else ["no match-preflop.json"]
                bit = r is not None and not same_play(rep, r, exact=True)
                passes, lbr, rpt = not d, None, None
                if passes:
                    lbr = self.lbr(folder, s, "seeds")
                    passes = lbr is not None and lbr["z"] <= s["pass_z"]
                    if passes:
                        rpt = self.lbr(folder, s, "repeat_seeds")
                        passes = rpt is not None and rpt["z"] <= s["pass_z"]
                out["preflop"] = {"no_harm": not d, "no_harm_bit_identical": bit,
                                  "lbr": lbr, "repeat": rpt, "passes": passes}
                md.append(f"- **Preflop**: no harm {'yes' if not d else 'no'}"
                          f"{' (bit for bit)' if bit else ''}; LBR with "
                          f"minus without "
                          + (f"{lbr['a_minus_b']:+.1f} ± {lbr['se']:.1f} (z {lbr['z']:+.2f})"
                             if lbr else "not played")
                          + (f", repeat z {rpt['z']:+.2f}" if rpt else "")
                          + f": {'used' if passes else 'not used'} against Slumbot")
                if passes != (dec.get("preflop") or {}).get("passes"):
                    self.differ("preflop: the job's pass differs")
                if passes:
                    agent += s["args"]
                    slots["preflop"] = s
            if dec.get("slumbot_agent") != agent:
                self.differ(f"slumbot_agent: the rule gives {agent}, the job "
                            f"{dec.get('slumbot_agent')}")
            if (dec.get("slumbot_slots") or {}) != slots:
                self.differ(f"slumbot_slots: the rule gives {sorted(slots)}, the job "
                            f"{sorted(dec.get('slumbot_slots') or {})}")
            out["slumbot_agent"] = agent
            out["slumbot_slots"] = sorted(slots)
            md += ["", f"The Slumbot run plays: `{' '.join(agent)}`", ""]
            if cfg.get("f16"):
                out["f16"] = self.f16(folder, cfg["f16"], dec)
            else:
                md.append("- **f16 (PR #60, Part B)**: slot empty, skipped")
            for name, spec in (cfg.get("no_worse") or {}).items():
                out.setdefault("no_worse", {})[name] = self.h_check(
                    folder, name, spec, (dec.get("no_worse") or {}).get(name),
                    spec["bench"].get("expect") or {}, f"no-worse check {name}",
                    f"no-worse check {name} (`{' '.join(spec['args'])}`, Kevin's no-worse bar)")
            # Reported: the gate agent's LBR runs on Phase 7's own seeds.
            same = []
            for k in range(1, 11):
                ours = maybe(folder, f"lbr-gate-b56_14-{7400 + k}.json")
                theirs = maybe(self.phase7, f"lbr-search-b56_14-{k}.json")
                if ours and theirs:
                    same.append(ours["lbr_bb_per_100"] - theirs["lbr_bb_per_100"])
            if same:
                out["phase7_lbr_differences"] = same
                md.append(f"- Reported: the gate agent's LBR on seeds 7401 to {7400 + len(same)} "
                          f"minus Phase 7's: largest {max(abs(x) for x in same):.6f} bb/100")
        self.out["checks"] = out
        md.append("")

    def layout(self, folder, rule, ref, rep, dec):
        """PR #60's Part A, read again: the bench, the pilot and the chunk against the gate
        run's (in --phase7)."""
        md = self.md
        files = {"bench.json": (maybe(self.phase7, "bench.json"), maybe(folder, "bench.json")),
                 "pilot.json": (maybe(self.phase7, "pilot.json"),
                                maybe(folder, "match-pilot.json")),
                 "match-01.json": (ref, rep)}
        missing = [k for k, (a, b) in files.items() if a is None or b is None]
        if missing:
            md.append(f"- **Layout (PR #60, Part A)**: not read, {', '.join(missing)} missing "
                      f"here or in --phase7")
            if (dec.get("layout") or {}).get("passes") is not None:
                self.differ(f"layout: the job read it, the files aren't here ({missing})")
            return None
        r = layout_reading(rule, files)
        if r["passes"] != (dec.get("layout") or {}).get("passes"):
            self.differ(f"layout: the rules say {r['passes']}, the job "
                        f"{(dec.get('layout') or {}).get('passes')}")
        md.append(f"- **Layout (PR #60, Part A)**: the bench, the pilot and the gate's first chunk "
                  f"{'play' if r['passes'] else 'do not all play'} as the gate run's (rule: "
                  f"{rule}, as PR #60's layout_check.py's exit 3); to the last digit (its exit "
                  f"0): "
                  f"{'yes' if r['bit_identical'] else 'no'}")
        for name, f in r["files"].items():
            md.append(f"  - `{name}`: " + ("the same play" if f["same"] else
                                           f"differs: {'; '.join(f['differences'][:5])}")
                      + (", to the last digit" if f["bit_identical"] else ""))
        md += ["", "| Time (reported) | Gate run | Check | Times faster |",
               "| --- | ---: | ---: | ---: |"]
        for k, v in r["times"].items():
            rows = v.items() if k in STREETS else [("", v)]
            for m, t in rows:
                name = f"{k} {m}".strip()
                cells = ["n/a" if t[x] is None else f"{t[x]:.2f}" for x in ("gate", "check",
                                                                            "faster")]
                md.append(f"| {name} | " + " | ".join(cells) + " |")
        peak = r["bench_peak_resident_bytes"]
        md += ["", f"The bench's peak memory: {peak / 1e9:.2f} GB (leaf values "
               f"{r['leaf_values']})." if peak else "No peak memory in bench.json.", ""]
        return r

    def f16(self, folder, f16, dec):
        """PR #60's Part B, read again from the reports and the comparisons."""
        return self.h_check(folder, "f16", f16, dec.get("f16"), {"leaf_values": "f16"},
                            "f16 (PR #60, Part B)", "f16 (PR #60, Part B, Kevin's no-worse bar)")

    def h_check(self, folder, name, spec, job, expect, title, long_title):
        """H against the gate agent (Part B's design; the f16 check, a no-worse check), read
        again from the reports and the comparisons: its files are named after the check."""
        md = self.md
        margin = float(spec["margin_bb_per_100"])
        bench = maybe(folder, f"bench-{name}.json")
        pilot = maybe(folder, f"match-{name}-pilot.json")
        res = {"passes": False, "error": None, "deals": None, "main": None, "repeat": None,
               "lbr": None, "blueprint": None}
        if not isinstance(job, dict):
            md.append(f"- **{title}**: not finished (the run stopped first?)")
            return res
        wrong = expected_fields(bench, expect) if bench is not None else []
        if wrong:
            res["error"] = f"H's bench doesn't show its options ({'; '.join(wrong)})"
        elif pilot is not None and (pilot.get("config") or {}).get("shared_randomness") \
                is not True:
            res["error"] = "the pilot was not played with shared randomness"
        elif bench is None or pilot is None:
            res["error"] = f"bench-{name}.json or match-{name}-pilot.json missing"
        if res["error"]:
            md.append(f"- **{title}**: not judged: {res['error']}")
            if job.get("passes") or not job.get("error"):
                self.differ(f"{name}: the rules say not judged ({res['error']}), the job "
                            f"{job.get('passes')}")
            return res
        size = f16_size(pilot, spec["size"], margin)
        step = int(spec["size"]["step"])
        chunks = size["deals"] // step
        res["deals"] = size["deals"]

        def reading(prefix):
            reports = [maybe(folder, f"match-{prefix}-{k:02d}.json") for k in range(1, chunks + 1)]
            return f16_reading(reports, margin) if all(reports) else None

        res["main"] = reading(name)
        if res["main"] and res["main"]["passes"]:
            res["repeat"] = reading(f"{name}-repeat")
        lc = spec["lbr"]
        compares, here = {}, {}
        for st in lc["settings"]:
            compares[st], here[st] = [], []
            for k in range(1, int(lc["chunks"]) + 1):
                # Paired with the gate run's deals, or (PR #60's fallback) with LBR against L
                # played in this run.
                c = maybe(folder, f"compare-{name}-{st}-{k}.json")
                if c is None:
                    c = maybe(folder, f"compare-{name}-fresh-{st}-{k}.json")
                    if c is not None:
                        here[st].append(str(k))
                compares[st].append(c)
        if all(all(c) for c in compares.values()):
            res["lbr"] = f16_lbr_reading(compares, float(lc["z"]))
            for st, r in res["lbr"].items():
                r["played_here"] = here[st]
                theirs = sorted(((job.get("lbr") or {}).get(st) or {}).get("played_here") or {})
                if theirs != sorted(here[st]):
                    self.differ(f"{name}: LBR {st} against L played here in runs {here[st]} by "
                                f"the files, {theirs} by the job")
        bp = maybe(folder, f"match-{name}-blueprint.json")
        if bp:
            s = [r for r in bp["results"] if r["agent"] == "search"][0]
            res["blueprint"] = {"bb_per_100": s.get("bb_per_100"), "se": s.get("se"),
                                "aivat": (s.get("aivat") or {}).get("bb_per_100"),
                                "peak_resident_bytes": (maybe(folder, "peaks.json") or {})
                                .get(f"match-{name}-blueprint.json")}
        res["passes"] = f16_passes(res)
        if res["passes"] != job.get("passes"):
            self.differ(f"{name}: the rules say {res['passes']}, the job {job.get('passes')}")

        def line(r):
            return (f"H {fmt(r['h_bb_per_100'])} ± {r['se']:.2f} bb/100 on {r['measure']}, "
                    f"{r['deals']:,} deals, lower bound {fmt(r['lower_bound'])} against "
                    f"{-margin:+.1f}: {'passes' if r['passes'] else 'fails'}")

        md.append(f"- **{long_title}**: "
                  f"{'not worse' if res['passes'] else 'not shown not worse'}. The pilot's sd "
                  f"{size['sd_per_deal']:.1f} a deal ({size['measure']}) gives "
                  f"{size['deals']:,} deals.")
        md.append("  - The match: " + (line(res["main"]) if res["main"] else "not all chunks "
                                       "are here"))
        if res["repeat"]:
            md.append("  - The repeat: " + line(res["repeat"]))
        for st, r in (res["lbr"] or {}).items():
            md.append(f"  - LBR {st}, against H minus against the gate agent: "
                      f"{r['a_minus_b']:+.1f} ± {r['se']:.1f} (z {r['z']:+.2f}): "
                      f"{'worse' if r['worse'] else 'not worse'}; paired with "
                      + (f"LBR against L played in this run in runs {', '.join(r['played_here'])}"
                         f" (PR #60's fallback: the gate run's deals were missing or not the "
                         f"same deals; {job['lbr'][st]['played_here']})" if r["played_here"]
                         else "the gate run's deals"))
        hb = bench.get("peak_resident_bytes")
        md.append(f"  - Reported: H's bench in {bench.get('seconds', 0):.0f} s (peak "
                  + (f"{hb / 1e9:.2f} GB" if hb else "n/a") + ")"
                  + (f"; H against the blueprint {fmt(res['blueprint']['bb_per_100'])} bb/100, "
                     f"peak {res['blueprint']['peak_resident_bytes'] / 1e9:.2f} GB"
                     if res["blueprint"] and res["blueprint"]["peak_resident_bytes"] else ""))
        return res

    def lbr(self, folder, s, key):
        first, count = s["lbr"][key]
        comps = [maybe(folder, f"compare-preflop-{first + k}.json") for k in range(count)]
        if not all(comps):
            return None
        return pool_compares(comps)

    def slumbot(self, folder):
        cfg = load(os.path.join(self.configs, "slumbot.json"))["slumbot"]
        md = self.md
        md += ["# Phase 7: the Slumbot match", ""]
        stages = {}
        for stage, seed in (("pilot", cfg["seed"]), ("main", cfg["seed"] + 1)):
            records = []
            for path in sorted(glob.glob(os.path.join(folder, f"slumbot-{stage}-*.jsonl"))):
                records += read_log(path)
            hands = hands_in(records)
            bad = 0
            for h in hands:
                for k, d in enumerate(h.get("engine") or []):
                    probs = d["probs"]
                    u = draw(seed, h["hand"], k)
                    total, acc, pick = sum(p for _, p in probs), 0.0, probs[-1][0]
                    for c, p in probs:
                        acc += p / total
                        if u < acc:
                            pick = c
                            break
                    if pick != d["chosen"] or abs(u - d["u"]) > 1e-15:
                        bad += 1
            if bad:
                self.differ(f"{stage}: {bad} decisions whose draw doesn't give the action logged")
            if any("token" in r for r in records):
                self.differ(f"{stage}: a record has a token")
            stages[stage] = {"hands": hands, "aborted": sum(r.get("type") == "aborted"
                                                            for r in records),
                             "cut_off": sum(r.get("event") == "hand_cut_off" for r in records),
                             "outages": sum(r.get("event") == "outage" for r in records)}
        pilot = luck.report(stages["pilot"]["hands"])
        chosen = luck.choose(pilot)
        job_pilot = maybe(folder, "pilot.json")
        if job_pilot and job_pilot.get("chosen") != chosen:
            self.differ(f"pilot: the rule chooses {chosen}, the job {job_pilot.get('chosen')}")
        md.append(f"Pilot: {pilot['hands']} hands (of {cfg['pilot']['hands']}), SE by measure: "
                  + ", ".join(f"{m} {pilot[m]['se']:.2f}" for m in luck.MEASURES
                              if pilot[m].get("se") is not None)
                  + f". Chosen: **{chosen}**.")
        main = luck.report(stages["main"]["hands"])
        done = main["hands"] >= cfg["match"]["hands"]
        j = luck.judge(main, chosen, cfg["match"]["pass_if_z_above"])
        r = main[chosen]
        result = {"pilot": {k: pilot[k] for k in luck.MEASURES}, "chosen": chosen,
                  "main": {k: main[k] for k in luck.MEASURES}, "hands": main["hands"],
                  "finished": done, "decides": j,
                  "ahead": j["ahead"],
                  "detectable_edge_bb_per_100": None if r.get("se") is None else 2.5 * r["se"],
                  "fixed_actions": main["fixed_actions"],
                  "counts": {s: {k: v for k, v in st.items() if k != "hands"}
                             for s, st in stages.items()}}
        job = maybe(folder, "slumbot.json")
        if job and done:
            if job["decides"]["measure"] != chosen or job["decides"]["passes"] != j["passes"]:
                self.differ("match: the job's reading differs from the rule's")
        md += ["", f"Match: {main['hands']} hands of {cfg['match']['hands']}"
               + ("" if done else " (**not finished: not judged**)"), ""]
        md += ["| Measure | bb/100 | SE | z |", "| --- | --- | --- | --- |"]
        for m in luck.MEASURES:
            x = main[m]
            se = "n/a" if x.get("se") is None else "%.2f" % x["se"]
            mark = " (decides)" if m == chosen else ""
            md.append(f"| {m}{mark} | {fmt(x.get('bb_per_100'))} | {se} | {fmt(x.get('z'))} |")
        if done:
            se_text = "n/a" if j["se"] is None else "%.2f" % j["se"]
            md += ["", f"On {chosen}: {fmt(j['bb_per_100'])} ± {se_text} bb/100, "
                   f"z {fmt(j['z'])}: **{'passes' if j['passes'] else 'does not pass'}** "
                   f"Kevin's bar (not behind Slumbot: z above {j['pass_if_z_above']}). "
                   f"Ahead of Slumbot (z at least 2.5): {'yes' if j['ahead'] else 'no'}. "
                   f"The match could detect {fmt(result['detectable_edge_bb_per_100'])} bb/100 "
                   f"(2.5 SE)."]
        md += ["", f"Aborted hands {stages['main']['aborted'] + stages['pilot']['aborted']}, "
               f"hands cut off by a stop {stages['main']['cut_off'] + stages['pilot']['cut_off']}"
               f", outage notes {stages['main']['outages'] + stages['pilot']['outages']}, "
               f"actions fixed {main['fixed_actions'] or 'none'}, showdowns {main['showdowns']} "
               f"(result checks {main['checks']}).", ""]
        self.out["slumbot"] = result


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--checks", required=True, help="the checks run's results")
    p.add_argument("--slumbot", help="the Slumbot run's results")
    p.add_argument("--configs", default=HERE, help="the folder of checks.json and slumbot.json "
                                                   "(default: this one)")
    p.add_argument("--reference", default=None, help="the match the reproduction must equal "
                                                     "(default: Phase 7's match-01.json)")
    p.add_argument("--phase7", default=PHASE7, help="Phase 7's results (LBR, reported)")
    a = p.parse_args(argv)
    r = Reader(a.configs, a.reference, a.phase7)
    r.checks(a.checks)
    if a.slumbot:
        r.slumbot(a.slumbot)
    r.out["differences"] = r.differs
    r.md += ["## Against the job", ""]
    r.md += [f"- {d}" for d in r.differs] or ["No differences: every decision of the job "
                                              "follows the rules."]
    dest = a.slumbot or a.checks
    with open(os.path.join(dest, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(r.md) + "\n")
    with open(os.path.join(dest, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(r.out, f, indent=1, sort_keys=True, default=str)
    print("\n".join(r.md))
    return 1 if r.differs else 0


if __name__ == "__main__":
    sys.exit(main())
