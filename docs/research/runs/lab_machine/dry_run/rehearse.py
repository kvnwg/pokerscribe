"""The lab job under the real cloud supervisor, on a free container ($0)::

    python3 docs/research/runs/lab_machine/dry_run/rehearse.py DIR [CASE ...]        # DIR: a new folder outside the repo. Without a CASE all of them

- ``empty``: machine 1 is stopped as Google stops a Spot machine, in the middle of the rows, and its disk is gone. Machine 2 builds again and plays only the rows that are missing.
- ``kept``: the same, and machine 2 finds machine 1's disk. Nothing is built again.
- ``cap``: the money ends in the middle of the rows. What was finished is in the bucket, and what comes later says that it wasn't started.
- ``stops``: the rows break off, and nothing goes on without them. The later steps say so.

In every case that gets so far, one step fails and one is ended because it runs too long, and the job goes on after both. What stands in: the toy's script for a test's (``toy/``), a local folder for
the bucket, this container for the machine, other prices for the cap. Everything else is the launch's own: ``lab.py settings`` makes the config, the settings and the scripts, tools/cloud's own code
packs the bundle, and the job runs from that bundle. This Python needs numpy, as the machine's has it. Writes ``report.json`` in DIR."""
import json
import os
import shutil
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import lab  # noqa: E402

from tools.cloud import control  # noqa: E402
from tools.cloud.local_test import run_config, start_supervisor, wait_for  # noqa: E402
from tools.cloud.supervisor import ARTIFACTS, STATE, LocalStore, read_json  # noqa: E402

P, S, ROOT = lab.P, lab.S, lab.ROOT
TOY, HEAD = os.path.join(HERE, "toy"), f"{S.PREFIX}{lab.SHARED}--"


class Rehearsal:
    def __init__(self, root: str) -> None:
        self.root, self.report = os.path.abspath(root), {"threads": os.cpu_count(), "python": sys.version.split()[0]}
        lab.job(TOY)

    def prepare(self) -> None:
        """The bundle as the launch makes it, from an owner's folder with nobody's name in it."""
        if subprocess.run(["git", "status", "--porcelain", "--", "engine", "tools", os.path.relpath(os.path.dirname(HERE), ROOT)], cwd=ROOT, capture_output=True, check=True).stdout.strip():
            raise SystemExit("commit first: the scripts are HEAD's")
        self.report["commit"] = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        home, conf = os.path.join(self.root, "home"), os.path.join(self.root, "home", ".config", "pokerscribe")
        cards, toy = os.path.join(home, "abstraction", "k200"), os.path.join(self.root, "toy.bps")
        for x in (conf, cards):
            os.makedirs(x)
        os.environ["HOME"] = home
        with open(toy, "w") as f:
            f.write("not a strategy")
        for c in P.MC.K200:
            with open(os.path.join(cards, c), "w") as f:
                f.write(c)
        P.MC.K200.update({c: P.MC.sha256_of(os.path.join(cards, c)) for c in P.MC.K200})
        with open(os.path.join(conf, P.OLD), "w") as f:
            f.write("PROJECT=somebodys-project\nBUCKET=somebodys-bucket\nSERVICE_ACCOUNT=somebody@example.com\n")
        # The file's own digest, as `lab.py digest` would have written it.
        load = P.load
        known = {"big-tree-small": {"run": "after-2", "file": "after-big-tree-small.bps", "bytes": os.path.getsize(toy), "sha256": P.MC.sha256_of(toy), "cards": "k200"}}
        P.load = lab.load = lambda name, none=None: {**x, "files": known} if "files" in (x := load(name, none)) else x
        self.report["settings"] = lab.settings(conf)
        self.report["ready"] = lab.ready(conf).split(": ", 1)[1].split(". ", 1)[1]
        self.settings = lab.cloud.load(os.path.join(conf, P.SETTINGS), environ={}, require_file=True)
        assert not self.settings.problems(), self.settings.problems()
        self.bundle = os.path.join(self.root, "bundle")
        manifest = control.build_bundle(self.settings, self.bundle)
        assert manifest["python_requirements"], manifest
        subprocess.run(["tar", "-xzf", os.path.join(self.bundle, "engine-src.tar.gz"), "-C", self.root], check=True)
        store = os.path.join(self.root, "bucket", "runs", "after-2", "artifacts")
        os.makedirs(store)
        shutil.copy(toy, os.path.join(store, "after-big-tree-small.bps"))
        # The config of the bundle, with the machine's folders where they are here.
        cargo = shutil.which("cargo") or "/root/.cargo/bin/cargo"
        with open(os.path.join(self.bundle, "config", P.CONFIG)) as f:
            cfg = json.loads(f.read().replace(P.MC.FILES, os.path.join(self.bundle, "files")))
        cfg["engine"]["path"] = os.path.join(self.root, "engine")
        top = os.path.dirname(os.path.dirname(os.path.dirname(cargo)))
        cfg["cargo"] = {"path": cargo, "env": {"CARGO_HOME": os.environ.get("CARGO_HOME", os.path.join(top, ".cargo")), "RUSTUP_HOME": os.environ.get("RUSTUP_HOME", os.path.join(top, ".rustup"))}}
        self.config = os.path.join(self.root, P.CONFIG)
        with open(self.config, "w") as f:
            json.dump(cfg, f, indent=1)

    def machine(self, case: str, name: str, **env) -> subprocess.Popen:
        at = os.path.join(self.root, case)
        os.makedirs(os.path.join(at, name), exist_ok=True)
        trainer = os.path.join(at, name, "trainer.sh")
        with open(trainer, "w") as f:       # as startup.sh writes it for TRAINER_PYTHON_MODULE, with nothing in the environment that a service hasn't
            words = " ".join(f"{k}={v}" for k, v in {"MACHINE": name, **env}.items())
            f.write(f"#!/bin/sh\nexec env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin PSCLOUD_STOP_AT=$PSCLOUD_STOP_AT PYTHONPATH={self.bundle}/python {words} {sys.executable} -m tools.exam.steps \"$@\"\n")
        os.chmod(trainer, 0o755)
        v = self.settings.values
        # At the cap: a dollar a minute, and money for a build and some of the rows.
        money = {"budget_usd": 2.0, "machine_per_hour": 60.0, "ip_per_hour": 0.0, "disk_per_hour": 0.0, "budget_margin_seconds": 5.0} if case == "cap" else {"budget_usd": v["BUDGET_USD"], "budget_margin_seconds": 60 * v["BUDGET_MARGIN_MINUTES"]}
        path = run_config(at, name, os.path.join(self.root, "bucket", "runs", case), self.config, trainer=[trainer], trainer_args=[], checkpoint_pattern=v["CHECKPOINT_PATTERN"], keep_checkpoints=1,
                          artifact_patterns=self.settings.artifact_patterns, reuse_artifacts=self.settings.reuse_artifacts, settle_seconds=0.5, scan_seconds=0.5, status_seconds=1.0, control_seconds=1.0,
                          max_trainer_crashes=0, delete_when_finished=True, **money,
                          self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')", os.path.join(at, f"{name}.deleted")])
        return start_supervisor(path, os.path.join(at, f"{name}.supervisor.out"))

    def kept(self, case: str) -> dict:
        store = LocalStore(os.path.join(self.root, "bucket", "runs", case))
        return {k[len(ARTIFACTS):]: store.url(k) for k, _ in store.list(ARTIFACTS)}

    def text(self, case: str, name: str) -> str:
        with open(self.kept(case)[name]) as f:
            return f.read()

    def states(self, case: str) -> dict:
        there = self.kept(case)
        return {s["name"]: json.loads(self.text(case, n))["state"] if (n := f"{S.PREFIX}{s['name']}.json") in there else "not reached" for s in lab.plan()["steps"]}

    def end(self, case: str, p: subprocess.Popen, name: str, *states: str) -> None:
        assert p.wait(timeout=900) == 0
        got = read_json(LocalStore(os.path.join(self.root, "bucket", "runs", case)), STATE) or {}
        assert got.get("state") in (states or ("done",)), got
        assert os.path.exists(os.path.join(self.root, case, f"{name}.deleted")), "the machine is still there"

    def page(self, case: str) -> str:
        """What the owner's Mac prints from the files that came down."""
        got = os.path.join(self.root, case, "got")
        os.makedirs(got)
        for n, at in self.kept(case).items():
            shutil.copy(at, os.path.join(got, n))
        return lab.result(got)

    def stopped(self, case: str, keep_disk: bool) -> dict:
        p = self.machine(case, "machine-1")
        wait_for(lambda: p.poll() is not None or HEAD + "rows--5.csv" in self.kept(case), 900, "five rows in the bucket", poll=0.1)
        os.killpg(p.pid, signal.SIGTERM)
        assert p.wait(timeout=120) == 0 and read_json(LocalStore(os.path.join(self.root, "bucket", "runs", case)), STATE) is None, "a stopped machine must not end the run"
        one = {n: self.text(case, n) for n in self.kept(case) if n.startswith(HEAD + "rows--")}
        assert 5 <= len(one) < 20, one
        old, new = (os.path.join(self.root, case, x, "checkpoints") for x in ("machine-1", "machine-2"))
        if keep_disk:
            os.makedirs(os.path.dirname(new))
            os.rename(old, new)
        else:
            shutil.rmtree(old)      # what comes back is the bucket's
        self.end(case, self.machine(case, "machine-2"), "machine-2")
        who = [x.split() for x in open(os.path.join(new, "work", "steps", lab.SHARED, "out", "who.log"))]
        second = [int(i) for i, m in who if m == "machine-2"]
        assert [int(i) for i, _ in who] == (list(range(1, 21)) if keep_disk else second) and 0 < len(second) <= 20 - len(one), who
        built = [x.split()[-1] for x in self.text(case, HEAD + "steps.txt").splitlines() if "built by" in x]
        assert built == (["machine-1"] if keep_disk else ["machine-1", "machine-2"]), built
        assert all(self.text(case, n) == x for n, x in one.items())
        return {"rows of machine 1": 20 - len(second), "rows of machine 2": len(second), "built by": built}

    def case(self, case: str) -> None:
        t0 = time.time()
        if case in ("empty", "kept"):
            said = self.stopped(case, case == "kept")
        elif case == "cap":
            self.end(case, self.machine(case, "machine-1", PAUSE=10), "machine-1", "done", "budget")
            said = {"rows in the bucket": sum(n.startswith(HEAD + "rows--") for n in self.kept(case))}
        else:
            self.end(case, self.machine(case, "machine-1", BREAK=3), "machine-1")
            said = {"rows in the bucket": sum(n.startswith(HEAD + "rows--") for n in self.kept(case))}
        states, page = self.states(case), self.page(case)
        good = {"build": "done", "rows": "done", "fails": "failed", "slow": "failed", "read": "done"}
        assert case not in ("empty", "kept") or states == good and "20 rows, the sum of their numbers is 210" in page and "this is why" in self.text(case, "after-fails-last-words.txt"), (states, page)
        assert case != "stops" or states == {"build": "done", "rows": "failed", "fails": "left out", "slow": "left out", "read": "left out"} and said["rows in the bucket"] == 3 and "told to break" in page, (states, page)
        # Either the job's own clock ends the step or the supervisor does, a moment later. Both say so.
        assert case != "cap" or states["rows"] in ("failed", "stopped") and states["read"] in ("left out", "not reached") and "the cap came" in page and 0 < said["rows in the bucket"] < 20, (states, said, page)
        assert not [n for n in self.kept(case) if "target" in n or n.endswith((".log", ".part"))]
        self.report[case] = {"seconds": round(time.time() - t0), "steps": states, **said, "page": page.splitlines()}


def main() -> int:
    d = Rehearsal(sys.argv[1])
    d.prepare()
    for c in sys.argv[2:] or ("empty", "kept", "cap", "stops"):
        d.case(c)
        print(c, {k: v for k, v in d.report[c].items() if k != "page"}, flush=True)
    with open(os.path.join(d.root, "report.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(d.report, indent=1, ensure_ascii=False).replace(d.root, "DIR") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
