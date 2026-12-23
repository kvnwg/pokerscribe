"""Each arm's per-table figure by training length: a look after the fact, not a rule.

    python3 by_table.py [--only-crossover] [--out results/by_table]

Asked for by the manager on 23 Dec 2026, after the 4,096M file's gain over the 1,024M file proved
to sit at the stations table with a loss at maniacs (PR #311). Nothing in PREREG_LENGTH.md reads
these figures and they decide nothing.

The figure is the R reading's: a run's bb/100 against the fixed reference R at one tuning table,
on 10,000 decks played six ways. R never changes and every run and length meets the same decks, so
the change of a run's figure between two lengths is what training did to that run at that table.
The runs are this study's S, M, L2 (seeds 1 to 4) and the crossover's C and Vlm (the same specs as
S and M, check 7.3).

SE with training noise, as section 8.1: s^2/n + the mean evaluation covariance between runs (from
their per-deck sums); 95% interval with t on n - 1. No correction for the number of tables.
"""
import argparse
import importlib.util
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("length_analyze", os.path.join(HERE, "analyze.py"))
an = importlib.util.module_from_spec(_s)
_s.loader.exec_module(an)
xo = an.xo

M = 1_000_000
TABLES = ["stations", "maniacs"] + [t for t in xo.TABLES if t not in ("stations", "maniacs")]
RUNGS = [64 * M, 256 * M, 512 * M, 1024 * M, 2048 * M]
PAIRS = [(64 * M, 256 * M), (256 * M, 512 * M), (64 * M, 512 * M), (512 * M, 2048 * M), (64 * M, 2048 * M)]
SPREAD = "stations less maniacs"


def load(only_xo: bool) -> dict:
    """{arm: {run: {rung: {table: (deck sums, hands)}}}}, whole rungs only."""
    where = {arm: [] if only_xo else [(os.path.join(HERE, "results", "R"), f"{arm}_{k}") for k in an.SEEDS]
             for arm in ("S", "M", "L2")}
    for arm, xs in an.XO_RUNS.items():
        where[arm] += [(os.path.join(an.BP2, "crossover", "results"), x) for x in xs]
    out = {}
    for arm, xs in where.items():
        out[arm] = {}
        for res, x in xs:
            got = {r: t for r in RUNGS if (t := xo.load_t(res, x, r))}
            if got:
                out[arm][x] = got
    return out


def vector(run: dict, terms: list, table: str):
    """sum of w * the run's per-deck sums at each length, and the hands."""
    v, n = None, None
    for w, r in terms:
        s, h = run[r][table]
        if v is None:
            v, n = [w * x for x in s], h
        else:
            if len(s) != len(v) or h != n:
                raise SystemExit(f"{table}: the lengths' decks differ")
            v = [a + w * b for a, b in zip(v, s)]
    return v, n


def over_runs(vecs: dict) -> dict:
    """vecs: {run: (per-deck values, hands)} -> the runs apart, the mean and its SE."""
    names = list(vecs)
    n = len(names)
    hands = vecs[names[0]][1]
    if any(vecs[x][1] != hands for x in names):
        raise SystemExit("runs with different hands")
    vals = [100 * sum(vecs[x][0]) / hands for x in names]
    cov = xo.eval_cov([vecs[x][0] for x in names], hands)
    mean = sum(vals) / n
    out = {"runs": {x: [v, math.sqrt(cov[i][i])] for i, (x, v) in enumerate(zip(names, vals))}, "n": n,
           "mean": mean, "se_eval": math.sqrt(max(sum(map(sum, cov)), 0.0)) / n}
    if n > 1:
        s2 = sum((v - mean) ** 2 for v in vals) / (n - 1)
        cbar = sum(cov[i][j] for i in range(n) for j in range(n) if i != j) / (n * (n - 1))
        se = math.sqrt(max(s2 / n + cbar, 0.0))
        q = xo.t_quantile(0.975, n - 1)
        out.update({"se": se, "lo": mean - q * se, "hi": mean + q * se})
    return out


def figures(data: dict) -> dict:
    out = {}
    arms = dict(data)
    arms["all arms"] = {x: v for runs in data.values() for x, v in runs.items()}
    asks = [(an.mill(r), [(1.0, r)]) for r in RUNGS]
    asks += [(f"{an.mill(a)} to {an.mill(b)}", [(1.0, b), (-1.0, a)]) for a, b in PAIRS]
    for arm, runs in arms.items():
        out[arm] = {}
        for name, terms in asks:
            have = [x for x, v in runs.items() if all(r in v for _, r in terms)]
            if not have:
                continue
            cell = {t: over_runs({x: vector(runs[x], terms, t) for x in have}) for t in TABLES}
            spread = {}
            for x in have:
                a, n1 = vector(runs[x], terms, "stations")
                b, n2 = vector(runs[x], terms, "maniacs")
                # different decks at the two tables: end to end, each scaled to its own hands
                spread[x] = (a + [-v * n1 / n2 for v in b], n1)
            cell[SPREAD] = over_runs(spread)
            out[arm][name] = cell
    return out


def tab_gaps() -> dict:
    """The Tab reading beside: each arm less S of its seed at the same length (128M is only here).
    Over seeds by section 8.1 with the pooled figure's measured rho from analysis.json, if there."""
    res = os.path.join(HERE, "results")
    path = os.path.join(res, "analysis.json")
    known = json.load(open(path)).get("Tab", {}) if os.path.exists(path) else {}
    out = {}
    for arm in ("M", "L2"):
        for r in an.RUNGS:
            got = {}
            for k in an.SEEDS:
                f = os.path.join(res, "tables", f"{arm}_{k}-{an.mill(r)}.json")
                if os.path.exists(f):
                    got[k] = json.load(open(f))["tables"]
            if got:
                rho = known.get(f"level|{arm}|{an.mill(r)}", {}).get("rho")
                out.setdefault(arm, {})[an.mill(r)] = {
                    t: an.over_seeds({k: v[t]["replayed6"] for k, v in got.items()}, None, rho) for t in TABLES}
    return out


def fmt(g: dict) -> str:
    if g.get("se") is None:
        return f"{g['mean']:+.2f} (one, eval SE {g['se_eval']:.2f})"
    star = "*" if g["lo"] > 0 or g["hi"] < 0 else ""
    return f"{g['mean']:+.2f} ± {g['se']:.2f}{star}"


def text(f: dict, gaps: dict) -> str:
    o = ["Per table against the fixed reference R, bb/100 (after the fact, not a rule).",
         "Mean over runs ± SE with training noise; * = the 95% t interval excludes 0, one table at a time.", ""]
    for arm, asks in f.items():
        for kind, names in (("level", [n for n in asks if " to " not in n]),
                            ("change", [n for n in asks if " to " in n])):
            if not names:
                continue
            o += [f"{arm}: {kind}", "", "| Table | " + " | ".join(f"{n} (n {asks[n]['stations']['n']})" for n in names) + " |",
                  "|---" * (len(names) + 1) + "|"]
            for t in TABLES + ([SPREAD] if kind == "change" else []):
                o.append(f"| {t} | " + " | ".join(fmt(asks[n][t]) for n in names) + " |")
            o.append("")
    o += ["Runs apart: change at stations, maniacs", ""]
    for a, b in PAIRS:
        name = f"{an.mill(a)} to {an.mill(b)}"
        if name not in f["all arms"]:
            continue
        cell = f["all arms"][name]
        o.append(f"{name}: " + "; ".join(f"{x} {cell['stations']['runs'][x][0]:+.1f}, {cell['maniacs']['runs'][x][0]:+.1f}"
                                         for x in cell["stations"]["runs"]))
    for arm, rungs in gaps.items():
        o += ["", f"Beside, from the Tab reading: {arm} less S of the same seed and length (12,006 hands a table)", "",
              "| Table | " + " | ".join(f"{r} (n {c['stations']['n']})" for r, c in rungs.items()) + " |",
              "|---" * (len(rungs) + 1) + "|"]
        o += [f"| {t} | " + " | ".join(
            f"{fmt(c[t])} [{', '.join(f'{v[0]:+.1f}' for v in c[t]['per_seed'])}]" for c in rungs.values()) + " |"
              for t in TABLES]
    return "\n".join(o) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-crossover", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "by_table"))
    a = ap.parse_args()
    f = figures(load(a.only_crossover))
    gaps = {} if a.only_crossover else tab_gaps()
    json.dump({"R": f, "Tab": gaps}, open(a.out + ".json", "w"), indent=1)
    s = text(f, gaps)
    open(a.out + ".txt", "w").write(s)
    print(s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
