"""One full-size training beside a finished file, as a tools/cloud job. The new file differs from the finished one ("plain" here) in one thing,
and the run ends early if that thing goes wrong::

    python3 -m tools.full_size.job --config F --checkpoint-dir D [--resume]

It is tools/going_on's job, starting from nothing. ``training.change`` names the one thing: "menu", another tree (tools/full_size/next_tree.py,
``docs/research/runs/next_tree/full_size``), or a word of the training's settings that the plain file was trained without ("weak_seats",
tools/full_size/weak_seats.py, ``docs/research/runs/trainer_hands/weak_seats_full``).

- The trainer's first line must say a new word with the value that was asked for: a program that doesn't know it would train without it. It is
  killed there, before it trains. (A menu that it doesn't know it refuses by itself.)
- The first stretch only reads the speed. The run ends as ``stopped early`` if that is under ``training.slowest_start``, or the speed up to a
  file, its saves counted in, under ``training.slowest``.
- ``training.places``, if it is there, is how many numbers the tree has. The first line says how much memory was written first, 12 bytes a number: a
  trainer with another tree is killed there too.
- The files come after ``training.at`` rounds, whatever the speed. The machine's own time, over all its starts, is counted in clock.json. All
  training ends ``training.end_by`` minutes into it, or ``AFTER`` before the machine's supervisor stops the run at its cap, whichever is first: a
  dearer machine and hours of waiting after a Spot stop use up the cap too. If the last file isn't there by then, the trainer saves, and the file is
  written at that round.
- After each file: its matches against R4 and against the plain file, on the same deals for every file. A file that learned another game can look
  brilliant when the two seatings are averaged, so the rule reads each seating by itself. ``stop`` names, for the first two files, how much the
  file may lose alone among five plain ones, and how much one plain one may win among five of it.
- Then an attacker (``attack``: fcpa6, who knows the file and asks at every decision what pays best) plays against the file and against the plain
  one, on the same deals. ``attack.stop`` names how much more it may win from the new one. ``attack.last``, if it is there, is a second attacker, who
  plays only against the last file and the plain one, and stops nothing, not even if it fails.
- The run ends as ``stopped early`` if one of these is clearly over its limit (2.5 standard errors).
- A process of a match or an attack runs on ``match_threads`` threads, with the same result: two files of this size take 2 GB a process beside the
  mapped ones, and 64 processes don't fit.

A trainer that says nothing for ``training.quiet`` seconds (``QUIET``) hangs: it is told to save and stop, and killed three minutes later if it doesn't.
The job then fails, and the machine's supervisor starts it again from the last saved state, three times at most.

A run that has ended well deletes its last checkpoint: nobody trains on from it, and an upload that hasn't begun would cost half an hour.
With ``--small-form`` nothing of this runs: the last file of a run that is over gets its small form (tools/full_size/small_form.py).

Nothing is adopted: the longest file sits the exam (``tools/exam``), a job of its own. Standard library only.
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import sys
import threading
import time
from typing import Dict, List, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import CURVE, POINTS, ROOT, TRAINING, Refused, need, read_json, sha256_of, write_json
from tools.full_size import small_form
from tools.going_on import job as G
from tools.going_on.job import CLOCK, LABELS  # noqa: F401 (the dry run and the tests use them here)
from tools.s1b_bp2 import job as J
from tools.s1b_bp2 import read as R

FORMAT = "full-size/1"
CLEARLY = 2.5       # standard errors
PYTHON_FILES = tuple(sorted({*G.PYTHON_FILES, "tools/full_size/job.py", "tools/full_size/small_form.py"}))
SEATS = {"alone": "c", "plain_alone": "d"}
ATTACK = ("settings", "deals", "shard_deals", "seed")
EARLY = set(LABELS[:-1])
QUIET = 15 * 60     # seconds without a line of the trainer, which says something every two minutes. Loading or saving the largest state takes under four
EDGES = 1e8         # bytes at the edges of the trainer's arrays that aren't written first, at the most: only whole big pages are. 40 to 63 million were seen (`five` itself: 62.6)
AFTER = 22 * 60     # seconds that a training which was cut off still needs: two saves, one more start, the file, its matches and two attackers


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def asked(cfg: dict) -> dict:
    """What the trainer's first line has to say: the new word and its value. Nothing for another menu."""
    word = cfg["training"]["change"]
    return {} if word == "menu" else {word: cfg["training"]["trainer"]["spec"]["training"].get(word)}


def whole_tree(written: float, places: int) -> bool:
    """Whether the memory written first is that of a tree with so many numbers. The edges are under 1% in a full-size training, but not in a dry run's."""
    return 0 <= 12 * places - written <= max(0.01 * 12 * places, EDGES)


def whole_attack(a: dict) -> bool:
    return type(a["deals"]) is int and a["deals"] > 0 and a["deals"] % a["shard_deals"] == 0 and type(a["seed"]) is int


def check_training(cfg: dict, form: str, python: Sequence[str], matches: Sequence[str] = G.ALL_MATCHES) -> None:
    """All but what the files are measured by."""
    G.check_common(cfg, form, cfg.get("kind"), "plain", "the file that this one is compared with", python, matches)
    need(isinstance(cfg["kind"], str) and cfg["kind"] not in ("hands-file", "strategy"), "the kind names the files, apart from the ones they meet")
    t = cfg["training"]
    at = t.get("at")
    need("goes_on_from" not in t["trainer"], "the training starts from nothing")
    need(isinstance(t.get("change"), str) and all(isinstance(x, dict) for x in asked(cfg).values()), "training.change: menu, or a word of the training's settings and its value there")
    need(isinstance(at, list) and len(at) == len(LABELS) and all(type(x) is int and x % t["round"] == 0 for x in at) and at == sorted(set(at)) and at[0] > 0,
         "three rising lengths in rounds")
    need(t["trainer"]["written_first"] is True, "all of the training's memory is taken at its start: then no number of rounds can use it up")
    need(t["trainer"]["spec"]["training"]["linear"][1] <= at[1], "the discounts have ended at the second file")
    need(t["slowest_start"] >= t["slowest"], "the first stretch has no saves in it, so its floor is no lower")
    need(cfg.get("match_threads") in (1, 2, 4), "the threads of a match")
    need(t["max_iterations"] >= at[-1] and t["end_by"] > 0, "the most rounds, and the machine's minute by which all training is over")
    need(cfg.get("play") in cfg["files"], "play: the file whose play before the flop the attacker takes")
    need(type(t.get("quiet", QUIET)) in (int, float) and t.get("quiet", QUIET) > 0, "training.quiet: the seconds without a word after which the trainer hangs")
    need(t.get("places") is None or type(t["places"]) is int and t["places"] > 0, "training.places: how many numbers the tree has")


def check_config(cfg: dict) -> None:
    check_training(cfg, FORMAT, PYTHON_FILES)
    stop, a = cfg.get("stop"), cfg.get("attack")
    need(isinstance(stop, dict) and set(stop) <= EARLY and all(x > 0 for x in stop.values()), "stop: how much each early look allows")
    need(isinstance(a, dict) and a["settings"] == "fcpa6" and whole_attack(a) and set(a["stop"]) <= EARLY
         and all(x > 0 for x in a["stop"].values()), "attack: its deals, and how much more it may win at each early look")
    if "last" in a:
        need(isinstance(a["last"], dict) and set(a["last"]) == set(ATTACK) and a["last"]["settings"] in ("wide-t", "off6") and whole_attack(a["last"]),
             "attack.last: an attacker with other bets, and its deals")


def too_much(x: dict, allowed: float) -> Optional[str]:
    """The seat in which a file clearly loses more than ``allowed`` to the plain one, or None."""
    a, b = x["alone"], x["plain_alone"]
    if a["bb100"] + CLEARLY * a["se"] < -allowed:
        return "alone"
    return "plain_alone" if clearly_over(b, allowed) else None


def clearly_over(x: dict, allowed: float) -> bool:
    return x["bb100"] - CLEARLY * x["se"] > allowed


class Job(G.Job):
    FORMAT = FORMAT

    def __init__(self, config: dict, *a, **kw) -> None:
        self.KIND = self.STAGES = str(config.get("kind"))
        super().__init__(config, *a, **kw)
        self.lbr6 = self.engine         # one program: `trainer lbr6` is the attacker

    def check_config(self) -> None:
        check_config(self.cfg)

    @property
    def begun(self) -> int:
        return 0

    def measure(self) -> dict:
        return B.Job.measure(self)      # nothing has to be there before it

    def heard(self, x: dict) -> None:
        self.heard_at = time.monotonic()
        want = asked(self.cfg)
        said = {k: x.get(k) for k in want}
        if x.get("event") in ("started", "resumed") and said != want:
            self.wrong = f"the trainer trains with {json.dumps(said)}, not with {json.dumps(want)}"
            self.trainer.kill()
        places = self.cfg["training"].get("places")
        if places and "written_first" in x and not whole_tree(x["written_first"]["bytes"], places):
            self.wrong = f"the trainer's tree isn't the one that was asked for: {x['written_first']['bytes'] / 12:,.0f} numbers, not {places:,}"
            self.trainer.kill()

    def run_trainer(self, name: str, calibrate: bool) -> tuple:
        self.wrong, self.heard_at, over = None, time.monotonic(), threading.Event()
        threading.Thread(target=self.listen, args=(over,), daemon=True).start()
        try:
            got = super().run_trainer(name, calibrate)
        finally:
            over.set()
        if self.wrong:
            raise Refused(self.wrong)
        return got

    def listen(self, over: threading.Event) -> None:
        """Ends a trainer that hangs: without this it would cost money until the cap."""
        quiet = self.cfg["training"].get("quiet", QUIET)
        for wait, how in ((quiet, signal.SIGTERM), (quiet + min(quiet, 180), signal.SIGKILL)):
            while time.monotonic() - self.heard_at < wait:
                if over.wait(min(1.0, quiet / 4)):
                    return
            p = self.trainer
            if p is not None and p.poll() is None:
                self.log(f"the trainer has said nothing for {time.monotonic() - self.heard_at:.0f} s: {how.name}")
                os.kill(p.pid, how)

    def shard_task(self, name: str):
        task, n = super().shard_task(name), self.cfg["match_threads"]
        task.cmd[task.cmd.index("--threads") + 1] = str(n)
        task.cores = n
        if self.kinds[name] == "lbr6":
            task.cmd.insert(1, "lbr6")
            if self.where[name][2]["settings"] in ("off6", "trap6"):        # as fcpa6 has it: else the engine takes the attacked file's own play before the flop
                task.cmd += ["--play", R.lbr6_agent(self.cfg, self.cfg["play"])]
        return task

    def until(self, n: int, speed: float) -> int:
        """The ``n``-th file's rounds: the plan's, whatever the speed."""
        pts = read_json(self.dir, POINTS) or {"at": [], "speeds": [], "cut": []}
        if len(pts["at"]) < n:
            pts["at"].append(self.cfg["training"]["at"][n - 1])
            pts["speeds"].append(speed)
            write_json(self.dir, POINTS, pts)
            self.summarize()
        self.name(pts["at"])
        return pts["at"][n - 1]

    def beat(self) -> float:
        """The seconds of training that still fit, before ``end_by`` and before the supervisor's stop at the cap."""
        left, stop = super().beat(), os.environ.get("PSCLOUD_STOP_AT")
        return min(left, float(stop) - time.time() - AFTER) if stop else left

    def run(self) -> int:
        status = super().run()
        if status == 0 and os.path.exists(self.path(J.CHECKPOINT)):
            os.remove(self.path(J.CHECKPOINT))
        return status

    def most_seconds(self, n: int) -> float:
        return max(self.beat(), self.cfg["training"]["least_seconds"])

    def attacked(self, files: List[dict], a: dict, step: str = "attack") -> Dict[str, dict]:
        """What the attacker ``a`` wins from the plain file and from each of ``files``, and how much more than from the plain one, deal by deal."""
        conds = {k: {"kind": "lbr6", "against": k, **{x: a[x] for x in ATTACK}} for k in ["plain"] + [x["label"] for x in files]}
        self.play({"label": step, "conditions": conds})
        got = {}
        for k, c in conds.items():
            rows, sig, illegal = R.lbr6_rows(self.cfg, self.dir, step, k, c)
            if any(illegal.values()):
                raise Refused(f"illegal moves in the attack on {k}: {illegal}")
            got[k] = {"_rows": rows, "_sig": sig, "wins": R.exploiter(rows)["all_in_equity"]}
        return {k: {"wins": x["wins"], "more": R.de(x, got["plain"])} for k, x in got.items()}

    def beside(self, files: List[dict]) -> List[dict]:
        """Every file so far beside R4 and beside the plain file, here each seating by itself, and against the attacker."""
        figs = self.figures(files)
        rec = B.curve(files, figs)
        a = self.cfg["attack"]
        attacked = self.attacked(files, a)
        for x in rec:
            x["plain"] = {k: {f: figs[x["label"] + s][f] for f in ("bb100", "se")} for k, s in SEATS.items()}
            x["attack"] = attacked[x["label"]]
        if "last" in a and files[-1]["label"] == LABELS[-1]:
            write_json(self.dir, CURVE, rec)
            try:
                rec[-1]["attack_last"] = self.attacked(files[-1:], a["last"], "last")[LABELS[-1]]
            except (Refused, R.ReadError) as e:         # it only reports, so it can't take the paid run's result with it
                rec[-1]["attack_last_failed"] = str(e)
        write_json(self.dir, CURVE, rec)
        self.summarize()
        return rec

    def over(self, label: str, x: dict) -> Optional[dict]:
        """What ends the run after an early file: a seat in which it is clearly over its limit."""
        allowed = self.cfg["stop"].get(label)
        seat = too_much(x["plain"], allowed) if allowed else None
        if seat:
            return {"seat": seat, "allowed": allowed, **x["plain"][seat]}
        allowed = self.cfg["attack"]["stop"].get(label)
        if allowed and clearly_over(x["attack"]["more"], allowed):
            return {"seat": "attack", "allowed": allowed, **{k: x["attack"]["more"][k] for k in ("bb100", "se")}}
        return None

    def steps(self) -> dict:
        self.log(f"{shutil.disk_usage(self.dir).free / 1e9:,.0f} GB are free on the disk")
        self.clock_lock = threading.Lock()
        self.beat()
        threading.Thread(target=self.beats, daemon=True).start()
        t, speed = self.cfg["training"], self.measure()["iterations_per_second"]
        if speed < t["slowest_start"]:
            return {"end": "stopped early", "at": "the start", "speed": speed, "slowest": t["slowest_start"]}
        self.whole((read_json(self.dir, TRAINING) or {"files": []})["files"])       # a restart's files are this run's
        for n, label in enumerate(LABELS, 1):
            files = self.train_to(n, speed)
            x = self.beside(files)[-1]
            if label == LABELS[-1]:
                return {"end": "trained", "exam": files[-1]["file"]}
            at = [0] + [f["iterations"] for f in files]
            speed = G.clock(self.mine(), at[-2], at[-1]) or speed       # a log lost with a machine: the speed stays
            end = {"end": "stopped early", "at": label, "file": files[-1]["file"]}
            if speed < t["slowest"]:
                return {**end, "speed": speed, "slowest": t["slowest"]}
            over = self.over(label, x)
            if over:
                return {**end, **over}
            room = self.beat()
            if room < t["least_seconds"] and len(read_json(self.dir, POINTS)["at"]) == n:
                return {**end, "minutes_left": room / 60}


def main(argv: Optional[Sequence[str]] = None) -> int:
    if small_form.asked(argv):
        return small_form.main(small_form.asked(argv))
    return B.main(argv, Job, "tools.full_size.job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
