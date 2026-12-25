"""One rented machine with a short list of steps (docs/research/runs/exam/after/PLAN.md), run by tools/cloud or by hand::

    python3 -m tools.exam.steps --config F --checkpoint-dir D [--resume]

A step has a switch, its own commands and its own result files. It plays and measures; its reader decides nothing here.

- **No step stops the next one.** One that is switched off, fails, or has no time left gets a line that says so
  (``after-STEP.json``), and the next one starts.
- **A step starts only if its time still fits under the cap.** tools/cloud says when the cap would stop the machine
  (``PSCLOUD_STOP_AT``). A step is ended at its own limit, so that a hung one doesn't eat the others' time.
- **Every result file goes to storage as soon as it is whole.** A step's commands write into its folder ``{out}``. What is
  finished there is copied to D as ``after-STEP--FILE``, and a new machine puts it back, so a command that skips what is there
  goes on where the last machine stopped. A file that isn't finished has the ending ``.part``.
- **A known reading comes first,** where a step has one: rows that were played before on another machine. If they don't come
  out the same to the last digit, that step has failed before it played anything, because it couldn't be compared with that
  machine. The other steps don't lean on it, so they go on. A reading may allow a few sessions to differ (``differ``): only where
  everything is compared inside the job, and the result names them.
- **Sealed seeds are refused,** wherever they stand in the config, and so is LBR6-wide-H.

For a plain script from the repo (docs/research/runs/lab_machine/) there is a little more, and nobody else needs it:

- ``stops``: true, if nothing after this step makes sense without it. If it doesn't come to its end, the later steps are left out and the job is over.
- ``each machine``: true for a step whose work isn't kept, such as a build. A new machine plays it again, if a later step still has to play.
- ``shares``: the name of one folder ``{out}`` for all steps that say the same name. ``only``: which of its files are kept, as patterns of paths (``rows/*``, and ``!*.log`` for never).
- ``repo`` in the config: ``dir`` and ``files``, scripts of the launched commit at their places in the repo. ``{repo}`` is a folder with them and with ``engine``, laid out as the repo is. Then
  cargo and this Python are on the PATH, too.

A step in the config: ``name``, ``about``, ``on`` (yes or no), ``why off``, ``expects`` (minutes, for the price), ``minutes`` (what it needs, or it doesn't
start), ``limit`` (when it is ended), ``needs`` (files), ``build`` (programs as [crate, bin or example, name]), ``gb`` (memory that must be free), ``at_once``, ``whole`` (it can't go on from
half: it starts over), ``known`` ({``name``, ``cmd``, ``rows``, and, if it has them, ``needs``: files for this reading only, ``differ``: how many sessions may come out different}), ``runs`` ({``to``: where the output goes, ``cmd``, ``env``}) and ``keep`` (a file made in ``{scratch}`` and the name it gets in
D, moved there only when every command has ended well).

In commands: ``{agent:NAME}``, ``{file:NAME}`` and ``{cards:NAME}`` (its path, its card tables), ``{program:NAME}``, ``{out}``, ``{scratch}`` (emptied after the
step), ``{kit}`` (the step's own scripts), ``{threads}``, ``{results}`` (D, for a step that builds on an earlier one's files), ``{repo}``, ``{names}`` (a folder with every file of the step
as ``NAME.bps`` and its card tables as ``NAME.cards``).

Exits: 0 done, 75 on SIGTERM, 2 on a refusal, 1 on another failure (tools/cloud starts the job again). Standard library only."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import sys
import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor
from fnmatch import fnmatchcase
from typing import Dict, List, Optional, Sequence

from tools.exam import job as J
from tools.exam import read as R
from tools.s1b_b.job import EXIT_STOPPED, Failed, Refused, Stopped, read_json, sha256_of, tree_digest, write_json

FORMAT = "steps/1"
PREFIX = "after-"
PYTHON_FILES = ("tools/exam/steps.py", *J.PYTHON_FILES)
JOB = PREFIX + "job.json"
# Nobody plays these before the owner's word: the exam's last range, and the folk's sealed people (engine/crates/folk/README.md).
SEALED = (R.RANGES["sealed"], (1317861, 1317880))
KEYS = {"name", "about", "on", "why off", "expects", "minutes", "limit", "needs", "build", "gb", "at_once", "whole", "tries", "known", "runs", "keep", "kit", "stops", "each machine", "shares", "only"}
HOLE = re.compile(r"{([a-z]+)(?::([a-z0-9_.-]+))?}")
PLAIN = ("out", "scratch", "kit", "threads", "results", "repo", "names")
SETTLED = 3.0       # seconds without a change, then a file without the ending .part is taken for whole while its step still runs
CAME = 5.0          # seconds before the cap: whatever ends a step by then was the cap, this job's clock or the supervisor's stop


def sealed(text: str) -> List[str]:
    """What of a config nobody may play: seeds in a sealed range, however they are written, and the held-out attacker."""
    numbers = {int(x.replace(",", "").replace("_", "")) for x in re.findall(r"\d[\d,_]*", text)} | {int(x) for x in re.findall(r"\d+", text)}
    return [str(n) for n in sorted(numbers) if any(a <= n <= b for a, b in SEALED)] + (["wide-h"] if "wide-h" in text.lower() else [])


def wants(s: dict, read: Sequence[str] = ()) -> List[str]:
    """The files a step needs, with those of its known readings that weren't read yet (``read``: the names of the others)."""
    return [*s.get("needs", ()), *(n for k in s.get("known", ()) if k["name"] not in read for n in k.get("needs", ()))]


def holes(s: dict) -> List[tuple]:
    text = [x for r in [*s.get("known", []), *s.get("runs", [])] for x in [*r["cmd"], *r.get("env", {}).values()]] + list(s.get("keep", {}))
    return [m for x in text for m in HOLE.findall(x)]


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    bad = sealed(json.dumps(cfg))
    need(not bad, f"{', '.join(bad)}: sealed, and nobody plays that here")
    known = {*cfg["files"], *cfg["trained"], *cfg.get("fetched", ())}
    for n, f in cfg["files"].items():
        need(J.NAME.match(n) is not None and "/" not in f["file"] and f["bytes"] > 0 and re.fullmatch("[0-9a-f]{64}", f["sha256"]) is not None and f["cards"] in cfg["cards"], f"files.{n}")
    need(all(x.get("sha256") for x in cfg["trained"].values()), "trained: only files that an earlier exam has kept")
    for n, a in cfg["agents"].items():
        need("," not in a and " " not in a and all(x.partition(".")[0] in known for x in re.findall(r"{([^}]*)}", a)), f"agents.{n}: a file nobody named")
    names = [s["name"] for s in cfg["steps"]]
    need(len(set(names)) == len(names) > 0 and all(J.NAME.match(n) and "--" not in n for n in names), "steps: each with a plain name of its own")
    for s in cfg["steps"]:
        n = f"steps.{s['name']}"
        need(set(s) <= KEYS, f"{n}: {', '.join(sorted(set(s) - KEYS))} isn't known")
        need(s["on"] in ("yes", "no") and (s["on"] == "yes" or bool(s.get("why off"))), f"{n}: on is yes, or no with a why off")
        if s["on"] == "no":
            continue
        need(bool(s["runs"]) and 0 < s["minutes"] <= s["limit"], f"{n}: commands, the minutes it needs, and a limit that isn't under them")
        need(set(wants(s)) <= known, f"{n}: a file nobody named")
        need(all(len(b) == 3 and b[1] in ("bin", "example") for b in s.get("build", ())), f"{n}: build is [crate, bin or example, name]")
        for kind, what in holes(s):
            where = {"agent": cfg["agents"], "file": wants(s), "cards": wants(s), "program": [b[2] for b in s.get("build", ())]}
            need(what in where[kind] if kind in where else kind in PLAIN and not what, f"{n}: {{{kind}{':' + what if what else ''}}} isn't there")
            if kind == "agent":
                need(all(x.partition(".")[0] in wants(s) for x in re.findall(r"{([^}]*)}", cfg["agents"][what])), f"{n}: {what} plays a file that the step doesn't need")
        to = [r["to"] for r in s["runs"] if r.get("to")]
        need(len(set(to)) == len(to) and all(re.fullmatch(r"[A-Za-z0-9_.-]+", t) and "--" not in t and not t.endswith(".part") for t in to), f"{n}: a file of its own for each output")
        need(all(set(r) <= {"to", "cmd", "env"} and r["cmd"] and all(isinstance(x, str) for x in r["cmd"]) for r in s["runs"]), f"{n}: runs have to, cmd and env, in words")
        need(all(set(k) <= {"name", "cmd", "rows", "needs", "differ"} and k["rows"] and J.NAME.match(k["name"]) and 0 <= k.get("differ", 0) < len(k["rows"]) for k in s.get("known", ())), f"{n}: a known reading has a name and rows")
        need(("repo", "") not in holes(s) or "repo" in cfg, f"{n}: {{repo}} without scripts in the config")
        need("shares" not in s or (J.NAME.match(s["shares"]) is not None and "--" not in s["shares"] and s["shares"] not in names and not s.get("whole")), f"{n}: shares is a plain name that no step has, and never with whole")
        need(all(k.startswith("{scratch}/") and "/" not in v for k, v in s.get("keep", {}).items()), f"{n}: keep moves a file out of {{scratch}}")


class Steps(J.Job):
    """The exam's job lends the plumbing: commands, stops, files and agents by name, the outside bot's download."""

    def __init__(self, cfg: dict, folder: str, *, stop_at: Optional[float] = None, **more):
        super().__init__(cfg, folder, **more)
        self.stop_at = float(stop_at) if stop_at else float("inf")
        self.checked: Dict[str, Optional[str]] = {}
        self.guest: Optional[Future] = None
        self.copied: Dict[str, tuple] = {}
        self.copying = threading.Lock()
        self.back: set = set()

    def log(self, text: str) -> None:
        print(f"steps: {text}", file=self.err, flush=True)

    # --- the start ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "name": self.cfg["name"], "fingerprint": self.fingerprint,
                                       "machine": {"cores": os.cpu_count(), "processor": os.uname().machine}})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused("this run was started with another config")
        cfg = self.cfg
        bad = [] if self.given or tree_digest(cfg["engine"]["path"])["digest"] == cfg["engine"]["digest"] else ["the engine source"]
        bad += [rel for rel, sha in cfg["python"].items() if sha256_of(os.path.join(J.ROOT, rel)) != sha]
        if (repo := cfg.get("repo")) and not bad:
            bad = [f for f, sha in repo["files"].items() if not os.path.isfile(at := os.path.join(repo["dir"], f)) or sha256_of(at) != sha]
        if bad:
            raise Refused(f"{', '.join(bad)}: not the launch commit's")
        if repo:
            self.lay_out(repo)

    def lay_out(self, repo: dict) -> None:
        """The scripts and the engine as they lie in the repo, in a folder where a script may build."""
        at = os.path.join(self.work, "repo")
        shutil.rmtree(at, ignore_errors=True)       # a link to the engine is only taken away, not followed
        for f in repo["files"]:
            os.makedirs(os.path.dirname(os.path.join(at, f)), exist_ok=True)
            shutil.copy(os.path.join(repo["dir"], f), os.path.join(at, f))
        os.symlink(self.engine(), os.path.join(at, "engine"))

    def engine(self) -> str:
        """The engine's source, copied to where it may be built."""
        eng = os.path.join(self.work, "engine")
        if not os.path.isfile(os.path.join(eng, "Cargo.lock")):
            shutil.copytree(self.cfg["engine"]["path"], eng, ignore=J.SKIP, dirs_exist_ok=True)
        return eng

    def around(self) -> Dict[str, str]:
        """What a script of the repo finds around it that a rented machine's service doesn't give: cargo, this Python with its packages, a home."""
        if "repo" not in self.cfg:
            return {}
        cargo = self.cfg["cargo"]
        return {**cargo["env"], "HOME": self.work, "PATH": os.pathsep.join([os.path.dirname(sys.executable), os.path.dirname(cargo["path"]), os.environ.get("PATH", os.defpath)])}

    def on(self) -> List[dict]:
        return [s for s in self.cfg["steps"] if s["on"] == "yes"]

    def record(self, s: dict) -> dict:
        return read_json(self.dir, f"{PREFIX}{s['name']}.json") or {"tries": 0}

    def write(self, s: dict, **what) -> None:
        write_json(self.dir, f"{PREFIX}{s['name']}.json", what)

    def wants(self, s: dict) -> List[str]:
        """What it needs from here on: a machine that took over needn't fetch the outside bot's file again for a reading that was made."""
        return wants(s, [k["name"] for k in s.get("known", ()) if read_json(self.dir, f"{PREFIX}{s['name']}-known-{k['name']}.json")])

    def left(self) -> float:
        return self.stop_at - time.time()

    # --- what a step needs ---
    def file(self, name: str) -> None:
        """A file is the planned one, or ``Failed``. Asked once for each."""
        if name not in self.checked:
            f, at = self.cfg["files"].get(name) or {**self.cfg["trained"][name], "cards": None}, self.where(name)["path"]
            wrong = "it isn't there" if not os.path.isfile(at) else "it has another size" if os.path.getsize(at) != f.get("bytes", os.path.getsize(at)) else (
                "its checksum is another one" if sha256_of(at) != f["sha256"] else None)
            if not wrong and f["cards"]:
                cards = self.cfg["cards"][f["cards"]]
                wrong = next((f"{c} is another card table" for c, sha in cards["files"].items() if sha256_of(os.path.join(cards["dir"], c)) != sha), None)
            self.checked[name] = wrong
        if self.checked[name]:
            raise Failed(f"{name}: {self.checked[name]}")

    def cards(self, name: str, limit: float) -> None:
        """The card tables of a small file from an earlier exam, made here as there."""
        x, at = self.cfg["trained"][name], self.where(name)["cards"]
        if not os.path.isfile(os.path.join(at, "done")):
            shutil.rmtree(at, ignore_errors=True)
            self.run_one(f"{name}-cards", [self.bins["abstraction-build"], "build", "--out", at, "--buckets", x["groups"], "--seed", x["cards_seed"], "--threads", self.threads], limit=limit)
            if {c: sha256_of(os.path.join(at, c)) for c in J.ABS} != x["cards"]:
                raise Failed(f"{name}'s card tables came out different on this machine")
            open(os.path.join(at, "done"), "w").close()

    def early(self) -> None:
        """The outside bot's file is long on its way, so it starts beside everything else if a step that still has to play needs it."""
        if any("b" in self.wants(s) and self.record(s).get("state") not in ("done", "failed") for s in self.on()) and self.cfg.get("fetched"):
            self.guest = ThreadPoolExecutor(1).submit(self.fetch)

    def programs(self, s: dict, limit: float) -> None:
        todo = [b for b in [*s.get("build", ()), *([["abstraction", "bin", "abstraction-build"]] if set(self.wants(s)) & set(self.cfg["trained"]) else [])] if b[2] not in self.bins]
        if self.given:
            return self.bins.update({b[2]: os.path.join(os.path.dirname(self.bins["exam"]), b[2]) for b in todo})
        if not todo:
            return
        eng = self.engine()
        self.run_one(f"{s['name']}-build", [self.cfg["cargo"]["path"], "build", "--release", "--locked", *(x for crate, kind, name in todo for x in ("-p", crate, "--" + kind, name))],
                     cwd=eng, env=dict(self.cfg["cargo"]["env"]), limit=limit)
        self.bins.update({name: os.path.join(eng, "target", "release", *(["examples"] if kind == "example" else []), name) for _, kind, name in todo})

    def fill(self, s: dict, text: str) -> str:
        def one(m) -> str:
            kind, what = m[1], m[2]
            return {"agent": lambda: self.agent(what), "file": lambda: self.where(what)["path"], "cards": lambda: self.where(what)["cards"], "program": lambda: self.bins[what],
                    "out": lambda: self.place(s, "out"), "scratch": lambda: self.place(s, "scratch"), "kit": lambda: s["kit"]["dir"], "results": lambda: self.dir,
                    "repo": lambda: os.path.join(self.work, "repo"), "names": lambda: os.path.join(self.work, "names"), "threads": lambda: str(self.threads)}[kind]()
        return HOLE.sub(one, text)

    def place(self, s: dict, what: str) -> str:
        return os.path.join(self.work, "steps", s.get("shares", s["name"]) if what == "out" else s["name"], what)

    def name_them(self, needs: Sequence[str]) -> None:
        """``{names}``: the files under their plain names, for a script that knows no other."""
        at = os.path.join(self.work, "names")
        os.makedirs(at, exist_ok=True)
        for n in needs:
            if n not in self.cfg.get("fetched", ()):
                for link, to in ((n + ".bps", self.where(n)["path"]), (n + ".cards", self.where(n)["cards"])):
                    if not os.path.islink(p := os.path.join(at, link)):
                        os.symlink(to, p)

    # --- its results, kept as they come ---
    def head(self, s: dict) -> str:
        return f"{PREFIX}{s.get('shares', s['name'])}--"

    def kept(self, s: dict, rel: str) -> bool:
        """Whether a file of the step's folder is one that is kept: all are, unless the step names some."""
        only = s.get("only")
        return not only or rel in [r.get("to") for r in s["runs"]] or (
            any(fnmatchcase(rel, x) for x in only if x[0] != "!") and not any(fnmatchcase(rel, x[1:]) for x in only if x[0] == "!"))

    def results(self, s: dict) -> Dict[str, str]:
        """The whole files in the step's folder, by the name each has in D."""
        top, out = self.place(s, "out"), {}
        for at, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d != "target"]        # what cargo makes is never a result
            for f in files:
                p = os.path.join(at, f)
                if not f.endswith(".part") and not f.startswith(".") and self.kept(s, rel := os.path.relpath(p, top)):
                    out[self.head(s) + rel.replace(os.sep, "--")] = p
        return out

    def copy(self, s: dict, *, all_: bool) -> None:
        with self.copying:
            for name, p in self.results(s).items():
                st = os.stat(p)
                if self.copied.get(name) != (st.st_size, st.st_mtime_ns) and (all_ or time.time() - st.st_mtime > SETTLED):
                    tmp = self.path(f".{name}.tmp")
                    shutil.copyfile(p, tmp)
                    os.replace(tmp, self.path(name))
                    self.copied[name] = (st.st_size, st.st_mtime_ns)

    def put_back(self, s: dict) -> None:
        head = self.head(s)
        if "shares" in s and head in self.back:     # once is enough, and a script may have taken a file away on purpose since
            return
        self.back.add(head)
        for name in sorted(os.listdir(self.dir)):
            if name.startswith(head):
                p = os.path.join(self.place(s, "out"), *name[len(head):].split("--"))
                if not os.path.exists(p):
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    shutil.copyfile(self.path(name), p + ".part")
                    os.replace(p + ".part", p)

    # --- a step ---
    def same(self, s: dict, k: dict, limit: float) -> None:
        """A known reading, or the end of this step."""
        name = f"{PREFIX}{s['name']}-known-{k['name']}.json"
        got = read_json(self.dir, name)
        if got is None:
            text = self.run_one(f"{s['name']}-known-{k['name']}", [self.fill(s, x) for x in k["cmd"]], limit=limit)
            rows = [x["bb_per_100"] for x in map(json.loads, text.strip().splitlines()) if "session" in x]
            other = [i for i, (now, then) in enumerate(zip(rows, k["rows"])) if now != then]
            got = {"same": len(rows) == len(k["rows"]) and len(other) <= k.get("differ", 0), "different": other, "rows": rows}
            write_json(self.dir, name, got)
        if not got["same"]:
            raise Failed(f"the known reading {k['name']} didn't repeat, so nothing played here can be set beside what was played there")
        other = got.get("different")
        self.log(f"{s['name']}: the known reading {k['name']} " + (f"came out different in {len(other)} of {len(k['rows'])} sessions (rows {', '.join(map(str, other))}), and {k['differ']} may" if other else
                                                                f"is the same to the last digit, {len(k['rows'])} sessions"))

    def play(self, s: dict, until: float) -> None:
        def limit() -> float:
            return max(1.0, until - time.time())

        needs = self.wants(s)
        for name in needs:
            if name in self.cfg.get("fetched", ()):
                self.guest = self.guest or ThreadPoolExecutor(1).submit(self.fetch)
            else:
                self.file(name)
        if s.get("kit"):
            bad = [f for f, sha in s["kit"]["files"].items() if sha256_of(os.path.join(s["kit"]["dir"], f)) != sha]
            if bad:
                raise Failed(f"{', '.join(bad)}: not the launch commit's")
        self.programs(s, limit())
        for name in set(needs) & set(self.cfg["trained"]):
            self.cards(name, limit())
        if self.guest is not None and set(needs) & set(self.cfg.get("fetched", ())):
            self.guest.result(timeout=limit())
        self.name_them(needs)
        if s.get("gb") and (free := J.free_memory() / 1e9) < s["gb"]:
            raise Failed(f"it needs {s['gb']:g} GB of memory and {free:.0f} are free")
        for k in s.get("known", ()):
            self.same(s, k, limit())
        out = self.place(s, "out")
        todo = {str(i): r for i, r in enumerate(s["runs"]) if not (r.get("to") and os.path.exists(os.path.join(out, r["to"])))}
        for some in J.batches(todo, s.get("at_once", 1)):
            if len({json.dumps(r.get("env")) for r in some.values()}) > 1:
                raise Failed("commands side by side have one env")
            env = {**self.around(), **{k: self.fill(s, v) for k, v in (next(iter(some.values())).get("env") or {}).items()}}
            got = self.run_all({f"{s['name']}-{i}": [self.fill(s, x) for x in r["cmd"]] for i, r in some.items()}, env=env, cwd=out, limit=limit())
            for i, r in some.items():
                if r.get("to"):
                    p = os.path.join(out, r["to"])
                    with open(p + ".part", "w", encoding="utf-8") as f:
                        f.write(got[f"{s['name']}-{i}"])
                    os.replace(p + ".part", p)
            self.copy(s, all_=True)
        for made, name in s.get("keep", {}).items():
            os.replace(self.fill(s, made), self.path(PREFIX + name))

    def take(self, s: dict) -> None:
        had = self.record(s)
        if s["on"] == "no":
            return self.write(s, state="off", why=s["why off"], tries=0)
        here = self.place(s, "played-here")
        if had.get("state") == "done" and s.get("each machine") and not os.path.exists(here) and self.later(s):
            had = {"tries": 0}
        if had.get("state") in ("done", "failed"):
            return None
        why, left = None, self.left()
        if had["tries"] >= s.get("tries", 2):
            return self.write(s, state="failed", why=f"it was started {had['tries']} times and never came to its end", tries=had["tries"])
        if left < 60 * s["minutes"]:
            why = f"{max(0.0, left) / 60:.0f} minutes are left under the cap, and it needs {s['minutes']}"
            self.log(f"{s['name']}: not started, {why}")
            return self.write(s, state="no time", why=why, tries=had["tries"])
        self.log(f"{s['name']}: starts, with " + (f"{left / 60:.0f} minutes left under the cap" if left < float("inf") else "no cap named"))
        # Counted before it starts: if the memory runs out, the machine ends the whole job and starts it again.
        self.write(s, state="started", tries=had["tries"] + 1)
        if s.get("whole"):
            shutil.rmtree(self.place(s, "out"), ignore_errors=True)
            for name in os.listdir(self.dir):
                if name.startswith(f"{PREFIX}{s['name']}--"):
                    os.remove(self.path(name))
        else:
            os.makedirs(self.place(s, "out"), exist_ok=True)
            self.put_back(s)
            for r in s["runs"] if s.get("each machine") else ():        # its output came back, what it made didn't
                if r.get("to") and os.path.exists(at := os.path.join(self.place(s, "out"), r["to"])):
                    os.remove(at)
        shutil.rmtree(self.place(s, "scratch"), ignore_errors=True)
        for x in ("out", "scratch"):
            os.makedirs(self.place(s, x), exist_ok=True)
        over, t0 = threading.Event(), time.monotonic()

        def keep_copying() -> None:
            while not over.wait(SETTLED):
                try:
                    self.copy(s, all_=False)
                except OSError as e:        # a file that went away while it was looked at
                    self.log(f"{s['name']}: {e}")

        lane = threading.Thread(target=keep_copying, daemon=True)
        lane.start()
        end = {}
        try:
            self.play(s, time.time() + min(60 * s["limit"], left))
            open(here, "w").close()
            end = {"state": "done", "tries": had["tries"] + 1}
        except Stopped:
            end = {"state": "stopped", "tries": had["tries"], **({"why": "the cap came"} if self.left() <= CAME else {})}       # told to stop: that wasn't its fault
            raise
        except Refused as e:
            end = {"state": "refused", "why": str(e), "tries": had["tries"] + 1}
            raise
        except Exception as e:      # noqa: BLE001  whatever it was, the next step goes on
            end = {"state": "failed", "why": f"{type(e).__name__}: " + " ".join(str(e).split())[-600:] + (", because the cap came" if self.left() <= CAME else ""), "tries": had["tries"] + 1}
            self.log(f"{s['name']} FAILED, and " + ("the job is over" if s.get("stops") else "the next step goes on") + f": {end['why']}")
            self.last_words(s)
        finally:
            over.set()
            lane.join()
            self.copy(s, all_=True)
            shutil.rmtree(self.place(s, "scratch"), ignore_errors=True)
            if end:
                self.write(s, **end, seconds=round(time.monotonic() - t0, 1))
        return None

    def later(self, s: dict) -> bool:
        """Whether a step after this one still has to play."""
        steps = self.cfg["steps"]
        return any(self.record(x).get("state") not in ("done", "failed") for x in steps[steps.index(s) + 1:] if x["on"] == "yes")

    def last_words(self, s: dict) -> None:
        """The end of what a failed step's commands said, for the one who has to find out why."""
        logs, text = os.path.join(self.work, "logs"), ""
        for f in sorted(os.listdir(logs)) if os.path.isdir(logs) else ():
            if re.fullmatch(re.escape(s["name"]) + r"-(build|\d+)\.(out|err)", f):
                with open(os.path.join(logs, f), encoding="utf-8", errors="replace") as x:
                    text += f"--- {f}\n" + x.read()[-10000:] + "\n"
        if text:
            with open(self.path(f"{PREFIX}{s['name']}-last-words.txt"), "w", encoding="utf-8") as x:
                x.write(text)

    def run(self) -> int:
        os.makedirs(self.work, exist_ok=True)
        try:
            self.check_job()
            self.early()
            over = None
            for i, s in enumerate(self.cfg["steps"]):
                if self.stop.is_set():
                    raise Stopped()
                if over and s["on"] == "yes" and self.record(s).get("state") not in ("done", "failed"):
                    self.write(s, state="left out", why=f"nothing goes on without {over}", tries=self.record(s)["tries"])
                else:
                    self.take(s)
                if s.get("stops") and self.record(s).get("state") not in ("done", "off"):
                    over = over or s["name"]
                self.say(iterations=i + 1, target_iterations=len(self.cfg["steps"]), step=s["name"], state=self.record(s).get("state"))
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        finally:
            if self.guest is not None:
                self.given_up.set()         # a download that nobody waits for any more
        self.say(event="done", **{s["name"]: self.record(s).get("state") for s in self.cfg["steps"]})
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.exam.steps", description=(__doc__ or "").split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="accepted; the job goes on from D")
    p.add_argument("--bins", help="a folder with the programs already built; without it the job builds them")
    p.add_argument("--tick", type=float, default=0.2, help=argparse.SUPPRESS)       # tests
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = Steps(json.loads(text), a.checkpoint_dir, text=text, bins=a.bins, tick=a.tick, blueprint=None if a.bins else os.environ.get("PSCLOUD_ENGINE_BIN"),
                config_path=os.path.abspath(a.config), stop_at=os.environ.get("PSCLOUD_STOP_AT"))
    signal.signal(signal.SIGTERM, job.on_signal)
    return job.run()


if __name__ == "__main__":
    sys.exit(main())
