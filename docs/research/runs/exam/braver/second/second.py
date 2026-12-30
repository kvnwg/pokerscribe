"""The braver exam (PLAN.md at 17f17437f), read a second time. Written from the plan's words before any counted row was opened; uses nothing of braver.py or kit.py.

    python3 second.py read ROWS SETTINGS     ROWS: a folder of archives; SETTINGS: settings.json of the rows' commit. For counted rows WORD= says when the manager gave the word
    python3 second.py old ROWS               a trial on the last exam's rows (../../thinker/kit/rows-FOUR), whose figures are known

A session is the unit: its figure is chips a hand, which is bb/100 (a big blind is 100 chips). The error of a part is the spread of its sessions / sqrt(sessions).
Groups are plain means of their tables, both tests together the mean of the two, errors in quadrature."""
import json, math, os, sys, tarfile

BEST, NEVER = "today's best", ("seconds", "thinking", "pricing")
LIMIT = 1.96            # errors in a limit: the owner's "lower 97.5% bound" (audit_2026_12_23/APPENDIX.md, section 5). PLAN.md says "errors included" and no number, so 2 and 2.5 stand beside it
WAYS = {"own": 1, "all": 2}     # a changed move counted for the hand held, or averaged over all hands. `all` is the figure where the rows have it (../../thinker/README.md, rule 4), `own` at the weak tables


def quiet(x):
    """A row without its clocks."""
    return {k: quiet(v) for k, v in x.items() if k not in NEVER} if isinstance(x, dict) else [quiet(v) for v in x] if isinstance(x, list) else x


def finite(x):
    return all(map(finite, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else not isinstance(x, float) or math.isfinite(x)


def load(folder):
    """Every part's heads and sessions. A session that two machines played must be the same in both."""
    heads, rows, wrong, twice = {}, {}, [], 0
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".tar.xz"): continue
        with tarfile.open(os.path.join(folder, f)) as tar:
            for m in tar:
                text = tar.extractfile(m).read().decode()
                if m.name.endswith(".json"): heads.setdefault(m.name[:-5], []).append(json.loads(text)); continue
                part = m.name.split(".")[0]
                for line in text.splitlines():
                    r = json.loads(line); r.pop("each", None)
                    if not finite(r): wrong.append(f"{part}, session {r['number']}: a figure that isn't a number")
                    had = rows.setdefault(part, {}).get(r["number"])
                    if had is None: rows[part][r["number"]] = r
                    else:
                        twice += 1
                        if quiet(had) != quiet(r): wrong.append(f"{part}, session {r['number']}: two machines played it and it isn't the same")
    return heads, rows, wrong, twice


def fig(values):
    n = len(values); m = sum(values) / n
    return m, math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1) / n) if n > 1 else math.inf


def mean(figs):
    figs = list(figs)
    return sum(f[0] for f in figs) / len(figs), math.sqrt(sum(f[1] ** 2 for f in figs)) / len(figs)


def plus(*figs):
    return sum(f[0] for f in figs), math.sqrt(sum(f[1] ** 2 for f in figs))


def z(f):
    return f[0] / f[1] if f[1] else math.copysign(math.inf, f[0]) if f[0] else 0.0


def show(f):
    return f"{f[0]:+.2f} ± {f[1]:.2f}"


class Rows:
    def __init__(self, rows): self.rows = rows
    def of(self, part, get): return [get(r["arms"]) / r["hands"] for _, r in sorted(self.rows[part].items())]
    def way(self, part, arm, way, less=None):
        """An arm's figure by a way of averaging, or less another arm's of the same sessions. `calm`: the way with the smaller error."""
        if way == "calm": return min((self.way(part, arm, w, less) for w in WAYS if self.worked(part, w)), key=lambda f: f[1])
        w = WAYS[way if self.worked(part, way) else "own"]
        return fig(self.of(part, lambda a: a[arm]["ways"][w] - (a[less]["ways"][w] if less is not None else 0)))
    def worked(self, part, way):
        """Whether a part's rows hold this way at all (weak tables: `own` alone)."""
        w = WAYS[way]
        return any(a["ways"][w] for r in self.rows[part].values() for a in r["arms"]) or not any(a["ways"][1] for r in self.rows[part].values() for a in r["arms"])
    def gap(self, part, arms, way):
        """The ruler less the plain chips of the same sessions: arms [a] or [a, less b]."""
        if way == "calm": way = min((w for w in WAYS if self.worked(part, w)), key=lambda w: self.way(part, arms[0], w, *arms[1:])[1])
        def g(a):
            one = lambda x: x["ways"][WAYS[way if self.worked(part, way) else "own"]] - x["chips"]
            return one(a[arms[0]]) - (one(a[arms[1]]) if len(arms) > 1 else 0)
        return fig(self.of(part, g))


def plan(cfg):
    """The parts by the plan: sessions, hands a session, and where each bot stands in a row. With two candidates A and B come first, then who is played once for both."""
    two = bool(cfg.get("words B")); ab = ["A", "B"] if two else ["A"]
    s, out, of = cfg["sessions"], {}, lambda hands: math.ceil(hands / cfg["session"])
    for t in "12":
        for k in cfg["weak"]: out[f"{k}-{t}"] = (of(cfg["hands"][k]), 300, [*ab, "same"])
        for k in cfg["strong"]:
            out[f"{k}-{t}"] = (of(cfg["hands"]["strong"]), 300, [*ab, "same"])
            out[f"alone-{k}-{t}"] = (of(cfg["hands"]["alone"]), 300, [*ab, BEST, "same"])
    for k in ("fcpa6", "wide-t"): out[k] = (s[k], cfg["attack session"], [*ab, BEST])
    out["fcpa6-long"] = (s["fcpa6-long"], 300, [*ab, BEST])
    out["tiny"] = (s["tiny"], 300, [*ab, "same"])
    for k in ("bad", "strong", "weak"): out[f"check-{k}"] = (s["chips"], 300, ["quick"])
    out["check-direct"] = (s["direct"], 300, ["ruler", "thinks", "doesn't"])
    for k in cfg["again"]: out[f"again-{k}"] = (s["again"], 300, out[k][2])
    return out, ab


def ready(cfg, heads, rows, wrong):
    """What must hold before any figure is worked out."""
    want, _ = plan(cfg)
    for p, (n, hands, arms) in want.items():
        got = rows.get(p, {})
        if set(got) != set(range(n)): wrong.append(f"{p}: {len(set(range(n)) - set(got))} of {n} sessions missing, {len(set(got) - set(range(n)))} too many")
        if any(r["hands"] != hands for r in got.values()): wrong.append(f"{p}: a session of another length than {hands} hands")
        if any(len(r["arms"]) != len(arms) for r in got.values()): wrong.append(f"{p}: another number of bots than {len(arms)}")
    wrong += [f"{p}: a part that the plan doesn't have" for p in rows if p not in want]
    every = [h for x in heads.values() for h in x]
    for k in ("commit", "engine", "settings"):
        if len({h[k] for h in every}) != 1: wrong.append(f"rows of {len({h[k] for h in every})} different {k}s")
    for h in every:
        for f, sha in h["files"].items():
            if sha != cfg["files"][f]["sha256"]: wrong.append(f"{f}: another file than the settings'")
    wrong += [f"{p}: rows without a head" for p in rows if p not in heads]
    return sorted(set(wrong))


def itself(cfg, R, rows, way):
    """The exam's look at itself: (what, holds, words). By the plan any that fails leaves both without a verdict."""
    want, ab = plan(cfg); out = []
    bad = R.way("check-bad", 0, way)
    out.append(("a bot that is bad for certain is refused (weak limit)", bad[0] - LIMIT * bad[1] <= cfg["limits"]["weak"], show(bad)))
    for k in ("bad", "strong", "weak"):
        g = R.gap(f"check-{k}", [0], way); out.append((f"the count and plain chips at check-{k}", abs(z(g)) < 3, f"{show(g)}, {abs(z(g)):.1f} errors"))
    d = R.way("check-direct", 0, way); two = R.way("check-direct", 1, way, 2)
    w = WAYS[way] if way in WAYS else None
    ways = [w] if w else [1, 2]
    g = min((fig(R.of("check-direct", lambda a: a[0]["ways"][w] - a[1]["ways"][w] + a[2]["ways"][w])) for w in ways), key=lambda f: f[1])
    out.append(("D's thinking is seen in one chair (2.5 errors)", z(d) >= 2.5, f"{show(d)}, {z(d):.1f} errors"))
    out.append(("one chair and two counts agree on it", abs(z(g)) < 3, f"two counts {show(two)}; apart {show(g)}, {abs(z(g)):.1f} errors"))
    for i, a in enumerate(ab):
        for what, kinds in (("weak tables", cfg["weak"]), ("strong files", cfg["strong"])):
            g = mean(R.gap(f"{k}-{t}", [i], way) for k in kinds for t in "12")
            out.append((f"{a}: the ruler and the chips of its own sessions, {what}", abs(z(g)) < 3, f"{show(g)}, {abs(z(g)):.1f} errors"))
    zero = [p for p, (n, h, arms) in want.items() if "same" in arms and any(r["arms"][arms.index("same")][k] for r in rows[p].values() for k in ("chips", "forks")) or
            "same" in arms and any(any(r["arms"][arms.index("same")]["ways"]) for r in rows[p].values())]
    out.append(("the file under a second name reads exactly 0 everywhere", not zero, ", ".join(zero) or "0"))
    odd = [p for p in want if any(a.get("odd") for r in rows[p].values() for a in r["arms"])]
    out.append(("a bot asked about all its hands says the same for its own", not odd, ", ".join(odd) or "never otherwise"))
    for k in cfg["again"]:
        n = sum(quiet(r) != quiet(rows[k][i]) for i, r in rows[f"again-{k}"].items())
        out.append((f"{k}, {want['again-' + k][0]} sessions played twice, digit for digit", n == 0, f"{n} differ"))
    return out


def figures(cfg, R, i, way):
    """Candidate i's figures. Positive is good for him, but `alone` and the attackers count what the other one wins more from him than from today's best."""
    _, ab = plan(cfg); best, f = len(ab), {}
    for k in cfg["weak"] + cfg["strong"]:
        for t in "12": f[k, t] = R.way(f"{k}-{t}", i, way)
        f[k] = mean([f[k, "1"], f[k, "2"]])
    for k in cfg["strong"]:
        for t in "12": f["alone " + k, t] = R.way(f"alone-{k}-{t}", i, way, best)
        f["alone " + k] = mean([f["alone " + k, "1"], f["alone " + k, "2"]])
    for name, kinds in (("weak", cfg["weak"]), ("strong", cfg["strong"]), ("strangers", cfg["strangers"]), ("alone", ["alone " + k for k in cfg["strong"]]), ("alone strangers", ["alone " + k for k in cfg["strangers"]])):
        for t in "12": f[name, t] = mean(f[k, t] for k in kinds)
        f[name] = mean([f[name, "1"], f[name, "2"]])
    for k in ("fcpa6", "wide-t", "fcpa6-long"): f[k] = R.way(k, i, way, best)
    f["tiny"] = R.way("tiny", i, way)
    return f


def against(cfg, f, key):
    """The same figure against the three bots that a limit holds against: today's best, that without its thinking, and the fixed file."""
    a, b = cfg["today's best over the bot without its thinking"].get(key), cfg["that bot over the fixed file"].get(key)
    out = {BEST: f[key]}
    if a: out["without its thinking"] = plus(f[key], a)
    if a and b: out["the fixed file"] = plus(f[key], a, b)
    return out


def verdict(cfg, f, errors=LIMIT, each=False, fcpa6=(BEST, "without its thinking")):
    """Wins and broken limits. each: a limit for every single strong file too. fcpa6: against whom his 5 count (`PLAN.md` can be read in more than one way)."""
    wins = []
    if z(f["weak", "1"]) >= 2.5 and z(f["weak", "2"]) >= 2.5: wins.append("the weak tables")
    if z(f["strong", "1"]) >= 2.5 and z(f["strong", "2"]) >= 2.5 and z(f["strangers"]) >= 2: wins.append("strong files")
    broken, lim, rows = [], cfg["limits"], []
    def low(key, limit):
        for whom, x in against(cfg, f, key).items(): rows.append((key, whom, x, x[0] - errors * x[1], f"above {limit}", x[0] - errors * x[1] > limit))
    def high(key, limit, only=None):
        for whom, x in against(cfg, f, key).items():
            if only is None or whom in only: rows.append((key, whom, x, x[0] + errors * x[1], f"below {limit}", x[0] + errors * x[1] < limit))
    for k in cfg["weak"]: low(k, lim["weak"])
    for k in ["strong", "strangers"] + (cfg["strong"] if each else []): low(k, lim["strong"])
    for k in ["alone", "alone strangers"] + (["alone " + k for k in cfg["strong"]] if each else []): high(k, lim["alone"])
    high("fcpa6", lim["fcpa6"], fcpa6); high("wide-t", lim["wide-t"], ["the fixed file"])
    return wins, rows


def said(wins, rows):
    broken = [f"{k} against {w}" for k, w, *_, ok in rows if not ok]
    return "PASSES, a clear win at " + " and ".join(wins) if wins and not broken else "NOT ADOPTED: " + "; ".join((["no clear win"] if not wins else []) + (["over a limit: " + ", ".join(broken)] if broken else []))


def read(folder, cfg):
    heads, rows, wrong, twice = load(folder); wrong = ready(cfg, heads, rows, wrong)
    print(f"{sum(map(len, rows.values()))} sessions, {twice} of them played by two machines. Commit {sorted({h['commit'][:9] for x in heads.values() for h in x})}")
    if wrong: return print("\n**THE EXAM SAYS NOTHING: not all rows are there or right.**\n" + "\n".join("- " + w for w in wrong[:40]))
    R, (_, ab) = Rows(rows), plan(cfg)
    print("\n## The exam's look at itself\n\n| | Holds | |\n| --- | --- | --- |")
    looks = itself(cfg, R, rows, "all")
    for w, ok, x in looks: print(f"| {w} | {'yes' if ok else '**NO**'} | {x} |")
    fails = [w for w, ok, _ in looks if not ok]
    if fails: print("\n**THE EXAM SAYS NOTHING, about none of them: " + "; ".join(fails) + "**")
    for i, a in enumerate(ab):
        f = figures(cfg, R, i, "all"); wins, lines = verdict(cfg, f)
        print(f"\n## {a}\n\n**{'No verdict (it would be: ' + said(wins, lines) + ')' if fails else said(wins, lines)}**\n\n| bb/100 over today's best | Test 1 | Test 2 | Both |\n| --- | ---: | ---: | ---: |")
        for k in [*cfg["weak"], "weak", *cfg["strong"], "strong", "strangers", *("alone " + s for s in cfg["strong"]), "alone", "alone strangers"]:
            print(f"| {k} | {show(f[k, '1'])} ({z(f[k, '1']):.1f}) | {show(f[k, '2'])} ({z(f[k, '2']):.1f}) | {show(f[k])} ({z(f[k]):.1f}) |")
        for k in ("fcpa6", "wide-t", "fcpa6-long", "tiny"): print(f"| {k} | | | {show(f[k])} |")
        print("\n| Limit | Against | Figure | With the error | Asked | |\n| --- | --- | ---: | ---: | ---: | --- |")
        for k, w, x, edge, ask, ok in lines: print(f"| {k} | {w} | {show(x)} | {edge:+.2f} | {ask} | {'holds' if ok else '**BROKEN**'} |")
        other = {}
        for way in ("all", "own", "calm"):
            g = figures(cfg, R, i, way)
            for e in (1.96, 2.0, 2.06, 2.5):
                for each in (False, True):
                    for whom in (BEST, "without its thinking"): other.setdefault(said(*verdict(cfg, g, e, each, (whom,))), []).append(f"{way}, {e} errors, {'each strong file too' if each else 'groups'}, fcpa6 against {whom}")
        print("\nThe plan read in other ways (48: which hands are averaged, 1.96, 2, 2.06 or 2.5 errors in a limit, groups or each strong file, fcpa6 against whom):")
        for v, who in other.items(): print(f"- {len(who)} of 48: {v}" + ("" if len(who) > 6 else " (" + "; ".join(who) + ")"))
    if len(ab) == 2:
        print("\n## A less B (decides nothing)\n")
        for name, kinds in (("weak", cfg["weak"]), ("strong", cfg["strong"])): print(f"- {name}: " + show(mean(R.way(f"{k}-{t}", 0, "all", 1) for k in kinds for t in "12")))


def old(folder):
    """The last exam's rows: means and errors of every part, by every arm and way, to hold against its page."""
    heads, rows, wrong, twice = load(folder); R = Rows(rows)
    print(len(rows), "parts", sum(map(len, rows.values())), "sessions,", twice, "twice;", wrong[:3] or "nothing wrong")
    for p in sorted(rows):
        n = len(next(iter(rows[p].values()))["arms"]); print(p, len(rows[p]), " | ".join(show(R.way(p, a, "all")) for a in range(n)), "| 1-2:", show(R.way(p, 0, "all", 1)) if n > 1 else "")


if __name__ == "__main__":
    if sys.argv[1] == "old": old(sys.argv[2])
    else:
        cfg = json.load(open(sys.argv[3]))
        if not os.environ.get("PRACTICE") and not os.environ.get("WORD"): sys.exit("Counted rows are opened after the manager's word alone. WORD='when and which commit', or PRACTICE=1")
        print(f"# Read {'in practice' if os.environ.get('PRACTICE') else 'after the word: ' + os.environ['WORD']}\n"); read(sys.argv[2], cfg)
