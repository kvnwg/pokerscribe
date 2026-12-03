"""A stand-in for the `blueprint` binary, for tools/smoke_test.py's tests: `size`, `bench` and
the trainer contract (`--config F --checkpoint-dir D [--resume] [--threads T]`) as the real one
prints and writes them (`engine/crates/blueprint/src/bin/blueprint.rs`), on a "training" that is
a hash chain over blocks of 1,000 iterations, so a run on one thread is repeatable to the bit and
a run on more threads is not (the threads' order), as in the real trainer.

Switches (environment), each a fault the smoke test must catch:
- FAKE_DRIFT=1: a resumed run's state is perturbed (a resume that isn't exact).
- FAKE_RISING=1: the change grows from one doubling to the next.
- FAKE_HUGE=1: `size` says the tree needs 10,000 GB.
- FAKE_SLEEP: seconds a block of 1,000 iterations takes (default 0.002).
"""
import hashlib
import json
import os
import signal
import sys
import time

BLOCK = 1000
STOP = {"asked": False}


def say(line, path=None):
    text = json.dumps(line)
    print(text, flush=True)
    if path:
        with open(path, "a") as f:
            f.write(text + "\n")


def rss():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    return 0


def hwm():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
    return 0


def args_of(items):
    out, flags, i = {}, set(), 0
    while i < len(items):
        if items[i] == "--resume":
            flags.add("resume")
            i += 1
        else:
            out[items[i].lstrip("-")] = items[i + 1]
            i += 2
    return out, flags


def size(a):
    b = int(a["buckets"])
    limp = a.get("limp")
    grow = 7.3 if limp == "everyone" else 1.0
    info_sets = 1_000_000 * b * grow
    slots = 2.1 * info_sets
    # Small fixed figures (the fake's arrays are tiny), a little above what a Python process
    # adds while it runs, so the memory reading passes as it does on a real run.
    dense = 10_000.0 if os.environ.get("FAKE_HUGE") else 0.05
    line = {"command": "size", "players": int(a["players"]), "stack_bb": int(a["stack"]),
            "menu": a["menu"], "info_sets": info_sets, "slots": slots,
            "decision_points": [1000, 2000, 3000, 4000],
            "memory_gb": {"regrets_and_sums": 0.05, "index_fresh": [0.001, 0.002],
                          "index_resumed": [0.001, 0.002], "dense": dense,
                          "checkpoint_file": 0.002, "dense_checkpoint_file": 0.002,
                          "strategy_file": 0.01}}
    if limp:
        line["limp"] = limp
    say(line)


def bench(a):
    spec = json.load(open(a["spec"]))
    speed = 150_000.0 if "dense" in spec["training"] else 100_000.0
    say({"command": "bench", "iterations_per_second": speed, "threads": int(a.get("threads", 4))})


def strategy_bytes(iterations, acc, seconds, spec):
    header = json.dumps({"format": 1, "iterations": iterations, "train_seconds": seconds,
                         "table": spec}).encode()
    body = hashlib.sha256(acc.encode()).digest() * 4
    return (b"PSBLUEP\n" + (1).to_bytes(4, "little") + len(header).to_bytes(4, "little") + header
            + body + b"\0" * 8)


def trainer(items):
    a, flags = args_of(items)
    config = json.load(open(a["config"]))
    spec, until = config["spec"], config["until"]
    threads = int(a.get("threads", spec["training"]["threads"]))
    d = a["checkpoint-dir"]
    os.makedirs(d, exist_ok=True)
    ckpt = os.path.join(d, "checkpoint.ckpt")
    stages = []
    if config.get("strategies"):
        s = config["strategies"]["first"]
        while s < until:
            stages.append(s)
            s *= config["strategies"]["factor"]
        stages.append(until)
    if "resume" in flags:
        if not os.path.exists(ckpt):
            print(f"--resume, but {ckpt} is not there", file=sys.stderr)
            return 1
        state = json.load(open(ckpt))
        # The seconds are the log's, not the checkpoint's (as the real run's log.jsonl).
        state["seconds"] = json.load(open(os.path.join(d, "log.json")))["seconds"]
        if os.environ.get("FAKE_DRIFT"):
            state["acc"] = hashlib.sha256((state["acc"] + "drift").encode()).hexdigest()
    else:
        state = {"iterations": 0, "acc": "seed-%d" % spec["training"]["seed"], "seconds": 0.0}
    signal.signal(signal.SIGTERM, lambda *_: STOP.update(asked=True))
    say({"event": "resumed" if state["iterations"] else "started", "iterations": state["iterations"],
         "target_iterations": until, "threads": threads, "stages": stages})
    sleep = float(os.environ.get("FAKE_SLEEP", "0.002"))

    def save():
        with open(ckpt + ".tmp", "w") as f:
            json.dump({"iterations": state["iterations"], "acc": state["acc"]}, f)
        os.replace(ckpt + ".tmp", ckpt)
        with open(os.path.join(d, "log.json"), "w") as f:
            json.dump({"seconds": state["seconds"]}, f)

    def stage():
        at = state["iterations"]
        name = f"strategy-{at}.bps"
        with open(os.path.join(d, name), "wb") as f:
            f.write(strategy_bytes(at, state["acc"], state["seconds"], spec))
        k = stages.index(at)
        change = None if k == 0 else (0.2 * (1.1 if os.environ.get("FAKE_RISING") else 0.8) ** k)
        say({"event": "stage", "iterations": at, "target_iterations": until, "strategy": name,
             "change": change, "export_seconds": 0.01, "resident_bytes": rss(),
             "peak_resident_bytes": hwm()}, os.path.join(d, "stages.jsonl"))

    while state["iterations"] < until:
        nxt = next((s for s in stages if s > state["iterations"]), until)
        started = time.time()
        while state["iterations"] < nxt and not STOP["asked"]:
            block = state["iterations"] // BLOCK
            noise = f"{os.getpid()}-{time.time_ns()}" if threads > 1 else ""
            state["acc"] = hashlib.sha256(f"{state['acc']}|{block}|{noise}".encode()).hexdigest()
            state["iterations"] += BLOCK
            time.sleep(sleep)
        took = time.time() - started
        state["seconds"] += took
        save()
        say({"iterations": state["iterations"], "target_iterations": until,
             "iterations_per_second": BLOCK / max(sleep, 1e-6), "resident_bytes": rss(),
             "save_seconds": 0.001, "stopped": STOP["asked"]})
        if STOP["asked"]:
            say({"event": "saved on SIGTERM", "iterations": state["iterations"], "target_iterations": until})
            return 75
        if state["iterations"] in stages:
            stage()
    with open(os.path.join(d, "strategy.bps"), "wb") as f:
        f.write(strategy_bytes(until, state["acc"], state["seconds"], spec))
    say({"event": "done", "iterations": until, "target_iterations": until,
         "train_seconds": state["seconds"], "peak_resident_bytes": hwm()})
    return 0


def main(argv):
    if argv and argv[0] == "size":
        return size(args_of(argv[1:])[0]) or 0
    if argv and argv[0] == "bench":
        return bench(args_of(argv[1:])[0]) or 0
    return trainer(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
