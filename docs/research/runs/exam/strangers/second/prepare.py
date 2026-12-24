"""LAUNCH.md's small steps for our own stranger's training: ``cards [DIR]`` (the new card tables are
the planned ones), ``settings`` (this run's tools/cloud file, with the account lines of an earlier run,
and beside it the config: this checkout's commit and digests), ``sources`` (the two still belong to this
checkout), ``result DIR`` (the outcome in words) and ``exam DIR`` (writes file.json here, which seats the
file in the exam, and only if it has passed). Standard library only."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
SETTINGS, CONFIG = "cloud-stranger2.env", "stranger2-launch.json"
CARDS = os.path.expanduser("~/abstraction/k200-second")
SUMMARY = "s1b-bp2-summary.json"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def load(folder: str, name: str) -> dict:
    with open(os.path.join(os.path.expanduser(folder), name), encoding="utf-8") as f:
        return json.load(f)


def cards(folder: str = CARDS) -> str:
    from tools.fast_trainer import stranger_config as C
    from tools.s1b_b.job import sha256_of
    for name, want in sorted(C.TABLES["files"].items()):
        p = os.path.join(folder, name)
        if not os.path.isfile(p) or sha256_of(p) != want["sha256"]:
            return f"{p} is not the planned table: stop"
    return "card tables match"


def settings(conf: str = CONF) -> str:
    from tools.fast_trainer import stranger_config as C
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    launch = C.launch()
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    out = []
    with open(os.path.join(HERE, SETTINGS + ".example"), encoding="utf-8") as f:
        for line in f:
            k = line.split("=", 1)[0]
            out.append(f"{k}={old[k]}\n" if k in ACCOUNT else
                       f"{k}={cfg}\n" if k == "TRAINER_CONFIG" else line)
    with open(cfg, "x", encoding="utf-8") as f:
        json.dump(launch, f, indent=1)
        f.write("\n")
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(out)
    half, end = launch["training"]["iterations"]
    return f"ready: {end:,} iterations, with a file at {half:,} too"


def sources(conf: str = CONF) -> str:
    """The launch's config is the committed plan, made from exactly this checkout's code."""
    from tools.fast_trainer import stranger as S
    from tools.fast_trainer import stranger_config as C
    from tools.s1b_b.job import tree_digest
    got, plan = load(conf, CONFIG), load(HERE, "stranger.json")
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "engine", "tools"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty or not C.MC.same_plan(got, plan) or got["build"] != C.MC.MC.commit() \
            or got["sources"]["python"] != S.python_sources() \
            or got["sources"]["engine"]["digest"] != tree_digest(os.path.join(ROOT, "engine"))["digest"]:
        return "SOURCES DIFFER: stop"
    return "sources match"


END = {"stranger": "IT IS A STRANGER: it goes into the exam (LAUNCH.md, the last step)",
       "too-weak": "NOT A STRANGER: it may be more than 2 bb/100 behind R+",
       "thinker-gets-through": "NOT A STRANGER: the thinking step may still win 2 bb/100 or more among five of it"}


def result(folder: str) -> str:
    s = load(folder, SUMMARY)
    lines, t, v, h = [], s["training"], s["verdict"], s["half"]

    def both(got: dict, judged: bool) -> None:
        for k, what in (("new_file_alone", "alone among five of R+"), ("r_plus_alone", "five of it, R+ alone")):
            x = got["sides"][k]
            lines.append(f"  {what}: {x['bb100']:+.2f} ± {x['se']:.2f} for the new file" + (
                f", at worst {x['lower']:+.2f} (must be above -2): {'holds' if x['holds'] else 'FAILS'}"
                if judged else ""))

    if t:
        for x in t["files"]:
            lines.append(f"{x['file']}: {x['iterations']:,} iterations in {x['train_seconds'] / 60:.1f} minutes")
        lines.append(f"{t['peak_resident_bytes'] / 1e9:.1f} GB of memory at the most")
    if v:
        lines.append("The last file, the only one judged:")
        both(v, True)
        x = v["thinker"]
        lines.append(f"  the thinking step among five of it: {x['bb100']:+.2f} ± {x['se']:.2f} against R+ in the same "
                     f"seat, at best {x['upper']:+.2f} (must be below +2): {'holds' if v['win_gone'] else 'FAILS'}")
        lines.append(f"  reported only, the strict reading: it {'loses' if x['loses_clearly'] else 'does not lose'} "
                     "by 2.5 standard errors or more")
    if h:
        lines.append("The half-way file, reported only:")
        both(h, False)
    lines.append(END[s["outcome"]["end"]] if s["complete"] and s["outcome"] else "NOT FINISHED: no outcome yet")
    return "\n".join(lines)


def exam(folder: str, out: str = os.path.join(HERE, "file.json")) -> str:
    """The new file as the exam wants it (tools/exam/make_config.py, ``with_strangers``). From the
    moment it is in the repo every version's exam seats this stranger, so only a pass writes it."""
    s = load(folder, SUMMARY)
    if s["phase"] != "launch" or not s["complete"] or s["outcome"]["end"] != "stranger":
        return "NOTHING WRITTEN: this run has not passed, so nothing goes into the exam"
    if os.path.exists(out):
        return f"{out} already exists: stop"
    x = {k: s["training"]["files"][-1][k] for k in ("file", "bytes", "sha256")}      # the one judged
    x["cards"] = {name: t["sha256"] for name, t in s["tables"]["files"].items()}
    with open(out, "x", encoding="utf-8") as f:
        json.dump(x, f, indent=1)
        f.write("\n")
    return f"wrote {out}"


if __name__ == "__main__":
    what = {f.__name__: f for f in (cards, settings, sources, result, exam)}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
