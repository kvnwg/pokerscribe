"""The rented job after the third exam, whole and small, on a free container ($0)::

    python3 docs/research/runs/exam/after/dry_run.py --root DIR --lab FILES --big BIG.bps

It runs the real job (``tools/exam/steps.py``) under the real cloud supervisor. The commands, their order, the build and the reader are the launch's own.

What stands in for what:
- ``big-tree``: BIG.bps, a few minutes of the same trainer in the same tree (``six-mwi``, merged limps, 128 hands a deal, lean storage), with 10 card groups a street;
- R4: ``mid.bps`` of FILES, the folder of engine/crates/exam/README.md, "On a free container";
- **the outside bot's file is the real one** (28.3 GB of disk), so its known rows are played with the real file, here as on the rented machine;
- the bucket: a local folder. The machine: this container;
- the sizes: 12 hands a table for 300 (all 1,000 tables), and a small BR6. The known rows have their full size;
- a step whose commands aren't there yet: a script that makes files as such a step does. One of the steps fails on purpose.

Machine 1 builds, repeats the known rows, plays the first 200 tables and is stopped as Google stops a Spot machine. Machine 2 starts with an empty disk and goes on.
``--quick`` leaves the outside bot's file and its known rows out, for a second run after a change: minutes, not half an hour. As the rented machine starts the job,
with Debian 12's Python, no HOME and the system's PATH: ``env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/exam/after/dry_run.py ...``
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
HANDS = "12"
BR6 = {"--iterations": "400000", "--linear": "13333,200000", "--seed": SEED, "--value-seed": SEED, "--value-hands": "40000"}
WHERE = {"SEED": "1318222", "FRESH": "1318225", "CARDS": "1318222", "DEALS": "2000", "PARTS": "2", "FRESH_DEALS": "4000", "SESSIONS": "20", "FOLK_SESSIONS": "20", "ATTACK": "400"}     # that step's practice seeds
STAND_IN = """import os, sys
what, *args = sys.argv[1:]
if what == "fail":
    sys.exit("told to fail, to see that the next step goes on")
for name in args:
    if not os.path.exists(name):
        with open(name + ".part", "w") as f:
            f.write(what)
        os.replace(name + ".part", name)
"""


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
        self.kit, self.store = os.path.join(self.root, "kit"), LocalStore(os.path.join(self.bucket, RUN))
        self.report = {"threads": os.cpu_count(), "python": sys.version.split()[0], "quick": a.quick}

    def prepare(self) -> None:
        def git(*x: str) -> bytes:
            return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, check=True).stdout
        if git("status", "--porcelain", "--", "engine", "tools").strip():
            raise SystemExit("commit first: the config's sources are HEAD's")
        self.report["commit"] = git("rev-parse", "--short", "HEAD").decode().strip()
        for d in (os.path.dirname(self.src), self.kit, self.run):
            os.makedirs(d)
        subprocess.run(["tar", "-x", "-C", os.path.dirname(self.src)], check=True, input=git("archive", "--format=tar", "HEAD", "engine"))
        self.engine = os.path.join(self.root, "engine-bin")         # as the machine's startup builds it
        subprocess.run([CARGO, "build", "--release", "--locked", "--bin", "blueprint", "-p", "blueprint"], cwd=self.src, env={**os.environ, **RUST}, check=True)
        shutil.copy(os.path.join(self.src, "target", "release", "blueprint"), self.engine)
        shutil.rmtree(os.path.join(self.src, "target"))
        with open(os.path.join(self.kit, "stand_in.py"), "w", encoding="utf-8") as f:
            f.write(STAND_IN)

    def late(self, name: str) -> dict:
        """What stands in for a step that has no commands yet."""
        x = ["python3", "{kit}/stand_in.py"]
        s = {"name": name, "about": "a stand-in", "on": "yes", "expects": 1, "minutes": 1, "limit": 2, "needs": ["big-tree"], "kit": {"dir": self.kit, "files": {"stand_in.py": sha256_of(os.path.join(self.kit, "stand_in.py"))}}}
        return {"longer": {**s, "runs": [{"cmd": [*x, "made", "{out}/one.jsonl", "{out}/two.jsonl"]}]},
                "where": {**s, "runs": [{"cmd": [*x, "made", "{out}/one.jsonl"]}, {"cmd": [*x, "fail"]}, {"cmd": [*x, "made", "{out}/never.jsonl"]}]},
                "small": {**s, "whole": True, "runs": [{"cmd": [*x, "small", "{scratch}/small.bps"]}], "keep": {"{scratch}/small.bps": "big-tree-small.bps"}}}[name]

    def config(self) -> str:
        steps = prepare.load("steps.json")["steps"]
        if self.a.quick:
            steps[0]["known"] = [k for k in steps[0]["known"] if not k.get("needs")]
        cfg = prepare.config(steps)
        lab = {"big-tree": self.a.big, "r4": os.path.join(self.a.lab, "mid.bps")}
        for n, f in cfg["files"].items():
            at = os.path.join(self.bucket, prepare.RUNS[n], "artifacts")
            os.makedirs(at, exist_ok=True)
            shutil.copy(lab[n], os.path.join(at, f["file"]))
            f.update(bytes=os.path.getsize(lab[n]), sha256=sha256_of(lab[n]))
        k10 = os.path.join(self.a.lab, "k10")
        cfg["cards"]["k200"] = {"dir": k10, "files": {c: sha256_of(os.path.join(k10, c)) for c in cfg["cards"]["k200"]["files"]}}
        cfg["engine"] = {**cfg["engine"], "path": self.src, "digest": tree_digest(self.src)["digest"]}
        cfg["cargo"] = {"path": CARGO, "env": RUST}
        for i, s in enumerate(cfg["steps"]):
            if s["on"] == "no":
                cfg["steps"][i] = self.late(s["name"])
            for r in s["runs"]:
                r["cmd"] = rows(r["cmd"], **({"--hands": HANDS} if s["name"] == "folk" else BR6 if s["name"] == "br6" else {}))
            if s["name"] == "br6":
                s["gb"] = 9.0
            if s["on"] == "yes" and s["name"] == "where" and "env" in s["runs"][0]:
                s["kit"]["dir"] = os.path.join(ROOT, prepare.load("steps.json")["steps"][i]["kit"])
                for r in s["runs"]:
                    r["env"] = {**r["env"], **WHERE}
        S.check_config(cfg)
        path = os.path.join(self.root, RUN + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str) -> subprocess.Popen:
        trainer = os.path.join(self.root, "trainer.sh")
        with open(trainer, "w", encoding="utf-8") as f:       # as startup.sh writes it for TRAINER_PYTHON_MODULE
            f.write(f"#!/bin/sh\nexport PYTHONPATH={ROOT}\nexport PSCLOUD_ENGINE_BIN={self.engine}\nexec {sys.executable} -m tools.exam.steps \"$@\"\n")
        os.chmod(trainer, 0o755)
        cfg = json.load(open(config, encoding="utf-8"))
        e = prepare.env(os.path.join(HERE, prepare.EXAMPLE))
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

        def first_part() -> bool:
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            return "after-folk--part-0.jsonl" in self.kept()
        wait_for(first_part, 2 * 3600, "the first 200 tables in the bucket", poll=0.2)
        os.killpg(p.pid, signal.SIGTERM)
        assert p.wait(timeout=300) == 0 and read_json(self.store, STATE) is None, "a stopped machine must not end the run"
        one = self.kept()
        assert "after-folk--part-600.jsonl" not in one, "it was over before it could be stopped"
        said = self.said("machine-1")
        assert f"the known reading {'people' if self.a.quick else 'b'} is the same to the last digit, 20 sessions" in said and "minutes left under the cap" in said, said[-3000:]
        self.report["machine 1"] = {"seconds": round(time.time() - t0), "in the bucket when it was stopped": sorted(one), "folk": json.loads(self.read("after-folk.json"))}
        shutil.rmtree(os.path.join(self.run, "machine-1", "checkpoints"))       # its disk goes with it: what comes back is the bucket's

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0 and (read_json(self.store, STATE) or {}).get("state") == "done", read_json(self.store, STATE)
        assert os.path.exists(os.path.join(self.run, "machine-2.deleted"))
        said, two = self.said("machine-2"), self.kept()
        steps = json.load(open(cfg, encoding="utf-8"))["steps"]
        assert any("b" in s.get("needs", ()) for s in steps) or "the outside bot's file is here" not in said, "it fetched the outside bot's file again for a reading that was made"
        states = {s["name"]: json.loads(self.read(f"after-{s['name']}.json")) for s in steps}
        assert all(two[n] == one[n] for n in one if "--" in n), "a finished file was made again"
        self.report["machine 2"] = {"seconds": round(time.time() - t0), "steps": states}
        off = {s["name"] for s in prepare.load("steps.json")["steps"] if s["on"] == "no"}
        want = {n: "failed" if n == "where" and n in off else "done" for n in states}
        assert {n: s["state"] for n, s in states.items()} == want, states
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
    p.add_argument("--quick", action="store_true")
    d = DryRun(p.parse_args())
    d.prepare()
    d.go()
    text = json.dumps(d.report, indent=1)
    with open(os.path.join(d.root, "report.json"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
