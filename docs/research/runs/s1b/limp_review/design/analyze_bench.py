"""Reads the co-training benchmark (PREREG.md, section 3) from results/bench.jsonl.

    python analyze_bench.py > results/bench.txt

Efficiency E(Qk) = v_Qk(S)/v_alone(S) + v_Qk(L2)/v_alone(L2), each repeat paired with the alone
run of the same round (round 1: steps 0 to 3, round 2: steps 4 to 7; Q1 and Q2 of the same
round). Makespan ratio M(Qk) = makespan(Qk) / (wall(Q1) + wall(Q2)). The rule: cheaper together
if E(Q3) >= 1.05 in both rounds, costlier if <= 0.95 in both, else no measurable difference.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GB = 1e9


def main() -> None:
    rows = [json.loads(t) for t in open(os.path.join(HERE, "results", "bench.jsonl"))]
    p1 = [r for r in rows if r["step"] == "phase1"]
    failed = [r for r in rows if r.get("exit") != 0]
    rows = [r for r in rows if r.get("exit") == 0]
    p2 = [r for r in rows if r["step"] != "phase1" and r.get("attempt", 1) == 2]
    print("## Phase 1 (warm-up, 4 threads, alone)\n")
    for r in p1:
        s = r["train"]["session"]
        print(f"- {r['arm']} to {r['to'] // 10**6}M: {s['iterations_per_second']:,.0f} it/s, "
              f"{r['wall']:.0f} s, peak {r['train']['peak_resident_bytes'] / GB:.2f} GB, "
              f"strategy {r['train']['strategy_bytes'] / GB:.3f} GB")
    v1 = {r["arm"]: r["train"]["session"]["iterations_per_second"] for r in p1 if r["to"] == 16_000_000}
    print(f"- rho_lab(L2) = v(S)/v(L2), 8M to 16M: {v1['S_b'] / v1['L2_b']:.3f}")
    print(f"- failed sessions, left out: {[(r['step'], r['arm'], r['at']) for r in failed]}")
    if not p2:
        return
    by = {}
    for r in p2:
        by.setdefault((r["rep"], r["step"]), []).append(r)
    # Round of each step: reps 0-3 round 1, 4-7 round 2.
    print("\n## Phase 2 (each from the 16M folders)\n")
    print("| Step | Round | Arm | Threads | it/s | Wall s | Makespan s | Peak GB | Longest save s | Export s |")
    print("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for (rep, q), rs in sorted(by.items()):
        for r in rs:
            t = r["train"]
            s = t["session"]
            print(f"| {q} | {1 + rep // 4} | {r['arm']} | {r['threads']} | {s['iterations_per_second']:,.0f} | "
                  f"{r['wall']:.0f} | {r['makespan']:.0f} | {t['peak_resident_bytes'] / GB:.2f} | "
                  f"{s['longest_save_seconds']:.2f} | {t['export_seconds']:.2f} |")
    out = {}
    print("\n## Efficiency and makespan\n")
    for rnd in (1, 2):
        def get(q):
            return [r for (rep, qq), rs in by.items() if qq == q and 1 + rep // 4 == rnd for r in rs]
        q1, q2 = get("Q1")[0], get("Q2")[0]
        va = {"S_b": q1["train"]["session"]["iterations_per_second"],
              "L2_b": q2["train"]["session"]["iterations_per_second"]}
        seq = q1["wall"] + q2["wall"]
        for q in ("Q3", "Q4"):
            rs = get(q)
            e = sum(r["train"]["session"]["iterations_per_second"] / va[r["arm"]] for r in rs)
            m = rs[0]["makespan"] / seq
            peak_sum = sum(r["train"]["peak_resident_bytes"] for r in rs) / GB
            out.setdefault(q, []).append(e)
            print(f"- Round {rnd}, {q}: E {e:.3f}, makespan ratio {m:.3f} "
                  f"(together {rs[0]['makespan']:.0f} s against {seq:.0f} s one after the other); "
                  f"the two peaks sum to {peak_sum:.2f} GB")
    e3 = out["Q3"]
    verdict = ("cheaper together" if all(e >= 1.05 for e in e3) else
               "costlier together" if all(e <= 0.95 for e in e3) else "no measurable difference")
    print(f"\n**Rule (Q3, both rounds)**: E {e3[0]:.3f} and {e3[1]:.3f}: **{verdict}**.")
    print(f"Q4 (oversubscribed), reported beside: E {out['Q4'][0]:.3f} and {out['Q4'][1]:.3f}.")


if __name__ == "__main__":
    main()
