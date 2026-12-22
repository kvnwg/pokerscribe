"""LAUNCH.md's small steps for the searcher check: ``sources`` (the config was made from this
checkout), ``settings`` (this run's tools/cloud file, with the judged run's account lines) and
``result DIR`` (the frozen reader's figures and outcome, short). Standard library only."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
CONFIG = os.path.join(HERE, "searcher-check.json")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
sys.path.insert(0, ROOT)


def sources() -> str:
    from tools.s1b_sc import make_config as M
    with open(CONFIG, encoding="utf-8") as f:
        got = json.load(f)
    return "sources match" if got == M.make("launch", got["build"]) else "SOURCES DIFFER: stop"


def settings(conf: str = CONF) -> str:
    new = os.path.join(conf, "cloud-s1b-sc.env")
    if os.path.exists(new):
        return f"{new} already exists: stop"
    with open(os.path.join(conf, "cloud-s1b-r0s-judged.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    out = []
    with open(os.path.join(HERE, "cloud-s1b-sc.env.example"), encoding="utf-8") as f:
        for line in f:
            k = line.split("=", 1)[0]
            out.append(f"{k}={old[k]}\n" if k in ACCOUNT else line)
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(out)
    return "ready"


def result(folder: str) -> str:
    from tools.s1b_sc import read as R
    folder = os.path.expanduser(folder)
    got = R.read(R.load(CONFIG), folder)
    with open(os.path.join(folder, "read.json"), "w", encoding="utf-8") as f:
        json.dump(got, f, indent=1)
    lines = []
    for name, labels in got["answers"].items():
        lines.append(f"{name}:")
        for k in labels:
            v = got["figures"][k]
            if v["se"] is not None:
                lines.append(f"  {k}: {v['bb100']:+.2f}, 95% {v['ci95'][0]:+.1f} to "
                             f"{v['ci95'][1]:+.1f} (SE {v['se']:.2f}, {v['units']:,} units)")
    short = {k: v for k, v in got["shards"].items() if len(v["read"]) < v["planned"]}
    lines += [f"replays of the judged S: {got.get('replays_of_the_judged_S')}",
              f"conditions not whole: {short or 'none'}", f"outcome: {got['rule']['outcome']}"]
    return "\n".join(lines)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
