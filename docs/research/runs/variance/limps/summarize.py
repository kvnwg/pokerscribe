"""The figures reported beside the rules of AIVAT's validation for limp menus (PREREG.md,
section 6): none of them decides a pass. The rules are validate.py's, run by run.sh.

    python docs/research/runs/variance/limps/summarize.py ROWS_DIR > summary.md

ROWS_DIR holds each match's rows (`<id>.bin`, from `six_max_lab match --rows`). Read beside
them: `plan-S.json`, `plan-M.json`, `plan-E.json`, `limps.json`, and the folders
`validation/` (the logs), `coverage/` and `timing/` here (in $LIMPS_OUT for run.sh's dry run).

Per arm: each match's AIVAT minus main, the deals AIVAT needs for main's SE ((SE AIVAT /
SE main) squared), and its wall-clock; AIVAT minus main pooled over the arm's agreement
matches and over all six, with |d| + 3 SE; the limp counts; AIVAT's cost (hands a second with
it on and off); and the smallest bias confined to limped hands the pooled agreement figure
would show at 3 SE (3 SE over the share of hands with a limp).
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
# run.sh's dry run keeps its plans and logs elsewhere (LIMPS_OUT); the run keeps them here.
OUT = Path(os.environ.get("LIMPS_OUT", HERE))
sys.path.insert(0, str(ROOT / "tools"))

from variance import Match, load_rows, stats  # noqa: E402

ARMS = ("S", "M", "E")


def deals_ratio(se_aivat: float, se_main: float) -> float:
    """The share of main's deals AIVAT needs for the same SE."""
    return (se_aivat / se_main) ** 2


def pool(figures: list[tuple[float, float]]) -> tuple[float, float]:
    """Inverse-variance pooling of independent (mean, SE) pairs."""
    w = [1.0 / se**2 for _, se in figures]
    mean = sum(wi * m for wi, (m, _) in zip(w, figures)) / sum(w)
    return mean, 1.0 / math.sqrt(sum(w))


def seconds(log: str) -> float | None:
    """The match's own wall-clock, the last `N.N s` line six_max_lab prints."""
    found = re.findall(r"^([0-9]+(?:\.[0-9]+)?) s$", log, flags=re.M)
    return float(found[-1]) if found else None


def match_figures(rows: Path) -> dict:
    """AIVAT, main and AIVAT minus main in bb/100 with their SEs, for the agent at the
    lineup's first place, deal by deal (as validate.py reads them)."""
    header, data = load_rows(rows)
    m = Match(header, data, rows.stem)
    main = m.per_100(m.deal_mean(m.main))
    aivat = m.per_100(m.deal_mean(m.aivat))
    out = {"deals": m.deals, "hands": m.deals * m.replays}
    for key, x in (("main", main), ("aivat", aivat), ("aivat-main", aivat - main)):
        out[key] = stats(x)
    out["ratio"] = deals_ratio(out["aivat"][1], out["main"][1])
    return out


def fmt(p: tuple[float, float]) -> str:
    return f"{p[0]:+.3f} ± {p[1]:.3f}"


def main() -> int:
    rows_dir = Path(sys.argv[1])
    plan = json.loads((OUT / "limps.json").read_text())
    print("# AIVAT for limp menus: the figures beside the rules\n")
    print("Reported, not judged (PREREG.md, section 6). The rules: `result-S.md`, `result-M.md`, "
          "`result-E.md`.\n")
    summary = {}
    for arm in ARMS:
        p = json.loads((OUT / f"plan-{arm}.json").read_text())
        menu = plan["arms"][arm]["limp"]
        print(f"## Arm {arm}: limp {menu}\n")
        print("| Match | Kind | Shared randomness | Deals | AIVAT minus main | "
              "Deals AIVAT needs (of main's) | Wall-clock (s) |")
        print("| --- | --- | --- | ---: | ---: | ---: | ---: |")
        figs = {}
        for m in p["matches"]:
            f = match_figures(rows_dir / f"{m['id']}.bin")
            log = OUT / "validation" / f"{m['id']}.log"
            f["seconds"] = seconds(log.read_text()) if log.exists() else None
            figs[m["id"]] = (m, f)
            wall = f"{f['seconds']:.0f}" if f["seconds"] is not None else "?"
            print(f"| {m['id']} | {m['kind']} | {'on' if m['shared'] else 'off'} | "
                  f"{f['deals']:,} | {fmt(f['aivat-main'])} | {f['ratio']:.3f} | {wall} |")
        agree = [f["aivat-main"] for m, f in figs.values() if m["kind"] == "agreement"]
        every = [f["aivat-main"] for _, f in figs.values()]
        ratios = [f["ratio"] for m, f in figs.values() if m["kind"] == "agreement"]
        ratios_off = [f["ratio"] for m, f in figs.values()
                      if m["kind"] == "agreement" and not m["shared"]]
        ratios_on = [f["ratio"] for m, f in figs.values()
                     if m["kind"] == "agreement" and m["shared"]]
        pa, pe = pool(agree), pool(every)
        print()
        print(f"- AIVAT minus main, pooled over the 4 agreement matches: {fmt(pa)} bb/100, "
              f"|d| + 3 SE = {abs(pa[0]) + 3 * pa[1]:.3f}")
        print(f"- ... over all 6 matches: {fmt(pe)} bb/100, |d| + 3 SE = "
              f"{abs(pe[0]) + 3 * pe[1]:.3f}")
        print(f"- Deals AIVAT needs for main's SE, agreement matches: mean {sum(ratios) / 4:.3f} "
              f"(shared randomness off {min(ratios_off):.3f} to {max(ratios_off):.3f}, on "
              f"{min(ratios_on):.3f} to {max(ratios_on):.3f})")
        cov = {}
        for kind in ("agreement", "identical"):
            path = OUT / "coverage" / f"{arm}-{kind}.json"
            if path.exists():
                cov[kind] = json.loads(path.read_text())["shares"]
        if cov:
            print("- Limp counts, shares of hands (agreement / identical lineup): "
                  + "; ".join(
                      f"{k.replace('_', ' ')} {cov['agreement'][k]:.4f} / "
                      f"{cov.get('identical', cov['agreement'])[k]:.4f}"
                      for k in ("limp", "limp_flop", "limp_raised", "limp_multiway_flop",
                                "complete_only", "flop", "multiway_flop")))
            share = cov["agreement"]["limp"]
            if share > 0:
                print(f"- Smallest bias confined to hands with a limp that the pooled agreement "
                      f"figure shows at 3 SE: {3 * pa[1] / share:.2f} bb/100 of those hands")
        on = OUT / "timing" / f"{arm}-on.log"
        off = OUT / "timing" / f"{arm}-off.log"
        timing = None
        if on.exists() and off.exists():
            s_on, s_off = seconds(on.read_text()), seconds(off.read_text())
            hands = plan["timing"]["deals"] * 6
            timing = (hands / s_on, hands / s_off)
            print(f"- AIVAT's cost, {plan['timing']['deals']:,} deals on "
                  f"{plan['timing']['threads']} threads: {timing[0]:,.0f} hands a second with "
                  f"AIVAT, {timing[1]:,.0f} without ({s_on:.1f} s and {s_off:.1f} s, "
                  f"{s_on / s_off:.2f} times the time)")
        print()
        summary[arm] = {"pooled_agreement": pa, "pooled_all": pe,
                        "ratio_mean": sum(ratios) / 4, "timing": timing, "coverage": cov}
    print("```json")
    print(json.dumps(summary, indent=1))
    print("```")
    return 0


if __name__ == "__main__":
    sys.exit(main())
