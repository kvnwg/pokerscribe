"""Runs a command under a memory cap (a Linux cgroup v1 memory controller), as a stand-in for a
machine with less memory (IDEAS.md A4: the 8 GB MacBook Air). It is a stand-in only: the cap
limits what the process and the file pages it touches may hold, as macOS would under memory
pressure, but macOS also compresses memory and swaps, and its page cache works differently.

    python3 capped.py --limit-gb 8 [--cold] [--out stats.json] -- COMMAND [ARGS...]

--cold empties the page cache first (sync, then drop_caches; needs root), so every page of the
strategy file and the leaf tables comes from the disk. The command's stdout goes to our
stdout; at the end one JSON line on stderr (and in --out) gives the cap, the exit (a negative
code is the signal; -9 with oom_kills > 0 is the cap's OOM killer), the wall time, the
cgroup's peak charge (private memory and file pages both), how often it hit the cap, and the
process's peaks sampled every 0.1 s: RssAnon (private memory), RssFile (file pages mapped and
resident) and VmRSS (their sum, with shared memory), from /proc/PID/status.
"""

import argparse
import json
import os
import subprocess
import sys
import threading
import time

ROOT = "/sys/fs/cgroup/memory"


def read(path):
    with open(path) as f:
        return f.read()


def status_kb(pid):
    out = {}
    try:
        for line in read(f"/proc/{pid}/status").splitlines():
            key, _, rest = line.partition(":")
            if key in ("VmRSS", "RssAnon", "RssFile", "RssShmem", "VmHWM"):
                out[key] = int(rest.split()[0]) * 1024
    except OSError:
        pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit-gb", type=float, required=True)
    ap.add_argument("--cold", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--name", default=f"a4-{os.getpid()}")
    ap.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    command = a.command[1:] if a.command[:1] == ["--"] else a.command
    group = os.path.join(ROOT, a.name)
    os.makedirs(group, exist_ok=True)
    limit = int(a.limit_gb * 2**30)
    with open(os.path.join(group, "memory.limit_in_bytes"), "w") as f:
        f.write(str(limit))
    if a.cold:
        os.sync()
        with open("/proc/sys/vm/drop_caches", "w") as f:
            f.write("3")

    def enter():
        with open(os.path.join(group, "cgroup.procs"), "w") as f:
            f.write(str(os.getpid()))

    peaks = {"RssAnon": 0, "RssFile": 0, "VmRSS": 0, "cgroup_rss": 0, "cgroup_mapped_file": 0}
    started = time.time()
    child = subprocess.Popen(command, preexec_fn=enter)
    done = threading.Event()

    def sample():
        while not done.is_set():
            s = status_kb(child.pid)
            for k in ("RssAnon", "RssFile", "VmRSS"):
                peaks[k] = max(peaks[k], s.get(k, 0))
            try:
                stat = dict(
                    line.split() for line in read(os.path.join(group, "memory.stat")).splitlines()
                )
                peaks["cgroup_rss"] = max(peaks["cgroup_rss"], int(stat["rss"]))
                peaks["cgroup_mapped_file"] = max(
                    peaks["cgroup_mapped_file"], int(stat["mapped_file"])
                )
            except (OSError, KeyError, ValueError):
                pass
            done.wait(0.1)

    t = threading.Thread(target=sample, daemon=True)
    t.start()
    code = child.wait()
    done.set()
    t.join()
    oom = dict(line.split() for line in read(os.path.join(group, "memory.oom_control")).splitlines())
    stats = {
        "command": command,
        "stand_in": "cgroup v1 memory cap on Linux, a stand-in for the 8 GB Mac",
        "limit_bytes": limit,
        "cold": a.cold,
        "exit": code,
        "seconds": round(time.time() - started, 3),
        "cgroup_peak_bytes": int(read(os.path.join(group, "memory.max_usage_in_bytes"))),
        "cgroup_hits_of_the_cap": int(read(os.path.join(group, "memory.failcnt"))),
        "oom_kills": int(oom.get("oom_kill", 0)),
        "peak_private_bytes": peaks["RssAnon"],
        "peak_file_pages_bytes": peaks["RssFile"],
        "peak_resident_bytes": peaks["VmRSS"],
        "cgroup_peak_rss_bytes": peaks["cgroup_rss"],
        "cgroup_peak_mapped_file_bytes": peaks["cgroup_mapped_file"],
    }
    line = json.dumps(stats)
    print(line, file=sys.stderr)
    if a.out:
        with open(a.out, "w") as f:
            f.write(line + "\n")
    try:
        os.rmdir(group)
    except OSError:
        pass
    sys.exit(0 if code == 0 else 1)


if __name__ == "__main__":
    main()
