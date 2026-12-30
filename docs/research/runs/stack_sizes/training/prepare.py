"""LAUNCH.md's small steps for the training at 50 big blinds, on the owner's Mac: ``settings PRICE "WHERE THE YES STANDS"`` (today's Spot price of c4a-highcpu-64, dollars an hour),
``sources``, ``bucket``, and after the run ``result DIR`` (DIR: the training's small results). Nothing here launches anything. They are tools/full_size/kit.py's steps with this
training's plan and settings, and with words of its own for what it was measured by. Standard library only."""
import json
import os
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.full_size import kit, stack_job, stack_tree  # noqa: E402

STACK, RUN = 50, "stack-50-1"
DEAREST = 1.50          # dollars an hour for the machine alone: above it the training's last minute doesn't fit under the cap any more
FORM = {"reading": ""}  # where the free check's and the owner's yes stand, from the command line
KIT = SimpleNamespace(form=lambda: FORM, plan=lambda f=None: stack_tree.plan(STACK), launch=lambda: stack_tree.launch(STACK), same_plan=stack_tree.same_plan,
                      say=lambda f: f"`five`'s tree with {STACK} blinds, {stack_tree.AT[STACK]['at'][-1]} million rounds", env=lambda f: stack_tree.env(STACK), cap=lambda f: stack_tree.cap(STACK))
STEPS = kit.Steps(HERE, KIT, RUN, f"stack-{STACK}.json", lambda f: (stack_tree.plan(STACK)["training"]["at"][-1], "the planned rounds"), look=True)
FIVES = 157291 * 1.24   # rounds a second at the start, as price.py reckons them from `five`'s own


def settings(price: str, yes: str = "", conf: str = "") -> str:
    if not yes.strip():
        return "NOTHING WRITTEN: say where the free check's GO and the owner's yes stand"
    if not 0.3 < float(price) <= DEAREST:
        return f"NO LAUNCH: the machine costs ${float(price):.2f} an hour, ${DEAREST:.2f} is the most that fits under the cap. Ask first"
    FORM["reading"] = yes.strip()
    said, path = STEPS.settings(conf), os.path.join(conf or STEPS.b.CONF, STEPS.b.SETTINGS)
    if said.startswith("ready"):
        with open(path, encoding="utf-8") as x:
            lines = [f"SPOT_PRICE_PER_HOUR={max(line.strip().split('=')[1], price, key=float)}\n" if line.startswith("SPOT_PRICE_PER_HOUR=") else line for line in x]
        with open(path, "w", encoding="utf-8") as x:
            x.writelines(lines)
    return said


def bucket(conf: str = "") -> str:
    return STEPS.bucket(conf).replace("big-tree", "five")


def line(x: dict, c: dict) -> str:
    """One file: its training, and how it did in `five`'s chair with everybody at its own stack."""
    out = kit.trained_line(x)
    for k in ("chair", *stack_job.S.KINDS):
        name = "among five of `five`" if k == "chair" else f"at `{k}`"
        if k in c:
            out += f"; {name} {kit.figure(c[k]['more'])} over `five`"
        elif k + "_failed" in c:
            out += f"; {name}: DIDN'T GET THROUGH ({c[k + '_failed']})"
    return out


def result(folder: str, conf: str = "") -> str:
    with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
        s = json.load(f)
    t, curve, lines = s["training"] or {}, {x["label"]: x for x in s["curve"] or []}, []
    if s["speed"]:
        lines.append(f"speed at the start: {s['speed']['iterations_per_second']:,.0f} rounds a second (about {FIVES:,.0f} expected)")
    if t:
        lines.append(f"memory: {t['peak_resident_bytes'] / 1e9:.1f} GB at the most")
    lines += [line(x, curve.get(x["label"], {})) for x in t.get("files", [])]
    lines += [f"{x['label']} was over its time: its file was planned at {x['planned']:,} rounds" for x in (s["points"] or {}).get("cut", [])]
    o = s["outcome"]
    if not s["complete"] or not o:
        return "\n".join(lines + ["NOT FINISHED"])
    if o["end"] != "trained":
        why = f"among five of `five` it reads {kit.figure(o)}, not clearly ahead, so something is broken" if o.get("seat") == "chair" else kit.why(o)
        return "\n".join(lines + [f"STOPPED EARLY at {o['at']}: {why}. No file"])
    last, env = t["files"][-1], STEPS.env(conf or STEPS.b.CONF)
    lost = [x["file"] for x in t["files"] if not STEPS.holds(env, env["RUN_NAME"], x["file"], x["bytes"])]
    if lost:
        return "\n".join(lines + [f"TRAINED, BUT NOT DONE: {', '.join(lost)} can't be seen in the bucket with the right size. Only the machine's disk may have it. NO `cleanup`: "
                                  "start `recover` again, and if it says `NOT deleted`, `resume` first (LAUNCH.md)"])
    lines += [f"DONE. The file: {last['file']}, {last['bytes']} bytes, sha256 {last['sha256']}", *STEPS.small(folder, last, env)]
    lines.append("This can only say that nothing is broken: `five` never practised at 50 blinds. Whether it is better than the free file, and good enough, comes after it (LAUNCH.md, part D)")
    planned = stack_tree.plan(STACK)["training"]["at"][-1]
    if last["iterations"] < kit.ENOUGH * planned:
        lines.append(f"NO EXAM before the manager has seen this: it has only {100 * last['iterations'] / planned:.0f}% of the planned rounds")
    return "\n".join(lines)


if __name__ == "__main__":
    ALL = {"settings": settings, "sources": lambda: STEPS.sources(), "bucket": bucket, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in ALL:
        raise SystemExit(__doc__)
    print(ALL[sys.argv[1]](*sys.argv[2:]))
