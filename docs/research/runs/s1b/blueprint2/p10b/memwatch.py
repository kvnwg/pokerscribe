"""Runs a command and records its memory: part 10b's watcher (`PREREG.md`, sections 6 and 11).

    python3 memwatch.py OUT.jsonl SECONDS [--guard BYTES] -- COMMAND [ARGS...]

Every SECONDS it appends the child's resident memory (VmRSS) and its peak so far (VmHWM),
both from /proc, as one JSON line to OUT.jsonl; when the child exits it appends a last line
with the exit code and the peak resident memory of the largest process under it, from the
kernel's own count (`getrusage(RUSAGE_CHILDREN).ru_maxrss`, which no poll can miss and which
also sees a test binary that cargo runs). The command's standard output and error pass
through. Exits with the child's exit code (128 + the signal when a signal ended it).

With `--guard BYTES` (section 6(d)'s limit L): when the child's resident memory passes BYTES it
gets SIGTERM (a trainer then saves and stops), and SIGKILL if it passes BYTES + 0.5 GB; each
is recorded as a line (`"event": "guard"`). Nothing else is done to the child.

Only the standard library.
"""
from __future__ import annotations

import json
import resource
import signal
import subprocess
import sys
import time

HARD_MARGIN = 500_000_000  # SIGKILL this far above the guard


def status(pid: int) -> dict:
    """VmRSS and VmHWM of `pid` in bytes, or {} once it is gone."""
    out = {}
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                key = line.split(":", 1)[0]
                if key in ("VmRSS", "VmHWM"):
                    out[key.lower() + "_bytes"] = int(line.split()[1]) * 1024
    except OSError:
        return {}
    return out


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def main(argv: list[str]) -> int:
    if "--" not in argv or argv.index("--") < 2:
        print(__doc__, file=sys.stderr)
        return 2
    cut = argv.index("--")
    head, cmd = argv[:cut], argv[cut + 1:]
    out, every = head[0], float(head[1])
    guard = None
    if len(head) == 4 and head[2] == "--guard":
        guard = int(head[3])
    elif len(head) != 2 or not cmd:
        print(__doc__, file=sys.stderr)
        return 2
    started = time.monotonic()
    child = subprocess.Popen(cmd)
    sent = None
    with open(out, "a") as log:
        def write(line: dict) -> None:
            line.setdefault("at", now())
            log.write(json.dumps(line) + "\n")
            log.flush()

        write({"event": "started", "pid": child.pid, "command": cmd, "guard_bytes": guard})
        while child.poll() is None:
            line = status(child.pid)
            if line:
                line["seconds"] = round(time.monotonic() - started, 1)
                write(line)
                rss = line.get("vmrss_bytes", 0)
                if guard is not None and rss > guard + HARD_MARGIN and sent != "SIGKILL":
                    child.send_signal(signal.SIGKILL)
                    sent = "SIGKILL"
                    write({"event": "guard", "signal": sent, "vmrss_bytes": rss})
                elif guard is not None and rss > guard and sent is None:
                    child.send_signal(signal.SIGTERM)
                    sent = "SIGTERM"
                    write({"event": "guard", "signal": sent, "vmrss_bytes": rss})
            time.sleep(every)
        peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * 1024
        write({"event": "exited", "code": child.returncode,
               "seconds": round(time.monotonic() - started, 1),
               "peak_resident_bytes": peak, "guard_signal": sent})
    return child.returncode if child.returncode >= 0 else 128 - child.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
