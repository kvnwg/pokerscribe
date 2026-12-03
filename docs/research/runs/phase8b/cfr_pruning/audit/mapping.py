"""The production estimate of AUDIT.md, section 2.3: the lab branches mapped onto Mark 3's stages.

    python3 mapping.py results/branches/branches.jsonl \
        ../../../phase8/results/calibration/stages.jsonl

(i) Nodes saved per pruned action, from the A64 ladder line whose pruned actions per iteration
are nearest Mark 3's last interval, times Mark 3's pruned actions per iteration in each interval.
(ii) Mark 3's ceiling: from 512M on, the fall in nodes per iteration below its peak.
Shares are of the nodes an unpruned run would touch. Standard library only.
"""

import collections
import json
import sys


def ladder(path):
    """Mean nodes, CPU-hours per million and pruned actions per iteration, by arm, at A64."""
    groups = collections.OrderedDict()
    with open(path) as f:
        for line in f:
            d = json.loads(line)
            if d["label"] == "A64" and not d.get("streets_counted"):
                groups.setdefault(d["arm"], []).append(d)

    def mean(v, k):
        return sum(x[k] for x in v) / len(v)

    return {
        a: {
            "nodes": mean(v, "nodes_per_iteration"),
            "cpu": mean(v, "cpu_hours_per_million"),
            "pruned": mean(v, "pruned_actions_per_iteration"),
        }
        for a, v in groups.items()
    }


def intervals(path):
    """(start, end, nodes per iteration, pruned actions per iteration) between Mark 3's stages."""
    out, prev = [], None
    with open(path) as f:
        for line in f:
            d = json.loads(line)
            p, it = d["pruning"], d["iterations"]
            if prev:
                n = it - prev[0]
                out.append((prev[0], it, (p["nodes_touched"] - prev[1]) / n,
                            (p["pruned_actions"] - prev[2]) / n))
            else:
                out.append((0, it, p["nodes_touched"] / it, 0.0))
            prev = (it, p["nodes_touched"], p["pruned_actions"])
    return out


def shares(iv, per_action, lo, hi):
    """Saved shares (i) and (ii) over the intervals inside [lo, hi], weighted by length."""
    peak = max(x[2] for x in iv)
    saved = total = saved_ub = total_ub = 0.0
    for a, b, n, pa in iv:
        if a < lo or b > hi:
            continue
        w = b - a
        s = per_action * pa
        ub = max(peak - n, 0.0) if a >= 512e6 else 0.0
        saved += w * s
        total += w * (n + s)
        saved_ub += w * ub
        total_ub += w * (n + ub)
    return 100 * saved / total, 100 * saved_ub / total_ub


def main():
    lab = ladder(sys.argv[1])
    iv = intervals(sys.argv[2])
    none = lab["none"]
    last = iv[-1][3]
    plain = [a for a in lab if a.startswith("plain")]
    line = min(plain, key=lambda a: abs(lab[a]["pruned"] - last))
    per_action = (none["nodes"] - lab[line]["nodes"]) / lab[line]["pruned"]
    print(f"Ladder line nearest Mark 3's last interval ({last:.2f} pruned actions an iteration): "
          f"{line}, {lab[line]['pruned']:.2f}; nodes saved per pruned action {per_action:.2f}\n")
    print("| Interval, M | Nodes an iteration | Pruned actions an iteration | (i) | (ii) |")
    print("| --- | ---: | ---: | ---: | ---: |")
    peak = max(x[2] for x in iv)
    for a, b, n, pa in iv:
        s = per_action * pa
        ub = max(peak - n, 0.0) if a >= 512e6 else 0.0
        print(f"| {a / 1e6:,.0f} to {b / 1e6:,.0f} | {n:.1f} | {pa:.2f} | "
              f"{100 * s / (n + s):.1f}% | {100 * ub / (n + ub):.1f}% |")
    print()
    for lo, hi in [(128e6, 1024e6), (0, 1024e6), (128e6, 4096e6), (0, 4096e6)]:
        i, ii = shares(iv, per_action, lo, hi)
        print(f"{lo / 1e6:,.0f}M to {hi / 1e6:,.0f}M: (i) {i:.2f}%, (ii) {ii:.2f}%")
    print("\nSensitivity, (i) with each plain line's nodes per pruned action:")
    for a in plain:
        if lab[a]["pruned"] > 0:
            k = (none["nodes"] - lab[a]["nodes"]) / lab[a]["pruned"]
            print(f"  {a}: {k:.2f} a pruned action; 128M to 1,024M "
                  f"{shares(iv, k, 128e6, 1024e6)[0]:.2f}%, 128M to 4,096M "
                  f"{shares(iv, k, 128e6, 4096e6)[0]:.2f}%")


if __name__ == "__main__":
    main()
