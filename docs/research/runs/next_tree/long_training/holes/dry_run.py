"""The check for holes from start to end, small, on a free container ($0; PLAN.md, "The dry run")::

    python3 docs/research/runs/next_tree/long_training/holes/dry_run.py --root DIR --file SMALL.bps --cards FOLDER

The real step ``prepare.py holes`` writes the job from a training's record and an exam's page (both made up here), the real job (tools/exam/steps.py) plays it under the real cloud
supervisor. The engine is built from HEAD as the machine does it. What stands in for what:

- the new file: SMALL.bps, the lab's finer file of the small tree, with the big training's unit and floor written into its header (``deeper``);
- the card tables: the real finer ones in FOLDER, held against their real sums;
- the bucket: a local folder. The machine: this container. Rounds and hands: a thousandth, and 3 GB of memory asked for.

Machine 1 is stopped in the middle of BR6 as Google stops a Spot machine. Machine 2 starts with an empty disk and plays it all once more. Machine 3 has too little left under
its cap, and must not start it. Nothing here says how strong or how fast anything is. Writes ``report.json`` in DIR and prints it. DIR: a new folder with 10 GB free."""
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
RUNS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SEED = "1320109"        # of the longer training's own range, for its dry runs
SMALLER = {"--iterations": "14265451", "--linear": "475515,7132726", "--seed": SEED, "--value-seed": SEED, "--value-hands": "400000"}
UNIT = [(b'"compact_scale":100.0,"regret_floor":-3100000.0,', b'"compact_scale":25.0,"regret_floor":-80000000.0,')]     # as long as before, so nothing else in the file moves


def load(name: str, *path: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(*path))
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


base = load("after_dry_run", RUNS, "exam", "after", "dry_run.py")
kit = load("long_training_prepare", HERE, "..", "prepare.py")
prepare, S = base.prepare, base.S


def deeper(small: str, out: str) -> None:
    """A copy of a strategy file whose header says that it was trained with the big training's unit and floor. BR6 takes both from there."""
    import xxhash       # pip install xxhash: only here
    shutil.copyfile(small, out)
    with open(out, "r+b") as f:
        head = f.read(1 << 16)
        for a, b in UNIT:
            assert head.count(a) == 1 and len(a) == len(b), "another header than the lab's"
            head = head.replace(a, b)
        f.seek(0)
        f.write(head)
        f.seek(0)
        sums, left = xxhash.xxh64(), os.path.getsize(out) - 8      # the file's own checksum, its last eight bytes
        while left:
            left -= len(part := f.read(min(1 << 24, left)))
            sums.update(part)
        f.seek(-8, os.SEEK_END)
        f.write(sums.intdigest().to_bytes(8, "little"))


class DryRun(base.DryRun):
    def job(self) -> None:
        """The training's record, the exam's page and the job's folder, and then the real step."""
        self.folder, down = os.path.join(self.root, "holes"), os.path.join(self.root, "down")
        self.new, row = os.path.join(self.root, "new.bps"), kit.longer.form()
        deeper(self.a.file, self.new)
        name = f"{row['length']}-{row['cards']}"
        file = {"file": f"{kit.RUN}-{kit.longer.AT[row['length']][-1]}.bps".replace("-1-", "-"), "bytes": os.path.getsize(self.new), "sha256": base.sha256_of(self.new)}
        page = {"sits": "yes", "name": name, **file, "bytes": str(file["bytes"]), "run": kit.RUN, "owner on memory": "made up", "cards": kit.finer.ROWS[row["cards"]]["folder"]}
        for d in (self.folder, down):
            os.makedirs(d)
        for f in ("cloud-long-tree-holes.env.example", "readers.py"):
            shutil.copy(os.path.join(HERE, f), self.folder)
        for at, x in ((os.path.join(down, "s1b-bp2-summary.json"), {"training": {"files": [file]}}), (os.path.join(self.root, "new_file.json"), page)):
            with open(at, "w", encoding="utf-8") as f:
                json.dump(x, f)
        kit.exams.NEW_FILE, kit.HOLES = os.path.join(self.root, "new_file.json"), os.path.join(self.folder, "steps.json")
        self.report["the step"] = kit.holes(down, "a dry run")
        prepare.job(self.folder)
        prepare.PRICE = kit.HOUR
        self.report["job"] = prepare.NAME
        self.report["price"] = prepare.price().splitlines()

    def config(self) -> str:
        cfg = prepare.config()
        (name, f), = cfg["files"].items()
        run, file = prepare.reuse(cfg)[0].split(":")
        at = os.path.join(self.bucket, run, "artifacts")
        os.makedirs(at)
        os.replace(self.new, os.path.join(at, file))
        (cards, x), = cfg["cards"].items()
        cfg["cards"] = {cards: {**x, "dir": os.path.abspath(self.a.cards)}}        # with the real sums
        cfg["engine"] = {**cfg["engine"], "path": self.src, "digest": base.tree_digest(self.src)["digest"]}
        cfg["cargo"] = {"path": base.CARGO, "env": base.RUST}
        s, = cfg["steps"]
        self.report["the command"] = " ".join(s["runs"][0]["cmd"])
        s["runs"][0]["cmd"], s["gb"] = base.rows(s["runs"][0]["cmd"], **SMALLER), 3.0
        S.check_config(cfg)
        path = os.path.join(self.root, "config.json")
        with open(path, "w", encoding="utf-8") as out:
            json.dump(cfg, out, indent=1)
        return path

    def state(self) -> dict:
        return json.loads(self.read("after-br6.json")) if "after-br6.json" in self.kept() else {}

    def playing(self) -> bool:
        return bool(subprocess.run(["pgrep", "-f", f"^{self.root}.* respond --strategy"], capture_output=True).stdout)

    def go(self) -> None:
        cfg, t0 = self.config(), time.time()
        p = self.machine("machine-1", cfg)

        def going() -> bool:
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            return self.state().get("state") == "started" and self.playing()
        base.wait_for(going, 3600, "BR6 is playing", poll=0.2)
        time.sleep(15)
        assert self.playing(), "it was over before it could be stopped"
        os.killpg(p.pid, signal.SIGTERM)
        assert p.wait(timeout=300) == 0 and base.read_json(self.store, base.STATE) is None, "a stopped machine must not end the run"
        assert self.state()["state"] == "stopped" and not self.playing() and not [n for n in self.kept() if n.startswith("after-br6--")], self.kept()
        self.report["machine 1, stopped"] = {"seconds": round(time.time() - t0), "br6": self.state()}
        shutil.rmtree(os.path.join(self.run, "machine-1", "checkpoints"))

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0 and (base.read_json(self.store, base.STATE) or {}).get("state") == "done", base.read_json(self.store, base.STATE)
        assert os.path.exists(os.path.join(self.run, "machine-2.deleted")) and self.state()["state"] == "done"
        kept, got = self.kept(), os.path.join(self.root, "got")
        assert not [n for n in kept if n.endswith(".bps")], "BR6's own answer stays on the machine"
        os.makedirs(got)
        for n in kept:
            shutil.copy(self.store.url(base.ARTIFACTS + n), got)
        row = json.loads(self.read("after-br6--answer.jsonl").strip().splitlines()[-1])
        assert (row["iterations"], row["seat"], row["value"]["hands"]) == (int(SMALLER["--iterations"]), None, int(SMALLER["--value-hands"])) and str(row["seed"]) == SEED
        self.report["machine 2, from the beginning"] = {"seconds": round(time.time() - t0), "br6": self.state(), "answer": row, "files": kept}
        self.report["page"] = prepare.result(got).splitlines()

        shutil.rmtree(os.path.join(self.bucket, base.RUN))        # a new run, whose cap leaves less than BR6 needs
        with open(os.path.join(self.folder, prepare.EXAMPLE), encoding="utf-8") as f:
            text = f.read()
        with open(os.path.join(self.folder, prepare.EXAMPLE), "w", encoding="utf-8") as f:
            f.write(text.replace("BUDGET_USD=10.50", "BUDGET_USD=7.00"))
        p = self.machine("machine-3", cfg)
        p.wait(timeout=1800)
        assert self.state()["state"] == "no time" and self.state()["tries"] == 0, self.state()
        self.report["machine 3, too little left under its cap"] = {"br6": self.state(), "the run": (base.read_json(self.store, base.STATE) or {}).get("state")}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for x in ("root", "file", "cards"):
        p.add_argument("--" + x, required=True)
    a = p.parse_args()
    a.b, a.quick = None, False
    d = DryRun(a)
    os.makedirs(d.root, exist_ok=True)
    d.job()
    d.prepare()
    d.go()
    text = json.dumps(d.report, indent=1, ensure_ascii=False)
    with open(os.path.join(d.root, "report.json"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
