"""Fills in RESULTS.md from the downloaded run (LAUNCH.md, step 7)::

    python3 docs/research/runs/exam/strangers/second/write_up.py ~/stranger2/results --minutes 71 --cost 1.80 --restarts 0

Every figure comes from the run's own files, or it stays a blank (@NAME@). It works the marks out a second
time, straight from the matches' and the tables' small files, and stops if the job's summary says
anything else. What a person has to write (what it means) stays blank.
Standard library only."""
import argparse
import glob
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = "14265fae"                       # the commit the run was launched from
SEEDS = range(1316645, 1316650)
ANSWER = {
    "stranger": "yes, it is a stranger. It is strong enough, and the thinking step's win is gone among five of it.",
    "too-weak": "no. It may be more than 2 bb/100 behind R+, so it doesn't go into the exam.",
    "thinker-gets-through": "no. It is strong enough, but the thinking step may still win 2 bb/100 or more among five of it, "
                            "so it doesn't go into the exam."}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fig(x, se):
    return f"{x:+.2f} ± {se:.2f}"


def shards(folder, label):
    """The new file's figure and squared error in every shard of one seating."""
    out = []
    for f in sorted(glob.glob(os.path.join(folder, f"s1b-bp2-{label}-[0-9][0-9][0-9].json"))):
        lone, = (r for r in load(f)["results"] if r["seats"] == 1)
        out.append(((-1 if label.endswith("b") else 1) * lone["bb_per_100"], lone["se"] ** 2))
    return out


def pooled(x):
    return sum(a for a, _ in x) / len(x), math.sqrt(sum(b for _, b in x)) / len(x)


def paired(new, old):
    """The last file minus the half-way one, shard by shard on the same deals."""
    d = [a - b for (a, _), (b, _) in zip(new, old)]
    m = sum(d) / len(d)
    return m, math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d))


def table(folder):
    n = s = s2 = 0
    for seed in SEEDS:
        x = load(os.path.join(folder, f"s1b-bp2-thinker-{seed}.json"))
        assert not any(x["illegal"]), "illegal actions"
        n, s, s2 = n + x["sessions"], s + x["minus"][0]["sums"][0], s2 + x["minus"][0]["sums"][1]
    m = s / n
    return m, math.sqrt((s2 / n - m * m) / (n - 1)), n


def same(what, a, b):
    if any(abs(x - y) > 1e-6 for x, y in zip(a, b)):
        raise SystemExit(f"{what}: worked out here {a}, the job says {b}: stop")


def figures(folder, dry=False):
    s = load(os.path.join(folder, "s1b-bp2-summary.json"))
    if not s["complete"] or not (dry or (s["phase"] == "launch" and s["build"].startswith(BUILD))):
        raise SystemExit("not the finished launch: stop")
    v, h, t = s["verdict"], s["half"], s["training"]
    raw = {k: shards(folder, k) for k in ("str-a", "str-b", "half-a", "half-b")}
    got = {}
    for name, part in (("str", v), ("half", h)):
        for k, side in (("a", "new_file_alone"), ("b", "r_plus_alone")):
            x = pooled(raw[f"{name}-{k}"])
            same(f"{name}-{k}", x, (part["sides"][side]["bb100"], part["sides"][side]["se"]))
            got[f"{name}-{k}"] = x
    m, se, n = table(folder)
    same("the thinking step", (m, se, n), [v["thinker"][k] for k in ("bb100", "se", "sessions")])
    low = {k: got[f"str-{k}"][0] - 1.96 * got[f"str-{k}"][1] for k in "ab"}
    high = m + 1.96 * se
    end = "too-weak" if min(low.values()) <= -2 else "stranger" if high < 2 else "thinker-gets-through"
    if end != s["outcome"]["end"]:
        raise SystemExit(f"the marks say {end} here, the job says {s['outcome']['end']}: stop")
    say = {True: "holds", False: "**fails**"}
    out = {"ANSWER": ANSWER[end], "T": fig(m, se), "T_HIGH": f"{high:+.2f}", "T_OK": say[high < 2],
           "T_SESSIONS": f"{n:,}", "STRICT": "loses" if m <= -2.5 * se else "does not lose"}
    for k in "ab":
        K = k.upper()
        out.update({f"N_{K}": fig(*got[f"str-{k}"]), f"N_{K}_LOW": f"{low[k]:+.2f}", f"N_{K}_OK": say[low[k] > -2],
                    f"H_{K}": fig(*got[f"half-{k}"]), f"G_{K}": fig(*paired(raw[f"str-{k}"], raw[f"half-{k}"]))})
    for K, name in (("N", "str"), ("H", "half")):
        a, b = got[f"{name}-a"], got[f"{name}-b"]
        out[f"{K}_BOTH"] = fig((a[0] + b[0]) / 2, math.hypot(a[1], b[1]) / 2)
    a, b = (paired(raw[f"str-{k}"], raw[f"half-{k}"]) for k in "ab")
    out["G_BOTH"] = fig((a[0] + b[0]) / 2, math.hypot(a[1], b[1]) / 2)
    out.update({f"T_{i}": f"{x:+.2f}" for i, x in enumerate(v["thinker"]["by_seed"], 1)})
    one, two = t["files"]
    out.update(TRAIN=f"{two['train_seconds'] / 60:.0f}", MEMORY=f"{t['peak_resident_bytes'] / 1e9:.1f}",
               SPEED_1=f"{one['iterations'] / one['train_seconds']:,.0f}",
               SPEED_2=f"{(two['iterations'] - one['iterations']) / (two['train_seconds'] - one['train_seconds']):,.0f}")
    for i, x in enumerate((one, two), 1):
        out.update({f"F_{i}": x["file"], f"B_{i}": f"{x['bytes']:,}", f"S_{i}": x["sha256"]})
    out["RECHECK"] = (f"the marks were worked out a second time from the {sum(map(len, raw.values()))} small match files and the "
                      f"{len(SEEDS)} tables of the thinking step. They agree with what the job wrote.")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__.split("::")[0])
    p.add_argument("folder")
    p.add_argument("--cost", type=float)
    p.add_argument("--minutes", type=int)
    p.add_argument("--restarts", type=int)
    p.add_argument("--page", default=os.path.join(HERE, "RESULTS.md"))
    p.add_argument("--dry-run", action="store_true", help="read a rehearsal's folder, to try this program")
    a = p.parse_args()
    out = figures(os.path.expanduser(a.folder), a.dry_run)
    if a.cost is not None:
        out["COST"] = f"{a.cost:.2f}"
    if a.minutes is not None:
        out["MINUTES"] = str(a.minutes)
    if a.restarts is not None:
        out["RESTARTS"] = {0: "no restart", 1: "1 restart"}.get(a.restarts, f"{a.restarts} restarts")
    with open(a.page, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"@([A-Z][A-Z_0-9]*)@", lambda m: out.get(m[1], m[0]), text)
    with open(a.page, "w", encoding="utf-8") as f:
        f.write(text)
    left = sorted(set(re.findall(r"@[A-Z][A-Z_0-9]*@", text)))
    print(f"filled in {a.page}\nstill blank: {', '.join(left) or 'nothing'}")


if __name__ == "__main__":
    sys.exit(main())
