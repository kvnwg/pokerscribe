"""Reads the pre-registered validation's matches and applies its rules (README.md, "The
validation"). Written and committed before any of its matches was played.

    python docs/research/runs/variance/validate.py PLAN.json ROWS_DIR > RESULT.md

PLAN.json lists the matches (`local.json` for the local part). ROWS_DIR holds each match's
rows (`<id>.bin`, from `six_max_lab match --rows` or `arena --rows`). Exit 0 when every rule
passes, 1 otherwise.

The rules, for the agent at the lineup's first place, per match:

- every match: played as planned (seed, deals, shared randomness, table size, stack); no
  unexplained decision and, for blueprint agents, no unknown one (the reports are checked
  too, `<id>.json` next to the rows when there);
- identical agents: AIVAT within 3 SE of 0, and AIVAT minus main within 3 SE of 0;
- agreement: AIVAT minus main and AIVAT minus the real chips, deal by deal, each within 3 SE
  of 0;
- the SEs: the deals split into 40 equal batches in order; for AIVAT minus main the mean of
  the batches' z squared is between 0.45 and 1.84 (40 times it is chi-squared with 40
  degrees of freedom when the SEs are right and there is no bias: 99.8% of runs fall there);
- reported, not judged: the bias bound |d| + 3 SE of AIVAT minus main pooled over each
  agreement match and its repeat, and the SE ratios.

The validation passes when every match passes every rule.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))

from variance import Match, load_rows, stats  # noqa: E402

Z_BAR = 3.0
BATCHES = 40
MEAN_SQUARE = (0.45, 1.84)


def batch_mean_square(x: np.ndarray, batches: int = BATCHES) -> float:
    n = len(x) // batches
    zs = []
    for b in range(batches):
        m, se = stats(x[b * n : (b + 1) * n])
        zs.append(m / se)
    return float(np.mean(np.square(zs)))


def check(match: dict, rows_dir: Path) -> tuple[dict, list[str]]:
    header, rows = load_rows(rows_dir / f"{match['id']}.bin")
    m = Match(header, rows, match["id"])
    config = header["config"]
    seed = config["seed"]
    failures = []
    stack_bb = config["stack"] / config["big_blind"]
    played = (seed, m.deals, config["shared_randomness"], m.players, stack_bb)
    planned = (match["seed"], match["deals"], match["shared"], match["players"], match["stack_bb"])
    if played != planned:
        failures.append(
            f"played (seed, deals, shared randomness, players, stack) {played}, planned {planned}"
        )
    actual = m.per_100(m.deal_mean(m.actual))
    main = m.per_100(m.deal_mean(m.main))
    aivat = m.per_100(m.deal_mean(m.aivat))
    out = {"id": match["id"], "kind": match["kind"], "deals": m.deals, "seed": seed,
           "shared": config["shared_randomness"]}
    for label, x in (
        ("main", main),
        ("aivat", aivat),
        ("aivat-main", aivat - main),
        ("aivat-actual", aivat - actual),
    ):
        mean, se = stats(x)
        out[label] = (mean, se)
    out["se_ratio"] = out["aivat"][1] / out["main"][1]
    out["mean_square"] = batch_mean_square(aivat - main)
    z = lambda key: out[key][0] / out[key][1]  # noqa: E731
    judged = ["aivat-main"]
    if match["kind"] == "identical":
        judged.append("aivat")
    else:
        judged.append("aivat-actual")
    for key in judged:
        if abs(z(key)) >= Z_BAR:
            failures.append(f"{key} z {z(key):+.2f}")
    lo, hi = MEAN_SQUARE
    if not lo <= out["mean_square"] <= hi:
        failures.append(f"batches' mean z squared {out['mean_square']:.2f}")
    report = rows_dir / f"{match['id']}.json"
    if report.exists():
        r = json.loads(report.read_text())
        mine = next(x for x in r["results"] if x["index"] == m.agent)
        a = mine["aivat"]
        if a["unexplained_decisions"]:
            failures.append(f"{a['unexplained_decisions']} unexplained decisions")
        if match.get("blueprints", True):
            for x in r["results"]:
                if x["aivat"]["unknown_decisions"]:
                    failures.append(f"{x['agent']}: {x['aivat']['unknown_decisions']} unknown decisions")
        if abs(a["minus_main"] - out["aivat-main"][0]) > 1e-6:
            failures.append("the rows and the report differ")
    out["failures"] = failures
    return out, failures


def main() -> int:
    plan = json.loads(Path(sys.argv[1]).read_text())
    rows_dir = Path(sys.argv[2])
    results = []
    all_failures = 0
    for match in plan["matches"]:
        out, failures = check(match, rows_dir)
        results.append(out)
        all_failures += len(failures)
    print(f"# {plan['title']}\n")
    print("| Match | Kind | Shared randomness | Deals | Seed | Main | AIVAT | AIVAT minus main (z) | AIVAT minus real chips (z) | SE ratio | Batches' z² | Passes |")
    print("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
    f = lambda p: f"{p[0]:+.2f} ± {p[1]:.2f}"  # noqa: E731
    for o in results:
        print(
            f"| {o['id']} | {o['kind']} | {'on' if o['shared'] else 'off'} | {o['deals']:,} | {o['seed']} | "
            f"{f(o['main'])} | {f(o['aivat'])} | "
            f"{f(o['aivat-main'])} ({o['aivat-main'][0] / o['aivat-main'][1]:+.2f}) | "
            f"{f(o['aivat-actual'])} ({o['aivat-actual'][0] / o['aivat-actual'][1]:+.2f}) | "
            f"{o['se_ratio']:.3f} | {o['mean_square']:.2f} | "
            f"{'yes' if not o['failures'] else 'no: ' + '; '.join(o['failures'])} |"
        )
    print("\n## Bias bounds (reported, not judged)\n")
    for pair in plan.get("pairs", []):
        xs = [o for o in results if o["id"] in pair]
        w = [1 / o["aivat-main"][1] ** 2 for o in xs]
        d = sum(wi * o["aivat-main"][0] for wi, o in zip(w, xs)) / sum(w)
        se = 1 / math.sqrt(sum(w))
        print(f"- {' and '.join(pair)}: AIVAT minus main {d:+.3f} ± {se:.3f} bb/100; "
              f"|d| + 3 SE = {abs(d) + 3 * se:.3f}")
    verdict = "passes" if all_failures == 0 else "fails"
    print(f"\n**The validation {verdict}** ({all_failures} rule(s) failed).")
    return 0 if all_failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
