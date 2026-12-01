"""Stage 1 of Phase 9 (``docs/research/runs/phase9/README.md``, sections 1, 2 and 5): from the
plan to O1, one step after another, each skipped when its files are already there, so a
stopped run goes on where it was.

    python -m tools.valuenet stage1 --plan docs/research/runs/phase9/phase9.json \\
        --work WORK --out OUT [--engine engine/target/release] [--threads T]

On the cloud machine it runs under the ``tools/cloud`` trainer contract as
``python3 -m tools.valuenet.job`` (``job.py``), with WORK and OUT one folder.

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
8. ``o1``: O1 with the kept F (``search o1`` in WORK/o1; its ``o1.jsonl`` and ``o1.json`` are
   copied to OUT).
9. OUT/stage1.json and OUT/stage1.md: every step's figures and what comes next by the plan's
   rules. ``docs/research/runs/phase9/gate.py`` reads every decision again from OUT.

The large files (the data job's, the arrays) stay in WORK; OUT holds what is read and kept.
Every file is written whole and then renamed, so a stop leaves no half file under its own name.
``--engine`` is the folder with the engine's ``search``, or that program itself.

**A stop** (``Run.stop``, from a SIGTERM handler): the engine command running gets SIGTERM
(the data job saves its unit and ends within a second; the others are only cut off), then
``Stopped`` is raised; with no command running (training, in this process), at once. The step
given up is done again at the next start; nothing finished is.
"""
from __future__ import annotations

import collections
import glob
import hashlib
import io
import json
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import netfile

REPO = Path(__file__).resolve().parents[2]
STEPS = ["data", "arrays", "t", "curve", "t_test", "noise", "f_labels", "f", "o1", "report"]
#: ``Run.child`` while an engine command is being started.
STARTING = "starting"


class Stopped(BaseException):
    """Stage 1 was asked to stop (SIGTERM): the step being run is given up. A BaseException, so
    that no ``except Exception`` on the way takes it for a failure."""


class Refused(RuntimeError):
    """Stage 1 won't run here (another plan's data job in WORK, no engine)."""


def copy_whole(src: Path, dst: Path) -> None:
    """Copies ``src`` to ``dst`` whole, then renamed (``netfile.write_text``'s ``.part`` name)."""
    tmp = Path(dst).with_name(Path(dst).name + ".part")
    shutil.copyfile(src, tmp)
    tmp.replace(dst)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path: Path):
    return json.loads(Path(path).read_text())


class LineRelay(io.TextIOBase):
    """A standard output that hands each whole line written to it to ``relay`` and keeps it."""

    def __init__(self, relay):
        self.relay, self.part, self.lines = relay, "", []

    def writable(self) -> bool:
        return True

    def write(self, text: str) -> int:
        self.part += text
        while "\n" in self.part:
            line, self.part = self.part.split("\n", 1)
            if line.strip():
                self.lines.append(line)
                self.relay(line)
        return len(text)


def print_now(line: str):
    """The default log: standard output, flushed at once (it is usually a file)."""
    print(line, flush=True)


class Run:
    def __init__(self, plan_path: Path, work: Path, out: Path, engine: Path, threads: int | None,
                 log=print_now, on_step=None):
        self.plan_path, self.plan = Path(plan_path), read(plan_path)
        self.work, self.out, self.engine, self.threads = Path(work), Path(out), Path(engine), threads
        self.search_bin = self.engine if self.engine.is_file() else self.engine / "search"
        self.arrays = self.work / "arrays"
        self.log = log
        self.on_step = on_step
        self.net = self.plan["networks"]
        self.child = None
        self.stop_asked = False
        self.finished = False
        for d in (self.work, self.out):
            d.mkdir(parents=True, exist_ok=True)

    # -- running things ---------------------------------------------------------------------
    def say(self, **line):
        self.log(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **line}))

    def at(self, step: str):
        """The step starting now: in the log, and to ``on_step(its number, its name)``."""
        self.say(step=step)
        if self.on_step:
            self.on_step(STEPS.index(step), step)

    def stop(self):
        """Asks the run to stop (a SIGTERM handler calls it, in the main thread). An engine
        command running gets SIGTERM and ``search`` raises ``Stopped`` when it has ended; with
        none running, ``Stopped`` is raised here, in whatever Python was doing. Only the first
        request raises: a stop comes as two SIGTERMs (the system's to every process, then the
        supervisor's), and the second must not cut the first one's way out short. Once the
        whole stage is done, a stop changes nothing."""
        if self.finished:
            return
        first = not self.stop_asked
        self.stop_asked = True
        child = self.child
        if child is STARTING:
            return                          # search() looks at stop_asked once it has started
        if child is not None:
            try:
                child.send_signal(signal.SIGTERM)
            except ProcessLookupError:
                pass
            return
        if first:
            raise Stopped()

    def search(self, *args: str) -> str:
        """Runs ``search ARGS`` and returns its standard output. Each line the command writes
        to standard error (the data job's progress, one JSON object a line) goes to the log as
        it comes, as ``{"time", "engine"}``, so a data job of hours is not silent; the last
        lines are in the error if the command fails."""
        cmd = [str(self.search_bin), *args]
        if self.threads:
            cmd += ["--threads", str(self.threads)]
        if self.stop_asked:
            raise Stopped()
        self.say(run=" ".join(cmd))
        last = collections.deque(maxlen=40)
        self.child = STARTING
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            self.child = p
            if self.stop_asked:
                p.send_signal(signal.SIGTERM)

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
        finally:
            self.child = None
        if self.stop_asked:
            self.say(stopped=" ".join(cmd), exit=p.returncode)
            raise Stopped()
        if p.returncode != 0:
            raise RuntimeError(f"{' '.join(cmd)} exited {p.returncode}: {chr(10).join(last)[-2000:]}")
        return out

    def valuenet(self, *args: str) -> dict:
        """``python -m tools.valuenet ARGS`` in this process; its last output line, as JSON.
        Each line it writes (training's, one an epoch) goes to the log as it comes, as
        ``{"time", "valuenet"}``, so the hours of F's training are not silent."""
        from .__main__ import main
        import contextlib
        real = sys.stdout

        def relay(line: str):
            try:
                said = json.loads(line)
            except ValueError:
                said = line
            with contextlib.redirect_stdout(real):
                self.say(valuenet=said)

        out = LineRelay(relay)
        with contextlib.redirect_stdout(out):
            code = main(list(args))
        if code != 0:
            raise RuntimeError(f"tools.valuenet {' '.join(args)} exited {code}")
        return json.loads(out.lines[-1])

    # -- the steps --------------------------------------------------------------------------
    def data(self):
        config = self.work / "data.json"
        text = json.dumps(self.plan["data"], indent=1) + "\n"
        if config.exists() and json.loads(config.read_text()) != self.plan["data"]:
            raise Refused(f"{config} is another plan's data job: a new WORK folder is needed")
        if not config.exists():
            netfile.write_text(config, text)
        if (self.work / "manifest.json").exists():
            return
        self.search("valuedata", "--config", str(config), "--work", str(self.work))

    def arrays_step(self):
        if not (self.arrays / "t.json").exists():
            self.search("netdata", "--work", str(self.work), "--out", str(self.arrays))
        copy_whole(self.arrays / "t.json", self.out / "t.json")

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
                "--best-response-weight", str(t.get("best_response_weight", 1.0))]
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
        copy_whole(self.arrays / "f-train.json", self.out / "f-train.json")

    def o1(self, f_net: Path):
        """O1 in WORK/o1, then its two files in OUT (o1.json last: it says O1 is done)."""
        if not (self.out / "o1.json").exists():
            scratch = self.work / "o1"
            if not (scratch / "o1.json").exists():
                self.search("o1", "--work", str(self.work), "--net", str(f_net), "--out", str(scratch))
            copy_whole(scratch / "o1.jsonl", self.out / "o1.jsonl")
            copy_whole(scratch / "o1.json", self.out / "o1.json")
        return read(self.out / "o1.json")

    # -- the whole stage --------------------------------------------------------------------
    def run(self, until: str = "report") -> dict:
        stop = STEPS.index(until)
        r: dict = {"plan": str(self.plan_path), "plan_sha256": sha256_file(self.plan_path)}
        self.at("data")
        self.data()
        r["manifest_sha256"] = sha256_file(self.work / "manifest.json")
        if stop < 1:
            return r
        self.at("arrays")
        self.arrays_step()
        r["t_arrays"] = read(self.out / "t.json")
        if stop < 2:
            return r
        self.at("t")
        for s in self.net["t_sizes"]:
            self.train("turn", "t", "t-train", s)
        r["t"] = self.sizes("t", self.net["t_sizes"])
        t_size = r["t"]["chosen"]
        t_net = self.out / f"t-{t_size}.psvnet"
        if stop < 3:
            return r
        self.at("curve")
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
        self.at("t_test")
        if not (self.out / "t-test.json").exists():
            netfile.write_text(self.out / "t-test.json", json.dumps(
                self.valuenet("evaluate", "--net", str(t_net), "--data", str(self.arrays), "--set", "t-test"), indent=1))
        r["t_test"] = read(self.out / "t-test.json")
        if stop < 5:
            return r
        self.at("noise")
        if not (self.out / "noise.json").exists():
            netfile.write_text(self.out / "noise.json", json.dumps(
                self.valuenet("noise", "--data", str(self.arrays)), indent=1))
        r["noise"] = read(self.out / "noise.json")
        if stop < 6:
            return r
        self.at("f_labels")
        self.f_labels(t_net)
        r["f_arrays"] = {k: v for k, v in read(self.out / "f-train.json").items() if k != "net"}
        if stop < 7:
            return r
        self.at("f")
        for s in self.net["f_sizes"]:
            self.train("flop_end", "f", "f-train", s)
        r["f"] = self.sizes("f", self.net["f_sizes"])
        if stop < 8:
            return r
        self.at("o1")
        r["o1"] = self.o1(self.out / f"f-{r['f']['chosen']}.psvnet")
        if stop < 9:
            return r
        self.at("report")
        r["next"] = next_step(r, self.plan)
        netfile.write_text(self.out / "stage1.md", markdown(r, self.plan))
        netfile.write_text(self.out / "stage1.json", json.dumps(r, indent=1))
        self.finished = True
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
