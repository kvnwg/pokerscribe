"""LAUNCH.md's small steps for Mark 3's 4,096M on fresh deals: ``sources`` (the config was made from
this checkout), ``settings`` (this run's tools/cloud file, with A0's account lines) and ``result
DIR`` (the conditions and the outcome). Standard library only."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")


def sources() -> str:
    sys.path.insert(0, ROOT)
    from tools.s1b_bp2 import make_config as MC
    with open(os.path.join(HERE, "m4r.json"), encoding="utf-8") as f:
        got = json.load(f)["sources"]
    return "sources match" if got == MC.m4r()["sources"] else "SOURCES DIFFER: stop"


def settings(conf: str = CONF) -> str:
    new = os.path.join(conf, "cloud-s1b-bp2-m4r.env")
    if os.path.exists(new):
        return f"{new} already exists: stop"
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    out = []
    with open(os.path.join(HERE, "cloud-s1b-bp2-m4r.env.example"), encoding="utf-8") as f:
        for line in f:
            k = line.split("=", 1)[0]
            out.append(f"{k}={old[k]}\n" if k in ACCOUNT else line)
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(out)
    return "ready"


def result(folder: str) -> str:
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-reading-r.json"),
              encoding="utf-8") as f:
        o = json.load(f)["outcome"]
    lines = [f"{c['name']}: {c['value']:+.2f} (bar {c['bar']:.2f}) "
             f"{'holds' if c['holds'] else 'FAILS'}" for c in o["conditions"]]
    for k in ("y", "y_repeat"):
        lines.append(f"{k}: {o[k]['bb100']:+.2f} ± {o[k]['se']:.2f}")
    for k, v in o["de"].items():
        lines.append(f"De {k}: {v['bb100']:+.2f} ± {v['se']:.2f}")
    lines.append("4,096M is S1b's base candidate" if o["base_candidate"] else
                 "4,096M failed: R+ stays the comparator, and this file is not tested again")
    return "\n".join(lines)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
