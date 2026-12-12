#!/usr/bin/env python3
"""A trainer that ends as the judged build run's job did (tools/s1b_r0s/job.py, 12 Dec 2026),
for the tests of the upload order: it builds a big table in its files folder, records it
(``s1b-r0s-leaf.json``) and hard-links it into the checkpoint folder as ``r0s-kept-x.bps.leaf``
(the build finished earlier, so the link has an old time). Then, once ``go_file`` exists (the
test makes it when the table's upload is in flight), it does the same with a second, smaller
table (``.pfleaf``), writes its last small results (``s1b-r0s-pfleaf.json``, the final
``s1b-r0s-leaf.json``, ``s1b-r0s-summary.json``) and exits 0. A start that finds the summary
exits 0 at once. The tables are sparse files: their size costs no disk.

    keeper_trainer.py --config F --checkpoint-dir D [--resume]

The config: {"leaf_bytes": N, "pfleaf_bytes": M, "go_file": path}.
"""
import json
import os
import signal
import sys
import time

args = sys.argv[1:]
cfg = json.load(open(args[args.index("--config") + 1]))
ck = args[args.index("--checkpoint-dir") + 1]
files = os.path.join(os.path.dirname(os.path.abspath(ck)), "r0s-files")
os.makedirs(ck, exist_ok=True)
os.makedirs(files, exist_ok=True)
signal.signal(signal.SIGTERM, lambda *_: sys.exit(75))


def say(**kw):
    print(json.dumps(kw), flush=True)


def write_json(name, obj):
    tmp = os.path.join(ck, f".{name}.tmp")
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, os.path.join(ck, name))


def table(kind, size, age):
    out = os.path.join(files, "x.bps." + kind)
    with open(out, "wb") as f:
        f.truncate(size)
    t = time.time() - age
    os.utime(out, (t, t))
    write_json(f"s1b-r0s-{kind}.json", {"state": "done", "bytes": size,
                                        "kept": {"name": "r0s-kept-x.bps." + kind}})
    kept = os.path.join(ck, "r0s-kept-x.bps." + kind)
    if os.path.lexists(kept):
        os.remove(kept)
    os.link(out, kept)
    say(event="step", step=kind + "-keep", state="done")


if os.path.exists(os.path.join(ck, "s1b-r0s-summary.json")):
    say(event="done", again=True)
    sys.exit(0)
write_json("s1b-r0s-job.json", {"format": "keeper/1"})
table("leaf", int(cfg["leaf_bytes"]), 3600)
end = time.time() + 120
while not os.path.exists(cfg["go_file"]):
    if time.time() > end:
        sys.exit("keeper_trainer: go_file never came")
    time.sleep(0.05)
table("pfleaf", int(cfg["pfleaf_bytes"]), 60)
write_json("s1b-r0s-leaf.json", {"state": "done", "bytes": int(cfg["leaf_bytes"]),
                                 "kept": {"name": "r0s-kept-x.bps.leaf"}, "final": True})
write_json("s1b-r0s-summary.json", {"complete": True})
say(event="done")
