"""Trains one lab blueprint to an iteration count, a session at a time, and logs each session's
CPU seconds (user + system of the trainer, all its threads) beside the trainer's own line, so
runs can be matched by core-hours. Usage: train_lab.py BLUEPRINT SPEC DIR UNTIL LOG"""
import json, os, resource, subprocess, sys, time
blueprint, spec, d, until, log = sys.argv[1:6]
before = resource.getrusage(resource.RUSAGE_CHILDREN)
t0 = time.time()
# S1a limps_approx: a checkpoint every 10 minutes (30 in Stage 1; 10 from Stage 2's sixth
# container restart on, 4 Dec 2026, as the Mac's runs used), so a container restart loses at most
# that (the session then resumes from it; its CPU seconds before the restart are not in this log)
p = subprocess.run([blueprint, "train", "--spec", spec, "--dir", d, "--until", until, "--every-minutes", "10"],
                   capture_output=True, text=True)
after = resource.getrusage(resource.RUSAGE_CHILDREN)
cpu = (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)
line = {"run": os.path.basename(d), "until": int(until), "wall": time.time() - t0, "cpu_seconds": cpu,
        "exit": p.returncode, "stderr_tail": p.stderr[-2000:]}
for out in p.stdout.splitlines():
    try:
        line["train"] = json.loads(out)
    except ValueError:
        pass
with open(log, "a") as f:
    f.write(json.dumps(line) + "\n")
sys.exit(p.returncode)
