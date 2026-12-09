"""The gate re-priced under the $0 savings (../PROFILE.md, "The savings, priced").

    python3 docs/research/runs/s1b/launch/profile/price.py CONFIG

CONFIG: a gate config from make_config at the plan's defaults (``--phase gate --searcher S
--edge 10``, unpaired, lab rates times 2; its projection is the plan's $252.52). Only the
exploiter conditions change: each saving scales the deals of C's side (``*-f-c``, ``*-wt-c``,
``*-wh-c``), of R0's (``*-r0``) and of R's (``*-r``, reported, on C's deals), and an exact
speed-up scales C's CPU a deal. Machine hours are each condition's CPU hours over its kind's
concurrency times the packing, plus the overhead, at the plan's price an hour."""
import json
import sys
from statistics import NormalDist

TE = {"f": 10.0, "wt": 20.0, "wh": 20.0}      # Kevin's Te, bb/100
REG = {"f": 47_040, "wt": 43_008, "wh": 43_008}  # the registered deals a side, as sharded
TE_SE = 3.753                                   # Te = 3.753 SE(delta e)
# One side's sd a deal, bb/100, all-in equity: C (the searcher) and R0. wide-T: the lab's E
# against S and against R (b_lab/results_n, 12,000 deals each); wide-H: wide-T's; fcpa6: the
# pilot's 410 on both (never measured against a searcher).
SD = {"f": (410.0, 410.0), "wt": (825.0, 738.0), "wh": (825.0, 738.0)}
COST_RATIO = 160.0  # a C deal's CPU over a blueprint deal's (the plan's 32 / 0.2)
# A6's variance over all-in equity's: wide-T from the lab's E (unpaired (6.51^2 + 5.34^2) /
# (7.53^2 + 6.74^2); paired (6.27 / 7.15)^2), wide-H on wide-T's, fcpa6 the blueprint files'
# upper end (runs/s0/lbr6.md: SE ratios 0.72 to 0.80).
A6_UNPAIRED = {"f": 0.64, "wt": 0.694, "wh": 0.694}
A6_PAIRED = {"f": 0.64, "wt": 0.769, "wh": 0.769}


def load(path):
    d = json.load(open(path))
    return d["projection"], d["conditions"]


def exploiter(name):
    parts = name.split("-")
    if len(parts) == 3 and parts[1] in TE and parts[2] in ("c", "r0", "r"):
        return parts[1], parts[2]
    return None


def price(p, conds, c=None, r0=None, speed=1.0, only=None):
    """CPU hours, machine hours and dollars with C's deals times ``c``, R0's times ``r0`` (R
    follows C), C's CPU a deal times ``speed``. ``only``: "strength" for every condition but
    the exploiters, "exploiters" for the exploiters alone (no overhead)."""
    c = c or {x: 1.0 for x in TE}
    r0 = r0 or {x: 1.0 for x in TE}
    cpu, hours = 0.0, 0.0 if only == "exploiters" else p["overhead_hours"]
    for name, v in p["by_condition"].items():
        e = exploiter(name)
        if (only == "strength" and e) or (only == "exploiters" and not e):
            continue
        h = v["cpu_hours"]
        if e:
            x, side = e
            h *= {"c": c[x] * speed, "r0": r0[x], "r": c[x]}[side]
        cpu += h
        hours += h / (p["concurrency"][conds[name]["kind"]] * p["packing"])
    return cpu, hours, hours * p["price_per_hour"]


def paired(sd):
    """C's and R0's deals for the registered SE from a paired sd a deal."""
    return {x: (sd[x] * TE_SE / TE[x]) ** 2 / REG[x] for x in TE}


def neyman(ratio=COST_RATIO):
    """Unpaired, each side's deals in proportion to its sd over the root of its cost a deal,
    for the registered SE: C's and R0's deals over the registered."""
    c, r = {}, {}
    for x, (sc, sr) in SD.items():
        k = ratio ** 0.5
        total, var = sc * k + sr, sc * sc + sr * sr
        c[x], r[x] = (sc / k) * total / var, sr * total / var
    return c, r


def times(a, b):
    return {x: a[x] * b[x] for x in TE}


def main():
    p, conds = load(sys.argv[1])
    p410, p470 = paired({"f": 410, "wt": 783, "wh": 783}), paired({"f": 470, "wt": 783, "wh": 783})
    nc, nr = neyman()
    cv = {x: 0.857 for x in TE}  # extra R0 deals, 5 times C's, as a control variate at rho 0.5
    rows = [
        ("registered: unpaired, all-in equity", None, None, 1.0),
        ("r: unpaired, Neyman allocation", nc, nr, 1.0),
        ("j: paired, fcpa6 paired sd 410", p410, p410, 1.0),
        ("j: paired, fcpa6 paired sd 470", p470, p470, 1.0),
        ("s: j plus R0 at 6 times C's deals (control variate)", times(p410, cv), times(p410, {x: 6.0 for x in TE}), 1.0),
        ("t: A6 decides, unpaired", A6_UNPAIRED, A6_UNPAIRED, 1.0),
        ("r + t", times(nc, A6_UNPAIRED), times(nr, A6_UNPAIRED), 1.0),
        ("j + t", times(p410, A6_PAIRED), times(p410, A6_PAIRED), 1.0),
        ("u: exact speed-up of C, 8%", None, None, 0.92),
        ("j + u", p410, p410, 0.92),
        ("j + t + u", times(p410, A6_PAIRED), times(p410, A6_PAIRED), 0.92),
        ("fcpa6 on C at 0.6 of wide-T's rate (a price, not a saving)", {"f": 0.6, "wt": 1, "wh": 1}, None, 1.0),
    ]
    print("Neyman: C", {k: round(v, 3) for k, v in nc.items()}, "R0", {k: round(v, 2) for k, v in nr.items()})
    print("paired: sd 410", {k: round(v, 3) for k, v in p410.items()}, "sd 470", {k: round(v, 3) for k, v in p470.items()})
    # How much a wrong cost ratio costs: wide-T's sides allocated at 160, against the optimum,
    # when a C deal really costs 68 blueprint deals (this container) or 1,000.
    sc, sr = SD["wt"]
    for true in (68, 160, 1000):
        got = []
        for alloc in (true, COST_RATIO):
            c, r = neyman(alloc)
            scale = (sc * sc / c["wt"] + sr * sr / r["wt"]) / (sc * sc + sr * sr)
            got.append(scale * (c["wt"] * true + r["wt"]) / (true + 1))
        print(f"wide-T at a true cost ratio of {true}: the optimum's cost {got[0]:.3f} of equal "
              f"sides', allocated at {COST_RATIO:.0f} {got[1]:.3f}")
    print(f"{'':58s} {'CPU h':>7} {'machine h':>10} {'dollars':>8}")
    for name, c, r0, speed in rows:
        cpu, hours, usd = price(p, conds, c, r0, speed)
        print(f"{name:58s} {cpu:7.0f} {hours:10.1f} {usd:8.2f}")

    # Strength first: the strength conditions and the reported rows in one launch, the
    # exploiters in a second only if all six strength readings pass (one more overhead).
    nd = NormalDist()
    se = 10 / (2.5 + nd.inv_cdf(0.8))  # edge 10: a true +10 passes one reading with 0.80
    first = price(p, conds, only="strength")[2]
    extra = p["overhead_hours"] * p["price_per_hour"]
    ex = {"registered": price(p, conds, only="exploiters")[2],
          "paired 410": price(p, conds, p410, p410, only="exploiters")[2]}
    print(f"q, strength first: the first launch ${first:.2f}, the exploiters' launch "
          + ", ".join(f"${v:.2f} ({k})" for k, v in ex.items()) + f", plus ${extra:.2f} overhead")
    for edge in (5, 10, 13.44, 15, 20):
        p6 = nd.cdf(edge / se - 2.5) ** 6
        print(f"  true edge {edge:5}: all six strength readings pass with {p6:.4f}; expected "
              + ", ".join(f"${first + p6 * (v + extra):.2f} ({k})" for k, v in ex.items()))


if __name__ == "__main__":
    main()
