"""LAUNCH.md's small steps for the training that goes on: ``numbers DIR`` (what the first run ended with, from its results), ``settings``,
``sources``, ``bucket`` (the first run's last checkpoint and log copied into this run's folder) and ``result DIR``. ``settings`` and
``sources`` are the bigger tree's (``../../../big_tree/prepare.py``) with this folder's names. Standard library only."""
import importlib.util
import json
import math
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("big_tree_prepare", os.path.join(HERE, *[".."] * 3, "big_tree", "prepare.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.HERE, B.SETTINGS, B.CONFIG, B.PLAN = HERE, "cloud-hands-file-3.env", "hands-file-3-launch.json", "longer.json"
FIRST, THIS = "hands-file-2", "hands-file-3"        # the two runs
# A checkpoint's first bytes (engine/crates/cfr/src/checkpoint.rs): up to the round it stands at.
HEAD = struct.Struct("<8sIBdQBQQBQddBdBdIIQ")
BEHIND = 0.6                                        # the exam's chance is small from there on (../PLAN.md)


def make_config():
    from tools.going_on import make_config as MC
    return MC


B.make_config = make_config
sources = B.sources


def summary(folder: str) -> dict:
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
        return json.load(f)


def numbers(folder: str) -> str:
    """The first run's last file goes into start.json and longer.json, both committed. Nothing is typed, and a run that didn't end by itself gives nothing."""
    MC, s = make_config(), summary(folder)
    if not s["complete"] or s["kind"] != "hands-file" or s["outcome"]["end"] != "trained" or not s["training"]["files"]:
        return "NOTHING WRITTEN, the first run isn't done or stopped early: stop"
    x, c = s["training"]["files"][-1], s["curve"][-1]
    if x["file"] != s["outcome"]["exam"] or not x["edges"] or c["label"] != x["label"]:
        return "NOTHING WRITTEN, the last file's record isn't whole: stop"
    again = s["points"].get("again") or s["speed"]
    n = {"test": s["build"], **{k: x[k] for k in ("file", "bytes", "sha256", "iterations")}, "speed": round(again["iterations_per_second"]),
         "highest": x["edges"]["highest"], "highest_at": [x["iterations"], x["edges"]["highest"]], "at_ceiling": x["edges"]["at_ceiling"], "at_floor": x["edges"]["at_floor"] / x["edges"]["slots"],
         "beside_r4": c["both"],
         "curve": [[f["iterations"], y["both"]["bb100"], y["both"]["se"]] for f, y in zip(s["training"]["files"], s["curve"]) if "both" in y]}
    for path, y in ((MC.START, n), (os.path.join(HERE, B.PLAN), MC.plan(n))):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(y, f, indent=1)
            f.write("\n")
    lines = [f"wrote {n['file']}: {n['iterations']:,} rounds, {n['speed']:,} a second, {c['both']['bb100']:+.2f} ± {c['both']['se']:.2f} beside R4; "
             f"its highest number is at {100 * n['highest']:.0f}% of the top, {n['highest'] * 100 / 4:.0f}% in the new unit; {100 * n['at_floor']:.1f}% of its numbers sit at the floor"]
    if n["at_ceiling"]:
        lines.append(f"ASK THE OWNER FIRST: {n['at_ceiling']:,} numbers were already cut off at the top, and going on doesn't mend them")
    if n["speed"] < 1.2 * MC.SLOWEST:
        lines.append(f"ASK THE OWNER FIRST: near the stop at {MC.SLOWEST:,} rounds a second, so the run would probably end early")
    return "\n".join(lines)


def settings(conf: str = B.CONF) -> str:
    said = B.settings(conf)
    if said == "ready":         # the file to go on from has the first run's rounds in its name
        path, file = os.path.join(conf, B.SETTINGS), make_config().start()["file"]
        with open(path, encoding="utf-8") as f:
            lines = [x.rstrip("\n") + f",{FIRST}:{file}\n" if x.startswith("REUSE_ARTIFACTS=") else x for x in f]
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(lines)
    return said


def gcloud(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["gcloud", "storage", *args], capture_output=True)


def listed(url: str) -> list:
    """(name, bytes) of everything under a folder of the bucket, sorted by name. Empty if there is nothing."""
    got = gcloud("ls", "-l", url)
    rows = [x.split() for x in got.stdout.decode().splitlines()]
    return sorted((w[2].rsplit("/", 1)[1], int(w[0])) for w in rows if len(w) == 3 and w[0].isdigit() and not w[2].endswith("/"))


def bucket(conf: str = B.CONF) -> str:
    """The checkpoint and the trainer's log, copied inside the bucket: nothing comes to this computer, and the first run keeps its own. The checkpoint's first
    bytes are read, so a wrong one costs nothing. An error's own words would name the bucket, so they aren't printed."""
    n = make_config().start()
    with open(os.path.join(conf, B.CONFIG), encoding="utf-8") as f:
        cfg = json.load(f)
    tr, files = cfg["training"]["trainer"], cfg["files"]
    want = {**tr["goes_on_from"], "seed": tr["spec"]["training"]["seed"]}
    with open(os.path.join(conf, B.SETTINGS), encoding="utf-8") as f:
        env = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    if env["RUN_NAME"] != THIS or want["iterations"] != n["iterations"]:
        return "THE SETTINGS ARE ANOTHER RUN'S: stop"
    old, new = (f"gs://{env['BUCKET']}/runs/{x}/" for x in (FIRST, THIS))
    there = listed(old + "checkpoints/")
    if not there:
        return "THE FIRST RUN HAS NO CHECKPOINT in the bucket: stop"
    name, size = there[-1]
    head = gcloud("cat", "-r", f"0-{HEAD.size - 1}", old + "checkpoints/" + name).stdout
    if len(head) != HEAD.size:
        return "THE CHECKPOINT CAN'T BE READ: stop"
    h = HEAD.unpack(head)
    got = {"iterations": h[18], "compact_scale": h[15], "regret_floor": h[13], "linear": [h[6], h[7]], "seed": h[4]}
    if h[0] != b"PSCFRCK1" or got != want:
        return f"ANOTHER CHECKPOINT, at {h[18]:,} rounds and not at {want['iterations']:,}: stop"
    if any(x != (name, size) for x in listed(new + "checkpoints/")):
        return "THIS RUN HAS A CHECKPOINT OF ITS OWN ALREADY: stop"
    left, mine = listed(old + "artifacts/"), listed(new + "artifacts/")
    log = [x for x in left if x[0] == "log.jsonl"]
    if not log:
        return "THE FIRST RUN'S log.jsonl isn't in the bucket: stop"
    if any(x not in log for x in mine):
        return "THIS RUN HAS FILES OF ITS OWN ALREADY: stop"
    # The two files that the settings have the machine fetch. Without one the job would refuse, on paid time.
    for pair in env["REUSE_ARTIFACTS"].split(","):
        run, file = pair.split(":")
        size_ = next(x["bytes"] for x in files.values() if x["file"] == file)
        if (file, size_) not in listed(f"gs://{env['BUCKET']}/runs/{run}/artifacts/"):
            return f"{file} ISN'T IN THE BUCKET with its {size_:,} bytes: stop"
    for folder, (x, bytes_) in (("checkpoints/", (name, size)), ("artifacts/", log[0])):
        if (x, bytes_) not in listed(new + folder):
            gcloud("cp", old + folder + x, new + folder + x)
            if (x, bytes_) not in listed(new + folder):
                return f"{x} DIDN'T ARRIVE: run this step again"
    return f"the bucket is ready: a checkpoint of {size / 1e9:.1f} GB at {got['iterations']:,} rounds, and the log"


def result(folder: str) -> str:
    s, n = summary(folder), make_config().start()
    t, pts, curve = s["training"], s["points"] or {}, {x["label"]: x for x in s["curve"] or []}
    lines = [f"speed at the start: {s['speed']['iterations_per_second']:,.0f} rounds a second"] if s["speed"] else []
    if t:
        lines.append(f"memory: {t['peak_resident_bytes'] / 1e9:.1f} GB at the most")
    for x in (t or {}).get("files", []):
        line, e, c = f"{x['label']}: {x['iterations']:,} rounds in all", x["edges"], curve.get(x["label"])
        if e:
            line += f"; the highest number is at {100 * e['highest']:.1f}% of the top, {e['at_ceiling']:,} cut off there; {100 * e['at_floor'] / e['slots']:.1f}% sit at the floor"
        if c:
            gain, doublings = c["over_start"], math.log2(x["iterations"] / n["iterations"])
            line += (f"; {gain['bb100']:+.2f} ± {gain['se']:.2f} over the file it went on from ({gain['bb100'] / doublings:+.2f} a doubling); "
                     f"beside R4 {c['both']['bb100']:+.2f} ± {c['both']['se']:.2f}")
        lines.append(line)
    lines += [f"{x['label']} was over its time: its file was planned at {x['planned']:,} rounds" for x in pts.get("cut", [])]
    o = s["outcome"]
    if not s["complete"] or not o:
        return "\n".join(lines + ["NOT FINISHED"])
    if o["end"] == "trained":
        last = t["files"][-1]
        lines.append(f"DONE. For the exam: {last['file']}, {last['bytes']} bytes, sha256 {last['sha256']}")
        lines.append("Nothing is adopted before the exam. A gain over our own files is among files with the same card groups.")
        if curve[last["label"]]["both"]["bb100"] <= -BEHIND + 1e-9:
            lines.append("NO EXAM before the owner has seen this: the longest file is that far behind R4 that the exam is probably lost money")
        return "\n".join(lines)
    why = f"{o['speed']:,.0f} rounds a second, the plan needs {o['slowest']:,}" if "speed" in o else \
        f"Spot stops left {o['minutes_left']:.0f} minutes under the cap, too few for the next file" if "minutes_left" in o else \
        f"{o['over_start']['bb100']:+.2f} ± {o['over_start']['se']:.2f} over the file it went on from, the plan asks for {o['least']:+.2f}"
    return "\n".join(lines + [f"STOPPED EARLY at {o['at']}: {why}. " + (f"Whether {o['file']} sits the exam is the owner's word" if "file" in o else "No new file")])


if __name__ == "__main__":
    what = {"numbers": numbers, "settings": settings, "sources": sources, "bucket": bucket, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
