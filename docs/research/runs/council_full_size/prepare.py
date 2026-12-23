"""LAUNCH.md's small steps: ``sources`` (the config was made from this checkout), ``settings`` (this
run's tools/cloud file, with the account lines of an earlier run's) and ``result DIR`` (the reading).
Standard library only."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 4))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
sys.path.insert(0, ROOT)


def config() -> dict:
    with open(os.path.join(HERE, "council.json"), encoding="utf-8") as f:
        return json.load(f)


def sources() -> str:
    from tools.council import make_config as MC
    return "sources match" if json.loads(json.dumps(MC.make())) == config() else "SOURCES DIFFER: stop"


def settings(conf: str = CONF) -> str:
    new = os.path.join(conf, "cloud-council.env")
    if os.path.exists(new):
        return f"{new} already exists: stop"
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    with open(os.path.join(HERE, "cloud-council.env.example"), encoding="utf-8") as f:
        out = [f"{k}={old[k]}\n" if (k := x.split("=", 1)[0]) in ACCOUNT else x for x in f]
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(out)
    return "ready"


def result(folder: str) -> str:
    from tools.council import read as R
    return R.text(R.reading(config(), R.load_results(os.path.expanduser(folder))))


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
