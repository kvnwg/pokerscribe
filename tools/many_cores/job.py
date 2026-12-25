"""The trainer's speed on many cores, today's way and the new one, as a tools/cloud job
(``docs/research/runs/many_cores/PLAN.md``)::

    python3 -m tools.many_cores.job --config F --checkpoint-dir D [--resume]

It trains nothing for use. One program (``blueprint speeds``) builds the game once and trains it for
seconds at a time, in the ways and on the threads that the config's plan lists. The job

1. checks the code and the card tables against the config's digests (exit 2 if one differs);
2. asks the system for ``perf``, two minutes at most, and goes on without it if that fails;
3. runs the plan. Every start and leg gives a line, kept in ``many-cores-speeds.jsonl``. If the
   program dies, the start it was in is given up and the others go on. A machine after the first
   does only the starts that aren't done;
4. records what the processors do during the legs named in ``profile``, and makes a small table of
   each at the end, ``many-cores-perf-<start>-<leg>.txt``;
5. reads the lines by the rules in ``read`` and writes ``many-cores-summary.json``.

Exits 0 at the end, 75 on SIGTERM, 2 on a refusal. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from typing import Dict, List, Optional, Sequence

from tools.s1b_b.job import EXIT_STOPPED, Refused, read_json, sha256_of, tree_digest, write_json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORMAT, PREFIX = "many-cores/1", "many-cores-"
LINES, SUMMARY, JOB = PREFIX + "speeds.jsonl", PREFIX + "summary.json", PREFIX + "job.json"
PYTHON_FILES = ("tools/many_cores/job.py", "tools/s1b_b/job.py")
EXIT_REFUSED = 2
QUIET = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
FRESH = ("fresh_today", "fresh_new", "fresh_written")


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def need(ok: bool, what: str) -> None:
    if not ok:
        raise Refused(f"the config: {what}")


def check_config(cfg: dict) -> None:
    need(cfg.get("format") == FORMAT, f"format {FORMAT}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None and isinstance(cfg.get("sources"), dict),
         "no build or sources: LAUNCH.md's settings step fills them in")
    need(set(PYTHON_FILES) <= set(cfg["sources"]["python"]), "the Python files' sha256s")
    starts = cfg["plan"]["starts"]
    names = [s["name"] for s in starts]
    need(len(set(names)) == len(names), "every start has a name of its own")
    legs = {(s["name"], x["name"]) for s in starts for x in s["legs"]}
    need(len(legs) == sum(len(s["legs"]) for s in starts), "every leg has a name of its own in its start")
    named = [tuple(x) for x in cfg["profile"]["legs"]]
    read = cfg["read"]
    named += [tuple(x) for k in ("new", "today", "merge", *FRESH) for x in read[k]]
    need(set(named) <= legs, "profile and read name legs of the plan")
    need(read["updates"] in names, "read names the start that counts the updates")
    need(0 < read["ask"] < read["train"], "two marks")
    need(cfg["limit_minutes"] > 0, "a time limit")


def read_lines(path: str) -> List[dict]:
    """Whole lines only: a stop can cut the last one."""
    try:
        with open(path, encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.endswith("}\n")]
    except OSError:
        return []


def ended(plan: dict, lines: Sequence[dict]) -> List[str]:
    """The starts with a line for every leg, and for the updates if they are counted."""
    legs = {(x["start"], x["leg"]) for x in lines if x.get("event") == "speed"}
    counted = {x["start"] for x in lines if x.get("event") == "updates"}
    return [s["name"] for s in plan["starts"] if all((s["name"], x["name"]) in legs for x in s["legs"])
            and (not s.get("count_updates") or s["name"] in counted)]


def reading(cfg: dict, lines: Sequence[dict]) -> dict:
    """PLAN.md's rules, fixed beforehand. The speed read is the best leg of ``new``. The training gets the
    fewest threads within 3% of it, the fewest rounds between two merges within 3% of the best of
    ``merge``, and written-first memory if a fresh start is 3% faster with it."""
    speed = {(x["start"], x["leg"]): x for x in lines if x.get("event") == "speed"}
    r = cfg["read"]

    def best(names) -> Optional[dict]:
        got = [speed[tuple(n)] for n in names if tuple(n) in speed]
        return max(got, key=lambda x: x["rounds_per_second"]) if got else None

    def rate(names) -> Optional[float]:
        x = best(names)
        return x and x["rounds_per_second"]

    counts = [x for x in lines if x.get("event") == "updates" and x["start"] == r["updates"]]
    lost = counts[-1]["lost"] if counts else None
    # The regrets are whole numbers. A strategy adds up to 1 only as nearly as 32-bit numbers can.
    nothing_lost = lost is not None and lost["regrets"] == 0 and abs(lost["strategies"]) <= 0.5 + 1e-7 * counts[-1]["added"]["strategies"]
    top, fresh = best(r["new"]), {k: rate(r[k]) for k in FRESH}
    if top is None or lost is None:
        verdict, why = "unfinished", "the legs or the count that decide are missing"
    elif not nothing_lost:
        verdict, why = "stop", "an update was lost"
    elif top["rounds_per_second"] < r["ask"]:
        verdict, why = "stop", f"under {r['ask']:,} rounds a second"
    elif top["rounds_per_second"] < r["train"]:
        verdict, why = "ask", f"between {r['ask']:,} and {r['train']:,} rounds a second: the training's sums first, then the owner"
    else:
        verdict, why = "train", f"{r['train']:,} rounds a second or more: the training as planned"

    def fewest(names, what: str) -> Optional[int]:
        """Of the legs within 3% of the best."""
        legs = [speed[tuple(n)] for n in names if tuple(n) in speed]
        return min((x[what] for x in legs if x["rounds_per_second"] >= 0.97 * rate(names)), default=None)

    written = None
    if fresh["fresh_new"] and fresh["fresh_written"]:
        written = fresh["fresh_written"] >= 1.03 * fresh["fresh_new"]
    return {"verdict": verdict, "why": why, "rounds_per_second": top and top["rounds_per_second"], "threads": fewest(r["new"], "threads"),
            # Half a comparison is none.
            "merge_every": fewest(r["merge"], "merge_every") if all(tuple(n) in speed for n in r["merge"]) else None,
            "written_first": written, "lost": lost, "warm": {"new": rate(r["new"]), "today": rate(r["today"])}, "fresh": fresh}


def readable(row: str) -> str:
    """A row of perf's table with Rust's names in plain words: ``_RNvMs2_NtCsl4qTAj3Yvwa_3cfr5storeNtB5_7Regrets8matching``
    is ``cfr::store::Regrets::matching``. Not every perf knows how."""
    def name(m) -> str:
        text, i, words = m.group(0), 2, []
        while i < len(text):
            mark = re.compile(r"[sB][0-9A-Za-z]*_").match(text, i)      # a number that tells two names apart, or a pointer back
            size = re.compile(r"\d+").match(text, i)
            if size:
                i = size.end() + (text[size.end():size.end() + 1] == "_")
                words.append(text[i:i + int(size.group(0))])
                i += int(size.group(0))
            else:
                i = mark.end() if mark else i + 1
        return "::".join(words) if words else text
    return re.sub(r"\s+-\s+-$", "", re.sub(r"_R\w+", name, row.rstrip())).rstrip()[:200]


class Job:
    def __init__(self, cfg: dict, folder: str, engine: str, perf: Optional[str] = None):
        self.cfg, self.dir, self.engine = cfg, os.path.abspath(folder), engine
        self.perf = perf                    # tests give their own, and nothing is installed
        self.stop = threading.Event()
        self.child: Optional[subprocess.Popen] = None
        self.ends = time.monotonic() + 60 * cfg["limit_minutes"]
        self.notes: List[str] = []
        self.records: List[threading.Thread] = []

    def path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def note(self, text: str) -> None:
        self.notes.append(text)
        print(f"many-cores: {text}", file=sys.stderr, flush=True)

    # --- 1: what runs here is what was planned ---
    def check(self) -> None:
        check_config(self.cfg)
        src, bad = self.cfg["sources"], []
        if tree_digest(src["engine"]["path"])["digest"] != src["engine"]["digest"]:
            bad.append("the engine's source")
        bad += [rel for rel, want in src["python"].items() if sha256_of(os.path.join(ROOT, rel)) != want]
        tables = self.cfg["tables"]
        for name, want in tables["files"].items():
            full = os.path.join(tables["dir"], name)
            if not os.path.isfile(full) or os.path.getsize(full) != want["bytes"] or sha256_of(full) != want["sha256"]:
                bad.append(f"the card table {name}")
        if bad:
            raise Refused(f"not what was planned: {', '.join(bad)}")

    # --- 2 and 4: what the processors do ---
    def find_perf(self) -> None:
        """perf if it is there, else from the system's packages."""
        if self.perf is None and shutil.which("perf") is None and self.cfg["profile"]["install"]:
            env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
            for cmd in (["apt-get", "update", "-q"], ["apt-get", "install", "-y", "-q", "--no-install-recommends", "linux-perf"]):
                try:
                    subprocess.run(cmd, env=env, **QUIET, timeout=60, check=True)
                except (OSError, subprocess.SubprocessError) as e:
                    self.note(f"no perf: {e}")
                    return
        self.perf = self.perf or shutil.which("perf")

    def data(self, start: str, leg: str) -> str:
        return self.path(f".perf-{start}-{leg}.data")

    def record(self, start: str, leg: str) -> None:
        """Every processor for a few seconds in the middle of a leg."""
        p = self.cfg["profile"]
        if self.stop.wait(p["after_seconds"]):
            return
        cmd = [self.perf, "record", "-a", "-F", "199", "-o", self.data(start, leg), "--", "sleep", str(p["seconds"])]
        try:
            subprocess.run(cmd, **QUIET, timeout=60, check=True)
        except (OSError, subprocess.SubprocessError) as e:
            self.note(f"no profile of {start}, {leg}: {e}")

    def tables(self) -> None:
        """The functions the processors were in, for each record. Not while the plan runs: it takes a core."""
        for start, leg in self.cfg["profile"]["legs"]:
            data = self.data(start, leg)
            if not os.path.exists(data):
                continue
            cmd = [self.perf, "report", "-i", data, "--stdio", "--no-children", "--percent-limit", "0.3", "--sort", "dso,symbol"]
            try:
                text = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                      timeout=60, check=True).stdout.decode("utf-8", "replace")
            except (OSError, subprocess.SubprocessError) as e:
                self.note(f"no table of {start}, {leg}: {e}")
                continue
            rows = [readable(x) for x in text.splitlines() if x.strip() and not x.startswith("#")]
            with open(self.path(f"{PREFIX}perf-{start}-{leg}.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(rows[:40]) + "\n")
            os.remove(data)

    # --- 3: the plan ---
    def run_plan(self) -> None:
        plan, given_up = self.cfg["plan"], []
        while True:
            done = ended(plan, read_lines(self.path(LINES)))
            left = [s for s in plan["starts"] if s["name"] not in done + given_up]
            if not left or self.stop.is_set():
                return
            write_json(self.dir, PREFIX + "plan.json", {**plan, "starts": left})
            rc = self.program()
            self.summarize()
            if self.stop.is_set():
                return
            if rc is None:
                self.note(f"the time limit of {self.cfg['limit_minutes']} minutes: the rest of the plan isn't run")
                return
            done = ended(plan, read_lines(self.path(LINES)))
            first = next((s["name"] for s in left if s["name"] not in done), None)
            if first is not None:
                self.note(f"the program ended with status {rc} in the start {first}: given up")
                given_up.append(first)

    def program(self) -> Optional[int]:
        """Runs the plan's file. Its exit status, or None if the time was up."""
        watched = [tuple(x) for x in self.cfg["profile"]["legs"]]
        with open(self.path(PREFIX + "program.err"), "ab") as err, open(self.path(LINES), "a", encoding="utf-8") as out:
            self.child = subprocess.Popen([self.engine, "speeds", "--plan", self.path(PREFIX + "plan.json")], cwd=self.dir,
                                          stdout=subprocess.PIPE, stderr=err, stdin=subprocess.DEVNULL)
            timer = threading.Timer(max(1.0, self.ends - time.monotonic()), self.child.kill)
            timer.start()
            if self.stop.is_set():
                self.child.kill()
            for raw in self.child.stdout:
                text = raw.decode("utf-8", "replace").strip()
                if not text.startswith("{") or not text.endswith("}"):
                    continue
                out.write(text + "\n")
                out.flush()
                print(text, flush=True)
                x = json.loads(text)
                if self.perf and x.get("event") == "leg" and (x["start"], x["leg"]) in watched:
                    th = threading.Thread(target=self.record, args=(x["start"], x["leg"]), daemon=True)
                    th.start()
                    self.records.append(th)
            rc = self.child.wait()
            timer.cancel()
        return None if time.monotonic() >= self.ends else rc

    # --- 5 ---
    def summarize(self, complete: bool = False) -> None:
        lines = read_lines(self.path(LINES))
        write_json(self.dir, SUMMARY, {
            "format": FORMAT, "build": self.cfg["build"], "complete": complete, "outcome": reading(self.cfg, lines),
            "ended": ended(self.cfg["plan"], lines), "notes": self.notes,
            "machine": {"cores": os.cpu_count(), "system": " ".join(os.uname()[i] for i in (0, 2, 4)),
                        "huge_pages": self.huge_pages()},
            "lines": [x for x in lines if x.get("event") != "leg"]})

    @staticmethod
    def huge_pages() -> dict:
        out, top = {}, "/sys/kernel/mm/transparent_hugepage/"
        for name in ("enabled", "defrag"):
            try:
                with open(top + name) as f:
                    out[name] = f.read().strip()
            except OSError:
                out[name] = None
        return out

    def on_signal(self, *_args) -> None:
        self.stop.set()
        if self.child is not None and self.child.poll() is None:
            self.child.kill()

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        try:
            self.check()
        except Refused as e:
            self.note(f"refused: {e}")
            return EXIT_REFUSED
        saved = read_json(self.dir, JOB)
        if saved is not None and saved != self.cfg:
            self.note("refused: this run was started with another config")
            return EXIT_REFUSED
        write_json(self.dir, JOB, self.cfg)
        self.find_perf()
        self.run_plan()
        for th in self.records:
            th.join(timeout=60)
        self.tables()       # also on a stop: the next machine doesn't have the records
        self.summarize(complete=not self.stop.is_set())
        return EXIT_STOPPED if self.stop.is_set() else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.many_cores.job", description=__doc__.split("::")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="tools/cloud's; the job goes on from what the folder holds either way")
    p.add_argument("--engine", default=None, help="the blueprint program (default: PSCLOUD_ENGINE_BIN)")
    p.add_argument("--perf", default=None, help=argparse.SUPPRESS)        # tests
    a = p.parse_args(argv)
    engine = a.engine or os.environ.get("PSCLOUD_ENGINE_BIN") or ""
    if not os.access(engine, os.X_OK):
        raise SystemExit("the blueprint program: --engine or PSCLOUD_ENGINE_BIN")
    with open(a.config, encoding="utf-8") as f:
        job = Job(json.load(f), a.checkpoint_dir, os.path.abspath(engine), a.perf)
    signal.signal(signal.SIGTERM, job.on_signal)
    return job.run()


if __name__ == "__main__":
    sys.exit(main())
