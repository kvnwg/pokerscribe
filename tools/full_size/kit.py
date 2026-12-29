"""What the launches of tools/full_size/job.py have in common. A kit is a module here (weak_seats.py, next_tree.py), which writes the config, and a
folder under docs/research/runs with its page, ``form.json`` (what the free check chose; empty until then), the committed plan, the tools/cloud
settings and a small ``prepare.py`` for LAUNCH.md's steps. Every new file is compared with `big-tree`, as the exam read it."""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys
from types import ModuleType
from typing import Callable, List, Optional

from tools.big_tree.make_config import arena
from tools.full_size import job as J
from tools.full_size import small_form
from tools.hands_file import make_config as H
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC

ROOT = J.ROOT
RUNS = os.path.join(ROOT, "docs", "research", "runs")
PLAIN = os.path.join(RUNS, "exam", "next", "file.json")         # big-tree, as the exam read it
BIG_TREE = [408750000, 817750000, 1438500000]   # the rounds of its first, second and last file
DEALS, SHARD, THREADS = 2000000, 100000, 2      # a match, one process's part of it, and the process's threads
SEATS = {"alone": "it alone among five big-tree", "plain_alone": "one big-tree among five of it", "attack": "what fcpa6 wins more from it than from big-tree"}
ENOUGH = 0.6    # of the rounds that a whole file has. A kit may ask for more
ASK = 0.75      # the exam allows a file to be this much behind among strong files, error included
ATTACK = 5      # bb/100 more for fcpa6: what the exam still lets through, with its error (weak_seats_full/README.md, part 2)


# --- the config ---

def matches(seed: int) -> dict:
    """Each file in both seatings against R4 and against big-tree. All files play the same deals: ``seed`` + 1 to + 4."""
    out = {}
    for p in J.LABELS:
        for i, field in enumerate(("R4", "plain")):
            out[p + "abcd"[2 * i]] = arena(p, field, DEALS, seed + 1 + 2 * i)
            out[p + "abcd"[2 * i + 1]] = arena(field, p, DEALS, seed + 2 + 2 * i)
    return {k: {**c, "shard_deals": SHARD} for k, c in out.items()}


def plan(kind: str, change: str, about: str, seed: int, at: List[int], stop: dict, attack: dict, slowest: int, slowest_start: int, end_by: int, memory: dict) -> dict:
    """big-tree's own config with three files instead of four, a new seed, the matches beside big-tree itself, and this job's stops. The one change
    is the kit's to make."""
    cfg = H.plan("bigger")
    cfg.pop("stop_behind"), cfg.pop("again")
    cfg.update(format=J.FORMAT, kind=kind, stop=stop, matches=matches(seed), match_threads=THREADS, play="R4", attack=attack, about=about)
    with open(PLAIN, encoding="utf-8") as x:
        cfg["files"]["plain"] = {k: v for k, v in json.load(x).items() if k in ("file", "bytes", "sha256")}
    cfg["agents"]["plain"] = cfg["files"]["plain"]["file"]
    t = cfg["training"]
    t.pop("factor"), t.pop("minutes")
    t.update(at=at, slowest=slowest, slowest_start=slowest_start, least_seconds=600, end_by=end_by, change=change)
    t["trainer"]["spec"]["training"]["seed"] = seed
    cfg["memory"].update(memory)
    return cfg


def read_form(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def launch(cfg: dict, engine: str = os.path.join(ROOT, "engine"), path: str = "/opt/pscloud/src/engine", job: ModuleType = J) -> dict:
    """The plan with this checkout's commit and the digests of the code."""
    d = tree_digest(engine)
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]}, "python": job.python_sources()}
    job.check_config(cfg)
    return cfg


def main(kit: ModuleType, about: str, argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog=f"python3 -m {kit.__spec__.name}", description=about.split("::")[0])
    p.add_argument("out")
    p.add_argument("--launch", action="store_true")
    a = p.parse_args(argv)
    write(a.out, kit.launch() if a.launch else kit.plan())
    print(f"wrote {a.out}")
    return 0


def write(path: str, x: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(x, f, indent=1)
        f.write("\n")


# --- LAUNCH.md's small steps ---

def big_tree_steps() -> ModuleType:
    """The bigger tree's ``settings`` and ``sources`` (docs/research/runs/big_tree/prepare.py), which take their names from its globals."""
    spec = importlib.util.spec_from_file_location("big_tree_prepare", os.path.join(RUNS, "big_tree", "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Steps:
    """``kit``: the config maker, with FORM, form(), plan(f), launch(), same_plan and say(f). ``whole``: the rounds of a whole file for a form, and
    what they are called."""
    FOR, WAIT = "For the exam", "NO EXAM before the manager has seen this"
    ABOUT = "This can only say that nothing is broken, never that it is better: nobody weak plays here, and all the files sort cards the same way. Only the exam can tell."

    def __init__(self, here: str, kit: ModuleType, run: str, plan: str, whole: Callable[[dict], tuple], look: bool = False) -> None:
        """``look``: ``result`` says DONE only once it has seen the files in the bucket."""
        self.kit, self.whole, self.look, self.b = kit, whole, look, big_tree_steps()
        self.b.HERE, self.b.SETTINGS, self.b.CONFIG, self.b.PLAN = here, f"cloud-{run}.env", f"{run}-launch.json", plan
        self.b.make_config = lambda: kit

    def form(self, f: dict) -> str:
        """The free check's answer goes into form.json and the committed plan."""
        f["reading"] = f["reading"].strip()
        if not f["reading"]:
            return "NOTHING WRITTEN: say which page has the reading that said yes"
        cfg = self.kit.plan(f)
        write(self.kit.FORM, f)
        write(os.path.join(self.b.HERE, self.b.PLAN), cfg)
        return f"wrote {self.kit.say(f)}, the last file after {cfg['training']['at'][-1]:,} rounds"

    def settings(self, conf: str = "") -> str:
        """The bigger tree's step, the lines that hang on the form (another machine, say), the form's own cap if it has one (never over the
        example's), and the form that this launch trains with."""
        conf = conf or self.b.CONF
        said, f = self.b.settings(conf), self.kit.form()
        if said != "ready":
            return said
        path = os.path.join(conf, self.b.SETTINGS)
        with open(path, encoding="utf-8") as x:
            lines = x.readlines()
        for k, v in (self.kit.env(f) if hasattr(self.kit, "env") else {}).items():
            at = [i for i, line in enumerate(lines) if line.startswith(k + "=")]
            if len(at) != 1:
                raise SystemExit(f"{self.b.SETTINGS}.example has {len(at)} lines {k}=, not one: stop")
            lines[at[0]] = f"{k}={v}\n"
        i = next(i for i, line in enumerate(lines) if line.startswith("BUDGET_USD="))
        cap = float(lines[i].split("=")[1])
        if hasattr(self.kit, "cap"):
            cap = min(cap, self.kit.cap(f))
            lines[i] = f"BUDGET_USD={cap:.2f}\n"
        with open(path, "w", encoding="utf-8") as x:
            x.writelines(lines)
        return f"ready: {self.kit.say(f)}, cap ${cap:.2f}, from {f['reading']}"

    def sources(self, conf: str = "") -> str:
        return self.b.sources(conf or self.b.CONF)

    def bucket(self, conf: str = "") -> str:
        """R4 and big-tree are in the bucket with their bytes. Without one the job would refuse, on paid time. An error's own words would name the
        bucket, so they aren't printed."""
        conf = conf or self.b.CONF
        with open(os.path.join(conf, self.b.CONFIG), encoding="utf-8") as f:
            want = {x["file"]: x["bytes"] for x in json.load(f)["files"].values()}
        env = self.env(conf)
        pairs = [x.split(":") for x in env["REUSE_ARTIFACTS"].split(",")]
        if sorted(file for _, file in pairs) != sorted(want):
            return "THE SETTINGS FETCH OTHER FILES than the config names: stop"
        for run, file in pairs:
            if not self.holds(env, run, file, want[file]):
                return f"{file} ISN'T IN THE BUCKET with its {want[file]:,} bytes: stop"
        return "the bucket has R4 and big-tree"

    def env(self, conf: str) -> dict:
        with open(os.path.join(conf, self.b.SETTINGS), encoding="utf-8") as f:
            return dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))

    @staticmethod
    def holds(env: dict, run: str, file: str, size: int) -> bool:
        """Whether the bucket has that run's file with that many bytes. False too if it can't be read."""
        got = subprocess.run(["gcloud", "storage", "ls", "-l", f"gs://{env['BUCKET']}/runs/{run}/artifacts/{file}"], capture_output=True)
        return [x.split()[0] for x in got.stdout.decode().splitlines() if x.strip().endswith(file)] == [str(size)]

    def result(self, folder: str, conf: str = "") -> str:
        with open(os.path.join(os.path.expanduser(folder), "s1b-bp2-summary.json"), encoding="utf-8") as f:
            s = json.load(f)
        t, curve, lines = s["training"], {x["label"]: x for x in s["curve"] or []}, []
        if s["speed"]:
            lines.append(f"speed at the start: {s['speed']['iterations_per_second']:,.0f} rounds a second (big-tree: 227,144)")
        if t:
            lines.append(f"memory: {t['peak_resident_bytes'] / 1e9:.1f} GB at the most")
        lines += [self.line(x, curve.get(x["label"])) for x in (t or {}).get("files", [])]
        lines += [f"{x['label']} was over its time: its file was planned at {x['planned']:,} rounds" for x in (s["points"] or {}).get("cut", [])]
        o = s["outcome"]
        if not s["complete"] or not o:
            return "\n".join(lines + ["NOT FINISHED"])
        if o["end"] != "trained":
            return "\n".join(lines + [f"STOPPED EARLY at {o['at']}: {why(o)}. No file for the exam"])
        last, env = t["files"][-1], self.env(conf or self.b.CONF) if self.look else {}
        lost = [x["file"] for x in t["files"] if self.look and not self.holds(env, env["RUN_NAME"], x["file"], x["bytes"])]
        if lost:
            return "\n".join(lines + [f"TRAINED, BUT NOT DONE: {', '.join(lost)} can't be seen in the bucket with the right size. Only the machine's disk may "
                                      "have it. NO `cleanup`: start `recover` again, and if it says `NOT deleted`, `resume` first (LAUNCH.md, step 7)"])
        lines.append(f"DONE. {self.FOR}: {last['file']}, {last['bytes']} bytes, sha256 {last['sha256']}")
        lines += self.small(folder, last, env)
        return "\n".join(lines + [self.ABOUT] + [f"{self.WAIT}: {x}" for x in self.doubts(last, curve)])

    def small(self, folder: str, last: dict, env: dict) -> List[str]:
        """The last file's small form, if the settings asked the training's machine for one. It is only nice to have: without it the run is as good."""
        if small_form.FLAG not in env.get("TRAINER_LAST_ARGS", ""):
            return []
        try:
            with open(os.path.join(os.path.expanduser(folder), small_form.RECORD), encoding="utf-8") as f:
                x = json.load(f)
        except (OSError, ValueError):
            x = {"none": "the machine left no word about it (no room under the cap, over its 15 minutes, or it went down)"}
        if "none" not in x and x["of_sha256"] != last["sha256"]:
            x = {"none": f"the one that was made is {x['of']}'s"}
        if "none" not in x and not self.holds(env, env["RUN_NAME"], x["file"], x["bytes"]):
            x = {"none": f"{x['file']} was made, but it isn't in the bucket"}
        if "none" in x:
            return [f"NO SMALL FORM: {x['none']}. Nothing else is missing"]
        return [f"SMALL FORM: {x['file']}, {x['bytes']} bytes, sha256 {x['sha256']}. None of {x['numbers']:,} numbers is different"]

    def line(self, x: dict, c: Optional[dict]) -> str:
        """One file: how it was trained, and what it did ``beside`` the others."""
        return trained_line(x) + (beside_line(c) if c else "")

    def doubts(self, last: dict, curve: dict) -> List[str]:
        rounds, name = self.whole(self.kit.form())
        x, first, out = curve[last["label"]], curve["p1"]["plain"]["alone"], []
        alone, share = x["plain"]["alone"], last["iterations"] / rounds
        more = getattr(self.kit, "room", lambda f: 0)(self.kit.form())      # a kit may allow its file more against the full tables
        if share < getattr(self.kit, "ENOUGH", ENOUGH):
            out.append(f"it has only {100 * share:.0f}% of {name}")
        if alone["bb100"] + J.CLEARLY * math.hypot(alone["se"], first["se"]) < first["bb100"]:
            out.append("alone among big-tree it got clearly worse with training, so it is learning another game")
        if alone["bb100"] < -ASK - more or x["plain"]["plain_alone"]["bb100"] > ASK + more:
            out.append(f"it loses more than {ASK + more:g} to big-tree in one seating, the limit for a finished file")
        if x["attack"]["more"]["bb100"] > ATTACK + more:
            out.append(f"fcpa6 wins over {ATTACK + more:g} more from it than from big-tree, the limit for a finished file")
        if "attack_last_failed" in x:
            out.append(f"the attacker with other bets didn't get through: {x['attack_last_failed']}")
        wide = x.get("attack_last")
        if wide and J.clearly_over(wide["more"], 0):
            out.append(f"the attacker with other bets wins clearly more from it than from big-tree, {figure(wide['more'])}")
        return out


def steps_main(steps: Steps, form: Callable[..., str], about: str) -> None:
    what = {"form": form, **{k: getattr(steps, k) for k in ("settings", "sources", "bucket", "result")}}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(about)
    print(what[sys.argv[1]](*sys.argv[2:]))


def figure(x: dict) -> str:
    return f"{x['bb100']:+.2f} ± {x['se']:.2f}"


def trained_line(x: dict) -> str:
    e, line = x["edges"], f"{x['label']}: {x['iterations']:,} rounds"
    if x["train_seconds"]:
        line += f", {x['train_seconds'] / 3600:.2f} hours"
    if e:
        line += f"; the highest number is at {100 * e['highest']:.1f}% of the top, {e['at_ceiling']:,} cut off there"
    return line


def beside_line(c: dict) -> str:
    line = f"; beside R4 {figure(c['both'])}; " + "; ".join(f"{SEATS[k]} {figure(x)}" for k, x in {**c["plain"], "attack": c["attack"]["more"]}.items())
    if "attack_last" in c:
        line += f"; the same for the attacker with other bets {figure(c['attack_last']['more'])}"
    return line


def why(o: dict) -> str:
    if "speed" in o:
        return f"{o['speed']:,.0f} rounds a second, the plan needs {o['slowest']:,}"
    if "minutes_left" in o:
        return f"Spot stops left {o['minutes_left']:.0f} minutes under the cap, too few for the next file"
    if o["seat"] == "weak":
        return f"it wins {figure(o)} more than big-tree from weak players, not clearly above 0, so something is broken"
    return f"{SEATS[o['seat']]} reads {figure(o)}, clearly over the {o['allowed']} that the plan allows"
