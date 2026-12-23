"""LAUNCH.md's small steps for the faster trainer's full-size run: ``settings`` (this run's
tools/cloud file, with the account lines of an earlier run, and beside it the config with this
checkout's commit and digests), ``sources`` (the two still belong to this checkout) and ``result
DIR`` (the outcome in words). Standard library only."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
SETTINGS, CONFIG = "cloud-fast64.env", "fast64-launch.json"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def make_config():
    from tools.fast_trainer import make_config as MC
    return MC


def settings(conf: str = CONF) -> str:
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    out = []
    with open(os.path.join(HERE, SETTINGS + ".example"), encoding="utf-8") as f:
        for line in f:
            k = line.split("=", 1)[0]
            out.append(f"{k}={old[k]}\n" if k in ACCOUNT else
                       f"{k}={cfg}\n" if k == "TRAINER_CONFIG" else line)
    launch = make_config().launch()
    with open(cfg, "x", encoding="utf-8") as f:
        json.dump(launch, f, indent=1)
        f.write("\n")
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(out)
    return "ready"


def sources(conf: str = CONF) -> str:
    """The launch's config is the committed plan, made from exactly this checkout's code."""
    mc = make_config()
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)
    with open(os.path.join(HERE, "fast64.json"), encoding="utf-8") as f:
        plan = json.load(f)
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "engine", "tools"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty or not mc.same_plan(got, plan) or got != mc.launch():
        return "SOURCES DIFFER: stop"
    return "sources match"


END = {"build": "PASSES: the new trainer is what the project builds on",
       "easier-to-attack": "ties R+ at a quarter of its computing, but an attacker wins too much "
                           "more from it: it does not pass",
       "lab": "ties R+ only with between 2 and 4 times less computing: lab use only",
       "stop": "does not tie R+ with even 2 times less computing: stop"}


def result(folder: str) -> str:
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"),
              encoding="utf-8") as f:
        s = json.load(f)
    lines = []
    for name, x in s["speeds"].items():
        if x:
            lines.append(f"{name}: {x['iterations_per_second']:,.0f} iterations/s, "
                         f"{x['nodes_per_second'] / 1e6:.1f}M nodes/s")
    if s["training"]:
        lines.append(f"memory at {s['training']['cores']} threads: "
                     f"{s['training']['peak_resident_bytes'] / 1e9:.1f} GB at the most")
        for x in s["training"]["files"]:
            e = x["edges"]
            if e:
                lines.append(f"{x['label']}: the highest regret is at {100 * e['highest']:.1f}% of "
                             f"the largest number it can hold; {e['at_ceiling']:,} regrets are "
                             f"cut off there, {e['at_floor']:,} of {e['slots']:,} at the floor")
    for p in (s["verdict"] or {}).get("points", []):
        a, b = (p["sides"][k] for k in ("new_file_alone", "r_plus_alone"))
        lines.append(f"{p['label']}: {p['iterations']:,} iterations, {p['times_less']:.2f} times "
                     f"less computing than R+; against it, alone at the table {a['bb100']:+.2f} ± "
                     f"{a['se']:.2f}, in the other five seats {b['bb100']:+.2f} ± {b['se']:.2f}: "
                     f"{'holds up' if p['holds_up'] else 'behind'}")
    if s["verdict"]:
        t = s["verdict"]["against_today"]
        lines.append(f"reported only: today's trainer with its new speed-ups would need "
                     f"{t['core_hours']:.1f} core hours for R+'s iterations, "
                     f"{t['times_less']['p3']:.2f} times what p3 took")
    o = s["outcome"]
    for k, x in ((o or {}).get("attackers") or {}).items():
        lines.append(f"{k}: wins {x['bb100']:+.2f} ± {x['se']:.2f} more than from R+, at most "
                     f"{x['upper']:+.2f} (limit {x['limit']:.0f}): "
                     f"{'holds' if x['holds'] else 'FAILS'}")
    lines.append(END[o["end"]] if s["complete"] and o else "NOT FINISHED: no outcome yet")
    return "\n".join(lines)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
