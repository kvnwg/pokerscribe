"""LAUNCH.md's small steps for the bigger tree's training: ``settings`` (this run's tools/cloud file,
with the account lines of an earlier run, and beside it the config with this checkout's commit and
digests), ``sources`` (the two still belong to this checkout) and ``result DIR`` (what came out, in
words). Standard library only."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 4))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
OLD, SETTINGS, CONFIG = "cloud-fast64.env", "cloud-big-tree.env", "big-tree-launch.json"
PLAN = "big-tree.json"      # the committed config (../trainer_hands/full_size/prepare.py sets its own names)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def make_config():
    from tools.big_tree import make_config as MC
    return MC


def settings(conf: str = CONF) -> str:
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    with open(os.path.join(conf, OLD), encoding="utf-8") as f:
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
    with open(os.path.join(HERE, PLAN), encoding="utf-8") as f:
        plan = json.load(f)
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "engine", "tools"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty or not mc.same_plan(got, plan) or got != mc.launch():
        return "SOURCES DIFFER: stop"
    return "sources match"


def result(folder: str) -> str:
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"),
              encoding="utf-8") as f:
        s = json.load(f)
    lines = []
    if s["speed"]:
        lines.append(f"speed on {s['speed']['threads']} threads: "
                     f"{s['speed']['iterations_per_second']:,.0f} iterations/s once warm")
    if s["training"]:
        lines.append(f"memory: {s['training']['peak_resident_bytes'] / 1e9:.1f} GB at the most")
        if s["training"]["log_misses"]:
            lines.append("the trainer's log has a hole: the hours below are too low")
    curve = {x["label"]: x for x in s["curve"] or []}
    for x in (s["training"] or {}).get("files", []):
        e, c = x["edges"], curve.get(x["label"])
        line = f"{x['label']}: {x['iterations']:,} iterations, "
        line += f"{x['train_seconds'] / 3600:.2f} hours" if x["train_seconds"] else "hours unknown (its line was lost with a machine)"
        if e:
            line += (f"; the highest number is at {100 * e['highest']:.1f}% of the top, "
                     f"{e['at_ceiling']:,} cut off there")
        if c:
            line += f"; beside R4 {c['both']['bb100']:+.2f} ± {c['both']['se']:.2f}"
            if "a_doubling" in c:
                line += f", {c['a_doubling']['bb100']:+.2f} ± {c['a_doubling']['se']:.2f} a doubling"
        lines.append(line)
    if s["complete"] and s["outcome"] and s["outcome"]["end"] == "trained":
        last = s["training"]["files"][-1]
        lines.append(f"DONE. For the exam: {last['file']}, {last['bytes']} bytes, sha256 {last['sha256']}")
        lines.append("Nothing is adopted before the exam. A gain beside R4 is among files with the same card groups.")
    elif s["complete"] and s["outcome"]:
        o = s["outcome"]
        lines.append(f"STOPPED EARLY at {o['at']}: {o['speed']:,.0f} iterations/s, the plan needs {o['slowest']:,}. No file for the exam" if "speed" in o else
                     f"STOPPED EARLY at {o['at']}: {o['beside_r4']['bb100']:+.2f} ± {o['beside_r4']['se']:.2f} beside R4, the plan allows "
                     f"{o['allowed']:+.2f}. No file for the exam")
    else:
        lines.append("NOT FINISHED")
    return "\n".join(lines)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
