"""The check for holes from start to end, small, on a free container ($0; PLAN.md, "The dry run")::

    python3 docs/research/runs/next_tree/long_training/holes/dry_run.py --root DIR --file SMALL.bps --cards FOLDER

The real step ``prepare.py holes`` writes the job from a training's record and an exam's page (both made up here), the real job (tools/exam/steps.py) plays it under the real cloud
supervisor. The engine is built from HEAD as the machine does it. What stands in for what:

- the new file: SMALL.bps, the lab's finer file of the small tree, with the big training's unit and floor written into its header (``deeper``);
- the card tables: the real finer ones in FOLDER, held against their real sums;
- the bucket: a local folder. The machine: this container. Rounds a five-hundredth, hands a fortieth, and 3 GB of memory asked for.

BR6 plays its six seats one after the other. Machine 1 is stopped in the middle of the third as Google stops a Spot machine. Machine 2 starts with an empty disk, keeps the two that
are there and plays the other four. Machine 3 has too little left under its cap for the two longest seats, and must not start them. At last the page reads those two as a
later run's, without and with the four. Nothing here says how strong or how fast anything is. Writes ``report.json`` in DIR and prints it. DIR: a new folder with 10 GB free."""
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
SMALLER = {"--iterations": "4755000", "--linear": "158500,2377500", "--seed": SEED, "--value-seed": SEED, "--value-hands": "100000"}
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
        self.report["the first seat's command"] = " ".join(cfg["steps"][0]["runs"][0]["cmd"])
        for s in cfg["steps"]:
            s["runs"][0]["cmd"], s["gb"] = base.rows(s["runs"][0]["cmd"], **SMALLER), 3.0
        S.check_config(cfg)
        with open(os.path.join(self.folder, "steps.json"), encoding="utf-8") as f:     # the page holds every seat against what steps.json asks
            job = json.load(f)
        for s in job["steps"]:
            s["runs"][0]["cmd"] = base.rows(s["runs"][0]["cmd"], **SMALLER)
        with open(os.path.join(self.folder, "steps.json"), "w", encoding="utf-8") as f:
            json.dump(job, f)
        path = os.path.join(self.root, "config.json")
        with open(path, "w", encoding="utf-8") as out:
            json.dump(cfg, out, indent=1)
        return path

    def states(self) -> dict:
        """How each seat's step stands in the bucket, in the order in which they play."""
        kept = self.kept()
        return {k: json.loads(self.read(f"after-br6-{k}.json")) if f"after-br6-{k}.json" in kept else {} for k in kit.ORDER}

    def answers(self) -> dict:
        return {n: self.read(n) for n in self.kept() if n.endswith("--answer.jsonl")}

    def page(self, name: str) -> list:
        got = os.path.join(self.root, name)
        os.makedirs(got)
        for n in self.kept():
            shutil.copy(self.store.url(base.ARTIFACTS + n), got)
        return prepare.result(got).splitlines()

    def playing(self) -> bool:
        return bool(subprocess.run(["pgrep", "-f", f"^{self.root}.* respond --strategy"], capture_output=True).stdout)

    def go(self) -> None:
        cfg, t0 = self.config(), time.time()
        first, second, third, *others = kit.ORDER
        p = self.machine("machine-1", cfg)

        def going() -> bool:
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            return self.states()[third].get("state") == "started" and self.playing()
        base.wait_for(going, 3600, "BR6 plays its third seat", poll=0.2)
        time.sleep(4)
        assert self.playing(), "it was over before it could be stopped"
        os.killpg(p.pid, signal.SIGTERM)
        assert p.wait(timeout=300) == 0 and base.read_json(self.store, base.STATE) is None, "a stopped machine must not end the run"
        one, had = self.states(), self.answers()
        assert [one[k].get("state") for k in kit.ORDER] == ["done", "done", "stopped", None, None, None] and len(had) == 2 and not self.playing(), one
        page = "\n".join(self.page("got-1"))
        assert "NO ANSWER YET: BR6 hasn't played " + ", ".join(kit.SEATS[k] for k in kit.ORDER[2:]) in page and "2 of 6 seats took" in page and "No hole" not in page
        self.report["machine 1, stopped in the third seat"] = {"seconds": round(time.time() - t0), "seats": one, "page": page.splitlines()}
        shutil.rmtree(os.path.join(self.run, "machine-1", "checkpoints"))

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0 and (base.read_json(self.store, base.STATE) or {}).get("state") == "done", base.read_json(self.store, base.STATE)
        kept, two, now = self.kept(), self.states(), self.answers()
        assert os.path.exists(os.path.join(self.run, "machine-2.deleted")) and {x["state"] for x in two.values()} == {"done"}, two
        assert len(now) == 6 and all(now[n] == x for n, x in had.items()) and [two[k] for k in (first, second)] == [one[k] for k in (first, second)], "a seat that was there was played again"
        assert not [n for n in kept if n.endswith(".bps")], "BR6's own answer stays on the machine"
        rows = {k: json.loads(now[f"after-br6-{k}--answer.jsonl"].strip().splitlines()[-1]) for k in kit.ORDER}
        assert all((x["seat"], x["iterations"], x["value"]["hands"], str(x["seed"])) == (k, int(SMALLER["--iterations"]), int(SMALLER["--value-hands"]), SEED) for k, x in rows.items())
        page = self.page("got-2")
        assert not [x for x in page if "NO ANSWER" in x] and [x for x in page if "The mean of the six seats" in x]
        self.report["machine 2, the other four"] = {"seconds": round(time.time() - t0), "seats": two, "wins": {k: x["value"]["bb_per_100"] for k, x in rows.items()}, "files": kept}
        self.report["page"] = page

        shutil.rmtree(os.path.join(self.bucket, base.RUN))        # a new run, whose cap leaves 40 minutes: less than each of the blinds needs, enough for any other seat
        with open(os.path.join(self.folder, prepare.EXAMPLE), encoding="utf-8") as f:
            text = f.read()
        with open(os.path.join(self.folder, prepare.EXAMPLE), "w", encoding="utf-8") as f:
            f.write(text.replace("BUDGET_USD=10.50", f"BUDGET_USD={55 * kit.HOUR / 60:.2f}"))
        p = self.machine("machine-3", cfg)
        assert p.wait(timeout=1800) == 0
        three, page = self.states(), "\n".join(self.page("got-3"))
        assert [three[k]["state"] for k in kit.ORDER] == ["no time", "no time", "done", "done", "done", "done"] and "NO ANSWER YET: BR6 hasn't played the big blind, the small blind.**" in page, three
        self.report["machine 3, too little left for the two longest seats"] = {"seats": three, "page": page.splitlines()[-5:]}

        # A later run plays only those two (here machine 2's rows stand in for it). Alone they are no answer, with the four from machine 3 they are all six.
        with open(os.path.join(self.folder, "steps.json"), encoding="utf-8") as f:
            job = json.load(f)
        with open(os.path.join(self.folder, "steps.json"), "w", encoding="utf-8") as f:
            json.dump({**job, "steps": [s for s in job["steps"] if s["name"] in (f"br6-{first}", f"br6-{second}")]}, f)
        alone, both = os.path.join(self.root, "later"), os.path.join(self.root, "got-3")
        os.makedirs(alone)
        for k in (first, second):
            for n in (f"after-br6-{k}.json", f"after-br6-{k}--answer.jsonl"):
                shutil.copy(os.path.join(self.root, "got-2", n), alone)
                shutil.copy(os.path.join(self.root, "got-2", n), both)
        alone, both = prepare.result(alone), prepare.result(both)
        assert "NO ANSWER YET: BR6 hasn't played the button, first to act, second, third.**" in alone and "o hole" not in alone, alone
        assert "The mean of the six seats" in both and "From an earlier run: the button" in both and "NO ANSWER" not in both, both
        self.report["a later run with the two missing seats"] = {"alone": alone.splitlines()[-5:], "with the first run's": both.splitlines()[-9:]}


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
