"""Run as root by ``test_bot.py``, since only root can make a cage. ``lock.py CASE`` prints "locked"
if the check lets the outside program start, or its refusal. Our file here is readable by everybody, so
only the cage hides it. A listener on the machine's own address stands for the metadata address."""
import os
import socket
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))

from tools.outside_bot import bot as B  # noqa: E402

# The namespaces the command joins: all of them, or all but the network, the files, the processes.
CASES = {"locked": "mnpiu", "network": "mpiu", "files": "npiu", "processes": "mniu"}


def run(name, cmd, *, cwd=None, env=None, limit=60):
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=dict(os.environ, **(env or {})), capture_output=True,
                       text=True, timeout=limit)
    if p.returncode:
        raise B.Failed(f"{name}: {p.stderr[-1500:]}")
    return p.stdout


def main(case: str, folder: str) -> None:
    os.chmod(folder, 0o755)
    ours, work = os.path.join(folder, "ours"), os.path.join(folder, "work")
    for d in (ours, work, os.path.join(work, "code"), os.path.join(work, "build")):
        os.makedirs(d, exist_ok=True)
        os.chmod(d, 0o755)
    secret = os.path.join(ours, "strategy.bps")
    with open(secret, "w") as f:
        f.write("ours")
    os.chmod(secret, 0o644)
    os.chown(os.path.join(work, "build"), B.NOBODY, B.NOBODY)
    theirs = (os.path.join(work, "code"), "/code", case == "writable")
    if case == "writable":
        os.chmod(theirs[0], 0o777)
    with socket.create_server(("127.0.0.1", 0)) as metadata, \
            B.Cage(work, [theirs, (os.path.join(work, "build"), "/build", True)]) as cage:
        port = metadata.getsockname()[1]
        if case == "writable":      # a folder that should be closed is open
            cage.folders[0] = (*theirs[:2], False)
        if case == "loopback-server":       # something answers at the address, inside the cage
            inside = subprocess.Popen(cage.beside([sys.executable, "-c", "import socket, time\n"
                                                   f"s = socket.create_server(('127.0.0.1', {port}))\n"
                                                   "print('up', flush=True)\ntime.sleep(60)"]), stdout=subprocess.PIPE)
            assert inside.stdout is not None
            inside.stdout.readline()
        try:
            B.check(cage, [secret, ours], run, metadata=[("127.0.0.1", port)], spaces=CASES.get(case, "mnpiu"))
            print("locked")
        except B.Refused as e:
            print(e)
        if case == "loopback-server":       # beside the cage, so it doesn't end with it
            inside.kill()
            inside.wait()
        # Dies with the cage, like everything in it.
        left = subprocess.Popen(cage.inside(["sleep", "1000"]), start_new_session=True)
    left.wait(timeout=20)
    print("ended with the cage")


with tempfile.TemporaryDirectory(dir="/tmp") as made:
    main(sys.argv[1], made)
