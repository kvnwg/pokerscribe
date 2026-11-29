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
  bit the same; then the layout and preflop chunks against it;
- preflop LBR: the paired comparisons pooled with equal weights, z against preflop.pass_z, on
  the first seeds and then the fresh ones; and, reported, the gate agent's LBR runs on seeds
  7401 to 7410 beside Phase 7's own;
- f16: the chunks pooled, on AIVAT unless a decision is unexplained, against z and the margin;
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
from tools.slumbot.job import pool, pool_compares, same_play  # noqa: E402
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
        if not diffs:
            for slot in ("layout", "preflop"):
                s = cfg.get(slot)
                if not s:
                    md.append(f"- **{slot.capitalize()}**: slot empty, skipped")
                    continue
                r = maybe(folder, f"match-{slot}.json")
                d = same_play(rep, r, exact) if r else [f"no match-{slot}.json"]
                bit = r is not None and not same_play(rep, r, exact=True)
                if slot == "layout":
                    passes = not d
                    speed = rep["timing"]["seconds"] / r["timing"]["seconds"] if r else None
                    md.append(f"- **Layout**: {'the same play' if passes else 'differs'}"
                              + (" (bit for bit)" if bit else "")
                              + (f", {speed:.2f} times as fast" if speed else ""))
                    out["layout"] = {"passes": passes, "speed_up": speed, "bit_identical": bit}
                    if passes != (dec.get("layout") or {}).get("passes"):
                        self.differ("layout: the job's pass differs")
                else:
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
                    slots[slot] = s
            if dec.get("slumbot_agent") != agent:
                self.differ(f"slumbot_agent: the rule gives {agent}, the job "
                            f"{dec.get('slumbot_agent')}")
            if (dec.get("slumbot_slots") or {}) != slots:
                self.differ(f"slumbot_slots: the rule gives {sorted(slots)}, the job "
                            f"{sorted(dec.get('slumbot_slots') or {})}")
            out["slumbot_agent"] = agent
            out["slumbot_slots"] = sorted(slots)
            md += ["", f"The Slumbot run plays: `{' '.join(agent)}`", ""]
            f16 = cfg.get("f16")
            if f16:
                reports = [maybe(folder, f"match-f16-{k:02d}.json")
                           for k in range(1, f16["chunks"] + 1)]
                if all(reports):
                    p = pool(reports, "search")
                    edge, se = -p["decides"]["bb_per_100"], p["decides"]["se"]
                    z = edge / se if se > 0 else None
                    passes = z is not None and z > f16["z"] and \
                        edge - 2.5 * se > -f16["margin_bb_per_100"]
                    out["f16"] = {"bb_per_100": edge, "se": se, "z": z, "passes": passes,
                                  "measure": p["measure"]}
                    md.append(f"- **f16** against f32 ({p['measure']}): {fmt(edge)} ± "
                              f"{se:.2f} bb/100, z {fmt(z)}: "
                              f"{'not worse' if passes else 'worse, or not shown not worse'}")
                    if passes != (dec.get("f16") or {}).get("passes"):
                        self.differ("f16: the job's pass differs")
                else:
                    md.append("- **f16**: not all chunks are there (the run stopped first?)")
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
