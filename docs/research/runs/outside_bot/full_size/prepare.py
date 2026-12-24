"""LAUNCH.md's small steps: ``settings`` (this run's tools/cloud file, with the account lines of an
earlier run, and beside it the config with this checkout's checksums), ``sources`` (the two still
belong to this checkout) and ``result DIR`` (the reading). Standard library only."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
# The second start (LAUNCH.md) has files of its own: the first one's stay as they were.
EXAMPLE, SETTINGS, CONFIG = "cloud-outside.env.example", "cloud-outside-2.env", "outside-launch-2.json"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def make_config():
    from tools.outside_bot import make_config as MC
    return MC


def plan() -> dict:
    with open(os.path.join(HERE, "outside.json"), encoding="utf-8") as f:
        return json.load(f)


def settings(conf: str = CONF) -> str:
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    out = []
    with open(os.path.join(HERE, EXAMPLE), encoding="utf-8") as f:
        for line in f:
            k = line.split("=", 1)[0]
            out.append(f"{k}={old[k]}\n" if k in ACCOUNT else f"{k}={cfg}\n" if k == "TRAINER_CONFIG" else line)
    with open(cfg, "x", encoding="utf-8") as f:
        json.dump(make_config().launch(), f, indent=1)
        f.write("\n")
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(out)
    return "ready"


def sources(conf: str = CONF) -> str:
    """The launch's config is the committed plan, made from exactly this checkout's code."""
    mc = make_config()
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "engine", "tools"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty or mc.make() != plan() or got != mc.launch():
        return "SOURCES DIFFER: stop"
    return "sources match"


def result(folder: str) -> str:
    from tools.outside_bot import read as R
    cfg = plan()
    return R.text(R.reading(cfg, R.load(os.path.expanduser(folder), cfg)))


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
