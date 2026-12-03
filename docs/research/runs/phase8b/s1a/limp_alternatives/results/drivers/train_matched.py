"""Matched-compute training of L, F and M after S (experiments.md, pre-registration): sessions to
8M and 16M, then to N = 16M + (C_S - C_16M) / r (r: CPU seconds an iteration of the 8M to 16M
session), rounded down to a million; one more session if the total is under 95% of C_S."""
import json, subprocess, sys, time, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LOG = "train.jsonl"
BIN = "./blueprint-train2"

def lines():
    try:
        return [json.loads(l) for l in open(LOG)]
    except FileNotFoundError:
        return []

def session(run, until):
    r = subprocess.run([sys.executable, "train_lab.py", BIN, f"{run}.json", run, str(until), LOG])
    if r.returncode:
        sys.exit(f"{run} to {until}: exit {r.returncode}")
    return [l for l in lines() if l["run"] == run]

while not any(l["run"] == "S" and l.get("exit") == 0 for l in lines()):
    time.sleep(30)
cs = next(l["cpu_seconds"] for l in lines() if l["run"] == "S")
for run in sys.argv[1:]:
    done = [l for l in lines() if l["run"] == run]
    if not any(l["until"] == 8_000_000 for l in done):
        done = session(run, 8_000_000)
    if not any(l["until"] == 16_000_000 for l in done):
        done = session(run, 16_000_000)
    c16 = sum(l["cpu_seconds"] for l in done if l["until"] <= 16_000_000)
    r = next(l["cpu_seconds"] for l in done if l["until"] == 16_000_000) / 8_000_000
    n = 16_000_000 + int((cs - c16) / r) // 1_000_000 * 1_000_000
    if not any(l["until"] == n for l in done):
        done = session(run, n)
    total = sum(l["cpu_seconds"] for l in done)
    if total < 0.95 * cs:
        r2 = done[-1]["cpu_seconds"] / (n - 16_000_000)
        n2 = n + int((cs - total) / r2) // 1_000_000 * 1_000_000
        if n2 > n:
            done = session(run, n2)
            total = sum(l["cpu_seconds"] for l in done)
            n = n2
    with open(LOG, "a") as f:
        f.write(json.dumps({"run": run, "matched": True, "final_until": n, "cpu_seconds": total,
                            "c_s": cs, "ratio": total / cs}) + "\n")
