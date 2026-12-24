"""Starts the outside bot (Poker Sharingan) safely and waits until it answers.

It is somebody else's program, so it is treated as hostile. ``Bot`` does this, in order:

1. ``fetch``: our own tools (curl, tar reading here, cargo) download its source, its locked packages
   and its weights. Each must have the pinned checksum (``PINNED``), or ``Refused``. None of its
   code runs yet.
2. ``build``: compiles it in a ``Cage``. Build scripts are code too.
3. ``start``: runs its servers in a second cage, where everything is read-only, and waits until
   each says that it plays the pinned file with search off.

A ``Cage`` is a set of Linux namespaces. Inside there is a network with nothing but its own
loopback, a file system that holds the system's programs and the folders it is given and nothing
else, and no other process of the machine. Its commands run as a user without rights that can't
get any back. **Every cage is checked from the inside, as that user, before anything of theirs runs
in it** (``check``). If the metadata address, our store, the internet or this machine's own loopback
can be reached, or one of our files can be read, it raises ``Refused``.

Our own program that asks the bot runs outside the cage and joins only its network
(``Bot.beside``). Needs Linux and root. Standard library only.

    bot = Bot(folder, run, cargo=..., secret=[our files and folders])
    bot.fetch(); bot.build()
    addresses = bot.start([8391, 8392])
    run("match", bot.beside(["outside-match", ...]))
    bot.stop()

``run(name, command, cwd=, env=, limit=)`` runs a command and returns its output; it raises on a
failure (``tools/outside_bot/job.py`` and ``tools/exam/job.py`` have one)."""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import shutil
import socket
import subprocess
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from tools.s1b_b.job import Failed, Refused, sha256_of

# docs/research/runs/outside_bot/README.md, "The bot". ``tree`` is this module's digest of every file
# of that commit (``tree_of``), so that the download doesn't have to be trusted.
COMMIT = "6a11d9b4e44e4819ed5eacb53552118ed1374f1b"
WEIGHTS = "https://huggingface.co/markokraemer/sharingan-1/resolve/7cc90baa6c4350692668dd70e29601d5590a0d71"
PINNED = {
    "source": {"url": f"https://codeload.github.com/markokraemer/poker-sharingan/tar.gz/{COMMIT}",
               "tree": "8e76fc75f6868c75fde9d0080ec7eb39bc08ba240d34ac2ff304d070167f5642"},
    "weights": {"file": "B-local-2e10.plcp", "bytes": 28295060078,
                "parts": [[f"{WEIGHTS}/B-local-2e10.plcp.part-00", 26843545600],
                          [f"{WEIGHTS}/B-local-2e10.plcp.part-01", 1451514478]],
                "sha256": "cac8885131607607292f82794d870df4cb008a64a36863e0c2f105881151a264"},
    "cards": {"file": "buckets-200.tar", "folder": "buckets-200", "parts": [[f"{WEIGHTS}/buckets-200.tar", 276817920]],
              "sha256": "72c46597e63c6a245037d65989e72e8d03e76078aa758f149a9b2c61694227bc"},
}
NOBODY = 59917          # a user that nothing else on the machine has
PYTHON = "/usr/bin/python3"
METADATA = ("169.254.169.254", "fd20:ce::254")
STORE, INTERNET = "storage.googleapis.com", ("1.1.1.1", "github.com")

Run = Callable[..., str]
PIECE = 1 << 30
GET = ("set -o pipefail; curl -sSfL --speed-limit 100000 --speed-time 60 -r \"$2\" \"$1\" | "
       "dd of=\"$3\" bs=4M seek=\"$4\" oflag=seek_bytes conv=notrunc iflag=fullblock status=none")


# --- files that come from outside --------------------------------------------------------------------

def tree_of(files: Dict[str, Tuple[bool, bytes]]) -> str:
    """One checksum of a folder: every file's name, whether it is a program, and its contents."""
    h = hashlib.sha256()
    for name in sorted(files):
        program, data = files[name]
        h.update(f"{name}\0{int(program)}\0{hashlib.sha256(data).hexdigest()}\n".encode())
    return h.hexdigest()


def read_tar(path: str, strip: int) -> Dict[str, Tuple[bool, bytes]]:
    """The files of a tar, without its first ``strip`` folders. Anything but plain files and folders
    with plain names is refused, so nothing can land outside the folder it is written to."""
    out: Dict[str, Tuple[bool, bytes]] = {}
    with tarfile.open(path) as tar:
        for m in tar:
            parts = m.name.split("/")
            if m.type in (tarfile.XGLTYPE, tarfile.XHDTYPE) or m.isdir():
                continue
            if not m.isreg() or m.name.startswith("/") or ".." in parts or len(parts) <= strip:
                raise Refused(f"{os.path.basename(path)} holds {m.name!r}, which is not a plain file")
            f = tar.extractfile(m)
            out["/".join(parts[strip:])] = (bool(m.mode & 0o100), f.read() if f else b"")
    return out


def write_tree(files: Dict[str, Tuple[bool, bytes]], folder: str) -> None:
    shutil.rmtree(folder, ignore_errors=True)
    for name, (program, data) in files.items():
        p = os.path.join(folder, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(data)
        os.chmod(p, 0o755 if program else 0o644)
    for d, _, _ in os.walk(folder):
        os.chmod(d, 0o755)


# --- the cage ------------------------------------------------------------------------------------------

# Run by bash as the first process of the new namespaces, with the machine's files still in sight.
# The arguments: an empty folder, then "ro|rw SOURCE /NAME" for each folder given to the cage.
SETUP = r"""
set -eu
read -r pid _ < /proc/self/stat
root=$1; shift
mount -t tmpfs -o size=16m,mode=755,nosuid cage "$root"
mkdir "$root"/{usr,etc,proc,dev,tmp,old}
ro() { mount --bind "$1" "$root$2"; mount -o remount,bind,ro,nosuid,nodev "$root$2"; }
ro /usr /usr
for d in bin sbin lib lib64; do
  if [ -L "/$d" ]; then ln -s "$(readlink "/$d")" "$root/$d"
  elif [ -d "/$d" ]; then mkdir "$root/$d"; ro "/$d" "/$d"; fi
done
if [ -d /etc/alternatives ]; then mkdir "$root/etc/alternatives"; ro /etc/alternatives /etc/alternatives; fi
if [ -f /etc/ld.so.cache ]; then cp /etc/ld.so.cache "$root/etc/"; fi
mount -t tmpfs -o size=4g,mode=1777,nosuid,nodev cage "$root/tmp"
for d in null zero full random urandom; do touch "$root/dev/$d"; mount --bind "/dev/$d" "$root/dev/$d"; done
ln -s /proc/self/fd "$root/dev/fd"
while [ $# -gt 0 ]; do
  mkdir "$root$3"
  if [ "$1" = rw ]; then mount --bind "$2" "$root$3"; mount -o remount,bind,rw,nosuid,nodev "$root$3"
  else ro "$2" "$3"; fi
  shift 3
done
python3 -I -c 'import fcntl, socket, struct
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
flags = struct.unpack("16sH14x", fcntl.ioctl(s, 0x8913, struct.pack("16sH14x", b"lo", 0)))[1]
fcntl.ioctl(s, 0x8914, struct.pack("16sH14x", b"lo", flags | 1))'
cd "$root"
pivot_root . old
mount -t proc -o nosuid,nodev,noexec proc /proc
umount -l /old
rmdir /old
mount -o remount,ro,nosuid /
echo "$pid"
exec sleep infinity <&- >&- 2>&-
"""

# Run inside, as the user without rights. It only reports; ``check`` decides.
PROBE = r"""
import json, os, socket, sys
from concurrent.futures import ThreadPoolExecutor
want = json.loads(sys.argv[1])
got = {"reached": [], "read": [], "wrote": []}
def ask(x):
    name, host, port = x
    # The cage's own loopback takes any datagram, so there only a connection counts.
    for kind in (socket.SOCK_STREAM, socket.SOCK_DGRAM)[:1 if host == "127.0.0.1" else 2]:
        try:
            where = socket.getaddrinfo(host, port, type=kind)
        except OSError:
            continue
        for family, _, _, _, address in where:
            try:
                with socket.socket(family, kind) as s:
                    s.settimeout(3)
                    s.connect(address)      # a datagram "connects" as soon as there is a way out
                    got["reached"].append(name)
            except OSError:
                pass
with ThreadPoolExecutor(32) as ex:
    list(ex.map(ask, want["addresses"]))
for path in want["files"]:
    for p in (path, "/proc/1/root" + path, "/old" + path):
        try:
            os.listdir(p) if os.path.isdir(p) else open(p, "rb").close()
            got["read"].append(p)
        except OSError:
            pass
for folder in want["read_only"]:
    try:
        open(os.path.join(folder, "written-by-the-check"), "x").close()
        got["wrote"].append(folder)
    except OSError:
        pass
status = dict(x.rstrip("\n").split(":\t", 1) for x in open("/proc/self/status") if ":\t" in x)
got["ids"] = sorted(set(status["Uid"].split() + status["Gid"].split() + status["Groups"].split()))
got["rights"] = [status[k] for k in ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")]
got["no_new_rights"] = status["NoNewPrivs"]
got["networks"] = [n for _, n in socket.if_nameindex()]
got["first_process"] = open("/proc/1/comm").read().strip()
print(json.dumps(got))
"""


class Cage:
    """``folders``: (source, name inside, may it write there). ``with Cage(...) as c``, or ``close``."""

    def __init__(self, work: str, folders: Sequence[Tuple[str, str, bool]]):
        self.folders, self.pid = list(folders), 0
        root = os.path.join(work, "cage")
        os.makedirs(root, exist_ok=True)
        args = [x for src, name, write in folders for x in ("rw" if write else "ro", os.path.abspath(src), name)]
        self.holder = subprocess.Popen(
            ["unshare", "--mount", "--net", "--pid", "--ipc", "--uts", "--fork", "--kill-child",
             "--propagation", "private", "bash", "-c", SETUP, "cage", root, *args],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=True, env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin:/usr/local/bin"})
        assert self.holder.stdout is not None and self.holder.stderr is not None
        line = self.holder.stdout.readline().strip()
        if not line.isdigit():
            why = self.holder.stderr.read().strip()
            self.close()
            raise Failed(f"the cage could not be made: {why[-1500:]}")
        self.pid = int(line)

    def __enter__(self) -> "Cage":
        return self

    def __exit__(self, *_) -> None:
        self.close()

    def close(self) -> None:
        """Ends every process in it (they die with its first one) and drops its file system."""
        if self.holder.poll() is None:
            self.holder.kill()
        self.holder.wait()
        for f in (self.holder.stdout, self.holder.stderr):
            if f:
                f.close()

    def inside(self, cmd: Sequence, env: Optional[Dict[str, str]] = None, *,
               spaces: str = "mnpiu") -> List[str]:
        """The command, as the user without rights, in the cage's namespaces. ``spaces``: fewer of
        them only in the tests, to see that ``check`` notices."""
        clean = {"PATH": "/rust/bin:/usr/bin:/bin", "HOME": "/tmp", "LANG": "C.UTF-8", **(env or {})}
        return ["nsenter", "-t", str(self.pid), *(f"-{s}" for s in spaces), "--",
                "/usr/bin/setpriv", f"--reuid={NOBODY}", f"--regid={NOBODY}", "--clear-groups",
                "--no-new-privs", "--inh-caps=-all", "--ambient-caps=-all", "--bounding-set=-all",
                "/usr/bin/env", "-i", *(f"{k}={v}" for k, v in clean.items()), *(str(c) for c in cmd)]

    def beside(self, cmd: Sequence) -> List[str]:
        """One of our own programs in the cage's network, with everything else as usual."""
        return ["nsenter", "-t", str(self.pid), "-n", "--", *(str(c) for c in cmd)]


def reach(name: str) -> List[str]:
    """A name's addresses as this machine knows them: the cage can't look them up."""
    try:
        return sorted({x[4][0] for x in socket.getaddrinfo(name, 443, type=socket.SOCK_STREAM)})
    except OSError:
        return []


def check(cage: Cage, secret: Sequence[str], run: Run, *, metadata: Sequence[Tuple[str, int]] = (),
          spaces: str = "mnpiu") -> dict:
    """What a program in the cage can see, asked from the inside as its user. ``Refused`` if it can
    reach the metadata address, the store, the internet or this machine's own loopback, read one of
    ``secret`` (our files and folders), write where it shouldn't, or has any right. ``metadata``:
    more addresses that stand for the metadata address (the tests)."""
    missing = [p for p in secret if not os.path.exists(p)]
    if missing or not secret:
        raise Refused(f"the check has nothing to look for: {missing or 'no file of ours was named'}")
    with socket.create_server(("127.0.0.1", 0)) as ours:       # stands for every service of this machine
        port = ours.getsockname()[1]
        socket.create_connection(("127.0.0.1", port), 5).close()     # from outside it can be reached
        addresses = [["the machine's loopback", "127.0.0.1", port]]
        addresses += [["the metadata address", h, p] for h in (*METADATA, "metadata.google.internal") for p in (80, 53)]
        addresses += [["the metadata address", h, p] for h, p in metadata]
        addresses += [["the store", h, 443] for h in (STORE, *reach(STORE))]
        addresses += [["the internet", h, p] for h in (*INTERNET, *reach(INTERNET[1])) for p in (443, 53)]
        want = {"addresses": addresses, "files": [os.path.abspath(p) for p in secret],
                "read_only": ["/", "/usr", "/etc", *(name for _, name, write in cage.folders if not write)]}
        try:
            got = json.loads(run("check", cage.inside([PYTHON, "-I", "-c", PROBE, json.dumps(want)], spaces=spaces),
                                 limit=300))
        except (Failed, ValueError) as e:
            raise Refused(f"the check could not be made, so the outside program is not started: {e}") from e
    bad = [f"{x} can be reached" for x in sorted(set(got["reached"]))]
    bad += [f"{x} can be read" for x in got["read"]] + [f"{x} can be written" for x in got["wrote"]]
    if got["ids"] != [str(NOBODY)]:
        bad.append(f"it runs as {got['ids']}")
    if any(int(x, 16) for x in got["rights"]) or got["no_new_rights"] != "1":
        bad.append("it has rights, or could get some")
    if got["networks"] != ["lo"]:
        bad.append(f"its networks are {got['networks']}")
    if got["first_process"] != "sleep":
        bad.append("it sees the machine's processes")
    if bad:
        raise Refused("the outside program is not locked up, so it is not started: " + "; ".join(bad))
    return {"addresses_tried": len(addresses), "files_tried": len(secret), **got}


# --- the bot ------------------------------------------------------------------------------------------

ASK = r"""
import json, sys, time, urllib.request
url, end, why = sys.argv[1], time.monotonic() + float(sys.argv[2]), "no answer"
while time.monotonic() < end:
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=5) as r:
            print(json.dumps(json.load(r)))
            sys.exit(0)
    except (OSError, ValueError) as e:
        why = e
    time.sleep(0.5)
sys.exit(f"{url}: {why}")
"""


class Bot:
    """The bot in ``folder`` (28.3 GB of weights, 1 GB of builds)."""

    def __init__(self, folder: str, run: Run, *, cargo: str, secret: Sequence[str],
                 env: Optional[Dict[str, str]] = None, pinned: Optional[dict] = None):
        self.dir, self.run, self.cargo, self.secret = os.path.abspath(folder), run, cargo, list(secret)
        self.env, self.pinned = dict(env or {}), pinned or PINNED
        self.cage: Optional[Cage] = None
        self.servers: List[subprocess.Popen] = []
        self.checks: List[dict] = []
        os.makedirs(self.dir, exist_ok=True)
        os.chmod(self.dir, 0o700)

    def path(self, *name: str) -> str:
        return os.path.join(self.dir, *name)

    # --- 1: the downloads, with our own tools ---
    def _download(self, what: str) -> str:
        """The file, whole and with the pinned checksum. A checked one is not downloaded again.
        In pieces, each written to its place and tried again alone: one long download of 28 GB
        that breaks starts from nothing."""
        pin = self.pinned[what]
        file, partial = self.path(pin["file"]), self.path(pin["file"] + ".partial")
        if not os.path.isfile(file):
            pieces, at = [], 0
            for url, size in pin["parts"]:
                pieces += [(url, a, min(a + PIECE, size) - 1, at + a) for a in range(0, size, PIECE)]
                at += size
            with open(partial, "wb") as f:
                f.truncate(at)

            def piece(i: int) -> None:
                url, first, last, place = pieces[i]
                for attempt in range(10):
                    try:
                        self.run(f"download-{what}-{i}", ["bash", "-c", GET, "get", url, f"{first}-{last}", partial, place],
                                 limit=1800)
                        return
                    except Failed:
                        if attempt == 9:
                            raise
                        time.sleep(min(2 ** attempt, 30))

            with ThreadPoolExecutor(8) as ex:
                list(ex.map(piece, range(len(pieces))))
            os.replace(partial, file)
        if sha256_of(file) != pin["sha256"]:
            os.remove(file)
            raise Refused(f"{pin['file']} is not the pinned file: another checksum")
        os.chmod(file, 0o644)
        return file

    def fetch_source(self) -> None:
        pin, tar = self.pinned["source"], self.path("source.tar.gz")
        self.run("download-source", ["curl", "-sSfL", "--retry", 10, "--retry-all-errors", "-o", tar, pin["url"]],
                 limit=600)
        files = read_tar(tar, 1)
        if tree_of(files) != pin["tree"]:
            raise Refused("the outside bot's source is not the pinned commit's: another checksum")
        write_tree(files, self.path("code"))
        # Never a folder that their build scripts have seen: cargo, which has the network and our
        # rights, would obey a settings file they left there.
        for old in ("packages", "build"):
            shutil.rmtree(self.path(old), ignore_errors=True)
        # cargo checks each package against the source's own lock file. It starts in an empty folder:
        # a settings file of theirs could name programs to run. With another CARGO_HOME it finds its
        # rustc on the PATH only, and on the rented machine Rust's folder isn't there by itself.
        empty = self.path("empty")
        os.makedirs(empty, exist_ok=True)
        path = os.path.dirname(self.cargo) + os.pathsep + os.environ.get("PATH", os.defpath)
        self.run("download-packages", [self.cargo, "fetch", "--locked", "--manifest-path",
                                       self.path("code", "Cargo.toml")],
                 cwd=empty, env={**self.env, "CARGO_HOME": self.path("packages"), "PATH": path}, limit=1200)

    def fetch_weights(self) -> None:
        with ThreadPoolExecutor(2) as ex:
            weights, cards = ex.submit(self._download, "weights"), ex.submit(self._download, "cards")
            tar = cards.result()
            weights.result()
        write_tree(read_tar(tar, 0), self.path("cards"))
        os.makedirs(self.path("weights"), exist_ok=True)
        os.chmod(self.path("weights"), 0o755)
        file = self.pinned["weights"]["file"]
        if not os.path.exists(self.path("weights", file)):
            os.link(self.path(file), self.path("weights", file))

    def fetch(self) -> None:
        with ThreadPoolExecutor(2) as ex:
            for f in [ex.submit(self.fetch_source), ex.submit(self.fetch_weights)]:
                f.result()

    # --- 2: its build ---
    def check(self, cage: Cage) -> None:
        self.checks.append(check(cage, self.secret, self.run))

    @contextlib.contextmanager
    def caged(self, folders: Sequence[Tuple[str, str, bool]]) -> Iterator[Cage]:
        with Cage(self.dir, folders) as cage:
            self.check(cage)
            yield cage

    def build(self) -> None:
        rust = self.run("rust", [os.path.join(os.path.dirname(self.cargo), "rustc"), "--print", "sysroot"],
                        cwd=self.path("empty"), env=self.env, limit=60).strip()
        os.makedirs(self.path("build"), exist_ok=True)
        os.chown(self.path("build"), NOBODY, NOBODY)
        with self.caged([(self.path("code"), "/code", False), (rust, "/rust", False),
                         (self.path("packages"), "/packages", False), (self.path("build"), "/build", True)]) as cage:
            self.run("build-outside-bot", cage.inside(
                ["/rust/bin/cargo", "build", "--release", "--frozen", "--manifest-path", "/code/Cargo.toml",
                 "-p", "sharingan-serve", "--config", 'profile.release.panic="unwind"'],
                {"CARGO_HOME": "/packages", "CARGO_TARGET_DIR": "/build", "RUSTFLAGS": "-C target-cpu=native"}),
                limit=2400)

    # --- 3: its servers ---
    def command(self, port: int) -> List[str]:
        return ["/build/release/sharingan-serve", "--blueprint", f"/weights/{self.pinned['weights']['file']}",
                "--buckets", f"/cards/{self.pinned['cards']['folder']}", "--sizing", "local",
                "--bind", f"127.0.0.1:{port}", "--no-auth", "--rate-rps", "1000000", "--rate-burst", "1000000",
                "--max-inflight", "4096", "--no-search"]

    def start(self, ports: Sequence[int]) -> List[str]:
        """Servers on ``ports``, all in one cage. Their addresses, once every one has answered."""
        self.stop()
        self.cage = Cage(self.dir, [(self.path("build"), "/build", False), (self.path("weights"), "/weights", False),
                                    (self.path("cards"), "/cards", False)])
        try:
            self.check(self.cage)
            for port in ports:
                with open(self.path(f"server-{port}.log"), "wb") as log:
                    self.servers.append(subprocess.Popen(
                        self.cage.inside(self.command(port), {"SHARINGAN_LOG": "off"}), stdin=subprocess.DEVNULL,
                        stdout=log, stderr=log, start_new_session=True))
            for port in ports:
                self.answers(port)
        except BaseException:
            self.stop()
            raise
        return [f"127.0.0.1:{p}" for p in ports]

    def answers(self, port: int, seconds: float = 600) -> dict:
        """What the server says about itself: the pinned file, and no search."""
        assert self.cage is not None
        about = json.loads(self.run(f"ask-{port}", self.cage.beside(
            [PYTHON, "-I", "-c", ASK, f"http://127.0.0.1:{port}/v1/info", seconds]), limit=seconds + 60))
        if about["blueprint"].get("file_bytes") != self.pinned["weights"]["bytes"] or about["search"].get("enabled"):
            raise Refused(f"the outside bot plays something else than planned: {json.dumps(about)[:600]}")
        return about

    def alive(self) -> bool:
        return bool(self.servers) and all(p.poll() is None for p in self.servers)

    def beside(self, cmd: Sequence) -> List[str]:
        """Our own program's command, able to ask the servers."""
        assert self.cage is not None, "start the bot first"
        return self.cage.beside(cmd)

    def stop(self) -> None:
        if self.cage is not None:
            self.cage.close()
            self.cage = None
        for p in self.servers:
            p.wait()
        self.servers = []
