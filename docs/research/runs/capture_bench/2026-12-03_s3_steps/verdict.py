"""Applies part 1's verdict rule (PREREG.md) to a stats.json written by tools/capture_stats.py.

    python docs/research/runs/capture_bench/2026-12-03_s3_steps/verdict.py <stats.json>

Prints, for each step, every condition with the bound that decided it, and for a failed no-harm
condition whether the point estimate is itself past the tolerance (harm) or within it (a lack of
precision). Bounds are one-sided at the level named (capture_stats' "upper"/"lower")."""
from __future__ import annotations

import json
import sys

PHONES = ("phone-nominal", "phone-hard")
INC_TOL, COR_TOL = 0.001, -0.005  # +0.1 point, -0.5 point


def pp(x: float) -> str:
    return f"{100 * x:+.2f}"


def main(path: str) -> int:
    d = json.load(open(path))
    pairs, gates = d["pairs"], d["gates"]

    def ch(profile, arm):
        return f"camera:{profile}" + ("" if arm == "B" else ":" + {"A": "raw", "G": "geom", "T": "tone"}[arm])

    def pair(profile, t, c):
        return pairs[f"{ch(profile, t)} against {ch(profile, c)}"]

    lines, verdicts = [], {}

    def no_harm(o, name, tol, upper):
        x = o["difference"]
        b = o["upper"]["0.95"] if upper else o["lower"]["0.95"]
        ok = b <= tol if upper else b >= tol
        other = o["lower"]["0.95"] if upper else o["upper"]["0.95"]
        clear = other > tol if upper else other < tol  # even the favourable bound is past the tolerance
        why = "" if ok else ((" (harm: the estimate itself is past the tolerance"
                              + ("; so is the other 95% bound, " + pp(other) if clear else
                                 "; the other 95% bound, " + pp(other) + ", is not") + ")")
                             if (x > tol if upper else x < tol)
                             else " (lack of precision: the estimate is within the tolerance)")
        side = "upper" if upper else "lower"
        lines.append(f"  - no harm, {name}: {side} 95% {pp(b)} against {pp(tol)} point: "
                     f"{'pass' if ok else 'FAIL'}{why}; estimate {pp(x)} (SE {100 * o['se']:.2f})")
        return ok

    for step, (t, c) in (("Geometry (G against A)", ("G", "A")), ("Tone table (T against G)", ("T", "G"))):
        lines.append(f"\n### {step}\n")
        benefit = []
        for prof in PHONES:
            o = pair(prof, t, c)["outcomes"]
            bi, bc = o["incorrect"]["upper"]["0.9875"], o["correct"]["lower"]["0.9875"]
            benefit.append(bi < 0 or bc > 0)
            lines.append(f"  - benefit, {prof}: incorrect upper 98.75% {pp(bi)}, correct lower 98.75% {pp(bc)}: "
                         f"{'yes' if benefit[-1] else 'no'}")
        harm_ok = []
        for prof in PHONES:
            o = pair(prof, t, c)["outcomes"]
            harm_ok.append(no_harm(o["incorrect"], f"{prof} incorrect", INC_TOL, True))
            harm_ok.append(no_harm(o["correct"], f"{prof} correct", COR_TOL, False))
        verdicts[step] = any(benefit) and all(harm_ok)
        lines.append(f"  - **verdict: {'earns its place' if verdicts[step] else 'does not earn its place'}**")

    lines.append("\n### Gate (B against T)\n")
    benefit = []
    for prof in PHONES + ("bad",):
        o = pair(prof, "B", "T")["outcomes"]["incorrect"]
        b = o["upper"]["0.9833"]
        benefit.append(b < 0)
        lines.append(f"  - benefit, {prof}: incorrect upper 98.33% {pp(b)} (estimate {pp(o['difference'])}): "
                     f"{'yes' if benefit[-1] else 'no'}")
    p = pair("phone-nominal", "B", "T")
    share = p["refused_treatment"] / p["pictures"]
    ok = [share <= 0.05]
    lines.append(f"  - no harm, refusals on phone-nominal: {p['refused_treatment']}/{p['pictures']} "
                 f"({100 * share:.2f}%) against 5%: {'pass' if ok[0] else 'FAIL'}")
    for prof in PHONES:
        ok.append(no_harm(pair(prof, "B", "T")["outcomes"]["incorrect"], f"{prof} incorrect", INC_TOL, True))
    cover = []
    for prof in PHONES + ("bad",):
        g = gates[f"{ch(prof, 'B')} against {ch(prof, 'T')}"]
        n = g["refused"]["pictures"] + g["accepted"]["pictures"]
        if g["refused"]["pictures"] < 0.01 * n:
            lines.append(f"  - coverage, {prof}: refuses {g['refused']['pictures']}/{n}, under 1%: not tested")
            continue
        r, a = g["refused"]["incorrect"], g["accepted"]["incorrect"]
        cover.append(r > a)
        lines.append(f"  - coverage, {prof}: refused {g['refused']['pictures']}/{n}; incorrect through T on refused "
                     f"{100 * r:.2f}% against accepted {100 * a:.2f}%: {'pass' if cover[-1] else 'FAIL'}")
    verdicts["Gate (B against T)"] = any(benefit) and all(ok) and all(cover)
    lines.append(f"  - **verdict: {'earns its place' if verdicts['Gate (B against T)'] else 'does not earn its place'}**")

    print("\n".join(lines).lstrip("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
