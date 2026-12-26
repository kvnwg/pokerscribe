"""The rented job council-2, whole and small, on a free container ($0)::

    python3 docs/research/runs/council/next_version/council_2/dry_run.py --root DIR --big BIG.bps --second FILE.bps --cards K10

It runs the real job (``tools/exam/steps.py``) under the real cloud supervisor. The commands, their order, the build and the reader are the launch's own.

What stands in for what:
- ``big-tree``: BIG.bps, a few minutes of the same trainer in the same tree (``six-mwi``, merged limps, 128 hands a deal, lean storage), with the 10 card groups a street of K10;
- the second stranger: FILE.bps, a whole lab file on the same card tables (a cut one, with the play before the flop only, can't sit at a table);
- the bucket: a local folder. The machine: this container;
- the sizes: ``SMALL`` below. With so few sessions every form would fail on paper, so the trick's and the planner's bar is out of the way here. The known readings have their full size;
- nothing for V2: the words of ``v2.json`` play, also while that page calls them open.

Machine 1 builds, repeats the known readings, works out the price, plays the trick and the exam's kinds, and is stopped as Google stops a Spot machine while the fresh tables play. Machine 2
starts with an empty disk and goes on. As the rented machine starts the job, with Debian 12's Python, no HOME and the system's PATH:
``env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/council/next_version/council_2/dry_run.py ...``. Nothing here says how strong or how fast anything is. Writes ``report.json`` in DIR and prints it."""
import argparse
import importlib.util
import json
import os
import shutil
import signal
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prepare  # noqa: E402

_spec = importlib.util.spec_from_file_location("after_dry_run", os.path.join(prepare.AFTER, "dry_run.py"))
D = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(D)                     # type: ignore[union-attr]
D.prepare, D.RUN = prepare.A, "council-2-dry"

SMALL = {
    "price": {"sessions": 20, "slots": 3, "deals": 4, "plain": 3, "payers": 4, "bar": 100000},
    "trick": {"gave": 20, "acting": 4, "calling": 4, "bar": 100000},
    "exam-kinds": {"sessions": 4, "hands": 60},
    "fresh": {"sessions": 4, "tables": 24, "hands": 60},
    "strong": {"sessions": 4, "hands": 60},
    "river-truth": {"numbers": 8}, "river-truth-b": {"numbers": 8}}
READ = {"price": 3, "gave": 20, "acting": 4, "calling": 4, "exam": 4, "weak": 4, "folk": 24, "strong": 4}
PLACES = {f"after-fresh--{x}" for x in ("formula.csv", "amateur.csv", "learned.csv", "gut.csv", "folk-000.jsonl")}


class DryRun(D.DryRun):
    def config(self) -> str:
        cfg, a = prepare.config(), self.a
        if not a.b:
            next(s for s in cfg["steps"] if s["name"] == "river-truth-b").update({"on": "no", "why off": "28 GB of the outside bot aren't fetched for a dry run without --b"})
        for n, f in cfg["files"].items():
            lab, at = {"big-tree": a.big, "second": a.second}[n], os.path.join(self.bucket, prepare.A.RUNS[n], "artifacts")
            os.makedirs(at, exist_ok=True)
            os.link(lab, os.path.join(at, f["file"])) if os.stat(lab).st_dev == os.stat(at).st_dev else shutil.copy(lab, os.path.join(at, f["file"]))
            f.update(bytes=os.path.getsize(lab), sha256=D.sha256_of(lab))
        for c in cfg["cards"].values():
            c.update(dir=a.cards, files={x: D.sha256_of(os.path.join(a.cards, x)) for x in c["files"]})
        cfg["engine"] = {**cfg["engine"], "path": self.src, "digest": D.tree_digest(self.src)["digest"]}
        cfg["cargo"] = {"path": D.CARGO, "env": D.RUST}
        for at in sorted({s["kit"] for s in prepare.load("steps.json")["steps"]}):       # as the bundle brings them: alone, away from the repository
            shutil.copytree(os.path.join(prepare.ROOT, at), os.path.join(self.kits, os.path.basename(at)), ignore=shutil.ignore_patterns("__pycache__"))
        for s in cfg["steps"]:
            if s["on"] == "yes":
                s["kit"]["dir"] = os.path.join(self.kits, os.path.basename(s["kit"]["dir"]))
            for r in s["runs"]:
                r["cmd"] += [y for k, v in SMALL[s["name"]].items() for y in ("--" + k, str(v))]
        prepare.S.check_config(cfg)
        path = os.path.join(self.root, D.RUN + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=1)
        return path

    def go(self) -> None:
        cfg, t0 = self.config(), time.time()
        p = self.machine("machine-1", cfg)

        def in_the_middle() -> bool:
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            return bool(PLACES & set(self.kept()))
        D.wait_for(in_the_middle, 2 * 3600, "the first of the fresh tables in the bucket", poll=0.2)
        os.killpg(p.pid, signal.SIGTERM)
        assert p.wait(timeout=300) == 0 and D.read_json(self.store, D.STATE) is None, "a stopped machine must not end the run"
        one, said = self.kept(), self.said("machine-1")
        assert PLACES - set(one), "it was over before it could be stopped"
        assert all(f"the known reading {k} is the same to the last digit, 20 sessions" in said for k in ("people", "councils")) and "minutes left under the cap" in said, said[-3000:]
        self.report["machine 1"] = {"seconds": round(time.time() - t0), "in the bucket when it was stopped": sorted(one), "steps": self.states(cfg)}
        shutil.rmtree(os.path.join(self.run, "machine-1", "checkpoints"))       # its disk goes with it: what comes back is the bucket's

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0 and (D.read_json(self.store, D.STATE) or {}).get("state") == "done", D.read_json(self.store, D.STATE)
        assert os.path.exists(os.path.join(self.run, "machine-2.deleted"))
        two, states = self.kept(), self.states(cfg)
        assert all(two[n] == one[n] for n in one if "--" in n), "a finished file was made again"
        assert {n for n, s in states.items() if s["state"] != "done"} == (set() if self.a.b else {"river-truth-b"}) and PLACES <= set(two), states
        self.report["machine 2"] = {"seconds": round(time.time() - t0), "steps": states}
        self.report["files"] = two
        got = os.path.join(self.root, "got")
        os.makedirs(got)
        for n in two:
            if not n.endswith(".bps"):
                shutil.copy(self.store.url(D.ARTIFACTS + n), got)
        prepare.read.PLAYED.update(READ)
        prepare.river.TABLES.update({n: (x[0], 8, x[2]) for n, x in prepare.river.TABLES.items()})
        prepare.read.sums.safe.__defaults__ = (float(SMALL["trick"]["bar"]),)        # the reader's bar as the machine's
        self.report["page"] = prepare.result(got).splitlines()
        assert not any("Not yet" in x or "No answer yet" in x or "ILLEGAL" in x for x in self.report["page"]), self.report["page"]

    def states(self, config: str) -> dict:
        with open(config, encoding="utf-8") as f:
            names = [s["name"] for s in json.load(f)["steps"]]
        there = self.kept()
        return {n: json.loads(self.read(f"after-{n}.json")) for n in names if f"after-{n}.json" in there}


def main() -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    p.add_argument("--root", required=True, help="a new folder outside the repo, with 8 GB free")
    for x in ("big", "second", "cards"):
        p.add_argument("--" + x, required=True)
    p.add_argument("--b", help="the outside bot's file and card tables, fetched before (an earlier run's work/outside-file). Without it the last step is off here")
    p.set_defaults(quick=False)
    d = DryRun(p.parse_args())
    d.prepare()
    try:
        d.go()
    finally:
        text = json.dumps(d.report, indent=1)
        with open(os.path.join(d.root, "report.json"), "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
