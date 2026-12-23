"""Part 6's match, R against E (PREREG.md here), played in shards of ``compare.py``:

    python run_p6.py pilot  --files DIR [--workers 4] [--python PY]
    python run_p6.py judged --files DIR --hands N [--workers 4] [--python PY]

DIR holds the run's files: ``B.bps`` (the shared blueprint), ``k10/`` (its bucket tables),
``Rx.leaf`` and ``Rx.pfleaf`` (the representative tables keyed by decision point,
``leaf_rep report --expand``), ``E.leaf`` and ``E.pfleaf`` (the tables at every member). Each
shard is

    python tools/compare.py R HANDS --base E --tables TABLE --seed SEED --first-hand H --jobs 1
        --save OUT/NAME.json

run from the repository's root, up to four at a time: a shard starts only while the machine
has at least ``--min-free-gb`` (default 4) available and 60 s after the last start, so the
shards running have grown before another joins (lab shards were killed by the memory limit with
four at once, ``../../b_lab/pf_b/PLAN.md``). The pilot is one shard of 120 hands a table on
1,302,905 (``p-<table>``); the judged run is N hands a table in shards of 600
(``t-<table>-<kkk>``, hands 600k to 600k + 599) on 1,302,906 + the table's place in
``TUNING_TABLES``. Results go to ``results/<step>/``: ``NAME.json`` (compare.py's --save),
``NAME.out``, ``NAME.err``, and ``NAME.done.json`` written last (the command, exit, seconds, CPU,
peak memory, the json file's sha256). A shard with a done file is skipped, so a stopped run goes
on with the same command; a shard that fails or is killed is played again from its start, alone
once the others are done (up to two more times), and its partial files are replaced, never
joined. The memory guard changes only the order and overlap of shards, never a result.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, *[".."] * 6))
TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
PILOT_SEED = 1302905
JUDGED_SEED = 1302906
PILOT_HANDS = 120
SHARD_HANDS = 600


def arm(files: str, leaf: str, pfleaf: str) -> str:
    """The search agent with the given tables (PREREG.md, "The match")."""
    j = lambda n: os.path.join(files, n)  # noqa: E731
    return (f"search6:{j('B.bps')}?tables={j('k10')}&read=never-all-in+near-all-in"
            f"&leaf={j(leaf)}&preflop=two&pf-leaf={j(pfleaf)}&map=1")


def arms(files: str) -> tuple:
    return arm(files, "Rx.leaf", "Rx.pfleaf"), arm(files, "E.leaf", "E.pfleaf")


def shards(step: str, hands: int) -> list:
    """(name, table, seed, first hand, hands) of every shard of the step."""
    if step == "pilot":
        return [(f"p-{t}", t, PILOT_SEED, 0, PILOT_HANDS) for t in TABLES]
    if hands <= 0 or hands % SHARD_HANDS:
        raise SystemExit(f"--hands {hands}: a positive multiple of {SHARD_HANDS}")
    return [(f"t-{t}-{k:03d}", t, JUDGED_SEED + i, k * SHARD_HANDS, SHARD_HANDS)
            for k in range(hands // SHARD_HANDS) for i, t in enumerate(TABLES)]


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def available_gb() -> float:
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / 1024 / 1024
    return 0.0


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("step", choices=["pilot", "judged"])
    p.add_argument("--files", required=True)
    p.add_argument("--hands", type=int, default=0)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--python", default=sys.executable)
    p.add_argument("--min-free-gb", type=float, default=4.0)
    a = p.parse_args()
    files = os.path.abspath(a.files)
    r, e = arms(files)
    out = os.path.join(HERE, "results", a.step)
    os.makedirs(out, exist_ok=True)
    todo = [s for s in shards(a.step, a.hands)
            if not os.path.exists(os.path.join(out, f"{s[0]}.done.json"))]
    log = open(os.path.join(out, "run.log"), "a")

    def say(text: str) -> None:
        log.write(f"{now()} {text}\n")
        log.flush()

    say(f"{a.step}: {len(todo)} shards to play")
    running = {}
    tries = {}
    failed = []
    last_start = 0.0

    def start(shard) -> None:
        nonlocal last_start
        name, table, seed, first, hands = shard
        cmd = [a.python, os.path.join(ROOT, "tools", "compare.py"), r, str(hands),
               "--base", e, "--tables", table, "--seed", str(seed), "--first-hand",
               str(first), "--jobs", "1", "--shared-cards", "--save", os.path.join(out, f"{name}.json")]
        for ext in (".json", ".out", ".err", ".done.json"):
            path = os.path.join(out, name + ext)
            if os.path.exists(path):
                os.remove(path)
        so = open(os.path.join(out, f"{name}.out"), "w")
        se = open(os.path.join(out, f"{name}.err"), "w")
        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=so, stderr=se, stdin=subprocess.DEVNULL)
        running[proc.pid] = (shard, cmd, time.time(), now(), so, se)
        tries[name] = tries.get(name, 0) + 1
        last_start = time.time()
        say(f"start {name} pid {proc.pid} (try {tries[name]}, {available_gb():.1f} GB free)")

    while todo or running or failed:
        if not todo and not running:
            # The failed shards, one at a time, alone.
            shard = failed.pop(0)
            if tries[shard[0]] >= 3:
                say(f"GAVE UP {shard[0]} after {tries[shard[0]]} tries")
                continue
            start(shard)
        while todo and len(running) < a.workers:
            if running and (time.time() - last_start < 60 or available_gb() < a.min_free_gb):
                break
            start(todo.pop(0))
        if todo and len(running) < a.workers:
            # Waiting for memory or time: wake up for a finished shard or in 10 s.
            pid, status, usage = os.wait4(-1, os.WNOHANG)
            if pid == 0:
                time.sleep(10)
                continue
        else:
            pid, status, usage = os.wait4(-1, 0)
        if pid not in running:
            continue
        shard, cmd, t0, started, so, se = running.pop(pid)
        name = shard[0]
        so.close()
        se.close()
        rc = os.waitstatus_to_exitcode(status)
        if rc != 0:
            failed.append(shard)
            say(f"FAILED {name} exit {rc} (peak {usage.ru_maxrss / 1024 / 1024:.2f} GB)")
            continue
        saved = os.path.join(out, f"{name}.json")
        done = {"name": name, "command": cmd, "exit": rc, "started": started, "ended": now(),
                "seconds": time.time() - t0, "cpu_seconds": usage.ru_utime + usage.ru_stime,
                "peak_bytes": usage.ru_maxrss * 1024, "tries": tries[name],
                "files": {os.path.basename(saved): sha256_of(saved)}}
        with open(os.path.join(out, f"{name}.done.json"), "w") as f:
            json.dump(done, f, indent=1, sort_keys=True)
        say(f"done {name} {done['seconds']:.0f} s, CPU {done['cpu_seconds']:.0f} s, "
            f"peak {done['peak_bytes'] / 1e9:.2f} GB")
    gave_up = [n for n, k in tries.items()
               if k >= 3 and not os.path.exists(os.path.join(out, f"{n}.done.json"))]
    say(f"{a.step}: finished, {len(gave_up)} not done: {gave_up}")
    return 1 if gave_up else 0


if __name__ == "__main__":
    sys.exit(main())
