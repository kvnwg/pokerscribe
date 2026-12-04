"""Read S1b step 3(a)'s pilot (`pilot_a.sh`) as PREREG.md fixes it: the stops, then the sizes.

    python docs/research/runs/s1b/preflop/pilot_a.py [results/pilot_a [FILES]]

FILES holds compare.py's full saves (`pilot_a.sh`'s `$F`, `pilot-T-A-<table>.json`).

- Stops for the manager before any judged deal: a crash (a step without its result), an
  illegal action, or a table where A loses to R by more than 3 SE at the pilot's 120 hands.
  An illegal action is LBR6's or A's in E (the report's counts), or at the tables a hand the
  engine could not replay or one of compare.py's "problems" (either arm) other than the flags
  that judge a legal move's strategy (`STRATEGY_FLAGS`: an all-in deep preflop, folding AA
  before the flop), which are reported beside and never stop. The rest (a wait on its turn, no
  amount, under the minimum, over the stack, a check facing a bet, a call or a fold with
  nothing to call, folding the best hand) stop, the legal-but-always-wrong ones as well.
- N_E: 12,000 deals if LBR6-wide-T against A projects at most 12 container-hours from the
  pilot's time a deal, else the largest multiple of 1,000 within 12.
- N_T: 60,000 hands a table if the seven tables project at most 12 container-hours from
  the pilot's time a hand at each table, else the largest multiple of 600 within 12.
  Each time is the wall time of the pilot's whole step, start-up included (loading the files,
  starting the workers), so the projection is on the high side: the judged run starts up once
  a shard (E 1,000 deals, T 6,000 hands), the pilot once in 200 deals or 120 hands.
- Each with its projected MDE, 3.34 SE (2.5 one-sided, power 0.8) from the pilot's sd: for
  E, the SE of De on N_E deals bounded by the unpaired one (twice the variance of A's deal
  figure; pairing by deal only lowers it); for T, the pooled figure's SE on N_T hands a
  table, each table's deck spread from the pilot.

Prints a report and writes `sizes.json` beside the pilot's results.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "tools"))
import shards  # noqa: E402

TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
PILOT_DEALS, PILOT_HANDS = 200, 120
HOURS = 12.0
E_FULL, E_STEP = 12_000, 1_000
T_FULL, T_STEP = 60_000, 600
MDE_SE = 3.34
# compare.py's problem labels (tools/simulate.py, check_advice) that judge a legal move's
# strategy rather than its legality: reported beside, never a stop.
STRATEGY_FLAGS = ("all in ", "folded AA before the flop")


def illegal(problems):
    return {k: v for k, v in problems.items() if v and not k.startswith(STRATEGY_FLAGS)}


def cluster(deck_sums, hands):
    """The "replayed 6 times" figure and its SE in bb/100, each deck one unit (summarize.py)."""
    g = len(deck_sums)
    m = sum(deck_sums) / hands
    per = hands / g
    ss = sum((s - per * m) ** 2 for s in deck_sums)
    return 100 * m, 100 * math.sqrt(ss * g / (g - 1)) / hands


def size(seconds_full, full, step):
    """The registered size: `full` if it fits the hours, else the largest multiple of `step`."""
    if seconds_full <= HOURS * 3600:
        return full
    return int(full * HOURS * 3600 / seconds_full) // step * step


def main(folder, files):
    stops, report = [], {}
    # E against A.
    e_json, e_rows = os.path.join(folder, "E-A.json"), os.path.join(folder, "E-A.csv")
    if not os.path.exists(e_json):
        stops.append("crash: LBR6-wide-T against A has no report (E-A.out)")
    else:
        deals = shards.read_lbr6_rows([e_rows])
        if len(deals) != PILOT_DEALS:
            stops.append(f"E: {len(deals)} deals, not {PILOT_DEALS}")
        fig = shards.lbr6_figures(deals)["all_in_equity"]
        wall = json.load(open(os.path.join(folder, "E-A.time.json")))["wall_ms"] / 1000
        full = wall / PILOT_DEALS * E_FULL
        n_e = size(full, E_FULL, E_STEP)
        se_unpaired = math.sqrt(2) * fig["se"] * math.sqrt(PILOT_DEALS / n_e) if n_e else None
        rep = json.load(open(e_json))
        counts = rep.get("pfsearch", {})
        if rep["illegal_lbr6"] or rep["illegal_opponents"]:
            stops.append(f"illegal actions in E: LBR6 {rep['illegal_lbr6']}, "
                         f"A {rep['illegal_opponents']}")
        report["E"] = {
            "pilot": {"deals": len(deals), "seconds": round(wall, 1), "bb100": fig["bb100"],
                      "se": fig["se"], "counts": counts},
            "projected_hours_12000": round(full / 3600, 2),
            "N_E": n_e,
            "MDE_De_bound": MDE_SE * se_unpaired if se_unpaired else None,
        }
    # The tables, A against R.
    report["T"] = {}
    total, var_sum = 0.0, 0.0
    for t in TABLES:
        p = os.path.join(folder, f"T-A-{t}.json")
        if not os.path.exists(p):
            stops.append(f"crash: the {t} table has no result (T-A-{t}.out)")
            continue
        tt = json.load(open(p))["tables"][t]
        x, se = cluster(tt["deck_sums"], tt["hands"])
        # compare.py's full save: the problems of each arm and the engine's replays.
        full = json.load(open(os.path.join(files, f"pilot-T-A-{t}.json")))["tables"][t]
        probs = {"R": full["problems"], "A": full["other_problems"]}
        bad = {arm: illegal(q) for arm, q in probs.items() if illegal(q)}
        if full["agent"]["unreplayable"]:
            bad["the engine could not replay"] = full["agent"]["unreplayable"]
        if bad:
            stops.append(f"illegal action at {t}: {bad}")
        if x + 3 * se < 0:
            stops.append(f"{t}: A loses by more than 3 SE ({x:+.1f} ± {se:.1f} bb/100)")
        wall = json.load(open(os.path.join(folder, f"T-A-{t}.time.json")))["wall_ms"] / 1000
        total += wall / PILOT_HANDS * T_FULL
        # Each table's figure has variance se^2 at the pilot's hands; pooled over equal sizes,
        # the pooled SE at N a table is sqrt(sum se_t^2 * PILOT / N) / 7.
        var_sum += se ** 2
        report["T"][t] = {"hands": tt["hands"], "bb100": x, "se": se, "seconds": round(wall, 1),
                          "problems": probs, "agent": full["agent"]}
    n_t = size(total, T_FULL, T_STEP) if report["T"] else None
    report["T_projected_hours_60000"] = round(total / 3600, 2)
    report["N_T"] = n_t
    if n_t:
        pooled_se = math.sqrt(var_sum * PILOT_HANDS / n_t) / len(report["T"])
        report["MDE_T"] = MDE_SE * pooled_se
    report["stops"] = stops
    json.dump(report, open(os.path.join(folder, "sizes.json"), "w"), indent=1)

    print("3(a) pilot")
    if "E" in report:
        e = report["E"]
        print(f"  E against A: {e['pilot']['deals']} deals in {e['pilot']['seconds']} s, "
              f"{e['pilot']['bb100']:+.1f} ± {e['pilot']['se']:.1f} bb/100 (all-in equity); "
              f"12,000 deals project {e['projected_hours_12000']} h: N_E = {e['N_E']:,}, "
              f"MDE of De at most {e['MDE_De_bound']:.1f} bb/100")
        print(f"  A's counts: {e['pilot']['counts']}")
    for t, r in report["T"].items():
        print(f"  {t:9} A against R {r['bb100']:+7.1f} ± {r['se']:5.1f} bb/100 over "
              f"{r['hands']} hands, {r['seconds']} s")
        flags = {arm: q for arm, q in r["problems"].items() if q}
        if flags:
            print(f"            problems (flags beside unless a STOP names them): {flags}")
    if n_t:
        print(f"  the seven tables at 60,000 hands project {report['T_projected_hours_60000']} h: "
              f"N_T = {n_t:,} a table, MDE of the pooled figure {report['MDE_T']:.1f} bb/100")
    for s in stops:
        print(f"STOP: {s}")
    print("STOPPED for the manager" if stops else "no stop: the judged runs at N_E and N_T")
    return 1 if stops else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results", "pilot_a"),
                  sys.argv[2] if len(sys.argv) > 2 else "/tmp/claude-0/s/319342955670/scratchpad/s1b/files/pre"))
