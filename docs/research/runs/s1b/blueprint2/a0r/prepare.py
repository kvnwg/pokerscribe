"""LAUNCH.md's small steps for A0's pending repeat: ``sources`` (the config was made from this
checkout), ``settings`` (this run's tools/cloud file, with A0's account lines) and ``result DIR``
(the outcome, and that the 2,048M file is the one A0 read). Standard library only."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
A0_2048 = "858274c15eaf"


def sources() -> str:
    sys.path.insert(0, ROOT)
    from tools.s1b_bp2 import make_config as MC
    with open(os.path.join(HERE, "a0r.json"), encoding="utf-8") as f:
        got = json.load(f)["sources"]
    return "sources match" if got == MC.a0r()["sources"] else "SOURCES DIFFER: stop"


def settings(conf: str = CONF) -> str:
    new = os.path.join(conf, "cloud-s1b-bp2-a0r.env")
    if os.path.exists(new):
        return f"{new} already exists: stop"
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    out = []
    with open(os.path.join(HERE, "cloud-s1b-bp2-a0r.env.example"), encoding="utf-8") as f:
        for line in f:
            k = line.split("=", 1)[0]
            out.append(f"{k}={old[k]}\n" if k in ACCOUNT else line)
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(out)
    return "ready"


def result(folder: str) -> str:
    def read(name):
        with open(os.path.join(os.path.expanduser(folder), name), encoding="utf-8") as f:
            return json.load(f)
    sha = read("s1b-bp2-files.json")["M2048"]["sha256"]
    if not sha.startswith(A0_2048):
        return f"VOID: the 2,048M file is {sha}, not A0's {A0_2048}..."
    o = read("s1b-bp2-reading-r.json")["outcome"]
    d = o["d2_repeat"]
    return (f"2,048M minus R+: {d['bb100']:+.2f} ± {d['se']:.2f} bb/100, "
            f"z {d['bb100'] / d['se']:+.2f}. {o['base']['note']}")


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
