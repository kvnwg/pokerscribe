"""Applies PLAN.md's reading.   python3 -I read_repeat.py RESULTS_DIR OLD_512M_PROCESSOR_SECONDS OLD_512M_WALL_SECONDS
The old file's times come from its own training log."""
import json, math, os, re, sys

FIRST = {"wall": 24.2, "processor": 23.5, "fcpa6": (1.3, 1.0), "wide-t": (10.0, 6.3)}  # the first test (seed 1 against S_4)


def lines(p):
    with open(p) as f:
        return [json.loads(x) for x in f if x.strip().startswith("{")]


def crossing(points):
    """points: (seconds, d) in order of time. The time at which d reaches 0, and which kind of answer it is."""
    if points[0][1] >= 0: return points[0][0], "at most"
    for (a, x), (b, y) in zip(points, points[1:]):
        if x < 0 <= y: return math.exp(math.log(a) + (math.log(b) - math.log(a)) * (0 - x) / (y - x)), "about"
    return points[-1][0], "more than"


def main(d, old_cpu, old_wall):
    grid = {(os.path.basename(r["own"]), os.path.basename(r["others"])): (r["bb100"], r["se"]) for r in lines(os.path.join(d, "grid.jsonl"))}
    olds = sorted({b for a, b in grid if a.startswith("vec-")}, key=lambda x: int(re.findall(r"(\d+)", x)[-1]))
    old = olds[-1]
    factors = {"wall": [FIRST["wall"]], "processor": [FIRST["processor"]]}
    short = []  # seeds whose last file still loses to the old one: their factor is only known to be lower than the one shown
    for s in (2, 3):
        t = {round(r["stage"]): r for r in lines(os.path.join(d, f"train-s{s}.jsonl")) if r.get("mode") == "vec"}
        print(f"Seed {s}: " + ", ".join(f"{k} s: {r['iterations'] / 1e6:.1f}M iterations, {r['rss_gb']:.2f} GB" for k, r in sorted(t.items())))
        for o in olds:
            row = []
            for k in sorted(t):
                v = f"vec-s{s}-{k}.bps"; a, b = grid[v, o], grid[o, v]
                row.append((k, (a[0] - b[0]) / 2, math.hypot(a[1], b[1]) / 2))
            print(f"  new minus {o}: " + ", ".join(f"{k} s {x:+.2f} +- {e:.2f}" for k, x, e in row))
            if o != old: continue
            for name, sec, total in (("wall", lambda k: t[k]["wall"], old_wall), ("processor", lambda k: t[k]["cpu"], old_cpu)):
                c, kind = crossing([(sec(k), x) for k, x, _ in row])
                lo, hi = (crossing([(sec(k), x + z * e) for k, x, e in row])[0] for z in (1, -1))
                word = {"about": "", "at most": "at least ", "more than": "less than "}[kind]
                print(f"  ties the 512M file after {kind} {c:.0f} s ({name}), factor {word}{total / c:.1f} ({total / hi:.1f} to {total / lo:.1f} for one error)")
                factors[name].append(total / c)
                if kind == "more than" and s not in short: short.append(s)
    new = factors["processor"][1:]
    if short: print("\nVerdict: NOT SHOWN: the last new file of seed " + " and ".join(map(str, short)) + " still loses to the old one, so a factor of 4 isn't shown. The full-size run waits")
    else: print("\nVerdict: " + ("it repeats (both factors are 4 or more)" if min(new) >= 4 else "IT DOES NOT REPEAT: a factor is under 4. The full-size run waits"))
    for name, f in factors.items():
        print(f"  {name}: first test {f[0]:.1f}, now {f[1]:.1f} and {f[2]:.1f}; geometric mean {math.exp(sum(map(math.log, f)) / 3):.1f} (lowest {min(f):.1f}, highest {max(f):.1f})" + (" (AN UPPER LIMIT)" if short else ""))
    for s in (2, 3):
        p, q = os.path.join(d, f"one-new{s}.json"), os.path.join(d, f"one-old{s}.json")
        if os.path.exists(p) and os.path.exists(q):
            a, b = (lines(x)[-1]["report"]["results"][1] for x in (p, q))
            print(f"  the project's evaluator, seed {s}: {(a['bb_per_100'] - b['bb_per_100']) / 2:+.2f} +- {math.hypot(a['se'], b['se']) / 2:.2f} (half the difference, illegal {a['illegal_actions'] + b['illegal_actions']})")
    for a in ("fcpa6", "wide-t"):
        got = []
        for s in (2, 3):
            p = os.path.join(d, f"{a}-new{s}.pair.json")
            if os.path.exists(p):
                r = lines(p)[-1]; got.append(tuple(float(x) for x in r["a6" if "a6" in r else "actual"]["A minus B"]))
        if len(got) == 2:
            # both new files met the same old one, so their errors are added in full, not as if they were independent
            m, e = (got[0][0] + got[1][0]) / 2, (got[0][1] + got[1][1]) / 2; x, y = FIRST[a]
            pm, pe = (x + 2 * m) / 3, math.sqrt(y * y + 4 * e * e) / 3
            print(f"  {a} wins, new minus old: {got[0][0]:+.1f} +- {got[0][1]:.1f}, {got[1][0]:+.1f} +- {got[1][1]:.1f}; with the first test {pm:+.1f} +- {pe:.1f}" + (" : THE LEAN IS REAL, step 1.4 comes first" if pm >= 2 * pe else ""))


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
