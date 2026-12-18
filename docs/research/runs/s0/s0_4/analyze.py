"""S0.4's analysis (PREREG.md, sections 6 and 7), run once on results/*.jsonl.

python3 docs/research/runs/s0/s0_4/analyze.py [DIR]   # DIR (default results/) gets analysis.md, .json

Standard library only. Definitions, as registered:

- Delta NC = nc1 - nc0, Delta Gap = gap1 - gap0 (exact, full game).
- harmful: Delta > tau + 1e-9; kept: B <= tau + 1e-9; violation: Delta > B + 1e-9;
  false accept: kept and harmful; false reject: not kept and not harmful. tau = 0.02 chips
  (sensitivity 0, 0.005, 0.05, no verdicts).
- Pairings: P (primary) B_NC against Delta NC; S1 B_cache against Delta Gap; S2 B_cache against
  Delta NC (not a bound there: its false accepts are not violations). Violations also for B_thm
  and B_dir against Delta Gap.
- Verdicts: "valid for full-depth" if the exact B_NC, B_thm, B_dir and B_cache are never violated
  on any update of any arm of any game; the depth-limited verdict from the local B_NC on every
  DL-U and DL-BR update of leduc3 and leduc2 (valid: no violation and at least 20 harmful; not
  valid: one violation or more; not tested: no violation, fewer than 20 harmful).
"""

import json
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results")
GAMES = ["kuhn3", "leduc3", "kuhn2", "leduc2"]
ARMS = ["FD-BR", "FD-U", "DL-U", "DL-BR"]
TAU = 0.02
SENSITIVITY = [0.0, 0.005, 0.05]
EPS = 1e-9


def betacf(a, b, x):
    """The continued fraction of the regularized incomplete beta function (Lentz's method)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 10000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return h


def betainc(a, b, x):
    """I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lbt) * betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * betacf(b, a, 1.0 - x) / b


def beta_quantile(q, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if betainc(a, b, mid) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(x, n, level=0.95):
    """The exact two-sided interval for x successes in n trials."""
    if n == 0:
        return (None, None)
    a = (1 - level) / 2
    lo = 0.0 if x == 0 else beta_quantile(a, x, n - x + 1)
    hi = 1.0 if x == n else beta_quantile(1 - a, x + 1, n - x)
    return (lo, hi)


def load():
    updates, roots, blueprints = [], [], []
    for g in GAMES:
        path = os.path.join(RESULTS, f"{g}.jsonl")
        if not os.path.exists(path):
            sys.exit(f"missing {path}")
        with open(path) as f:
            for line in f:
                v = json.loads(line)
                (updates if v["type"] == "update" else roots).append(v)
        with open(os.path.join(RESULTS, f"{g}_blueprints.jsonl")) as f:
            blueprints.extend(json.loads(l) for l in f)
    return updates, roots, blueprints


def deltas(u):
    return u["nc1"] - u["nc0"], u["gap1"] - u["gap0"]


def judge(rows, tau):
    """rows: (bound, delta, resolver gain) triples. Counts at tolerance tau."""
    c = dict(n=len(rows), harmful=0, kept=0, fa=0, fr=0, viol=0, max_excess=None,
             max_delta_kept=None, gain_all=0.0, gain_kept=0.0)
    for b, d, gi in rows:
        harmful = d > tau + EPS
        kept = b <= tau + EPS
        c["harmful"] += harmful
        c["kept"] += kept
        c["fa"] += kept and harmful
        c["fr"] += (not kept) and (not harmful)
        if d > b + EPS:
            c["viol"] += 1
            c["max_excess"] = max(c["max_excess"] or 0.0, d - b)
        if kept:
            c["max_delta_kept"] = d if c["max_delta_kept"] is None else max(c["max_delta_kept"], d)
            c["gain_kept"] += gi
        c["gain_all"] += gi
    harmless = c["n"] - c["harmful"]
    c["fa_rate_harmful"] = c["fa"] / c["harmful"] if c["harmful"] else None
    c["fa_ci_harmful"] = clopper_pearson(c["fa"], c["harmful"])
    c["fa_rate_all"] = c["fa"] / c["n"] if c["n"] else None
    c["fa_ci_all"] = clopper_pearson(c["fa"], c["n"])
    c["fr_rate_harmless"] = c["fr"] / harmless if harmless else None
    c["fr_ci_harmless"] = clopper_pearson(c["fr"], harmless)
    c["gain_all"] = c["gain_all"] / c["n"] if c["n"] else None
    c["gain_kept"] = c["gain_kept"] / c["kept"] if c["kept"] else None
    return c


def pairings(u, local=False):
    """(name, bound, delta) for one update; local=True for the depth-limited certificate."""
    dnc, dgap = deltas(u)
    c = u["local"] if local else u["exact"]
    return [
        ("P: B_NC vs dNC", c["b_nc"], dnc),
        ("S1: B_cache vs dGap", c["b_cache"], dgap),
        ("S2: B_cache vs dNC", c["b_cache"], dnc),
        ("B_thm vs dGap", c["b_thm"], dgap),
        ("B_dir vs dGap", c["b_dir"], dgap),
    ]


def fmt(x, digits=4):
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x:.{digits}f}"
    return str(x)


def ci(c):
    lo, hi = c
    if lo is None:
        return "-"
    return f"[{lo:.3f}, {hi:.3f}]"


def table(title, groups, tau, out, per_blueprint=None):
    out.append(f"\n### {title}\n")
    out.append("| Group | Updates | Harmful | Kept | False accepts | FA / harmful (95% CI) | "
               "False rejects | FR / harmless (95% CI) | Violations | Largest excess | "
               "Largest Delta kept | Mean g_i all | Mean g_i kept |")
    out.append("| --- | ---: | ---: | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |")
    res = {}
    for name, rows in groups:
        c = judge(rows, tau)
        res[name] = c
        far = fmt(c["fa_rate_harmful"], 3)
        frr = fmt(c["fr_rate_harmless"], 3)
        out.append(
            f"| {name} | {c['n']} | {c['harmful']} | {c['kept']} | {c['fa']} | {far} {ci(c['fa_ci_harmful'])} | "
            f"{c['fr']} | {frr} {ci(c['fr_ci_harmless'])} | {c['viol']} | {fmt(c['max_excess'], 6)} | "
            f"{fmt(c['max_delta_kept'])} | {fmt(c['gain_all'])} | {fmt(c['gain_kept'])} |")
    return res


def main():
    updates, roots, blueprints = load()
    out = ["# S0.4 analysis (generated by analyze.py; PREREG.md, sections 6 and 7)\n"]
    js = {"tau": TAU}

    # Blueprints and roots.
    out.append("## Blueprints\n")
    out.append("| Game | Blueprint | Information sets | NashConv | Gap |")
    out.append("| --- | --- | ---: | ---: | ---: |")
    for b in blueprints:
        out.append(f"| {b['game']} | {b['blueprint']} | {b['info_sets']} | {b['nash_conv']:.4f} | {b['gap']:.4f} |")
    out.append("\n## Roots\n")
    out.append("| Game | Kind | Roots (all blueprints) | Used (rho > 0) | Updates |")
    out.append("| --- | --- | ---: | ---: | ---: |")
    for g in GAMES:
        for k in ["kuhn", "r1", "r2"]:
            rs = [r for r in roots if r["game"] == g and r["kind"] == k]
            if rs:
                n_up = sum(1 for u in updates if u["game"] == g and u["kind"] == k)
                out.append(f"| {g} | {k} | {len(rs)} | {sum(r['used'] for r in rs)} | {n_up} |")

    # Checks of the machinery.
    out.append("\n## Checks\n")
    chk = {
        "updates": len(updates),
        "max |g local - g full game|": max(u["check_g"] for u in updates),
        "max |Lambda| (exact)": max(abs(u["exact"]["lambda"]) for u in updates),
        "max Theta (exact)": max(u["exact"]["theta"] for u in updates),
    }
    dl = [u for u in updates if "local" in u]
    if dl:
        chk["max |blueprint values, depth-limited - exact|"] = max(u["local"]["check_ev0"] for u in dl)
        chk["max |g depth-limited - g exact|"] = max(u["local"]["check_g"] for u in dl)
    for k, v in chk.items():
        out.append(f"- {k}: {v:.3g}" if isinstance(v, float) else f"- {k}: {v}")
    js["checks"] = chk

    # Full depth: the exact certificate on every update.
    out.append("\n## Full depth: the exact certificate on every update\n")
    viol = defaultdict(int)
    excess = defaultdict(float)
    for u in updates:
        for name, b, d in pairings(u):
            if name.startswith("S2"):
                continue
            if d > b + EPS:
                viol[name] += 1
                excess[name] = max(excess[name], d - b)
    full_valid = sum(viol.values()) == 0
    for name in ["P: B_NC vs dNC", "S1: B_cache vs dGap", "B_thm vs dGap", "B_dir vs dGap"]:
        out.append(f"- {name}: {viol[name]} violations of {len(updates)}"
                   + (f", largest excess {excess[name]:.3g}" if viol[name] else ""))
    verdict_fd = "valid for full-depth" if full_valid else "not valid as implemented"
    out.append(f"\n**Verdict (full depth): {verdict_fd}.**")
    js["full_depth"] = {"violations": dict(viol), "verdict": verdict_fd}

    # Depth-limited: the local certificate.
    out.append("\n## Depth-limited: the local certificate (DL-U and DL-BR)\n")
    dl_rows = [u for u in updates if u["arm"] in ("DL-U", "DL-BR") and u["game"] in ("leduc3", "leduc2")]
    v_local = [u for u in dl_rows if deltas(u)[0] > u["local"]["b_nc"] + EPS]
    harmful = [u for u in dl_rows if deltas(u)[0] > TAU + EPS]
    if v_local:
        verdict_dl = "not valid for our depth-limited search"
    elif len(harmful) >= 20:
        verdict_dl = "valid for our depth-limited search (on these games)"
    else:
        verdict_dl = "not tested"
    out.append(f"- updates: {len(dl_rows)}; harmful (Delta NC > tau): {len(harmful)}; "
               f"violations of the local B_NC: {len(v_local)}"
               + (f", largest excess {max(deltas(u)[0] - u['local']['b_nc'] for u in v_local):.4f}" if v_local else ""))
    for g in ["leduc3", "leduc2"]:
        for arm in ["DL-U", "DL-BR"]:
            rows = [u for u in dl_rows if u["game"] == g and u["arm"] == arm]
            vv = [u for u in rows if deltas(u)[0] > u["local"]["b_nc"] + EPS]
            hh = [u for u in rows if deltas(u)[0] > TAU + EPS]
            out.append(f"  - {g} {arm}: {len(rows)} updates, {len(hh)} harmful, {len(vv)} violations"
                       + (f", largest excess {max(deltas(u)[0] - u['local']['b_nc'] for u in vv):.4f}" if vv else ""))
    out.append(f"\n**Verdict (depth-limited): {verdict_dl}.**")
    js["depth_limited"] = {"updates": len(dl_rows), "harmful": len(harmful),
                           "violations": len(v_local), "verdict": verdict_dl}

    # Counts at tau, per game and arm, every pairing.
    for tau in [TAU] + SENSITIVITY:
        head = "Counts" if tau == TAU else "Sensitivity (no verdict)"
        out.append(f"\n## {head} at tau = {tau}\n")
        js_tau = {}
        for g in GAMES:
            for arm in ARMS:
                rows = [u for u in updates if u["game"] == g and u["arm"] == arm]
                if not rows:
                    continue
                for local in ([False, True] if arm.startswith("DL") else [False]):
                    groups = defaultdict(list)
                    for u in rows:
                        gi = u["exact"]["g"][u["resolver"]]
                        for name, b, d in pairings(u, local):
                            if local and name.startswith(("B_thm", "B_dir")):
                                continue
                            groups[name].append((b, d, gi))
                    cert = "local" if local else "exact"
                    title = f"{g}, {arm}, {cert} certificate"
                    js_tau[title] = table(title, list(groups.items()), tau, out)
                # Round 1's start alone.
                start = [u for u in rows if u["kind"] == "r1" and u["start"]]
                if start and tau == TAU:
                    for local in ([False, True] if arm.startswith("DL") else [False]):
                        cert = "local" if local else "exact"
                        groups = [(n, [(b, d, u["exact"]["g"][u["resolver"]])
                                       for u in start for n2, b, d in pairings(u, local) if n2 == n])
                                  for n in ["P: B_NC vs dNC", "S1: B_cache vs dGap"]]
                        title = f"{g}, {arm}, {cert} certificate, round 1 start only"
                        js_tau[title] = table(title, groups, tau, out)
        js[f"tau={tau}"] = js_tau

    # Per blueprint, primary pairing, at tau.
    out.append(f"\n## Per blueprint, primary pairing (B_NC vs Delta NC), tau = {TAU}\n")
    out.append("| Game | Arm | Certificate | Blueprint | Updates | Harmful | Kept | False accepts | False rejects | Violations |")
    out.append("| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for g in GAMES:
        for arm in ARMS:
            for local in ([False, True] if arm.startswith("DL") else [False]):
                for b in [x["blueprint"] for x in blueprints if x["game"] == g]:
                    rows = [u for u in updates if u["game"] == g and u["arm"] == arm and u["blueprint"] == b]
                    if not rows:
                        continue
                    key = "local" if local else "exact"
                    c = judge([(u[key]["b_nc"], deltas(u)[0], 0.0) for u in rows], TAU)
                    out.append(f"| {g} | {arm} | {key} | {b} | {c['n']} | {c['harmful']} | {c['kept']} | {c['fa']} | {c['fr']} | {c['viol']} |")

    # Descriptive: how the arms move NashConv, and the local certificate against the exact one.
    out.append("\n## Descriptive\n")
    out.append("| Game | Arm | Updates | Mean Delta NC | Largest Delta NC | Mean Delta Gap | Share Delta NC > tau | Mean g_i | No-op updates |")
    out.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for g in GAMES:
        for arm in ARMS:
            rows = [u for u in updates if u["game"] == g and u["arm"] == arm]
            if not rows:
                continue
            dn = [deltas(u)[0] for u in rows]
            dg = [deltas(u)[1] for u in rows]
            gi = [u["exact"]["g"][u["resolver"]] for u in rows]
            noop = sum(1 for u in rows if u["change"] == 0.0)
            out.append(f"| {g} | {arm} | {len(rows)} | {sum(dn)/len(dn):.4f} | {max(dn):.4f} | {sum(dg)/len(dg):.4f} | "
                       f"{sum(d > TAU + EPS for d in dn)/len(dn):.3f} | {sum(gi)/len(gi):.4f} | {noop} |")
    if dl:
        out.append("\nThe local certificate against the exact one (DL-U and DL-BR):\n")
        out.append("| Game | Arm | Updates | Local B_NC < exact B_NC | Mean exact B_NC | Mean local B_NC | Mean local - exact |")
        out.append("| --- | --- | ---: | ---: | ---: | ---: | ---: |")
        for g in ["leduc3", "leduc2"]:
            for arm in ["DL-U", "DL-BR"]:
                rows = [u for u in dl if u["game"] == g and u["arm"] == arm]
                if not rows:
                    continue
                ex = [u["exact"]["b_nc"] for u in rows]
                lo = [u["local"]["b_nc"] for u in rows]
                under = sum(1 for a, b in zip(lo, ex) if a < b - EPS)
                out.append(f"| {g} | {arm} | {len(rows)} | {under} | {sum(ex)/len(ex):.4f} | {sum(lo)/len(lo):.4f} | "
                           f"{sum(a - b for a, b in zip(lo, ex))/len(rows):.4f} |")

    with open(os.path.join(RESULTS, "analysis.md"), "w") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(RESULTS, "analysis.json"), "w") as f:
        json.dump(js, f, indent=1, default=str)
    print("\n".join(out[: out.index("\n## Counts at tau = 0.02\n") if "\n## Counts at tau = 0.02\n" in out else 60]))


if __name__ == "__main__":
    main()
