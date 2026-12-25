"""A rented job with its own steps, whole and small, on a free container ($0)::

    python3 docs/research/runs/exam/after/dry_run.py [--job FOLDER] --root DIR --lab FILES --big BIG.bps [--b FOLDER] [--quick]

It runs the real job (``tools/exam/steps.py``) under the real cloud supervisor. The commands, their order, the build and the reader are the launch's own. FOLDER is the job's
(``prepare.py --job``); without it the job in this folder.

What stands in for what:
- ``big-tree``: BIG.bps, a few minutes of the same trainer in the same tree (``six-mwi``, merged limps, 128 hands a deal, lean storage), with 10 card groups a street;
- every other file of ours: one of FILES, the folder of engine/crates/exam/README.md, "On a free container". The small stranger's card tables are really made, and are the real ones;
- **the outside bot's file is the real one** (28.3 GB of disk). ``--b`` takes it from a folder that an earlier run has fetched (its ``work/outside-file``), by hard links;
- the bucket: a local folder. The machine: this container;
- the sizes: ``SMALLER``. A known reading has its full size.

Machine 1 builds and plays, and is stopped as Google stops a Spot machine as soon as the first part of a step that can go on is in the bucket. Machine 2 starts with an empty disk and goes on.
``--quick`` leaves out the known readings that need the outside bot's file. As the rented machine starts the job, with Debian 12's Python, no HOME and the system's PATH:
``env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/exam/after/dry_run.py ...``
Nothing here says how strong or how fast anything is. Writes ``report.json`` in DIR and prints it."""
import argparse
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, ROOT)
_spec = importlib.util.spec_from_file_location("after_prepare", os.path.join(HERE, "prepare.py"))
prepare = importlib.util.module_from_spec(_spec)    # type: ignore[arg-type]
_spec.loader.exec_module(prepare)                   # type: ignore[union-attr]

from tools.cloud.local_test import run_config, start_supervisor, wait_for   # noqa: E402
from tools.cloud.supervisor import ARTIFACTS, STATE, LocalStore, read_json  # noqa: E402
from tools.s1b_b.job import sha256_of, tree_digest                          # noqa: E402

S, RUN = prepare.S, "after-dry"
CARGO = shutil.which("cargo") or "/root/.cargo/bin/cargo"
RUST = {"CARGO_HOME": os.path.dirname(os.path.dirname(CARGO)), "RUSTUP_HOME": os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(CARGO))), ".rustup")}     # as the machine's config names them
SEED = "1316656"        # the tuning seed of the third exam's small attackers: BR6's own stays unused
LAB = {"r4": "mid.bps", "second": "wide.bps", "stranger": "one.bps", "big-tree-409": "one.bps", "big-tree-818": "half.bps", "big-tree-1128": "two.bps"}
# By step: other numbers behind some words of its commands, other values in its environment, other text in its own scripts, the memory it asks for.
SMALLER = {
    "folk": {"cmd": {"--hands": "12"}},
    "br6": {"cmd": {"--iterations": "400000", "--linear": "13333,200000", "--seed": SEED, "--value-seed": SEED, "--value-hands": "40000"}, "gb": 9.0},
    "where": {"env": {"SEED": "1318222", "FRESH": "1318225", "CARDS": "1318222", "DEALS": "2000", "PARTS": "2", "FRESH_DEALS": "4000", "SESSIONS": "20", "FOLK_SESSIONS": "20", "ATTACK": "400"}},     # that step's practice seeds
    "longer": {"text": {"four_files.py": [("SEED = 1316680 if", "SEED = 1316656 if"), ('SESSIONS = {"strong": 240000, "lone": 240000, "weak": 120000}', 'SESSIONS = {"strong": 60, "lone": 60, "weak": 30}'),
                                          ("else 1316658", "else 1316656")]}},
}


def rows(names, **change):
    """A command with other numbers behind some of its words."""
    out = list(names)
    for k, v in change.items():
        out[out.index(k) + 1] = v
    return out


class DryRun:
    def __init__(self, a) -> None:
        self.a, self.root = a, os.path.abspath(a.root)
        self.src, self.bucket, self.run = os.path.join(self.root, "src", "engine"), os.path.join(self.root, "bucket", "runs"), os.path.join(self.root, RUN)
        self.kits, self.store = os.path.join(self.root, "kits"), LocalStore(os.path.join(self.bucket, RUN))
        self.report = {"threads": os.cpu_count(), "python": sys.version.split()[0], "job": prepare.NAME, "quick": a.quick}

    def prepare(self) -> None:
        def git(*x: str) -> bytes:
            return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, check=True).stdout
        if git("status", "--porcelain", "--", "engine", "tools").strip():
            raise SystemExit("commit first: the config's sources are HEAD's")
        self.report["commit"] = git("rev-parse", "--short", "HEAD").decode().strip()
        for d in (os.path.dirname(self.src), self.kits, self.run):
            os.makedirs(d)
        subprocess.run(["tar", "-x", "-C", os.path.dirname(self.src)], check=True, input=git("archive", "--format=tar", "HEAD", "engine"))
        self.engine = os.path.join(self.root, "engine-bin")         # as the machine's startup builds it
        subprocess.run([CARGO, "build", "--release", "--locked", "--bin", "blueprint", "-p", "blueprint"], cwd=self.src, env={**os.environ, **RUST}, check=True)
        shutil.copy(os.path.join(self.src, "target", "release", "blueprint"), self.engine)
        shutil.rmtree(os.path.join(self.src, "target"))

    def config(self) -> str:
        steps = prepare.load("steps.json")["steps"]
        if self.a.quick:
            for s in steps:
                if s.get("known"):
                    s["known"] = [k for k in s["known"] if not k.get("needs")]
        prepare.recorded = lambda name, x, ours: {"file": x["file"], "bytes": 1, "sha256": "0" * 64}        # the training's record is on the Mac
        cfg = prepare.config(steps)
        for x in prepare.reuse(cfg):
            run, file = x.split(":")
            name = next((n for n, f in cfg["files"].items() if f["file"] == file), None) or next(n for n in cfg["trained"] if file == f"exam-{n}.bps")
            lab, at = self.a.big if name == "big-tree" else os.path.join(self.a.lab, LAB[name]), os.path.join(self.bucket, run, "artifacts")
            os.makedirs(at, exist_ok=True)
            shutil.copy(lab, os.path.join(at, file))
            (cfg["files"].get(name) or cfg["trained"][name]).update({"sha256": sha256_of(lab), **({"bytes": os.path.getsize(lab)} if name in cfg["files"] else {})})
        k10 = os.path.join(self.a.lab, "k10")
        cfg["cards"] = {n: {"dir": k10, "files": {c: sha256_of(os.path.join(k10, c)) for c in x["files"]}} for n, x in cfg["cards"].items()}
        cfg["engine"] = {**cfg["engine"], "path": self.src, "digest": tree_digest(self.src)["digest"]}
        cfg["cargo"] = {"path": CARGO, "env": RUST}
        for planned, s in zip(steps, cfg["steps"]):
            less = SMALLER.get(s["name"], {})
            for r in s["runs"]:
                r["cmd"] = rows(r["cmd"], **less.get("cmd", {}))
                r["env"] = {k: less.get("env", {}).get(k, v) for k, v in r.get("env", {}).items()}
            if less.get("gb"):
                s["gb"] = less["gb"]
            if s.get("kit"):        # as the bundle brings it: the folder alone, away from the repository
                own = os.path.join(self.kits, os.path.basename(planned["kit"]))
                shutil.copytree(os.path.join(ROOT, planned["kit"]), own)
                for f, changes in less.get("text", {}).items():
                    text = open(os.path.join(own, f), encoding="utf-8").read()
                    for a, b in changes:
                        assert text.count(a) == 1, a
                        text = text.replace(a, b)
                    with open(os.path.join(own, f), "w", encoding="utf-8") as x:
                        x.write(text)
                s["kit"] = {"dir": own, "files": {f: sha256_of(os.path.join(own, f)) for f in s["kit"]["files"]}}
        S.check_config(cfg)
        path = os.path.join(self.root, RUN + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str) -> subprocess.Popen:
        if self.a.b:
            shutil.copytree(self.a.b, os.path.join(self.run, name, "checkpoints", "work", "outside-file"), copy_function=os.link)
        trainer = os.path.join(self.root, "trainer.sh")
        with open(trainer, "w", encoding="utf-8") as f:       # as startup.sh writes it for TRAINER_PYTHON_MODULE
            f.write(f"#!/bin/sh\nexport PYTHONPATH={ROOT}\nexport PSCLOUD_ENGINE_BIN={self.engine}\nexec {sys.executable} -m tools.exam.steps \"$@\"\n")
        os.chmod(trainer, 0o755)
        cfg = json.load(open(config, encoding="utf-8"))
        e = prepare.env(os.path.join(prepare.JOB, prepare.EXAMPLE))
        path = run_config(self.run, name, os.path.join(self.bucket, RUN), config, trainer=[trainer], trainer_args=[], checkpoint_pattern=e["CHECKPOINT_PATTERN"], keep_checkpoints=1,
                          artifact_patterns=e["ARTIFACT_PATTERNS"].split(","), reuse_artifacts=[dict(zip(("run", "pattern"), x.split(":"))) for x in prepare.reuse(cfg)],
                          budget_usd=float(e["BUDGET_USD"]), machine_per_hour=prepare.PRICE, settle_seconds=1.0, scan_seconds=1.0, status_seconds=2.0, control_seconds=2.0,
                          stop_grace_seconds=60.0, final_upload_seconds=120.0, max_trainer_crashes=0, delete_when_finished=True,
                          self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')", os.path.join(self.run, f"{name}.deleted")])
        return start_supervisor(path, os.path.join(self.run, f"{name}.supervisor.out"))

    def kept(self) -> dict:
        return {k[len(ARTIFACTS):]: v for k, v in self.store.list(ARTIFACTS)}

    def said(self, name: str) -> str:
        logs = os.path.join(self.run, name, "logs")
        return "".join(open(os.path.join(logs, f), encoding="utf-8", errors="replace").read() for f in sorted(os.listdir(logs)))

    def go(self) -> None:
        cfg, t0 = self.config(), time.time()
        p = self.machine("machine-1", cfg)

        steps = json.load(open(cfg, encoding="utf-8"))["steps"]
        goes_on = tuple(f"after-{s['name']}--" for s in steps if not s.get("whole"))

        def first_part() -> bool:
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            return any(n.startswith(goes_on) for n in self.kept())
        wait_for(first_part, 2 * 3600, "the first part in the bucket", poll=0.2)
        os.killpg(p.pid, signal.SIGTERM)
        assert p.wait(timeout=300) == 0 and read_json(self.store, STATE) is None, "a stopped machine must not end the run"
        one = self.kept()
        cut = next(s["name"] for s in steps if any(n.startswith(f"after-{s['name']}--") for n in one) and not s.get("whole"))
        assert json.loads(self.read(f"after-{cut}.json"))["state"] == "stopped", "it was over before it could be stopped"
        said = self.said("machine-1")
        assert "minutes left under the cap" in said and all(f"the known reading {k['name']} is the same to the last digit" in said for s in steps if s["name"] == cut for k in s.get("known", ())), said[-3000:]
        self.report["machine 1"] = {"seconds": round(time.time() - t0), "in the bucket when it was stopped": sorted(one), cut: json.loads(self.read(f"after-{cut}.json"))}
        shutil.rmtree(os.path.join(self.run, "machine-1", "checkpoints"))       # its disk goes with it: what comes back is the bucket's

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0 and (read_json(self.store, STATE) or {}).get("state") == "done", read_json(self.store, STATE)
        assert os.path.exists(os.path.join(self.run, "machine-2.deleted"))
        said, two = self.said("machine-2"), self.kept()
        assert any("b" in s.get("needs", ()) for s in steps) or "the outside bot's file is here" not in said, "it fetched the outside bot's file again for a reading that was made"
        states = {s["name"]: json.loads(self.read(f"after-{s['name']}.json")) for s in steps}
        assert all(two[n] == one[n] for n in one if "--" in n and not n.endswith(".txt")), "a finished file was made again"     # a .txt is a step's log or its reading
        self.report["machine 2"] = {"seconds": round(time.time() - t0), "steps": states}
        assert {s["state"] for s in states.values()} == {"done"}, states
        self.report["files"] = two
        got = os.path.join(self.root, "got")
        os.makedirs(got)
        for n in two:
            if n.endswith((".json", ".jsonl", ".txt")):
                shutil.copy(self.store.url(ARTIFACTS + n), got)
        self.report["page"] = prepare.result(got).splitlines()

    def read(self, name: str) -> str:
        with open(self.store.url(ARTIFACTS + name), encoding="utf-8") as f:
            return f.read()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--root", required=True, help="a new folder outside the repo, with 45 GB free")
    p.add_argument("--lab", required=True)
    p.add_argument("--big", required=True)
    p.add_argument("--job", default=HERE)
    p.add_argument("--b", help="the outside bot's file and card tables, fetched before")
    p.add_argument("--quick", action="store_true")
    a = p.parse_args()
    prepare.job(a.job)
    d = DryRun(a)
    d.prepare()
    d.go()
    text = json.dumps(d.report, indent=1)
    with open(os.path.join(d.root, "report.json"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
