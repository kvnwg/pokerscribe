"""The fourth cloud run's $0 check in the container: run shards and the equivalence's pieces with
the fix (RAYON_NUM_THREADS=1, MALLOC_ARENA_MAX=2) on 4add526's container build, measure each
one's CPU, wall time and peak memory, and compare its results bit for bit:

- es-008 and t-maniacs-00 against the cloud's own files from s1b-b-lab-n-3 (no fix there);
- the four equivalence pieces against job.json's digests (the container's references).

    python3 fixcheck.py NAME [NAME ...]     # names: es-008, t-maniacs-00, a-00, eq-tags, ...

Commands come from tools/s1b_b/job.py itself (Job.shard_task, Job.piece_task), with the
container's paths. One line a name goes to results.jsonl.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)
REPO = os.environ.get("JOBREPO", "/home/user/pokerscribe")
sys.path.insert(0, REPO)
from tools.s1b_b import job as J  # noqa: E402

PY311 = os.path.join(SP, "eqdiag/venv311/bin/python")
CLOUD = os.path.join(SP, "cloud3/s1b-b-3/results")
FIX = {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"}

cfg = json.load(open(os.path.join(REPO, "docs/research/runs/s1b/b_lab/cloud/job.json")))
cfg["tables"]["dir"] = "/root/abstraction/k10"
cfg["compare"] = os.path.join(SP, "wt4add526/tools/compare.py")


def job(python):
    j = J.Job(cfg, os.path.join(HERE, "out"), engine=os.path.join(SP, "s1b_lab/bin/search.4add526"),
              config_text="fixcheck", python=python)
    j.play = os.path.join(SP, "s1b_lab")
    return j


def run(name):
    cloud_py = name.startswith("t-") or name == "eq-tags"   # the cloud's Python is 3.11
    j = job(PY311 if cloud_py else sys.executable)
    if name.startswith("eq-"):
        p = next(x for x in cfg["equivalence"]["pieces"] if "eq-" + x["name"] == name)
        t = j.piece_task(p)
    else:
        t = j.shard_task(name)
        p = None
    work = os.path.join(HERE, "work", name)
    os.makedirs(work, exist_ok=True)
    cmd = [str(c).replace("{work}", work) for c in t.cmd]
    files = {k: v.replace("{work}", work) for k, v in t.files.items()}
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONPATH=os.path.join(SP, "py4add526"), **FIX)
    t0 = time.monotonic()
    with open(os.path.join(work, "stdout"), "w") as so, open(os.path.join(work, "stderr"), "w") as se:
        proc = subprocess.Popen(cmd, stdout=so, stderr=se, stdin=subprocess.DEVNULL, cwd=j.play,
                                env=env)
        _, status, usage = os.wait4(proc.pid, 0)
    rc = os.waitstatus_to_exitcode(status)
    rec = {"name": name, "exit": rc, "wall_s": round(time.monotonic() - t0, 1),
           "cpu_s": round(usage.ru_utime + usage.ru_stime, 1),
           "peak_gb": round(usage.ru_maxrss * 1024 / 1e9, 3), "fix": FIX,
           "python": "3.11" if cloud_py else sys.version.split()[0], "command": cmd}
    with open(os.path.join(HERE, "measured.jsonl"), "a") as f:   # before any comparison
        f.write(json.dumps(rec) + "\n")
    if rc == 0:
        table = p.get("table") if p else (name[2:].rsplit("-", 1)[0] if name.startswith("t-") else None)
        if not p and not name.startswith("t-"):
            files.pop("out", None)   # lbr6 and table-match print a line with their speed in it
        got = J.piece_digest(files, table)["digest"]
        rec["digest"] = got
        if p:
            rec["reference"] = "job.json's digest"
            rec["same"] = got == p["digest"]
        else:
            ref = {role: os.path.join(CLOUD, f"s1b-b-{name}.{ {'json': 'json', 'csv': 'csv', 'rows': 'rows', 'out': 'out'}[role] }")
                   for role in files}
            if all(os.path.exists(f) for f in ref.values()):
                rec["reference"] = "the cloud's s1b-b-lab-n-3 files"
                rec["same"] = got == J.piece_digest(ref, table)["digest"]
                # Also every raw file but the JSON's clock fields: rows whole.
                rec["raw_same"] = {role: open(files[role], "rb").read() == open(ref[role], "rb").read()
                                   for role in files if role in ("csv", "rows")}
            else:
                rec["reference"] = None
    with open(os.path.join(HERE, "results.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k != "command"}), flush=True)


for n in sys.argv[1:]:
    run(n)
