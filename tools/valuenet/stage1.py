"""Stage 1 of Phase 9 (``docs/research/runs/phase9/README.md``, sections 1, 2 and 5): from the
plan to O1, one step after another, each skipped when its files are already there, so a
stopped run goes on where it was.

    python -m tools.valuenet stage1 --plan docs/research/runs/phase9/phase9.json \\
        --work WORK --out OUT [--engine engine/target/release] [--threads T]

1. ``data``: the data job (``search valuedata``) on the plan's ``data`` config, in WORK.
2. ``arrays``: T's arrays (``search netdata``) in WORK/arrays; ``t.json`` is copied to OUT.
3. ``t``: T in each of ``networks.t_sizes``, seed ``networks.seeds[size]`` (OUT/t-SIZE.psvnet
   and its training report, ``.json``); the size kept by section 1's rule (``choose``).
4. ``curve``: the kept size again on the first ``networks.learning_curve_first`` rows
   (OUT/t-SIZE-firstN.psvnet), for the learning curve and Stage 1+'s rule.
5. ``t_test``, ``noise``: T's error on its test set; the label noise.
6. ``f_labels``: F's labels, T averaged over the turn card (``search netvalues``) at the
   harvested training states and the random states of ``networks.f_states.random_seed``, in
   WORK/arrays as ``f-train``; ``f-train.json`` is copied to OUT.
7. ``f``: F in each of ``networks.f_sizes``, the same seeds and rule.
8. ``o1``: O1 with the kept F (``search o1``, OUT/o1).
9. OUT/stage1.json and OUT/stage1.md: every step's figures and what comes next by the plan's
   rules. ``docs/research/runs/phase9/gate.py`` reads every decision again from OUT.

The large files (the data job's, the arrays) stay in WORK; OUT holds what is read and kept.
"""
from __future__ import annotations

import collections
import glob
import hashlib
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STEPS = ["data", "arrays", "t", "curve", "t_test", "noise", "f_labels", "f", "o1", "report"]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path: Path):
    return json.loads(Path(path).read_text())


def print_now(line: str):
    """The default log: standard output, flushed at once (it is usually a file)."""
    print(line, flush=True)


class Run:
    def __init__(self, plan_path: Path, work: Path, out: Path, engine: Path, threads: int | None,
                 log=print_now):
        self.plan_path, self.plan = Path(plan_path), read(plan_path)
        self.work, self.out, self.engine, self.threads = Path(work), Path(out), Path(engine), threads
        self.arrays = self.work / "arrays"
        self.log = log
        self.net = self.plan["networks"]
        for d in (self.work, self.out):
            d.mkdir(parents=True, exist_ok=True)

    # -- running things ---------------------------------------------------------------------
    def say(self, **line):
        self.log(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **line}))

    def search(self, *args: str) -> str:
        """Runs ``search ARGS`` and returns its standard output. Each line the command writes
        to standard error (the data job's progress, one JSON object a line) goes to the log as
        it comes, as ``{"time", "engine"}``, so a data job of hours is not silent; the last
        lines are in the error if the command fails."""
        cmd = [str(self.engine / "search"), *args]
        if self.threads:
            cmd += ["--threads", str(self.threads)]
        self.say(run=" ".join(cmd))
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        last = collections.deque(maxlen=40)

        def relay():
            for line in p.stderr:
                line = line.rstrip("\n")
                last.append(line)
                try:
                    said = json.loads(line)
                except ValueError:
                    said = line
                self.say(engine=said)

        t = threading.Thread(target=relay, daemon=True)
        t.start()
        out = p.stdout.read()
        p.wait()
        t.join()
        if p.returncode != 0:
            raise RuntimeError(f"{' '.join(cmd)} exited {p.returncode}: {chr(10).join(last)[-2000:]}")
        return out

    def valuenet(self, *args: str) -> dict:
        """``python -m tools.valuenet ARGS`` in this process; its last output line, as JSON."""
        from .__main__ import main
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(list(args))
        if code != 0:
            raise RuntimeError(f"tools.valuenet {' '.join(args)} exited {code}")
        lines = [l for l in buf.getvalue().splitlines() if l.strip()]
        return json.loads(lines[-1])

    # -- the steps --------------------------------------------------------------------------
    def data(self):
        config = self.work / "data.json"
        text = json.dumps(self.plan["data"], indent=1) + "\n"
        if config.exists() and json.loads(config.read_text()) != self.plan["data"]:
            raise RuntimeError(f"{config} is another plan's data job: a new WORK folder is needed")
        if not config.exists():
            config.write_text(text)
        if (self.work / "manifest.json").exists():
            return
        self.search("valuedata", "--config", str(config), "--work", str(self.work))

    def arrays_step(self):
        if not (self.arrays / "t.json").exists():
            self.search("netdata", "--work", str(self.work), "--out", str(self.arrays))
        shutil.copyfile(self.arrays / "t.json", self.out / "t.json")

    def train(self, kind: str, prefix: str, data_set: str, size: str, first: int = 0) -> Path:
        name = f"{prefix}-{size}" + (f"-first{first}" if first else "")
        out = self.out / f"{name}.psvnet"
        if out.exists() and Path(str(out) + ".json").exists():
            return out
        t = self.net["training"]
        args = ["train", "--data", str(self.arrays), "--set", data_set, "--hidden",
                ",".join(str(h) for h in self.net["sizes"][size]), "--seed", str(self.net["seeds"][size]),
                "--kind", kind, "--out", str(out), "--epochs", str(t["epochs"]),
                "--patience", str(t["patience"]), "--lr-patience", str(t["lr_patience"]),
                "--batch", str(t["batch"]), "--lr", str(t["lr"]), "--huber-delta", str(t["huber_delta"]),
                "--best-response-weight", str(t.get("best_response_weight", 1.0)), "--quiet"]
        if first:
            args += ["--first", str(first)]
        if self.threads:
            args += ["--threads", str(self.threads)]
        self.say(step="train", net=name)
        self.valuenet(*args)
        return out

    def choose(self, prefix: str, sizes: list[str]) -> str:
        from .train import choose_size
        losses = {s: read(self.out / f"{prefix}-{s}.psvnet.json")["best_validation_loss"] for s in sizes}
        return choose_size(losses, [s for s in self.net["order"] if s in losses], self.net["within"])

    def t_rows(self) -> int:
        return int(read(self.arrays / "t.json")["rows"]["train"])

    def curve_first(self) -> int:
        """The learning curve's first rows, or 0 when the set has no more rows than that."""
        first = int(self.net["learning_curve_first"])
        return first if first < self.t_rows() else 0

    def f_states(self) -> list[Path]:
        fs = self.net["f_states"]
        files = [self.work / f"{fs['harvested']}.pbs"]
        files += [Path(p) for p in sorted(glob.glob(str(self.work / f"random-train-{fs['random_seed']}-*.pbs")))]
        missing = [str(f) for f in files if not f.exists()]
        if missing or len(files) < 2:
            raise RuntimeError(f"F's states: missing {missing or 'the random states'}")
        return files

    def f_labels(self, t_net: Path):
        if not (self.arrays / "f-train.json").exists():
            best = self.plan["data"]["solve"].get("best_response", True)
            self.search("netvalues", "--net", str(t_net), "--states", ",".join(str(f) for f in self.f_states()),
                        "--prune", str(self.plan["data"]["solve"]["prune"]), "--out", str(self.arrays),
                        "--name", "f-train", "--best-response", "on" if best else "off")
        shutil.copyfile(self.arrays / "f-train.json", self.out / "f-train.json")

    def o1(self, f_net: Path):
        if not (self.out / "o1" / "o1.json").exists():
            self.search("o1", "--work", str(self.work), "--net", str(f_net), "--out", str(self.out / "o1"))
        return read(self.out / "o1" / "o1.json")

    # -- the whole stage --------------------------------------------------------------------
    def run(self, until: str = "report") -> dict:
        stop = STEPS.index(until)
        r: dict = {"plan": str(self.plan_path), "plan_sha256": sha256_file(self.plan_path)}
        self.say(step="data")
        self.data()
        r["manifest_sha256"] = sha256_file(self.work / "manifest.json")
        if stop < 1:
            return r
        self.say(step="arrays")
        self.arrays_step()
        r["t_arrays"] = read(self.out / "t.json")
        if stop < 2:
            return r
        for s in self.net["t_sizes"]:
            self.train("turn", "t", "t-train", s)
        r["t"] = self.sizes("t", self.net["t_sizes"])
        t_size = r["t"]["chosen"]
        t_net = self.out / f"t-{t_size}.psvnet"
        if stop < 3:
            return r
        first = self.curve_first()
        if first:
            self.train("turn", "t", "t-train", t_size, first=first)
            lc = read(self.out / f"t-{t_size}-first{first}.psvnet.json")
            loss_first, loss_all = lc["best_validation_loss"], r["t"]["sizes"][t_size]["best_validation_loss"]
            r["curve"] = {"size": t_size, "first": first, "rows_first": lc["train_rows"],
                          "rows_all": r["t"]["sizes"][t_size]["train_rows"],
                          "loss_first": loss_first, "loss_all": loss_all,
                          "drop": 1 - loss_all / loss_first if loss_first > 0 else None}
        else:
            r["curve"] = {"size": t_size, "first": None,
                          "why": f"the set has {self.t_rows()} training rows, not more than "
                                 f"{self.net['learning_curve_first']}"}
        if stop < 4:
            return r
        if not (self.out / "t-test.json").exists():
            (self.out / "t-test.json").write_text(json.dumps(
                self.valuenet("evaluate", "--net", str(t_net), "--data", str(self.arrays), "--set", "t-test"), indent=1))
        r["t_test"] = read(self.out / "t-test.json")
        if stop < 5:
            return r
        if not (self.out / "noise.json").exists():
            (self.out / "noise.json").write_text(json.dumps(
                self.valuenet("noise", "--data", str(self.arrays)), indent=1))
        r["noise"] = read(self.out / "noise.json")
        if stop < 6:
            return r
        self.say(step="f_labels")
        self.f_labels(t_net)
        r["f_arrays"] = {k: v for k, v in read(self.out / "f-train.json").items() if k != "net"}
        if stop < 7:
            return r
        for s in self.net["f_sizes"]:
            self.train("flop_end", "f", "f-train", s)
        r["f"] = self.sizes("f", self.net["f_sizes"])
        if stop < 8:
            return r
        self.say(step="o1")
        r["o1"] = self.o1(self.out / f"f-{r['f']['chosen']}.psvnet")
        if stop < 9:
            return r
        r["next"] = next_step(r, self.plan)
        (self.out / "stage1.json").write_text(json.dumps(r, indent=1))
        (self.out / "stage1.md").write_text(markdown(r, self.plan))
        self.say(step="done", next=r["next"])
        return r

    def sizes(self, prefix: str, sizes: list[str]) -> dict:
        out = {}
        for s in sizes:
            rep = read(self.out / f"{prefix}-{s}.psvnet.json")
            out[s] = {k: rep[k] for k in ("parameters", "train_rows", "validation_rows", "best_epoch",
                                           "best_validation_loss", "validation_error", "seconds")}
            out[s]["epochs"] = len(rep["epochs"])
            out[s]["data_sha256"] = rep["net"]["data_sha256"]
        return {"sizes": out, "chosen": self.choose(prefix, sizes)}


def next_step(r: dict, plan: dict) -> dict:
    """What the plan's rules say after Stage 1 (sections 5, 6 and 8)."""
    o1 = r["o1"]
    drop = (r.get("curve") or {}).get("drop")
    if o1.get("passes"):
        return {"o1": "passes", "then": "Stage 2 (O2, the pilot, G1, G2), within its cap"}
    steep = drop is not None and drop >= plan["stage1_plus"]["loss_drop"]
    if steep:
        return {"o1": "fails", "then": "Stage 1+ is proposed (its rule: O1 failed and T's loss on all "
                                     f"its rows was {drop:.1%} below its loss on the first ones); "
                                     "it runs only if Kevin approves it"}
    return {"o1": "fails", "then": "stop the value-network line: O1 failed and the learning curve is "
                                   f"flat ({'no curve' if drop is None else f'{drop:.1%} drop'}); back to Kevin"}


def markdown(r: dict, plan: dict) -> str:
    lines = ["# Phase 9, Stage 1: the networks and O1", ""]
    ta = r["t_arrays"]["rows"]
    lines += [f"T's arrays: {ta['train']:,} training rows, {ta['test']:,} test, {ta['noise']:,} "
              f"solved again for the label noise.", ""]
    for key, title in (("t", "T, the turn network"), ("f", "F, the flop-end network")):
        x = r[key]
        lines += [f"{title} (kept: {x['chosen']}):", "",
                  "| Size | Parameters | Training rows | Epochs | Best epoch | Validation loss | Validation error | Seconds |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for s, v in x["sizes"].items():
            lines.append(f"| {s} | {v['parameters']:,} | {v['train_rows']:,} | {v['epochs']} | {v['best_epoch']} | "
                         f"{v['best_validation_loss']:.6g} | {v['validation_error']:.6g} | {v['seconds']:,.0f} |")
        lines.append("")
    c = r["curve"]
    if c.get("first"):
        lines += [f"Learning curve ({c['size']}): validation loss {c['loss_first']:.6g} on the first "
                  f"{c['rows_first']:,} rows, {c['loss_all']:.6g} on all {c['rows_all']:,}: "
                  f"{c['drop']:.1%} lower.", ""]
    else:
        lines += [f"Learning curve: not run ({c['why']}).", ""]
    t, n = r["t_test"], r["noise"]
    lines += [f"T on its test set: error {t['error']:.6g} ± {t['se'] or 0:.2g} over {t['rows']:,} rows. "
              f"Label noise: {n.get('mean', float('nan')):.6g} (max {n.get('max', float('nan')):.6g}) "
              f"over {n['examples']} examples.", ""]
    o = r["o1"]
    lanes = o.get("lane_errors") or []
    lines += ["O1, F against the leaf tables' lane 0 on the harvested test states (range-weighted "
              "squared error against the solves' flop-end estimate):", "",
              f"- States: {o['states']:,}. F: {o['f_error']:.6g}. Lane 0: {lanes[0] if lanes else float('nan'):.6g}. "
              f"Best lane for each state: {o['best_lane_error']:.6g}.",
              f"- F minus lane 0: {o['difference']:+.6g} ± {o['se']:.2g} (sd {o['sd']:.3g}), z {o['z']:+.2f}: "
              f"**{'passes' if o['passes'] else 'does not pass'}** (z <= {plan['o1']['pass_z']}).", "",
              f"Next: {r['next']['then']}.", ""]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    import argparse
    p = argparse.ArgumentParser(prog="python -m tools.valuenet stage1", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--plan", required=True)
    p.add_argument("--work", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--engine", default=str(REPO / "engine" / "target" / "release"))
    p.add_argument("--threads", type=int)
    p.add_argument("--until", choices=STEPS, default="report")
    a = p.parse_args(argv)
    r = Run(Path(a.plan), Path(a.work), Path(a.out), Path(a.engine), a.threads).run(a.until)
    print(json.dumps({"next": r.get("next"), "out": a.out}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
