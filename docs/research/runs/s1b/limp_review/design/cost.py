"""Item 8's full-scale cost arithmetic (BENCH.md, section 4). Inputs, all from the repository:
PLAN.md (prices; six-lean dense speed 410,000 central, 330,000 slow; sizes), Route L's record
(lab rho 1.70 against about 1.37 at full scale), A0 (18 minutes for 11 readings), this lane's
benchmark (rho_lab(L2) 1.13 to 1.22). Standard library only.

    python cost.py > results/cost.txt
"""
from __future__ import annotations

PRICE = {"c4a-highcpu-64": 1.60, "c4a-highmem-64": 2.42}       # $/h, Spot + disk (PLAN.md, 4)
S_SPEED = {"central": 410_000, "slow": 330_000}                 # six-lean, dense, unpruned, 64 vCPUs
RHO_L2_LAB = (1.134, 1.222)                                     # phase 1, phase 2 (alone)
SHRINK = (1.37 - 1) / (1.70 - 1)                                # Route L: full-scale (rho-1) / lab (rho-1)
RHO_L2 = {"central": 1 + SHRINK * (sum(RHO_L2_LAB) / 2 - 1), "slow": 1 + (max(RHO_L2_LAB) - 1)}
CKPT = 1.04                                                     # checkpoints, 4% of training (PLAN.md)
H = {  # hours, (central, slow)
    "boot": (0.5, 0.5),
    "read_m1": (0.3, 0.4), "read_m2": (0.3, 0.4),               # A0-sized: 11 conditions in 18 min
    "read_m4": (1.0, 1.3),                                      # 4 x the exploiter deals, a repeat
    "br6": (1.4, 1.8), "uploads": (0.5, 0.5),
    "preempt": (0.9, 2.4),                                      # 1.5 and 4 preemptions, 0.6 h each
}


def train_hours(iters: float, case: str, arm: str) -> float:
    v = S_SPEED[case] / (RHO_L2[case] if arm == "L2" else 1.0)
    return iters / v / 3600 * CKPT


def main() -> None:
    print(f"rho(L2) at full scale: central {RHO_L2['central']:.3f} (lab {sum(RHO_L2_LAB) / 2:.3f} "
          f"shrunk by Route L's {SHRINK:.2f}), slow {RHO_L2['slow']:.3f} (the lab's larger, unshrunk)")
    out = {}
    for i, case in enumerate(("central", "slow")):
        t_s = train_hours(4.096e9, case, "S")
        t_l = train_hours(4.096e9, case, "L2")
        over = sum(v[i] for v in H.values())
        comp = t_s + t_l + over
        rep = t_s + t_l + H["read_m1"][i] + H["read_m2"][i] + H["read_m4"][i] + H["boot"][i] + H["preempt"][i] / 2
        cont = train_hours(16.384e9 - 4.096e9, case, "S") + 1.0 + (0.2 if case == "slow" else 0)
        out[case] = (comp, rep, cont)
        print(f"\n{case}: S to 4,096M {t_s:.2f} h, L2 {t_l:.2f} h, overheads {over:.1f} h")
        for m, p in PRICE.items():
            print(f"- {m}: comparison (one seed each) {comp:.1f} h ${comp * p:.1f}; "
                  f"a second seed each +{rep:.1f} h ${rep * p:.1f}; "
                  f"the selected arm on to 16,384M +{cont:.1f} h ${cont * p:.1f} (S's speed; L2 x {RHO_L2[case]:.2f})")
    p = PRICE["c4a-highcpu-64"]
    c, r, n = out["central"]
    s_c, s_r, s_n = out["slow"]
    m_min = (H["boot"][0] + 0.5) * p
    m1 = (H["boot"][0] + train_hours(1.024e9, "central", "S") + train_hours(1.024e9, "central", "L2") + H["read_m1"][0]) * p
    print(f"\nc4a-highcpu-64, two arms (S, L2):")
    print(f"- minimum: the calibration stop ${m_min:.1f}; a futility stop at 1,024M ${m1:.1f}")
    print(f"- expected: the comparison ${c * p:.1f} + 0.4 x a second seed ${r * p:.1f} = ${(c + 0.4 * r) * p:.1f}; "
          f"with the winner on to 16,384M ${(c + 0.4 * r + n) * p:.1f}")
    print(f"- maximum (slow, a second seed, the winner to 16,384M): ${(s_c + s_r + s_n) * p:.1f}; "
          f"with a remedy arm (1.5 x the comparison) ${(1.5 * (s_c + s_r) + s_n) * p:.1f}")


if __name__ == "__main__":
    main()
