"""Our two full-size files against the outside bot (``docs/research/runs/outside_bot/full_size/PLAN.md``),
one tools/cloud job::

    python3 -m tools.outside_bot.job --config F --checkpoint-dir D [--resume]

The steps, each with its record in D (``outside-*``, which tools/cloud keeps in the bucket):

1. ``outside-job.json``: the config's fingerprint. Another config on a started run is refused.
2. ``outside-sources.json``: the engine source, this package, the card tables and our two files are
   the planned ones (sha256).
3. The outside bot (``bot.py``): downloaded, checked against its pinned checksums, built and started
   where it can reach nothing of ours. ``outside-lock.json``: what the checks from the inside found.
4. ``outside-speed.json``: a few seconds of play with each arrangement (how many of its servers side
   by side, how many threads each), and the fastest is kept. A result doesn't depend on it.
5. The matches in the config's order, in parts of ``part_deals`` deals. Every server takes the next
   part. ``outside-p-<match>-<part>.json``: a part that is there is never played again, so a Spot stop
   loses only the parts in progress.
6. ``outside-reading.txt`` and ``.json`` (``read.py``), rewritten after every part.

A part that fails is played once more; a second failure is recorded and the others go on.
Exits: 0 done, 75 on SIGTERM, 2 on a refusal or a part that failed twice, 1 on another failure
(tools/cloud starts the job again). A refusal is kept (``outside-refused.json``), and every later start
refuses at once. Standard library only. tools/cloud builds our own program, ``outside-match``."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from typing import Callable, Dict, List, Optional, Sequence

from tools.outside_bot import read as R
from tools.outside_bot.bot import Bot
from tools.s1b_b.job import (EXIT_STOPPED, Failed, Refused, Stopped, kill_group, read_json, sha256_of,
                             tree_digest, write_json)

FORMAT = "outside-bot/1"
PREFIX = R.PREFIX
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PYTHON_FILES = ("tools/outside_bot/bot.py", "tools/outside_bot/job.py", "tools/outside_bot/read.py",
                "tools/s1b_b/job.py", "tools/multiway_guard.py")
SHA = re.compile(r"^[0-9a-f]{64}$")
JOB, SOURCES, LOCK, SPEED, REFUSED = (PREFIX + x + ".json" for x in ("job", "sources", "lock", "speed", "refused"))
FIRST_PORT = 8391


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    need(list(cfg["files"]) != [] and all(re.match(r"^[a-z0-9-]+$", n) for n in cfg["files"]), "files: plain names")
    for n, f in cfg["files"].items():
        need("/" not in f["file"] and f["bytes"] > 0 and SHA.match(f["sha256"]) is not None, f"files.{n}")
    need(len(cfg["tests"]) == 2 and all(set(t) == set(R.SEATINGS) for t in cfg["tests"]), "two tests, both seatings")
    seeds = [s for t in cfg["tests"] for s in t.values()] + [cfg["speed"]["seed"]]
    need(len(set(seeds)) == len(seeds), "every match and the speed test on its own seed")
    need(cfg["deals"] > 0 and cfg["deals"] % cfg["part_deals"] == 0 and cfg["deals"] // cfg["part_deals"] >= 2,
         "deals: two whole parts or more")
    need(cfg["arrangements"] != [] and all(n >= 1 and t >= 1 for n, t in cfg["arrangements"]), "arrangements")
    need(all(cfg["speed"]["deals"] % n == 0 for n, _ in cfg["arrangements"]), "the speed test's deals split evenly")


class Job:
    def __init__(self, cfg: dict, folder: str, *, text: str, match: str, config_path: str = "",
                 bot: Optional[Callable[..., Bot]] = None, tick: float = 0.2, out=None, err=None):
        self.cfg, self.dir = cfg, os.path.abspath(folder)
        self.work = os.path.join(self.dir, "work")      # never uploaded
        self.fingerprint = hashlib.sha256(text.encode()).hexdigest()[:16]
        self.match, self.config_path, self.make_bot, self.tick = os.path.abspath(match), config_path, bot or Bot, tick
        self.out, self.err = out or sys.stdout, err or sys.stderr
        self.stop, self.given_up = threading.Event(), threading.Event()
        self.lock, self.procs = threading.Lock(), set()     # type: ignore[var-annotated]
        self.started, self.grace = time.monotonic(), 2.0
        self.bot: Optional[Bot] = None
        self.addresses: List[str] = []
        self.rates: Dict[str, float] = {}

    # --- plumbing ---
    def say(self, **kv) -> None:
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"outside bot: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        self.stop.set()     # every waiting command sees it within a tick

    def path(self, *name: str) -> str:
        return os.path.join(self.dir, *name)

    def run(self, name: str, cmd: Sequence, *, cwd: Optional[str] = None, env: Optional[dict] = None,
            limit: float = 3600) -> str:
        """One command's output; any number of threads may call it at the same time. ``Failed`` with
        its last lines, ``Stopped`` on SIGTERM. ``limit``: seconds after which a hung one is killed."""
        logs = os.path.join(self.work, "logs")
        os.makedirs(logs, exist_ok=True)
        log, t0 = os.path.join(logs, name), time.monotonic()
        with open(log + ".out", "w") as so, open(log + ".err", "w") as se:
            p = subprocess.Popen([str(c) for c in cmd], stdout=so, stderr=se, stdin=subprocess.DEVNULL, cwd=cwd,
                                 env=dict(os.environ, **(env or {})), start_new_session=True)
        try:
            while p.poll() is None:
                if self.stop.is_set() or self.given_up.is_set():
                    raise Stopped()
                if time.monotonic() - t0 > limit:
                    raise Failed(f"{name}: still running after {limit:.0f} s")
                time.sleep(self.tick)
        finally:
            kill_group(p)
            p.wait()
        if p.returncode < 0 or p.returncode > 128:
            # Killed. A machine that is shutting down kills every program at the same time as it
            # tells this one: that is a stop, not a part that failed.
            self.stop.wait(self.grace)
        if p.returncode != 0 and self.stop.is_set():
            raise Stopped()
        if p.returncode != 0:
            with open(log + ".err", encoding="utf-8", errors="replace") as f:
                raise Failed(f"{name}: exit {p.returncode}: {f.read()[-1500:].strip()}")
        with open(log + ".out", encoding="utf-8") as f:
            return f.read()

    def together(self, jobs: Sequence[Callable[[], object]]) -> List[object]:
        """The calls at the same time. The first failure ends the others and is raised."""
        with ThreadPoolExecutor(len(jobs)) as ex:
            todo = [ex.submit(j) for j in jobs]
            done, _ = wait(todo, return_when=FIRST_EXCEPTION)
            failed = [f.exception() for f in done if f.exception()]
            if failed:
                self.given_up.set()
        self.given_up.clear()
        if self.stop.is_set():
            raise Stopped()
        for e in failed:
            if e is not None:
                raise e
        return [f.result() for f in todo]

    # --- 1 and 2: the config, the sources, our files ---
    def check_job(self) -> None:
        old = read_json(self.dir, REFUSED)
        if old is not None:
            raise Refused(f"refused before: {old['why']}")
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint, "machine": {
                "cores": os.cpu_count(), "processor": os.uname().machine}})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused("this run was started with another config")

    def sources(self) -> None:
        cfg, bad = self.cfg, []
        if tree_digest(cfg["engine"]["path"])["digest"] != cfg["engine"]["digest"]:
            bad.append("the engine source is not the launch commit's")
        want = {os.path.join(ROOT, rel): sha for rel, sha in cfg["python"].items()}
        want.update({os.path.join(cfg["cards"]["dir"], n): sha for n, sha in cfg["cards"]["files"].items()})
        want.update({self.path(f["file"]): f["sha256"] for f in cfg["files"].values()})
        with ThreadPoolExecutor(8) as ex:
            got = dict(zip(want, ex.map(lambda p: sha256_of(p) if os.path.isfile(p) else None, want)))
        bad += [f"{os.path.basename(p)} is not the planned file" for p in want if got[p] != want[p]]
        write_json(self.dir, SOURCES, {"bad": bad, "sha256": {os.path.basename(p): s for p, s in got.items()}})
        if bad:
            raise Refused("; ".join(bad))

    # --- 3: the outside bot ---
    def ours(self) -> List[str]:
        """What the outside bot must not be able to read."""
        must = [self.dir, self.match, self.cfg["engine"]["path"], self.cfg["cards"]["dir"], ROOT,
                *(self.path(f["file"]) for f in self.cfg["files"].values())]
        also = [self.config_path, "/root", "/etc/shadow", "/etc/passwd", "/opt/pscloud", "/var/lib/pscloud",
                "/run", "/root/.config/gcloud"]
        return must + [p for p in also if p and os.path.exists(p)]

    def start_bot(self) -> None:
        t0 = time.monotonic()
        cargo = self.cfg["cargo"]
        bot = self.bot = self.make_bot(os.path.join(self.work, "bot"), self.run, cargo=cargo["path"],
                                       env=cargo["env"], secret=self.ours())

        def program() -> None:
            bot.fetch_source()
            bot.build()
            self.log(f"the outside bot is built after {time.monotonic() - t0:.0f} s")

        def weights() -> None:
            bot.fetch_weights()
            self.log(f"its weights are here and checked after {time.monotonic() - t0:.0f} s")

        self.together([program, weights])
        self.addresses = bot.start([FIRST_PORT + i for i in range(max(n for n, _ in self.cfg["arrangements"]))])
        write_json(self.dir, LOCK, {"checks": bot.checks})
        self.log(f"it is locked up and answers, {len(self.addresses)} servers, after {time.monotonic() - t0:.0f} s")
        self.say(event="step", step="outside-bot", seconds=round(time.monotonic() - t0))

    # --- 4 and 5: the matches ---
    def command(self, file: str, seating: str, seed: int, first: int, deals: int, address: str,
                threads: int) -> List[str]:
        """The second agent sits alone among five of the first."""
        theirs, ours = f"outside:{address}", self.path(self.cfg["files"][file]["file"]) + "?read=" + self.cfg["read"]
        pair = (theirs, ours) if seating == "ours-alone" else (ours, theirs)
        assert self.bot is not None
        return self.bot.beside([self.match, "--strategies", ",".join(pair), "--tables", self.cfg["cards"]["dir"],
                                "--map", "on", "--deals", deals, "--first-deal", first, "--seed", seed,
                                "--threads", threads])

    def play(self, name: str, file: str, seating: str, seed: int, first: int, deals: int, address: str,
             threads: int) -> dict:
        out = self.run(name, self.command(file, seating, seed, first, deals, address, threads),
                       limit=self.cfg["part_limit_seconds"])
        line = json.loads(out.strip().splitlines()[-1])
        R.part(line, seating, seed, first, deals)       # ValueError unless it is what was asked for
        return line

    def time_it(self, lanes: int, threads: int, seating: str) -> float:
        """Deals a second with this arrangement, in all. The deals are never read as a result."""
        s, file = self.cfg["speed"], next(iter(self.cfg["files"]))
        each = s["deals"] // lanes
        lines = self.together([lambda i=i: self.play(        # type: ignore[misc]
            f"speed-{lanes}-{i}", file, seating, s["seed"], i * each, each, self.addresses[i], threads)
            for i in range(lanes)])
        bad = [t for x in lines for t in R.trouble(x)]      # type: ignore[arg-type]
        if bad:
            raise Refused(f"the two programs don't agree on the rules: {'; '.join(bad[:3])}")
        return each * lanes / max(x["report"]["timing"]["seconds"] for x in lines)     # type: ignore[index]

    def speed(self) -> List[int]:
        """The fastest arrangement here, tried where five of theirs play: that is the slow seating."""
        slow, quick = R.SEATINGS
        tried = []
        self.time_it(*self.cfg["arrangements"][0], slow)        # not counted: it warms the files up
        for lanes, threads in self.cfg["arrangements"]:
            tried.append({"servers": lanes, "threads_each": threads,
                          "deals_per_second": round(self.time_it(lanes, threads, slow), 1)})
            self.log(f"speed with {lanes} x {threads} threads: {tried[-1]['deals_per_second']:,.0f} deals a second")
        best = max(tried, key=lambda x: x["deals_per_second"])
        kept = [best["servers"], best["threads_each"]]
        self.rates = {slow: best["deals_per_second"], quick: round(self.time_it(*kept, quick), 1)}
        old = read_json(self.dir, SPEED) or {"machines": []}
        write_json(self.dir, SPEED, {"machines": old["machines"] + [{"tried": tried, "kept": best, "rates": self.rates}]})
        self.log(self.forecast(1.0))
        return kept

    def seconds(self, ps: Sequence[dict]) -> float:
        """How long these parts take at the speeds measured."""
        return sum(self.cfg["part_deals"] / self.rates[p["seating"]] for p in ps)

    def forecast(self, slower: float) -> str:
        """How long the rest takes, file by file in the order played, against the cap. ``slower``: how
        much longer than measured the parts have taken so far."""
        money, spent = self.cfg["money"], (time.monotonic() - self.started) / 3600
        lines, hours = [], 0.0
        for file, f in self.cfg["files"].items():
            hours += slower * self.seconds([p for p in R.parts(self.cfg) if p["file"] == file and not self.done(p)]) / 3600
            cost = (spent + hours) * money["price_per_hour"] + money["before_the_job"]
            fits = "inside" if cost < money["cap"] - money["price_per_hour"] * 0.25 else "OVER"
            lines.append(f"{f['label']} done in {hours * 60:.0f} minutes (about ${cost:.2f} by then, {fits} the "
                         f"${money['cap']:.0f} cap)")
        return "the rest: " + "; ".join(lines)

    def done(self, p: dict) -> bool:
        return os.path.isfile(self.path(R.name(p)))

    def play_all(self, lanes: int, threads: int) -> List[str]:
        parts = R.parts(self.cfg)
        todo = [p for p in parts if not self.done(p)]
        failed: List[str] = []
        t0, ended = time.monotonic(), []        # type: ignore[var-annotated]

        def after(p: dict) -> None:
            with self.lock:
                ended.append(p)
                self.read()
                self.say(iterations=sum(self.done(x) for x in parts) * self.cfg["part_deals"],
                         target_iterations=len(parts) * self.cfg["part_deals"], part=R.name(p))
                if len(ended) % (2 * lanes) == 0:
                    self.log(self.forecast((time.monotonic() - t0) / self.seconds(ended)))

        def lane(i: int) -> None:
            while True:
                with self.lock:
                    if not todo:
                        return
                    p = todo.pop(0)
                name, lost = R.name(p), R.name(p).replace(PREFIX + "p-", PREFIX + "failed-")
                for attempt in (1, 2):
                    if read_json(self.dir, lost) is not None:       # an earlier start tried it twice
                        failed.append(name)
                        break
                    try:
                        line = self.play(name[:-len(".json")], p["file"], p["seating"], p["seed"], p["first"],
                                         self.cfg["part_deals"], self.addresses[i], threads)
                        write_json(self.dir, name, line)
                        break
                    except (Failed, ValueError) as e:
                        self.log(f"{name}: attempt {attempt}: {e}")
                        if self.bot is None or not self.bot.alive():
                            raise Failed("a server of the outside bot has ended") from e
                        if attempt == 2:
                            failed.append(name)
                            write_json(self.dir, lost, {"why": str(e)})
                after(p)

        self.together([lambda i=i: lane(i) for i in range(lanes)])      # type: ignore[misc]
        return failed

    # --- 6: the reading ---
    def read(self) -> str:
        got = R.reading(self.cfg, R.load(self.dir, self.cfg))
        write_json(self.dir, PREFIX + "reading.json", got)
        text = R.text(got)
        tmp = self.path(".reading.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        os.replace(tmp, self.path(PREFIX + "reading.txt"))
        return text

    def steps(self) -> None:
        self.check_job()
        if not all(self.done(p) for p in R.parts(self.cfg)):
            self.sources()
            self.start_bot()
            failed = self.play_all(*self.speed())
            if failed:
                raise Refused(f"failed twice: {', '.join(failed)}")
        self.log("the reading\n" + self.read())

    def go(self) -> int:
        os.makedirs(self.work, exist_ok=True)
        try:
            self.steps()
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            if not str(e).startswith("refused before"):
                write_json(self.dir, REFUSED, {"why": str(e)})
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        finally:
            if self.bot is not None:
                self.bot.stop()
        self.say(event="done")
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.outside_bot.job", description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="accepted; the job goes on from D")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    match = os.environ.get("PSCLOUD_ENGINE_BIN")
    if not match:
        print("PSCLOUD_ENGINE_BIN is not set: our program outside-match", file=sys.stderr)
        return 2
    job = Job(json.loads(text), a.checkpoint_dir, text=text, match=match, config_path=os.path.abspath(a.config))
    signal.signal(signal.SIGTERM, job.on_signal)
    signal.signal(signal.SIGINT, job.on_signal)
    return job.go()


if __name__ == "__main__":
    sys.exit(main())
