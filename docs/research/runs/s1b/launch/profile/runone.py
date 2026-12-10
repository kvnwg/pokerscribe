"""runone.py NAME CMD...: runs CMD with its output in NAME.out and NAME.err, and prints its
wall time, CPU time (user and system, every thread) and peak resident memory as one JSON line."""
import json
import os
import resource
import subprocess
import sys
import time

name, cmd = sys.argv[1], sys.argv[2:]
t0 = time.monotonic()
with open(name + ".out", "w") as out, open(name + ".err", "w") as err:
    p = subprocess.run(cmd, stdout=out, stderr=err)
wall = time.monotonic() - t0
u = resource.getrusage(resource.RUSAGE_CHILDREN)
print(json.dumps({"name": os.path.basename(name), "exit": p.returncode, "wall": round(wall, 2),
                  "cpu": round(u.ru_utime + u.ru_stime, 2), "maxrss_mb": u.ru_maxrss // 1024}),
      flush=True)
