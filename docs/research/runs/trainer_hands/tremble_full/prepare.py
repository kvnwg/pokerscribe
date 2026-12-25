"""LAUNCH.md's small steps for the full-size training with a trembling hand: ``hand plain|corrected CHANCE "WHERE THE READING IS"``, ``settings``,
``sources``, ``bucket`` (the two files that the machine will fetch are there) and ``result DIR``. ``settings`` and ``sources`` are the bigger
tree's (``../../big_tree/prepare.py``) with this folder's names. Standard library only."""
import importlib.util
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("big_tree_prepare", os.path.join(HERE, *[".."] * 2, "big_tree", "prepare.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.HERE, B.SETTINGS, B.CONFIG, B.PLAN = HERE, "cloud-hands-file-3.env", "hands-file-3-launch.json", "tremble-full.json"
SEATS = {"alone": "it alone among five big-tree", "plain_alone": "one big-tree among five of it"}
ENOUGH = 0.9    # of big-tree's rounds
ASK = 0.75      # the exam allows a file to be this much behind among strong files, error included


def make_config():
    from tools.trembling import make_config as MC
    return MC


B.make_config = make_config
sources = B.sources


def hand(form: str, chance: str, reading: str) -> str:
    """The free check's answer goes into hand.json and tremble-full.json, both committed. Nothing else changes with it."""
    MC = make_config()
    h = {"form": form, "chance": float(chance), "reading": reading.strip()}
    if not h["reading"]:
        return "NOTHING WRITTEN: say which page has the reading that said yes"
    cfg = MC.plan(h)
    for path, x in ((MC.HAND, h), (os.path.join(HERE, B.PLAN), cfg)):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(x, f, indent=1)
            f.write("\n")
    return f"wrote the {form} hand with a chance of {h['chance']}: {json.dumps(cfg['training']['trainer']['spec']['training']['tremble'])}"


def settings(conf: str = B.CONF) -> str:
    """The bigger tree's step, and the hand that this launch trains with."""
    said = B.settings(conf)
    h = make_config().hand()
    return f"ready: the {h['form']} hand with a chance of {h['chance']}, from {h['reading']}" if said == "ready" else said


def bucket(conf: str = B.CONF) -> str:
    """R4 and big-tree are in the bucket with their bytes. Without one the job would refuse, on paid time. An error's own words would name the
    bucket, so they aren't printed."""
    with open(os.path.join(conf, B.CONFIG), encoding="utf-8") as f:
        want = {x["file"]: x["bytes"] for x in json.load(f)["files"].values()}
    with open(os.path.join(conf, B.SETTINGS), encoding="utf-8") as f:
        env = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    pairs = [x.split(":") for x in env["REUSE_ARTIFACTS"].split(",")]
    if sorted(file for _, file in pairs) != sorted(want):
        return "THE SETTINGS FETCH OTHER FILES than the config names: stop"
    for run, file in pairs:
        got = subprocess.run(["gcloud", "storage", "ls", "-l", f"gs://{env['BUCKET']}/runs/{run}/artifacts/{file}"], capture_output=True)
        if [x.split()[0] for x in got.stdout.decode().splitlines() if x.strip().endswith(file)] != [str(want[file])]:
            return f"{file} ISN'T IN THE BUCKET with its {want[file]:,} bytes: stop"
    return "the bucket has R4 and big-tree"


def figure(x: dict) -> str:
    return f"{x['bb100']:+.2f} ± {x['se']:.2f}"


def result(folder: str) -> str:
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
        s = json.load(f)
    t, curve, lines = s["training"], {x["label"]: x for x in s["curve"] or []}, []
    if s["speed"]:
        lines.append(f"speed at the start: {s['speed']['iterations_per_second']:,.0f} rounds a second (big-tree: 227,144)")
    if t:
        lines.append(f"memory: {t['peak_resident_bytes'] / 1e9:.1f} GB at the most")
    for x in (t or {}).get("files", []):
        e, c = x["edges"], curve.get(x["label"])
        line = f"{x['label']}: {x['iterations']:,} rounds"
        if x["train_seconds"]:
            line += f", {x['train_seconds'] / 3600:.2f} hours"
        if e:
            line += f"; the highest number is at {100 * e['highest']:.1f}% of the top, {e['at_ceiling']:,} cut off there"
        if c:
            line += f"; beside R4 {figure(c['both'])}; " + "; ".join(f"{say} {figure(c['plain'][k])}" for k, say in SEATS.items())
        lines.append(line)
    lines += [f"{x['label']} was over its time: its file was planned at {x['planned']:,} rounds, so big-tree has more" for x in (s["points"] or {}).get("cut", [])]
    o = s["outcome"]
    if not s["complete"] or not o:
        return "\n".join(lines + ["NOT FINISHED"])
    if o["end"] == "trained":
        last = t["files"][-1]
        plain = curve[last["label"]]["plain"]
        lines.append(f"DONE. For the exam: {last['file']}, {last['bytes']} bytes, sha256 {last['sha256']}")
        lines.append("Nothing here says how it does at the weak tables, and big-tree sorts cards as it does: only the exam can tell.")
        share = min([last["iterations"] / x["planned"] for x in s["points"]["cut"] if x["label"] == last["label"]] + [1])
        first = curve["p1"]["plain"]["alone"]
        if share < ENOUGH:
            lines.append(f"NO EXAM before the manager has seen this: it has only {100 * share:.0f}% of big-tree's rounds, so the two differ in more than the hand")
        if plain["alone"]["bb100"] + 2.5 * math.hypot(plain["alone"]["se"], first["se"]) < first["bb100"]:
            lines.append("NO EXAM before the manager has seen this: alone among big-tree it got clearly worse with training, so it is learning another game")
        if plain["alone"]["bb100"] < -ASK or plain["plain_alone"]["bb100"] > ASK:
            lines.append(f"NO EXAM before the manager has seen this: it loses more than {ASK} to big-tree in one seating, and the exam allows no more")
        return "\n".join(lines)
    why = f"{o['speed']:,.0f} rounds a second, the plan needs {o['slowest']:,}" if "speed" in o else \
        f"Spot stops left {o['minutes_left']:.0f} minutes under the cap, too few for the next file" if "minutes_left" in o else \
        f"{SEATS[o['seat']]} reads {figure(o)}, clearly over the {o['allowed']} that the plan allows"
    return "\n".join(lines + [f"STOPPED EARLY at {o['at']}: {why}. No file for the exam"])


if __name__ == "__main__":
    what = {"hand": hand, "settings": settings, "sources": sources, "bucket": bucket, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
