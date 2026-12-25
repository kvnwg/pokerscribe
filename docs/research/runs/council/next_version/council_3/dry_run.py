"""The rented job council-3, whole and small, on a free container ($0)::

    python3 docs/research/runs/council/next_version/council_3/dry_run.py --root DIR --big BIG.bps --practised FILE2.bps --second FILE.bps --cards K10

It runs the real job (``tools/exam/steps.py``) under the real cloud supervisor. The commands, their order, the build and the reader are the launch's own.

What stands in for what:
- ``big-tree``: BIG.bps, a few minutes of the same trainer in the same tree (``six-mwi``, merged limps, 128 hands a deal, lean storage), with the 10 card groups a street of K10;
- the second file: FILE2.bps, a few minutes in the same tree with the same card groups, with weak players in the practice (``weak_seats``);
- the second stranger: FILE.bps, a whole lab file on the same card tables;
- the lab's page: ``PAGE`` below, both forms, so that every command is played with all four councils;
- the bucket: a local folder. The machine: this container;
- the sizes: ``SMALL``. So few sessions prove nothing, so the bars are out of the way here. The known reading has its full size.

Machine 1 builds, repeats the known reading, lets a small BR6 learn, works out the prices, plays the trick, and is stopped as Google stops a Spot machine while the fresh tables play. Machine 2
starts with an empty disk and goes on. As the rented machine starts the job, with Debian 12's Python, no HOME and the system's PATH:
``env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin python3.11 docs/research/runs/council/next_version/council_3/dry_run.py ...``. Nothing here says how strong or how fast anything is. Writes ``report.json`` in DIR and prints it."""
import argparse
import json
import os
import shutil
import signal
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prepare  # noqa: E402

D = prepare.module("after_dry_run", os.path.join(prepare.AFTER, "dry_run.py"))
D.prepare, D.RUN = prepare.A, "council-3-dry"

PAGE = {"passed": "yes", "form": "T and V", "practised with": "GR", "p": "0.2", "lab's c": "0.05", "lab's P": "0.18", "attackers": {"fcpa6": "+7.5 ± 1.1", "off6": "+10.8 ± 1.1", "trap6": "-0.5 ± 1.1"}}
BR6 = {"--iterations": "400000", "--linear": "13333,200000", "--value-hands": "40000", "--seed": "1318770", "--value-seed": "1318770"}
SMALL = {
    "plain": {"deals": 40},
    "br6": {"sessions": 4},
    "price": {"sessions": 20, "slots": 3, "deals": 4, "payers": 4, "lone-deals": 6, "bar": 100000},
    "trick": {"gave": 20, "acting": 4, "calling": 4, "bar": 100000},
    "fresh": {"sessions": 4, "hands": 60},
    "strong": {"sessions": 4, "alone": 8, "hands": 60},
    "seats": {"sessions": 4, "turned": 4, "hands": 60},
    "exam-kinds": {"sessions": 4, "hands": 60},
    "river-truth": {"numbers": 8}, "river-truth-b": {"numbers": 8}}
READ = {"fresh": 4, "strong": 4, "alone": 8, "seats": 4, "turned": 4, "exam": 4}
PLACES = {f"after-fresh--{x}-000.csv" for x in ("formula", "amateur", "learned", "folk", "gut")}


class DryRun(D.DryRun):
    def config(self) -> str:
        a, real = self.a, prepare.load
        labs = {"big-tree": a.big, "second": a.second, prepare.SECOND: a.practised}
        page = {**real("lab.json"), **PAGE, "file": {"run": "dry-practice", "file": "practised.bps", "bytes": str(int(prepare.BIG_TREE)), "sha256": "0" * 64}}
        prepare.load = lambda n: json.loads(json.dumps(page)) if n == "lab.json" else real(n)
        cfg, runs = prepare.config(), {**prepare.A.RUNS, prepare.SECOND: "dry-practice"}
        if not a.b:
            next(s for s in cfg["steps"] if s["name"] == "river-truth-b").update({"on": "no", "why off": "28 GB of the outside bot aren't fetched for a dry run without --b"})
        for n, f in cfg["files"].items():
            at = os.path.join(self.bucket, runs[n], "artifacts")
            os.makedirs(at, exist_ok=True)
            os.link(labs[n], os.path.join(at, f["file"])) if os.stat(labs[n]).st_dev == os.stat(at).st_dev else shutil.copy(labs[n], os.path.join(at, f["file"]))
            f.update(bytes=os.path.getsize(labs[n]), sha256=D.sha256_of(labs[n]))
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
                if "respond" in r["cmd"]:
                    r["cmd"] = D.rows(r["cmd"], **BR6)
                elif "ready" not in r["cmd"]:
                    r["cmd"] += [y for k, v in SMALL[s["name"]].items() for y in ("--" + k, str(v))]
            if s.get("gb"):
                s["gb"] = a.gb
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
        assert "the known reading councils is the same to the last digit, 30 sessions" in said and "minutes left under the cap" in said, said[-3000:]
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
        read, theirs = prepare.module("council_3_read", os.path.join(HERE, "read.py")), prepare.module
        read.PLAYED.update(READ)
        prepare.module = lambda name, path: read if name == "council_3_read" else theirs(name, path)
        prepare.river.TABLES.update({n: (x[0], 8, x[2]) for n, x in prepare.river.TABLES.items()})
        self.report["page"] = prepare.result(got).splitlines()
        assert not any("Not yet" in x or "NOT YET" in x or "ILLEGAL" in x for x in self.report["page"]), self.report["page"]

    def states(self, config: str) -> dict:
        with open(config, encoding="utf-8") as f:
            names = [s["name"] for s in json.load(f)["steps"]]
        there = self.kept()
        return {n: json.loads(self.read(f"after-{n}.json")) for n in names if f"after-{n}.json" in there}


def main() -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    p.add_argument("--root", required=True, help="a new folder outside the repo, with 10 GB free")
    for x in ("big", "practised", "second", "cards"):
        p.add_argument("--" + x, required=True)
    p.add_argument("--b", help="the outside bot's file and card tables, fetched before (an earlier run's work/outside-file). Without it the last step is off here")
    p.add_argument("--gb", type=float, default=9.0, help="the memory that must be free for the small BR6")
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
