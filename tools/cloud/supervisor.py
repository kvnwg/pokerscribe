#!/usr/bin/env python3
"""The supervisor: runs the trainer on the cloud machine and keeps its checkpoints safe.

systemd starts it at every boot (see vm/startup.sh). It:

1. records this boot as a session in the bucket (start time, prices), for the cost estimate;
2. stops at once if the budget is spent or a stop was requested;
3. downloads the newest checkpoint from the bucket if it is newer than anything on the disk;
4. runs ``<trainer> --config <file> --checkpoint-dir <dir> [--resume]``, with ``--resume``
   whenever a checkpoint is on the disk;
5. copies every new checkpoint to the bucket as soon as it is written, and keeps the last 3 there;
   copies the trainer's other results (``artifact_patterns``, such as strategy files) to
   ``artifacts/`` and keeps them all, and puts them back on a new machine's empty disk. Each
   version of a file goes up once; small results never wait behind a big table (two lanes),
   and when the trainer exits the small ones go up before the big ones;
6. writes ``status.json`` to the bucket every minute: progress, iterations per second, memory,
   checkpoints, cost so far;
7. stops the trainer with SIGTERM (it saves, then exits) when Google gives notice of preemption,
   when the budget is reached, or when ``python -m tools.cloud stop`` asks for it;
8. restarts the trainer with ``--resume`` if it crashes, up to a limit;
9. writes the run's final state (done, failed, budget, stopped) and powers the machine off.

Standard library only, Python 3.9 or later: this one file is copied to the machine as it is.
The bucket is reached through the gcloud CLI, or is a local folder in the tests.

    python3 supervisor.py --run-config run.json

The trainer contract (README.md, "The trainer"): exit 0 only when training is finished; on
SIGTERM, save a checkpoint and exit; write checkpoints atomically (a temporary name, then a
rename) as files matching ``checkpoint_pattern``; optionally print progress lines on stdout,
each a JSON object with an ``iterations`` field.
"""
from __future__ import annotations

import argparse
import collections
import fnmatch
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid

FORMAT = 1

# Object names under the run's prefix in the bucket (gs://<bucket>/runs/<run>/...).
STATUS = "status.json"
STATE = "state.json"
STOP_MARKER = "control/stop"
RESTARTS = "restarts.json"
LAUNCH = "launch.json"
SESSIONS = "sessions/"
CHECKPOINTS = "checkpoints/"
ARTIFACTS = "artifacts/"
LOGS = "logs/"
BUNDLE = "bundle/"

# Artifacts under this size go up together, as many as ARTIFACT_BATCH at a time, in one
# `gcloud storage cp` checked by one listing (a job that writes thousands of small results
# would otherwise spend seconds on each); a bigger one goes up alone, pinned by a hard link.
# The two go in separate lanes (threads), so a small result never waits behind a big table:
# the checkpoints and the small artifacts in one, the big artifacts in the other, one at a
# time, the smallest first.
SMALL_ARTIFACT_BYTES = 64 * 1024 * 1024
ARTIFACT_BATCH = 500

# A new machine puts the run's artifacts back this many at a time, each batch in one
# `gcloud storage cp` (gcloud moves its objects in parallel and checks each one's hash) and
# each file's size checked against the listing. One call an object took a second or more each,
# hours for the thousands of small results a sharded reading leaves (the review of Route L's
# final run, 17 Dec 2026). A batch also stops at RESTORE_BATCH_BYTES, so a call that fails
# sends back at most that much again; an object bigger than that comes alone.
RESTORE_BATCH = 500
RESTORE_BATCH_BYTES = 64 * 1000 ** 3

# gcloud's time limit for a transfer: GcsStore.timeout, plus a second for each this many bytes,
# so a big table that moves slowly but steadily is never cut off and sent again from nothing
# (the judged build run's 117.8 GB leaf table took most of an hour to go up, 12 Dec 2026).
TRANSFER_FLOOR_BYTES_PER_SECOND = 10 * 1000 * 1000

FINAL_STATES = ("done", "failed", "budget", "stopped")
LAST_SPARE_SECONDS = 600.0      # a last step (last_step) has to end this long before the cap
UNSENT = "unsent"       # the stop reason, and state.json's list, when big files are on the machine's disk alone

# A run whose artifacts hold this file is a benchmark (tools/gtowizard/job.py writes it): its
# hands and results are an exam's, never training or tuning data, so no other run may reuse
# them through reuse_artifacts.
BENCHMARK_MARK = "benchmark-only.json"

DEFAULTS = {
    "run": None,
    "store": None,
    "gcloud": ["gcloud"],
    "trainer": None,
    "trainer_args": [],
    "last_args": [],
    "last_seconds": 900.0,
    "config": None,
    "checkpoint_dir": None,
    "work_dir": None,
    "staging_dir": None,
    "checkpoint_pattern": "*.ckpt",
    "keep_checkpoints": 3,
    "artifact_patterns": [],
    "reuse_artifacts": [],
    "settle_seconds": 2.0,
    "scan_seconds": 1.0,
    "status_seconds": 60.0,
    "control_seconds": 15.0,
    "preempt_poll_seconds": 2.0,
    "budget_usd": None,
    "budget_margin_seconds": 900.0,
    "machine_per_hour": None,
    "ip_per_hour": 0.0,
    "disk_per_hour": 0.0,
    "session_tail_seconds": None,
    "max_trainer_crashes": 3,
    "crash_backoff_seconds": 30.0,
    "stop_grace_seconds": 600.0,
    "final_upload_seconds": 600.0,
    "power_off": [],
    "power_off_when_done": True,
    "power_off_on_failure": True,
    "power_off_on_budget": True,
    "power_off_on_stop": True,
    "power_off_after_preemption": True,
    "delete_when_finished": False,
    "self_delete": None,
    "gce_metadata": False,
    "session_from_boot": False,
    "log_tail_bytes": 1_000_000,
    "rate_window_seconds": 600.0,
    "instance": None,
    "zone": None,
    "machine_type": None,
    "provisioning": None,
    "secrets": [],
    "secrets_dir": None,
    "secret_retry_seconds": [5.0, 15.0, 40.0],
}

# Instance metadata attributes set by `python -m tools.cloud launch` (they override run.json, so
# a restarted or recreated machine carries its own prices, and `resume` can raise the budget).
METADATA_OVERRIDES = {
    "pscloud-budget-usd": "budget_usd",
    "pscloud-machine-per-hour": "machine_per_hour",
    "pscloud-ip-per-hour": "ip_per_hour",
    "pscloud-disk-per-hour": "disk_per_hour",
    "pscloud-provisioning": "provisioning",
}


# --- time --------------------------------------------------------------------------------------

def utc_stamp(t: float) -> str:
    """20261126T153000Z: whole seconds, sortable, no dashes (checkpoint object names)."""
    return time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(int(t)))


def parse_stamp(s: str) -> float:
    import calendar
    return float(calendar.timegm(time.strptime(s, "%Y%m%dT%H%M%SZ")))


def iso(t: float | None) -> str | None:
    if t is None:
        return None
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


# --- the bucket ----------------------------------------------------------------------------------

class StoreError(Exception):
    pass


class LocalStore:
    """A local folder standing in for the bucket (tests, `python -m tools.cloud local-test`)."""

    def __init__(self, root: str):
        self.root = os.path.abspath(root)
        os.makedirs(self.root, exist_ok=True)

    def __repr__(self):
        return f"LocalStore({self.root})"

    def sibling(self, run: str) -> "LocalStore":
        """Another run's prefix in the same bucket (read here, never written)."""
        other = LocalStore.__new__(LocalStore)
        other.root = os.path.join(os.path.dirname(self.root), run)
        return other

    def url(self, name: str) -> str:
        return os.path.join(self.root, *name.split("/"))

    def _atomic_write(self, name: str, writer) -> None:
        path = self.url(name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
        try:
            writer(tmp)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    def put_bytes(self, name: str, data: bytes) -> None:
        def w(tmp):
            with open(tmp, "wb") as f:
                f.write(data)
        self._atomic_write(name, w)

    def put_file(self, name: str, path: str) -> None:
        self._atomic_write(name, lambda tmp: shutil.copyfile(path, tmp))

    def put_files(self, prefix: str, paths: list[str]) -> list[tuple[str, int]]:
        """Each file to ``prefix`` + its own name; the listing of ``prefix`` after (as
        GcsStore.put_files)."""
        for path in paths:
            self.put_file(prefix + os.path.basename(path), path)
        return self.list(prefix)

    def get_bytes(self, name: str) -> bytes | None:
        try:
            with open(self.url(name), "rb") as f:
                return f.read()
        except FileNotFoundError:
            return None

    def get_file(self, name: str, dest: str, size: int | None = None) -> None:
        src = self.url(name)
        if not os.path.isfile(src):
            raise StoreError(f"not in the bucket: {name}")
        shutil.copyfile(src, dest)

    def get_files(self, names: list[str], folder: str, size: int | None = None) -> None:
        """Each object into ``folder`` under its own last name (as GcsStore.get_files)."""
        for name in names:
            self.get_file(name, os.path.join(folder, name.rsplit("/", 1)[-1]))

    def stat(self, name: str) -> tuple[int, float] | None:
        """(size, time of the last write) of one object, or None if it isn't there."""
        try:
            st = os.stat(self.url(name))
        except FileNotFoundError:
            return None
        return st.st_size, st.st_mtime

    def list(self, prefix: str) -> list[tuple[str, int]]:
        """Objects whose name starts with ``prefix`` (a folder ending in /), with sizes."""
        base = self.url(prefix.rstrip("/"))
        out = []
        if not os.path.isdir(base):
            return out
        for dirpath, _dirs, files in os.walk(base):
            for fn in files:
                if fn.endswith(".tmp"):
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, self.root).replace(os.sep, "/")
                try:
                    out.append((rel, os.path.getsize(full)))
                except FileNotFoundError:
                    pass
        return sorted(out)

    def delete(self, name: str) -> None:
        try:
            os.unlink(self.url(name))
        except FileNotFoundError:
            pass


_NOT_FOUND = re.compile(r"matched no objects|no urls matched|not found|404|does not exist",
                        re.IGNORECASE)
# What `gcloud storage ls` says when a URL lists nothing. stat() takes only this as "not
# listed": it is the check on a read of status.json that found nothing, and a looser match
# ("not found", "404") is the kind of answer that fooled that read on 27 Nov 2026.
_NOT_LISTED = re.compile(r"matched no objects|no urls matched", re.IGNORECASE)


class GcsStore:
    """A Cloud Storage prefix (gs://bucket/runs/<run>) through the gcloud CLI."""

    def __init__(self, base_url: str, gcloud=("gcloud",), timeout: float = 3600.0):
        if not base_url.startswith("gs://"):
            raise ValueError(f"not a gs:// URL: {base_url}")
        self.base = base_url.rstrip("/")
        self.gcloud = list(gcloud)
        self.timeout = timeout

    def __repr__(self):
        return f"GcsStore({self.base})"

    def sibling(self, run: str) -> "GcsStore":
        """Another run's prefix in the same bucket (gs://bucket/runs/<run>)."""
        return GcsStore(self.base.rsplit("/", 1)[0] + "/" + run, gcloud=self.gcloud,
                        timeout=self.timeout)

    def url(self, name: str) -> str:
        return f"{self.base}/{name}"

    def _run(self, args, data: bytes | None = None, timeout: float | None = None,
             env: dict | None = None):
        env = dict(os.environ, CLOUDSDK_CORE_DISABLE_PROMPTS="1", **(env or {}))
        try:
            return subprocess.run(self.gcloud + ["storage"] + list(args), input=data,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
                                  timeout=timeout or self.timeout)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise StoreError(f"gcloud storage {args[0]}: {e}") from e

    @staticmethod
    def _err(p) -> str:
        return (p.stderr or b"").decode("utf-8", "replace").strip()

    def put_bytes(self, name: str, data: bytes) -> None:
        p = self._run(["cp", "-", self.url(name)], data=data, timeout=300)
        if p.returncode:
            raise StoreError(f"upload {name}: {self._err(p)}")

    def _transfer_timeout(self, size: int | None) -> float:
        return self.timeout + float(size or 0) / TRANSFER_FLOOR_BYTES_PER_SECOND

    def put_file(self, name: str, path: str) -> None:
        size = os.path.getsize(path)
        p = self._run(["cp", path, self.url(name)], timeout=self._transfer_timeout(size))
        if p.returncode:
            raise StoreError(f"upload {name}: {self._err(p)}")
        # gcloud checks the hash of every upload; the size check catches a wrong object name.
        listed = dict(self.list(name))
        if listed.get(name) != size:
            raise StoreError(f"upload {name}: the bucket has {listed.get(name)} bytes, "
                             f"the file {size}")

    def put_files(self, prefix: str, paths: list[str]) -> list[tuple[str, int]]:
        """Many files in one ``gcloud storage cp`` to the folder ``prefix`` (ending in /),
        each under its own name, then one listing of ``prefix`` that checks every size;
        returns that listing. A StoreError if any is missing or the wrong size (the caller
        uploads them all again: an object written twice is the same object). gcloud's
        parallel workers are held to one process and four threads, so a burst of uploads
        takes little of a machine that the trainer keeps busy."""
        assert prefix.endswith("/"), prefix
        sizes = {prefix + os.path.basename(p): os.path.getsize(p) for p in paths}
        env = {"CLOUDSDK_STORAGE_PROCESS_COUNT": "1", "CLOUDSDK_STORAGE_THREAD_COUNT": "4"}
        p = self._run(["cp", *paths, self.url(prefix)], env=env,
                      timeout=self._transfer_timeout(sum(sizes.values())))
        if p.returncode:
            raise StoreError(f"upload of {len(paths)} files to {prefix}: {self._err(p)}")
        listing = self.list(prefix)
        listed = dict(listing)
        wrong = [f"{n} ({listed.get(n)} bytes in the bucket, {s} in the file)"
                 for n, s in sorted(sizes.items()) if listed.get(n) != s]
        if wrong:
            raise StoreError(f"upload of {len(paths)} files to {prefix}: "
                             f"{len(wrong)} not right: {', '.join(wrong[:5])}")
        return listing

    def get_bytes(self, name: str) -> bytes | None:
        p = self._run(["cat", self.url(name)], timeout=300)
        if p.returncode:
            if _NOT_FOUND.search(self._err(p)):
                return None
            raise StoreError(f"read {name}: {self._err(p)}")
        return p.stdout

    def get_file(self, name: str, dest: str, size: int | None = None) -> None:
        """One object to ``dest``. ``size`` (its size in the listing, if known) lengthens
        gcloud's time limit for a big one."""
        p = self._run(["cp", self.url(name), dest], timeout=self._transfer_timeout(size))
        if p.returncode:
            raise StoreError(f"download {name}: {self._err(p)}")

    def get_files(self, names: list[str], folder: str, size: int | None = None) -> None:
        """Many objects in one ``gcloud storage cp`` into ``folder``, each under its own last
        name (gcloud checks each one's hash). ``size`` (their total in the listing, if known)
        lengthens gcloud's time limit as for get_file."""
        p = self._run(["cp", *[self.url(n) for n in names], folder.rstrip("/") + "/"],
                      timeout=self._transfer_timeout(size))
        if p.returncode:
            raise StoreError(f"download of {len(names)} objects: {self._err(p)}")

    def list(self, prefix: str) -> list[tuple[str, int]]:
        p = self._run(["ls", "-l", self.url(prefix)], timeout=300)
        if p.returncode:
            if _NOT_FOUND.search(self._err(p)):
                return []
            raise StoreError(f"list {prefix}: {self._err(p)}")
        return parse_ls_long(p.stdout.decode("utf-8", "replace"), self.base + "/")

    def stat(self, name: str) -> tuple[int, float] | None:
        """(size, time of the last write) of one object from the listing, or None if it isn't
        there. A listing that fails for another reason raises StoreError, a 404 or "not found"
        included unless gcloud says the URL matched no objects (_NOT_LISTED)."""
        p = self._run(["ls", "-l", self.url(name)], timeout=300)
        if p.returncode:
            if _NOT_LISTED.search(self._err(p)):
                return None
            raise StoreError(f"list {name}: {self._err(p)}")
        for obj, size, updated in parse_ls_long_times(p.stdout.decode("utf-8", "replace"),
                                                      self.base + "/"):
            if obj == name:
                if updated is None:
                    raise StoreError(f"list {name}: no time in the listing")
                return size, updated
        return None

    def delete(self, name: str) -> None:
        p = self._run(["rm", self.url(name)], timeout=300)
        if p.returncode and not _NOT_FOUND.search(self._err(p)):
            raise StoreError(f"delete {name}: {self._err(p)}")


def parse_ls_long(text: str, base: str) -> list[tuple[str, int]]:
    """Parse ``gcloud storage ls -l`` output: "  <size>  <time>  gs://...". Folders and the
    TOTAL line are skipped. Names are returned relative to ``base``."""
    return [(name, size) for name, size, _t in parse_ls_long_times(text, base)]


def parse_listed_time(text: str) -> float | None:
    """A time as ``gcloud storage ls -l`` prints it (2026-11-27T21:30:01Z), as a Unix time."""
    import datetime
    try:
        t = datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=datetime.timezone.utc)
    return t.timestamp()


def parse_ls_long_times(text: str, base: str) -> list[tuple[str, int, float | None]]:
    """As parse_ls_long, with each object's last write time (None if it can't be read)."""
    out = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0].isdigit() and parts[-1].startswith("gs://"):
            url = parts[-1]
            if url.startswith(base) and not url.endswith("/"):
                out.append((url[len(base):], int(parts[0]), parse_listed_time(parts[1])))
    return sorted(out, key=lambda r: r[:2])


def make_store(url: str, gcloud=("gcloud",)):
    if url.startswith("gs://"):
        return GcsStore(url, gcloud=gcloud)
    return LocalStore(url)


def read_json(store, name: str):
    data = store.get_bytes(name)
    if data is None:
        return None
    try:
        return json.loads(data.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None


def write_json(store, name: str, obj) -> None:
    store.put_bytes(name, (json.dumps(obj, indent=1, sort_keys=True) + "\n").encode("utf-8"))


# --- secrets -----------------------------------------------------------------------------------
# TRAINER_SECRETS (README.md, "Secrets"): read from Google Secret Manager at every start into
# owner-only files in ``secrets_dir`` (outside the trainer's folder), and never uploaded. Every
# upload is checked for their values: a log or a status has them cut out, and a checkpoint or
# an artifact that holds one is not uploaded at all.

SECRET_MIN_BYTES = 8         # shorter values can't be cut out of the logs without harm
SECRET_SCAN_BYTES = 8 << 20  # read files in chunks of this when looking for a secret
REDACTED = b"<secret>"


class SecretError(Exception):
    """A secret could not be read from Secret Manager."""


class BenchmarkReuse(Exception):
    """reuse_artifacts names a benchmark run (BENCHMARK_MARK)."""


class SecretRefused(StoreError):
    """An upload refused because the file holds a secret. That version is never tried again."""


def redact(data: bytes, secrets) -> bytes:
    for v in secrets:
        if v and v in data:
            data = data.replace(v, REDACTED)
    return data


def file_holds(path: str, secrets) -> bool:
    """Whether the file at ``path`` holds any of ``secrets`` (read in chunks, overlapping by
    the longest secret, so a value across a chunk's end is found too)."""
    secrets = [v for v in secrets if v]
    if not secrets:
        return False
    keep = max(len(v) for v in secrets) - 1
    tail = b""
    with open(path, "rb") as f:
        while True:
            chunk = f.read(SECRET_SCAN_BYTES)
            if not chunk:
                return False
            data = tail + chunk
            if any(v in data for v in secrets):
                return True
            tail = data[-keep:] if keep > 0 else b""


class SecretGuard:
    """The store, with each upload checked for the run's secrets. ``put_bytes`` (status,
    state, sessions, logs) cuts them out; ``put_file`` (checkpoints, artifacts) refuses a file
    that holds one, with a StoreError that names the object and never the value. Everything
    else goes to the store as it is."""

    def __init__(self, inner, secrets: list, log=None):
        self.inner = inner
        self.secrets = secrets       # the supervisor's list: filled in once they are read
        self._log = log

    def __repr__(self):
        return repr(self.inner)

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def put_bytes(self, name: str, data: bytes) -> None:
        clean = redact(data, self.secrets)
        if clean != data and self._log is not None:
            self._log(f"cut a secret out of {name} before uploading it")
        self.inner.put_bytes(name, clean)

    def put_file(self, name: str, path: str) -> None:
        if file_holds(path, self.secrets):
            raise SecretRefused(f"refused to upload {name}: it holds a secret (TRAINER_SECRETS)")
        self.inner.put_file(name, path)

    def put_files(self, prefix: str, paths: list[str]):
        """``put_files`` of the files that hold no secret. Returns the listing and the paths
        refused (each to be logged as ``put_file``'s refusal is)."""
        refused = [p for p in paths if file_holds(p, self.secrets)]
        clean = [p for p in paths if p not in refused]
        listing = self.inner.put_files(prefix, clean) if clean else self.inner.list(prefix)
        return listing, refused

    @staticmethod
    def refusal(name: str) -> str:
        return f"refused to upload {name}: it holds a secret (TRAINER_SECRETS)"


# --- checkpoints -------------------------------------------------------------------------------

_CKPT = re.compile(r"^(\d{8})-(\d{8}T\d{6}Z)-(.+)$")


def checkpoint_object(seq: int, mtime: float, name: str) -> str:
    """checkpoints/00000042-20261126T153000Z-blueprint.ckpt: a sequence number (newest is
    highest, across restarts), the file's modification time, and its name on the disk."""
    return f"{CHECKPOINTS}{seq:08d}-{utc_stamp(mtime)}-{name}"


class RemoteCheckpoint(collections.namedtuple("RemoteCheckpoint",
                                              "object seq written_at name size")):
    pass


def parse_checkpoint_object(obj: str, size: int = 0) -> RemoteCheckpoint | None:
    if not obj.startswith(CHECKPOINTS):
        return None
    m = _CKPT.match(obj[len(CHECKPOINTS):])
    if not m:
        return None
    try:
        written = parse_stamp(m.group(2))
    except ValueError:
        return None
    return RemoteCheckpoint(obj, int(m.group(1)), written, m.group(3), size)


def remote_checkpoints(store) -> list[RemoteCheckpoint]:
    out = []
    for obj, size in store.list(CHECKPOINTS):
        c = parse_checkpoint_object(obj, size)
        if c is not None:
            out.append(c)
    return sorted(out, key=lambda c: c.seq)


def restore_batches(todo: list[tuple[str, str, int]]) -> list[list[tuple[str, str, int]]]:
    """(object, name, size) in order, in batches of at most RESTORE_BATCH objects and
    RESTORE_BATCH_BYTES bytes; an object bigger than that is a batch of its own."""
    out: list[list[tuple[str, str, int]]] = []
    batch: list[tuple[str, str, int]] = []
    total = 0
    for item in todo:
        if batch and (len(batch) >= RESTORE_BATCH or total + item[2] > RESTORE_BATCH_BYTES):
            out.append(batch)
            batch, total = [], 0
        batch.append(item)
        total += item[2]
    if batch:
        out.append(batch)
    return out


def is_temporary(name: str) -> bool:
    return name.startswith(".") or name.endswith((".tmp", ".part", ".partial", ".download"))


def local_checkpoints(ckdir: str, pattern: str) -> list[tuple[str, os.stat_result]]:
    """Finished checkpoint files in the trainer's folder: matching ``pattern``, not temporary."""
    out = []
    try:
        entries = list(os.scandir(ckdir))
    except FileNotFoundError:
        return out
    for e in entries:
        if is_temporary(e.name) or not fnmatch.fnmatch(e.name, pattern):
            continue
        try:
            if e.is_file(follow_symlinks=False):
                out.append((e.name, e.stat(follow_symlinks=False)))
        except FileNotFoundError:
            pass
    return sorted(out, key=lambda x: (x[1].st_mtime, x[0]))


def file_key(st: os.stat_result) -> tuple:
    """A version of a file on the disk: a rename over it or a write changes it."""
    return (st.st_ino, st.st_mtime_ns, st.st_size)


def local_artifacts(ckdir: str, patterns, checkpoint_pattern: str) -> list[tuple[str, os.stat_result]]:
    """The trainer's other finished files in its folder: matching one of ``patterns``, not a
    checkpoint, not temporary. Oldest first."""
    out = []
    if not patterns:
        return out
    try:
        entries = list(os.scandir(ckdir))
    except FileNotFoundError:
        return out
    for e in entries:
        if is_temporary(e.name) or fnmatch.fnmatch(e.name, checkpoint_pattern) \
                or not any(fnmatch.fnmatch(e.name, p) for p in patterns):
            continue
        try:
            if e.is_file(follow_symlinks=False):
                out.append((e.name, e.stat(follow_symlinks=False)))
        except FileNotFoundError:
            pass
    return sorted(out, key=lambda x: (x[1].st_mtime, x[0]))


def plan_restore(local: list[tuple[str, float]], remote: list[RemoteCheckpoint]):
    """The bucket checkpoint to download before the trainer starts, or None.

    ``local`` is (name, mtime) of the checkpoints on the disk. The newest one in the bucket is
    downloaded only if it is newer (by whole seconds) than every checkpoint on the disk. A disk
    checkpoint that is newer than the bucket's (a save the 30-second window cut off) stays and is
    uploaded as soon as the supervisor runs.
    """
    if not remote:
        return None
    newest = max(remote, key=lambda c: c.seq)
    newest_local = max((int(m) for _n, m in local), default=None)
    if newest_local is None or int(newest.written_at) > newest_local:
        return newest
    return None


def retention(remote: list[RemoteCheckpoint], keep: int) -> list[RemoteCheckpoint]:
    """The bucket checkpoints to delete: all but the newest ``keep``."""
    ordered = sorted(remote, key=lambda c: c.seq, reverse=True)
    return ordered[max(1, keep):]


# --- cost ----------------------------------------------------------------------------------------

def session_rate(s: dict) -> float:
    return float(s.get("machine_per_hour") or 0.0) + float(s.get("ip_per_hour") or 0.0)


def session_end(s: dict, now: float | None, tail: float) -> float:
    """A live session runs to ``now``; a closed one to its last report plus ``tail`` (the minute
    or so between the last report and the power-off that no report covers), or to ``ended_at``
    when it has one (a boot no supervisor reported, recorded from Kevin's computer with the time
    Google stopped the machine: control.record_unreported_boot)."""
    if now is not None:
        return now
    if s.get("ended_at") is not None:
        return float(s["ended_at"])
    return float(s["last_seen_at"]) + tail


def run_cost(sessions: list[dict], now: float, live_id: str | None = None,
             tail: float = 120.0, disk_per_hour: float = 0.0, disk_to_now: bool = True) -> dict:
    """Estimated cost of a run: each session's hours times its machine and IP prices, plus the
    disk from the first session's start (it exists while the machine is stopped too)."""
    machine = ip = hours = 0.0
    first = None
    last_end = None
    for s in sessions:
        start = float(s["started_at"])
        end = session_end(s, now if s.get("session") == live_id else None, tail)
        h = max(0.0, end - start) / 3600.0
        hours += h
        machine += h * float(s.get("machine_per_hour") or 0.0)
        ip += h * float(s.get("ip_per_hour") or 0.0)
        first = start if first is None else min(first, start)
        last_end = end if last_end is None else max(last_end, end)
    disk = 0.0
    if first is not None and disk_per_hour:
        disk_end = now if disk_to_now else last_end
        disk = max(0.0, disk_end - first) / 3600.0 * disk_per_hour
    return {"machine_usd": machine, "ip_usd": ip, "disk_usd": disk,
            "total_usd": machine + ip + disk, "machine_hours": hours,
            "sessions": len(sessions)}


# --- the machine ---------------------------------------------------------------------------------

class GceMetadata:
    """The metadata server (only reachable on the cloud machine)."""

    BASE = "http://metadata.google.internal/computeMetadata/v1/"

    def __init__(self, base: str | None = None):
        self.base = base or self.BASE

    def get(self, path: str, timeout: float = 2.0) -> str | None:
        req = urllib.request.Request(self.base + path, headers={"Metadata-Flavor": "Google"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8")
        except (urllib.error.URLError, OSError, ValueError):
            return None

    def attributes(self) -> dict:
        raw = self.get("instance/attributes/?recursive=true")
        try:
            return json.loads(raw) if raw else {}
        except ValueError:
            return {}

    def preempted(self) -> bool:
        return (self.get("instance/preempted", timeout=1.0) or "").strip().upper() == "TRUE"

    def instance_info(self) -> dict:
        def last(v):
            return v.rsplit("/", 1)[-1] if v else None
        return {"instance": self.get("instance/name"),
                "zone": last(self.get("instance/zone")),
                "machine_type": last(self.get("instance/machine-type"))}


def boot_session() -> tuple[str | None, float | None]:
    """(boot id, boot time) on Linux, so a supervisor restarted within one boot continues the
    same session and the minutes before it started are counted."""
    try:
        with open("/proc/sys/kernel/random/boot_id") as f:
            boot_id = f.read().strip()
        with open("/proc/uptime") as f:
            uptime = float(f.read().split()[0])
        return boot_id, time.time() - uptime
    except (OSError, ValueError, IndexError):
        return None, None


def memory_info(pid: int | None) -> dict:
    """Memory of the trainer (resident and peak) and of the machine, from /proc (Linux)."""
    out = {"trainer_rss_bytes": None, "trainer_peak_bytes": None,
           "total_bytes": None, "available_bytes": None}
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                k, v = line.split(":", 1)
                if k == "MemTotal":
                    out["total_bytes"] = int(v.split()[0]) * 1024
                elif k == "MemAvailable":
                    out["available_bytes"] = int(v.split()[0]) * 1024
    except (OSError, ValueError):
        pass
    if pid:
        try:
            with open(f"/proc/{pid}/status") as f:
                for line in f:
                    if line.startswith("VmRSS:"):
                        out["trainer_rss_bytes"] = int(line.split()[1]) * 1024
                    elif line.startswith("VmHWM:"):
                        out["trainer_peak_bytes"] = int(line.split()[1]) * 1024
        except (OSError, ValueError, IndexError):
            pass
    return out


# --- progress ------------------------------------------------------------------------------------

def parse_progress(line: str) -> dict | None:
    """A trainer progress line: a JSON object with a numeric ``iterations`` field."""
    line = line.strip()
    if not (line.startswith("{") and line.endswith("}")):
        return None
    try:
        obj = json.loads(line)
    except ValueError:
        return None
    if isinstance(obj, dict) and isinstance(obj.get("iterations"), (int, float)) \
            and not isinstance(obj.get("iterations"), bool):
        return obj
    return None


class Rate:
    """Iterations per second over the last ``window`` seconds."""

    def __init__(self, window: float):
        self.window = window
        self.samples: collections.deque = collections.deque()

    def add(self, t: float, iterations: float) -> None:
        if self.samples and iterations < self.samples[-1][1]:
            self.samples.clear()            # a restart from an older checkpoint
        self.samples.append((t, iterations))
        while len(self.samples) > 2 and self.samples[1][0] < t - self.window:
            self.samples.popleft()

    def per_second(self) -> float | None:
        if len(self.samples) < 2:
            return None
        (t0, i0), (t1, i1) = self.samples[0], self.samples[-1]
        return (i1 - i0) / (t1 - t0) if t1 > t0 else None


# --- configuration -------------------------------------------------------------------------------

def load_run_config(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    unknown = set(raw) - set(DEFAULTS) - {"format"}
    if unknown:
        raise ValueError(f"{path}: unknown settings {sorted(unknown)}")
    cfg = dict(DEFAULTS)
    cfg.update(raw)
    return cfg


def check_run_config(cfg: dict) -> None:
    for key in ("run", "store", "trainer", "checkpoint_dir", "work_dir"):
        if not cfg.get(key):
            raise ValueError(f"run config: {key} is missing")
    if not isinstance(cfg["trainer"], list):
        raise ValueError("run config: trainer must be a list (the command)")
    budget = cfg.get("budget_usd")
    if budget is None or float(budget) <= 0:
        raise ValueError("run config: budget_usd must be above 0 (the hard cap)")
    if cfg.get("machine_per_hour") is None or float(cfg["machine_per_hour"]) < 0:
        raise ValueError("run config: machine_per_hour is missing")
    if int(cfg["keep_checkpoints"]) < 1:
        raise ValueError("run config: keep_checkpoints must be at least 1")
    if not isinstance(cfg.get("artifact_patterns") or [], list):
        raise ValueError("run config: artifact_patterns must be a list of file name patterns")
    secrets = cfg.get("secrets") or []
    if not isinstance(secrets, list):
        raise ValueError("run config: secrets must be a list")
    if secrets:
        d = cfg.get("secrets_dir")
        if not d:
            raise ValueError("run config: secrets need secrets_dir")
        real = os.path.realpath(d)
        ck = os.path.realpath(cfg["checkpoint_dir"])
        staging = os.path.realpath(cfg.get("staging_dir") or os.path.join(
            os.path.dirname(ck.rstrip(os.sep)), ".pscloud-staging"))
        for other in (ck, os.path.realpath(cfg["work_dir"]), staging):
            if real == other or real.startswith(other.rstrip(os.sep) + os.sep) \
                    or other.startswith(real.rstrip(os.sep) + os.sep):
                raise ValueError(f"run config: secrets_dir {d} must be apart from the "
                                 f"checkpoint, work and staging folders")
        pats = list(cfg.get("artifact_patterns") or []) + [cfg["checkpoint_pattern"]]
        names = set()
        for e in secrets:
            if not isinstance(e, dict) or not e.get("secret") or not e.get("file"):
                raise ValueError("run config: each secret needs secret and file")
            f = str(e["file"])
            if "/" in f or f.startswith(".") or f in names \
                    or any(fnmatch.fnmatch(f, p) for p in pats):
                raise ValueError(f"run config: secret file {f!r} must be a plain, unique name "
                                 f"that no artifact or checkpoint pattern matches")
            names.add(f)


# --- the supervisor ------------------------------------------------------------------------------

class Supervisor:
    def __init__(self, cfg: dict, store=None, metadata: GceMetadata | None = None,
                 clock=time.time):
        self.cfg = dict(cfg)
        self.clock = clock
        self.metadata = metadata
        if self.metadata is None and self.cfg.get("gce_metadata"):
            self.metadata = GceMetadata()
        if self.metadata is not None:
            self._apply_metadata()
        check_run_config(self.cfg)
        self.secrets: list[bytes] = []   # the values, once read (fetch_secrets)
        self.secrets_dir = os.path.abspath(self.cfg["secrets_dir"]) \
            if self.cfg.get("secrets") else None
        self.store = SecretGuard(store or make_store(self.cfg["store"],
                                                     gcloud=self.cfg["gcloud"]),
                                 self.secrets, log=self.log)
        self.ckdir = os.path.abspath(self.cfg["checkpoint_dir"])
        self.work = os.path.abspath(self.cfg["work_dir"])
        self.staging = os.path.abspath(self.cfg.get("staging_dir") or os.path.join(
            os.path.dirname(self.ckdir.rstrip(os.sep)), ".pscloud-staging"))
        self.logdir = os.path.join(self.work, "logs")
        for d in (self.ckdir, self.work, self.staging, self.logdir):
            os.makedirs(d, exist_ok=True)
        self.tail = float(self.cfg["session_tail_seconds"]
                          if self.cfg["session_tail_seconds"] is not None
                          else float(self.cfg["status_seconds"]) + 60.0)
        self.lock = threading.RLock()
        self.stop_reason: str | None = None      # shutdown, preempted, budget, stopped
        self.user_stop = False
        self.preempted = False
        self.proc: subprocess.Popen | None = None
        self.trainer = {"state": "starting", "pid": None, "started_at": None, "resumed": None,
                        "exit_code": None, "crashes": 0, "runs": 0}
        self.progress: dict = {}
        self.progress_at: float | None = None
        self.rate = Rate(float(self.cfg["rate_window_seconds"]))
        self.ckpt = {"last_written_at": None, "last_written_name": None,
                     "last_written_bytes": None, "last_uploaded_at": None,
                     "last_uploaded_object": None, "uploads": 0, "upload_failures": 0,
                     "last_error": None, "restored_from": None, "in_bucket": None}
        self.art = {"uploads": 0, "upload_failures": 0, "last_uploaded_at": None,
                    "last_uploaded_name": None, "last_error": None, "restored": 0,
                    "reused": 0, "in_bucket": None, "uploading": None}
        # The version of each artifact in the bucket (file_key), and the names an upload has
        # taken (_claim): both under self.lock, read by both lanes.
        self._art_uploaded: dict[str, tuple] = {}
        self._art_busy: set[str] = set()
        self.closed_sessions: list[dict] = []
        self.session: dict = {}
        self.outcome: str | None = None
        self.detail: str | None = None
        self._quit = threading.Event()              # the upload lanes
        self._quit_reporter = threading.Event()     # the reporter: after the last uploads
        self._shutdown = threading.Event()          # SIGTERM: the machine is going down
        self._uploaded: dict[str, tuple] = {}
        self._next_seq = 1
        self.upload_lock = threading.Lock()         # checkpoints
        self.small_lock = threading.Lock()          # small artifacts: no checkpoint holds them up
        self.big_lock = threading.Lock()            # big artifacts, one at a time
        self._next_preempt_poll = 0.0
        self.sup_log_path = os.path.join(self.logdir, "supervisor.log")
        self.trainer_log_path = None
        # The big files that a finished run has on this disk alone. Kept on the disk too, so that
        # a later start says so from its first report on (keep).
        self.keep_path = os.path.join(self.work, "unsent.json")
        self.kept: list[str] = self._read_kept()

    # --- small helpers ---

    def log(self, msg: str) -> None:
        if getattr(self, "secrets", None):
            msg = redact(msg.encode("utf-8", "replace"), self.secrets).decode("utf-8", "replace")
        line = f"{iso(self.clock())} {msg}"
        print(line, file=sys.stderr, flush=True)
        try:
            with open(self.sup_log_path, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass

    def _apply_metadata(self) -> None:
        attrs = self.metadata.attributes()
        for attr, key in METADATA_OVERRIDES.items():
            if attr in attrs and attrs[attr] != "":
                v = attrs[attr]
                self.cfg[key] = v if key == "provisioning" else float(v)
        info = self.metadata.instance_info()
        for k, v in info.items():
            if v and not self.cfg.get(k):
                self.cfg[k] = v

    def _rates(self) -> float:
        return float(self.cfg["machine_per_hour"]) + float(self.cfg["ip_per_hour"] or 0) \
            + float(self.cfg["disk_per_hour"] or 0)

    def cost(self, now: float | None = None) -> dict:
        now = self.clock() if now is None else now
        sessions = self.closed_sessions + ([self.session] if self.session else [])
        c = run_cost(sessions, now, live_id=self.session.get("session"), tail=self.tail,
                     disk_per_hour=float(self.cfg["disk_per_hour"] or 0))
        c["budget_usd"] = float(self.cfg["budget_usd"])
        c["price_per_hour"] = self._rates()
        return c

    def budget_reached(self, now: float | None = None) -> bool:
        margin = self._rates() * float(self.cfg["budget_margin_seconds"]) / 3600.0
        return self.cost(now)["total_usd"] >= float(self.cfg["budget_usd"]) - margin

    def stop_at(self) -> float:
        """When ``budget_reached`` will be true if the machine goes on running (Unix time). The
        trainer gets it as ``PSCLOUD_STOP_AT``, so that it starts only what can still end."""
        now, rate = self.clock(), self._rates()
        left = float(self.cfg["budget_usd"]) - self.cost(now)["total_usd"]
        return now + max(0.0, left * 3600.0 / rate - float(self.cfg["budget_margin_seconds"])) if rate > 0 else now + 1e9

    def request_stop(self, reason: str) -> None:
        with self.lock:
            if self.stop_reason is None:
                self.stop_reason = reason
                self.log(f"stop requested: {reason}")
            elif self.stop_reason == "shutdown" and reason == "preempted":
                self.stop_reason = "preempted"
            proc = self.proc
        if proc is not None and proc.poll() is None:
            try:
                proc.send_signal(signal.SIGTERM)
            except OSError:
                pass

    def _on_signal(self, signum, _frame) -> None:
        # SIGTERM from systemd (shutdown, preemption, Google's stop at the cap, `systemctl
        # stop`) or Ctrl-C.
        self._shutdown.set()
        self.request_stop("shutdown")

    # --- sessions ---

    def _load_sessions(self) -> None:
        boot_id, boot_time = (boot_session() if self.cfg.get("session_from_boot")
                              else (None, None))
        sid = self.session.get("session") or boot_id or uuid.uuid4().hex
        own = None
        self.closed_sessions = []
        for obj, _size in self.store.list(SESSIONS):
            s = read_json(self.store, obj)
            if not isinstance(s, dict) or "started_at" not in s:
                continue
            if s.get("session") == sid:
                own = s
            else:
                self.closed_sessions.append(s)
        now = self.clock()
        if own is None:
            own = {"session": sid, "run": self.cfg["run"], "started_at": boot_time or now,
                   "instance": self.cfg.get("instance") or socket.gethostname(),
                   "zone": self.cfg.get("zone"), "machine_type": self.cfg.get("machine_type"),
                   "provisioning": self.cfg.get("provisioning")}
        own.update({"last_seen_at": now,
                    "machine_per_hour": float(self.cfg["machine_per_hour"]),
                    "ip_per_hour": float(self.cfg["ip_per_hour"] or 0)})
        self.session = own
        self.log(f"session {sid}: {len(self.closed_sessions)} earlier session(s) in the bucket")

    def _write_session(self) -> None:
        with self.lock:
            self.session["last_seen_at"] = self.clock()
            s = dict(self.session)
        write_json(self.store, f"{SESSIONS}{s['session']}.json", s)

    # --- status ---

    def status(self) -> dict:
        now = self.clock()
        with self.lock:
            prog = dict(self.progress)
            st = {
                "format": FORMAT,
                "run": self.cfg["run"],
                "session": self.session.get("session"),
                "instance": self.session.get("instance"),
                "zone": self.session.get("zone"),
                "machine_type": self.session.get("machine_type"),
                "provisioning": self.session.get("provisioning"),
                "updated_at": now,
                "session_started_at": self.session.get("started_at"),
                "supervisor_pid": os.getpid(),
                "trainer": dict(self.trainer),
                "progress": {
                    "iterations": prog.get("iterations"),
                    "target_iterations": prog.get("target_iterations"),
                    "iterations_per_second": self.rate.per_second(),
                    "updated_at": self.progress_at,
                    "line": prog,
                },
                "memory": self._memory(),
                "checkpoints": dict(self.ckpt),
                "artifacts": dict(self.art),
                "cost": self.cost(now),
                "stop_reason": self.stop_reason,
                "outcome": self.outcome,
                UNSENT: list(self.kept),
            }
        return st

    def _memory(self) -> dict:
        """memory_info for the running trainer. The trainer's peak is kept for the session, so
        the report written after it exits still has it (the peak is what TRAINER_MEMORY_GB is
        set from)."""
        mem = memory_info(self.trainer.get("pid")
                          if self.trainer.get("state") == "running" else None)
        peak = max(mem.get("trainer_peak_bytes") or 0, getattr(self, "_trainer_peak", 0))
        self._trainer_peak = peak
        mem["session_trainer_peak_bytes"] = peak or None
        return mem

    def _read_kept(self) -> list[str]:
        try:
            with open(self.keep_path, encoding="utf-8") as f:
                names = json.load(f)
            return [n for n in names if os.path.exists(os.path.join(self.ckdir, n))]
        except (OSError, ValueError, TypeError):
            return []

    def keep(self, names: list[str]) -> None:
        """The run is finished and only this disk has ``names``: written on the disk and in every
        status.json from here on, also those of later starts, until each one is in the bucket.
        recover then never puts a new machine in this one's place (that would delete the disk)."""
        with self.lock:
            if list(names) == self.kept:
                return
            self.kept = list(names)
            try:
                if self.kept:
                    with open(self.keep_path + ".tmp", "w", encoding="utf-8") as f:
                        json.dump(self.kept, f)
                    os.replace(self.keep_path + ".tmp", self.keep_path)
                elif os.path.exists(self.keep_path):
                    os.remove(self.keep_path)
            except OSError as e:
                self.log(f"{self.keep_path} not written: {e}")

    def _still_kept(self) -> list[str]:
        """The names of ``kept`` that are still on this disk and that the bucket doesn't have."""
        out = []
        with self.lock:
            for n in self.kept:
                try:
                    st = os.stat(os.path.join(self.ckdir, n))
                except OSError:
                    continue
                if self._art_uploaded.get(n) != file_key(st):
                    out.append(n)
        return out

    def write_status(self) -> None:
        if self.kept:
            self.keep(self._still_kept())
        try:
            write_json(self.store, STATUS, self.status())
            self._write_session()
        except StoreError as e:
            self.log(f"status not written: {e}")

    def upload_logs(self) -> None:
        sid = self.session.get("session")
        for path, suffix in ((self.trainer_log_path, "trainer"),
                             (self.sup_log_path, "supervisor")):
            if not path or not os.path.exists(path):
                continue
            try:
                size = os.path.getsize(path)
                with open(path, "rb") as f:
                    f.seek(max(0, size - int(self.cfg["log_tail_bytes"])))
                    data = f.read()
                self.store.put_bytes(f"{LOGS}{sid}-{suffix}.log", data)
            except (OSError, StoreError) as e:
                self.log(f"log not uploaded: {e}")

    def write_state(self, state: str, detail: str, left: list[str] | None = None) -> None:
        """``left``: the files that only this machine's disk has, so that recover keeps it."""
        obj = {"state": state, "at": self.clock(), "detail": detail,
               "session": self.session.get("session"), **({UNSENT: left} if left else {})}
        try:
            write_json(self.store, STATE, obj)
        except StoreError as e:
            self.log(f"state not written: {e}")

    # --- checkpoints ---

    def _init_checkpoints(self) -> None:
        """Restore the newest bucket checkpoint if it is newer than the disk's, and note which
        disk files are already in the bucket."""
        remote = remote_checkpoints(self.store)
        self._next_seq = (max(c.seq for c in remote) + 1) if remote else 1
        local = local_checkpoints(self.ckdir, self.cfg["checkpoint_pattern"])
        pick = plan_restore([(n, st.st_mtime) for n, st in local], remote)
        if pick is not None:
            dest = os.path.join(self.ckdir, pick.name)
            tmp = os.path.join(self.ckdir, f".{pick.name}.download")
            self.log(f"restoring {pick.object} ({pick.size} bytes) from the bucket")
            self.store.get_file(pick.object, tmp)
            if pick.size and os.path.getsize(tmp) != pick.size:
                os.unlink(tmp)
                raise StoreError(f"download of {pick.object} has the wrong size")
            os.utime(tmp, (pick.written_at, pick.written_at))
            os.replace(tmp, dest)
            self.ckpt["restored_from"] = pick.object
            local = local_checkpoints(self.ckdir, self.cfg["checkpoint_pattern"])
        elif local:
            self.log(f"the disk has the newest checkpoint ({local[-1][0]})")
        for name, st in local:
            if any(c.name == name and int(c.written_at) == int(st.st_mtime) for c in remote):
                self._uploaded[name] = (st.st_ino, st.st_mtime_ns, st.st_size)
        if local:
            name, st = local[-1]
            self.ckpt.update(last_written_at=st.st_mtime, last_written_name=name,
                             last_written_bytes=st.st_size)
        self.ckpt["in_bucket"] = len(remote)
        self._init_artifacts()
        self._reuse_artifacts()
        for f in os.listdir(self.staging):
            path = os.path.join(self.staging, f)
            try:
                if os.path.isdir(path) and not os.path.islink(path):
                    shutil.rmtree(path)      # a batch's folder (upload_artifact_batch)
                else:
                    os.unlink(path)
            except OSError:
                pass

    def _init_artifacts(self) -> None:
        """Put back the artifacts the run uploaded that this disk lacks (a new machine starts
        with an empty disk), so the trainer finds its earlier results. A file the disk has
        stays as it is: it is the same or newer, and is uploaded if it changed."""
        patterns = self.cfg.get("artifact_patterns") or []
        if not patterns:
            return
        remote = dict(self.store.list(ARTIFACTS))
        self.art["in_bucket"] = len(remote)
        have = {n for n, _st in local_artifacts(self.ckdir, patterns,
                                                 self.cfg["checkpoint_pattern"])}
        todo = []
        for obj, size in sorted(remote.items()):
            name = obj[len(ARTIFACTS):]
            if "/" in name or name in have or is_temporary(name) \
                    or not any(fnmatch.fnmatch(name, p) for p in patterns):
                continue
            todo.append((obj, name, size))
        # Each batch lands in a hidden folder on the same disk (never taken for an artifact),
        # and each file is moved into place only once its size is the listing's: a batch that
        # fails leaves the files moved before it, and the retry fetches the rest.
        folder = os.path.join(self.ckdir, ".restore")
        try:
            for batch in restore_batches(todo):
                shutil.rmtree(folder, ignore_errors=True)
                os.makedirs(folder)
                total = sum(size for _obj, _name, size in batch)
                more = f" and {len(batch) - 1} more" if len(batch) > 1 else ""
                self.log(f"restoring {batch[0][0]}{more} ({total} bytes) from the bucket")
                self.store.get_files([obj for obj, _name, _size in batch], folder, size=total)
                for obj, name, size in batch:
                    src = os.path.join(folder, name)
                    got = os.path.getsize(src) if os.path.isfile(src) else None
                    if got != size:
                        raise StoreError(f"download of {obj} has the wrong size ({got} bytes, "
                                         f"the bucket lists {size})")
                    dest = os.path.join(self.ckdir, name)
                    os.replace(src, dest)
                    self._art_uploaded[name] = file_key(os.stat(dest))
                    self.art["restored"] += 1
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        for name, st in local_artifacts(self.ckdir, patterns, self.cfg["checkpoint_pattern"]):
            if name not in self._art_uploaded and remote.get(ARTIFACTS + name) == st.st_size:
                # In the bucket already, from an earlier boot of this machine.
                self._art_uploaded[name] = file_key(st)

    def _reuse_artifacts(self) -> None:
        """Put on the disk the earlier runs' artifacts that ``reuse_artifacts`` names
        ({"run", "pattern"}) and the disk lacks, such as leaf table parts another run built.
        They are counted as uploaded, so they never go to this run's artifacts/ (unless the
        trainer changes them)."""
        for r in self.cfg.get("reuse_artifacts") or []:
            other = self.store.sibling(r["run"])
            found = [(obj[len(ARTIFACTS):], size) for obj, size in other.list(ARTIFACTS)]
            if any(n == BENCHMARK_MARK for n, _size in found):
                raise BenchmarkReuse(f"reuse_artifacts names run {r['run']}, a benchmark run "
                                 f"({BENCHMARK_MARK}): its files are never reused by another run")
            found = [(n, size) for n, size in found if "/" not in n and not is_temporary(n)
                     and fnmatch.fnmatch(n, r["pattern"])]
            if not found:
                self.log(f"reuse: run {r['run']} has no artifacts matching {r['pattern']}")
            for name, size in found:
                dest = os.path.join(self.ckdir, name)
                if os.path.exists(dest) and os.path.getsize(dest) == size:
                    st = os.stat(dest)
                else:
                    tmp = os.path.join(self.ckdir, f".{name}.download")
                    self.log(f"reusing {name} ({size} bytes) from run {r['run']}")
                    other.get_file(ARTIFACTS + name, tmp, size=size)
                    if os.path.getsize(tmp) != size:
                        os.unlink(tmp)
                        raise StoreError(f"download of {r['run']}/{name} has the wrong size")
                    os.replace(tmp, dest)
                    st = os.stat(dest)
                    self.art["reused"] += 1
                self._art_uploaded[name] = file_key(st)

    def pending_artifacts(self, settle: bool = True,
                          big: bool | None = None) -> list[tuple[str, os.stat_result]]:
        """The artifacts to upload: changed since their last upload, not being uploaded, and
        settled unless ``settle`` is False. ``big`` False: the small ones, oldest first; True:
        the big ones (SMALL_ARTIFACT_BYTES and over), the smallest first; None: both, the
        small ones first."""
        now = time.time()
        with self.lock:
            done = dict(self._art_uploaded)
            busy = set(self._art_busy)
        small_out, big_out = [], []
        for name, st in local_artifacts(self.ckdir, self.cfg.get("artifact_patterns") or [],
                                        self.cfg["checkpoint_pattern"]):
            if name in busy or done.get(name) == file_key(st):
                continue
            if settle and now - st.st_mtime < float(self.cfg["settle_seconds"]):
                continue
            (big_out if st.st_size >= SMALL_ARTIFACT_BYTES else small_out).append((name, st))
        big_out.sort(key=lambda x: (x[1].st_size, x[0]))
        if big is None:
            return small_out + big_out
        return big_out if big else small_out

    def _claim(self, name: str) -> bool:
        """Take ``name`` for an upload, under the lane's lock: False if the version on the
        disk now is in the bucket already, or another upload has the name. A caller may have
        listed it as pending while another upload was sending that very version: each version
        of a file goes up once (the judged build run's 117.8 GB leaf table went up twice, the
        second copy taking the time its small results needed before the cap, 12 Dec 2026).
        _unclaim gives the name back."""
        try:
            st = os.stat(os.path.join(self.ckdir, name), follow_symlinks=False)
        except FileNotFoundError:
            return False
        with self.lock:
            if name in self._art_busy or self._art_uploaded.get(name) == file_key(st):
                return False
            self._art_busy.add(name)
        return True

    def _unclaim(self, names) -> None:
        with self.lock:
            self._art_busy.difference_update(names)

    def _art_done(self, name: str, key: tuple | None) -> None:
        if key is not None:
            with self.lock:
                self._art_uploaded[name] = key

    def upload_artifact(self, name: str, st: os.stat_result | None = None) -> bool:
        """Upload one version of an artifact to artifacts/<name>: the big lane's (one at a
        time), unless that version is in the bucket already or being sent (_claim). Never
        deleted from the bucket. A big file is pinned with a hard link (the trainer writes
        those whole and renames them); a small one, which the trainer may append to, is copied
        first. False only if an upload failed."""
        with self.big_lock:
            if not self._claim(name):
                return True
            try:
                return self._upload_artifact(name)
            finally:
                self._unclaim([name])

    def _upload_artifact(self, name: str) -> bool:
        src = os.path.join(self.ckdir, name)
        staged = os.path.join(self.staging, f"artifact-{name}.{os.getpid()}")
        try:
            if os.path.exists(staged):
                os.unlink(staged)
            linked = False
            if os.path.getsize(src) >= SMALL_ARTIFACT_BYTES:
                try:
                    os.link(src, staged)
                    linked = True
                except OSError:
                    pass
            if not linked:
                shutil.copy2(src, staged)
            after = os.stat(src)
            sst = os.stat(staged)
            key = file_key(after) if sst.st_size == after.st_size else None
        except FileNotFoundError:
            return False
        try:
            t0 = time.time()
            with self.lock:
                self.art["uploading"] = {"name": name, "bytes": sst.st_size,
                                         "since": self.clock()}
            self.store.put_file(ARTIFACTS + name, staged)
            self._art_done(name, key)
            with self.lock:
                self.art.update(uploads=self.art["uploads"] + 1, last_uploaded_at=self.clock(),
                                last_uploaded_name=name, last_error=None)
            self.log(f"uploaded {ARTIFACTS}{name} ({sst.st_size} bytes, "
                     f"{time.time() - t0:.1f} s)")
            return True
        except (StoreError, OSError) as e:
            if isinstance(e, SecretRefused):
                self._art_done(name, key)        # this version stays on the machine
            with self.lock:
                self.art["upload_failures"] += 1
                self.art["last_error"] = str(e)[-500:]
            self.log(f"upload of artifact {name} failed: {e}")
            return False
        finally:
            with self.lock:
                self.art["uploading"] = None
            try:
                os.unlink(staged)
            except OSError:
                pass
            try:
                n = len(self.store.list(ARTIFACTS))
                with self.lock:
                    self.art["in_bucket"] = n
            except StoreError:
                pass

    def upload_artifacts(self, pending: list[tuple[str, os.stat_result]]) -> bool:
        """Upload some of what ``pending_artifacts`` found: the small ones (at most
        ARTIFACT_BATCH) together with ``upload_artifact_batch``, or if there are none, the
        smallest big one alone. False only if an upload failed."""
        small = [(n, s) for n, s in pending if s.st_size < SMALL_ARTIFACT_BYTES]
        if small:
            return self.upload_artifact_batch(small[:ARTIFACT_BATCH])
        name, st = min(pending, key=lambda x: (x[1].st_size, x[0]))
        return self.upload_artifact(name, st)

    def upload_artifact_batch(self, items: list[tuple[str, os.stat_result]]) -> bool:
        """Upload small artifacts together, each to artifacts/<name>: the checkpoint lane's.
        Each is copied first into a staging folder under its own name (pinning that version,
        as upload_artifact does for a small one), then all of them go up in one upload checked
        by one listing. One whose version is in the bucket already or being sent is left out
        (_claim). A file that holds a secret is refused and logged as upload_artifact refuses
        it; if the upload fails, none of them counts as uploaded and the next try sends them
        all. False only if the upload failed."""
        with self.small_lock:
            names = [name for name, _st in items if self._claim(name)]
            if not names:
                return True
            folder = os.path.join(self.staging, f"artifacts.{os.getpid()}")
            shutil.rmtree(folder, ignore_errors=True)
            os.makedirs(folder)
            try:
                staged = []
                for name in names:
                    src = os.path.join(self.ckdir, name)
                    dst = os.path.join(folder, name)
                    try:
                        shutil.copy2(src, dst)
                        after = os.stat(src)
                    except FileNotFoundError:
                        continue
                    size = os.path.getsize(dst)
                    key = file_key(after) if size == after.st_size else None
                    staged.append((name, dst, size, key))
                if not staged:
                    return False
                t0 = time.time()
                try:
                    listing, refused = self.store.put_files(ARTIFACTS,
                                                            [d for _, d, _, _ in staged])
                except (StoreError, OSError) as e:
                    with self.lock:
                        self.art["upload_failures"] += 1
                        self.art["last_error"] = str(e)[-500:]
                    self.log(f"upload of {len(staged)} artifacts failed: {e}")
                    return False
                secs = time.time() - t0
                refused = set(refused)
                sent = []
                for name, dst, size, key in staged:
                    self._art_done(name, key)            # a refused one stays on the machine
                    if dst in refused:
                        error = SecretGuard.refusal(ARTIFACTS + name)
                        with self.lock:
                            self.art["upload_failures"] += 1
                            self.art["last_error"] = error
                        self.log(f"upload of artifact {name} failed: {error}")
                        continue
                    sent.append(name)
                    self.log(f"uploaded {ARTIFACTS}{name} ({size} bytes, {secs:.1f} s)")
                with self.lock:
                    self.art["in_bucket"] = len(listing)
                    if sent:
                        self.art.update(uploads=self.art["uploads"] + len(sent),
                                        last_uploaded_at=self.clock(),
                                        last_uploaded_name=sent[-1])
                        if not refused:
                            self.art["last_error"] = None
                return True
            finally:
                self._unclaim(names)
                shutil.rmtree(folder, ignore_errors=True)

    def has_local_checkpoint(self) -> bool:
        return bool(local_checkpoints(self.ckdir, self.cfg["checkpoint_pattern"]))

    def pending_checkpoints(self, settle: bool = True) -> list[tuple[str, os.stat_result]]:
        now = time.time()
        out = []
        for name, st in local_checkpoints(self.ckdir, self.cfg["checkpoint_pattern"]):
            if self._uploaded.get(name) == (st.st_ino, st.st_mtime_ns, st.st_size):
                continue
            if settle and now - st.st_mtime < float(self.cfg["settle_seconds"]):
                continue
            out.append((name, st))
        return out

    def upload_one(self, name: str, st: os.stat_result) -> bool:
        """Upload one version of a checkpoint file, then delete all but the newest few. A
        version that went up while this waited for the lock (the uploader sending it as the
        trainer exited) is not sent again."""
        with self.upload_lock:
            try:
                now = os.stat(os.path.join(self.ckdir, name))
            except FileNotFoundError:
                return False
            if self._uploaded.get(name) == file_key(now):
                return True
            return self._upload_one(name, st)

    def _upload_one(self, name: str, st: os.stat_result) -> bool:
        src = os.path.join(self.ckdir, name)
        staged = os.path.join(self.staging, f"{name}.{os.getpid()}")
        try:
            if os.path.exists(staged):
                os.unlink(staged)
            before = os.stat(src)
            try:
                os.link(src, staged)       # pins this version: the trainer may rename over src
                linked = True
            except OSError:
                shutil.copy2(src, staged)  # another file system: copy, then check src held still
                linked = False
            sst = os.stat(staged)
            if linked:
                key = (sst.st_ino, sst.st_mtime_ns, sst.st_size)
            else:
                after = os.stat(src)
                same = (before.st_ino, before.st_mtime_ns, before.st_size) == \
                    (after.st_ino, after.st_mtime_ns, after.st_size)
                key = (after.st_ino, after.st_mtime_ns, after.st_size) if same else None
        except FileNotFoundError:
            return False
        try:
            obj = checkpoint_object(self._next_seq, sst.st_mtime, name)
            t0 = time.time()
            self.store.put_file(obj, staged)
            self._next_seq += 1
            if key is not None:
                self._uploaded[name] = key
            with self.lock:
                self.ckpt.update(last_uploaded_at=self.clock(), last_uploaded_object=obj,
                                 uploads=self.ckpt["uploads"] + 1, last_error=None)
            self.log(f"uploaded {obj} ({sst.st_size} bytes, {time.time() - t0:.1f} s)")
        except (StoreError, OSError) as e:
            if isinstance(e, SecretRefused) and key is not None:
                self._uploaded[name] = key              # this version stays on the machine
            with self.lock:
                self.ckpt["upload_failures"] += 1
                self.ckpt["last_error"] = str(e)[-500:]
            self.log(f"upload of {name} failed: {e}")
            return False
        finally:
            try:
                os.unlink(staged)
            except OSError:
                pass
        self.prune()
        return True

    def prune(self) -> None:
        """Delete all but the newest ``keep_checkpoints`` in the bucket (after an upload, so the
        bucket never holds fewer). A failure here is retried after the next upload."""
        try:
            remote = remote_checkpoints(self.store)
            for c in retention(remote, int(self.cfg["keep_checkpoints"])):
                self.store.delete(c.object)
            with self.lock:
                self.ckpt["in_bucket"] = min(len(remote), int(self.cfg["keep_checkpoints"]))
        except StoreError as e:
            self.log(f"old checkpoints not deleted yet: {e}")

    def note_written(self) -> None:
        local = local_checkpoints(self.ckdir, self.cfg["checkpoint_pattern"])
        if local:
            name, st = local[-1]
            with self.lock:
                self.ckpt.update(last_written_at=st.st_mtime, last_written_name=name,
                                 last_written_bytes=st.st_size)

    def _uploader(self) -> None:
        """The checkpoint lane: the checkpoints, then the small artifacts in batches. A big
        table being sent in the big lane never holds them up."""
        backoff = 0.0
        while not self._quit.is_set():
            self.note_written()
            pending = self.pending_checkpoints()
            if pending:
                name, st = pending[0]
                if self.upload_one(name, st):
                    backoff = 0.0
                    continue
                backoff = min(60.0, max(5.0, backoff * 2))
                self._quit.wait(backoff)
                continue
            # Checkpoints first: they are what a new machine resumes from.
            pending = self.pending_artifacts(big=False)
            if pending:
                if self.upload_artifact_batch(pending[:ARTIFACT_BATCH]):
                    backoff = 0.0
                    continue
                backoff = min(60.0, max(5.0, backoff * 2))
                self._quit.wait(backoff)
                continue
            self._quit.wait(float(self.cfg["scan_seconds"]))

    def _big_uploader(self) -> None:
        """The big lane: the big artifacts, one at a time, the smallest first."""
        backoff = 0.0
        while not self._quit.is_set():
            pending = self.pending_artifacts(big=True)
            if pending:
                name, st = pending[0]
                if self.upload_artifact(name, st):
                    backoff = 0.0
                    continue
                backoff = min(60.0, max(5.0, backoff * 2))
                self._quit.wait(backoff)
                continue
            self._quit.wait(float(self.cfg["scan_seconds"]))

    def flush_checkpoints(self, deadline: float) -> None:
        """After the trainer exits: upload whatever is new, retrying until the deadline.
        Checkpoints first, then the small artifacts (the big ones are flush_big's, after)."""
        # An upload the checkpoint lane is still making ends first (it may be the version
        # listed as pending here: upload_one and _claim then leave it out).
        for lock in (self.upload_lock, self.small_lock):
            if lock.acquire(timeout=max(0.0, deadline - time.time())):
                lock.release()
        attempt = 0
        while time.time() < deadline:
            self.note_written()
            pending = self.pending_checkpoints(settle=False)
            if not pending:
                break
            name, st = pending[0]
            if not self.upload_one(name, st):
                attempt += 1
                time.sleep(min(10.0, 1.0 * attempt))
        if self.pending_checkpoints(settle=False):
            self.log("final upload not finished before the deadline; the disk keeps it")
            return
        self.flush_small(deadline)

    def flush_small(self, deadline: float) -> None:
        """After the trainer exits: the small artifacts, retrying until the deadline."""
        attempt = 0
        while time.time() < deadline:
            pending = self.pending_artifacts(settle=False, big=False)
            if not pending:
                return
            if not self.upload_artifact_batch(pending[:ARTIFACT_BATCH]):
                attempt += 1
                time.sleep(min(10.0, 1.0 * attempt))
        if self.pending_artifacts(settle=False, big=False):
            self.log("artifacts not all uploaded before the deadline; the disk keeps them")

    def _going_down(self) -> bool:
        """The machine is being shut down: SIGTERM (a preemption, Google's stop at the cap,
        systemctl stop) or Google's preemption notice."""
        if self._shutdown.is_set() or self.preempted:
            return True
        now = time.time()
        if self.metadata is not None and now >= self._next_preempt_poll:
            self._next_preempt_poll = now + float(self.cfg["preempt_poll_seconds"])
            if self.metadata.preempted():
                self.preempted = True
        return self.preempted

    def flush_big(self, lane: threading.Thread | None) -> list[tuple[str, int]]:
        """After the trainer exits and the checkpoints and small artifacts are up: the big
        artifacts. The one the big lane is sending goes on to its end, then each one left,
        the smallest first, each tried at most three times. No deadline but the cap (Google
        stops the machine there) and gcloud's time limit: a big table takes longer than
        FINAL_UPLOAD_SECONDS by nature, and it is what the run was for. If the machine is
        going down meanwhile, what is left stays on the disk (the next start sends it).
        Returns what is left, (name, bytes)."""
        while lane is not None and lane.is_alive() and not self._going_down():
            lane.join(timeout=1.0)
        tries: dict[str, int] = {}
        while not self._going_down():
            pending = [(n, st) for n, st in self.pending_artifacts(settle=False, big=True)
                       if tries.get(n, 0) < 3]
            if not pending:
                break
            name, st = pending[0]
            if not self.upload_artifact(name, st):
                tries[name] = tries.get(name, 0) + 1
                time.sleep(min(10.0, 1.0 * tries[name]))
        left = self.big_left()
        if left:
            self.log(f"{len(left)} big artifact(s) not uploaded "
                     f"({sum(b for _n, b in left)} bytes: {', '.join(n for n, _b in left)}); "
                     f"the disk keeps them")
        return left

    def last_step(self) -> str:
        """``last_args``: a run is done and all of it is in the bucket. The trainer's program runs
        once more with these words behind its command, for something that is only nice to have,
        and what it wrote goes up too. It gets ``last_seconds``, and never the last ten minutes
        before the cap. Whatever comes of it, the run ends as it would have ended: if the program
        fails or is late, if the machine goes down or an upload fails, its big files are deleted,
        so that no file of this step keeps the machine. Before the final state: recover deletes
        a finished run's machine at once. Returns what became of it, for that state."""
        rate, new = self._rates(), []
        room = 1e9 if rate <= 0 else (float(self.cfg["budget_usd"]) - self.cost()["total_usd"]) \
            * 3600.0 / rate - LAST_SPARE_SECONDS
        limit = float(self.cfg["last_seconds"])
        if room < min(limit, 300.0):
            said = f"no last step: {max(0.0, room) / 60:.0f} minutes of room under the cap"
            self.log(said)
            return said
        t0, limit = time.time(), min(limit, room)
        end, before = t0 + limit, {n for n, _st in self._artifacts_here()}

        def over() -> str | None:
            if self._going_down():
                return "the machine is going down"
            if self.user_stop:
                return "a stop was asked for"
            return f"it isn't done after {limit / 60:.0f} minutes" if time.time() >= end else None

        try:
            why = self._last_program(over)
            new = [n for n, _st in self._artifacts_here() if n not in before]
            if why is None:
                # In a thread: gcloud itself may take an hour over an upload that hangs.
                lane = threading.Thread(target=self.flush_big, args=(None,), daemon=True)
                lane.start()
                while lane.is_alive() and why is None:
                    lane.join(timeout=0.2)
                    why = over() if lane.is_alive() else None
                missing = [n for n, _size in self.big_left() if n in new]
                if why is None and missing:
                    why = f"{', '.join(missing)} didn't get through to the bucket"
        except Exception as e:                              # nothing here may cost a finished run
            why = f"{type(e).__name__}: {e}"
            new = [n for n, _st in self._artifacts_here() if n not in before]
        if why is not None:
            for name in new:
                path = os.path.join(self.ckdir, name)
                try:
                    if os.path.getsize(path) >= SMALL_ARTIFACT_BYTES:
                        os.unlink(path)
                except OSError as e:
                    self.log(f"{name} not deleted: {e}")
        self.flush_small(time.time() + 60.0)                # its record, whatever it says
        said = f"the last step: {'done' if why is None else 'nothing, ' + why}"
        self.log(f"{said} ({time.time() - t0:.0f} s)")
        return said

    def _artifacts_here(self) -> list[tuple[str, os.stat_result]]:
        return local_artifacts(self.ckdir, self.cfg.get("artifact_patterns") or [],
                               self.cfg["checkpoint_pattern"])

    def _last_program(self, over) -> str | None:
        """The last step's program, until ``over`` says why it has to end. None if it ended well."""
        cmd = self.trainer_command(False) + list(self.cfg["last_args"])
        self.log(f"the last step: {' '.join(cmd)}")
        env = dict(os.environ, PYTHONUNBUFFERED="1", PSCLOUD_RUN=str(self.cfg["run"]),
                   PSCLOUD_SESSION=str(self.session.get("session")))
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, cwd=self.work, env=env,
                                start_new_session=True)
        path = self.trainer_log_path or os.path.join(self.logdir, "trainer-last.log")
        reader = threading.Thread(target=self._read_output, args=(proc, path), daemon=True)
        reader.start()
        why = None
        while proc.poll() is None and why is None:
            time.sleep(0.1)
            why = over()
        # What it started goes with it: first asked, so that it can write its record, then not.
        for sig, wait in ((signal.SIGTERM, 10.0), (signal.SIGKILL, 10.0)):
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, sig)
                    proc.wait(timeout=wait)
                except (OSError, subprocess.TimeoutExpired):
                    pass
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        reader.join(timeout=10)
        if why is None and proc.returncode != 0:
            why = f"it ended with code {proc.returncode}"
        return why

    def big_left(self) -> list[tuple[str, int]]:
        """The big artifacts on this disk that this start hasn't seen in the bucket, (name, bytes)."""
        with self.lock:
            done = dict(self._art_uploaded)
        return [(n, st.st_size) for n, st in local_artifacts(
            self.ckdir, self.cfg.get("artifact_patterns") or [], self.cfg["checkpoint_pattern"])
            if st.st_size >= SMALL_ARTIFACT_BYTES and done.get(n) != file_key(st)]

    # --- the reporter thread ---

    def _reporter(self) -> None:
        now = time.time()
        next_status = now
        next_control = now
        while not self._quit_reporter.is_set():
            now = time.time()
            if now >= next_status:
                self.write_status()
                self.upload_logs()
                next_status = now + float(self.cfg["status_seconds"])
            if now >= next_control:
                try:
                    if self.store.get_bytes(STOP_MARKER) is not None:
                        self.user_stop = True
                except StoreError as e:
                    self.log(f"stop marker not read: {e}")
                next_control = now + float(self.cfg["control_seconds"])
            self._quit_reporter.wait(0.5)

    # --- the trainer ---

    def trainer_command(self, resume: bool) -> list[str]:
        cmd = list(self.cfg["trainer"])
        if self.cfg.get("config"):
            cmd += ["--config", self.cfg["config"]]
        cmd += ["--checkpoint-dir", self.ckdir]
        if resume:
            cmd.append("--resume")
        return cmd + list(self.cfg.get("trainer_args") or [])

    def _read_output(self, proc, log_path: str) -> None:
        with open(log_path, "ab") as log:
            for raw in iter(proc.stdout.readline, b""):
                raw = redact(raw, self.secrets)
                log.write(raw)
                log.flush()
                p = parse_progress(raw.decode("utf-8", "replace"))
                if p is not None:
                    t = self.clock()
                    with self.lock:
                        self.progress = p
                        self.progress_at = t
                        self.rate.add(t, float(p["iterations"]))

    def _check_triggers(self) -> None:
        if self.stop_reason is not None:
            return
        # The preemption notice is polled here, not in the reporter thread, whose bucket
        # writes can take seconds. The metadata server is local and answers in milliseconds.
        now = time.time()
        if self.metadata is not None and now >= self._next_preempt_poll:
            self._next_preempt_poll = now + float(self.cfg["preempt_poll_seconds"])
            if self.metadata.preempted():
                self.preempted = True
        if self.preempted:
            self.request_stop("preempted")
        elif self.user_stop:
            self.request_stop("stopped")
        elif self.budget_reached():
            self.request_stop("budget")

    def run_trainer(self, resume: bool) -> int:
        cmd = self.trainer_command(resume)
        self.trainer_log_path = os.path.join(self.logdir,
                                             f"trainer-{self.session['session']}.log")
        self.log(f"starting the trainer: {' '.join(cmd)}")
        env = dict(os.environ, PYTHONUNBUFFERED="1", PSCLOUD_RUN=str(self.cfg["run"]),
                   PSCLOUD_SESSION=str(self.session["session"]),
                   PSCLOUD_STOP_AT=f"{self.stop_at():.0f}")
        if self.secrets_dir:
            env["PSCLOUD_SECRETS_DIR"] = self.secrets_dir
        with self.lock:
            if self.stop_reason is not None:
                return -1
            try:
                self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                             stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                             cwd=self.work, env=env)
            except OSError as e:
                self.log(f"the trainer did not start: {e}")
                self.trainer.update(state="exited", exit_code=127)
                return 127
            self.trainer.update(state="running", pid=self.proc.pid, started_at=self.clock(),
                                resumed=resume, exit_code=None,
                                runs=self.trainer["runs"] + 1)
        reader = threading.Thread(target=self._read_output, args=(self.proc, self.trainer_log_path),
                                  daemon=True)
        reader.start()
        signalled_at = None
        while True:
            rc = self.proc.poll()
            if rc is not None:
                break
            self._check_triggers()
            if self.stop_reason is not None:
                if signalled_at is None:
                    signalled_at = time.time()
                    try:
                        self.proc.send_signal(signal.SIGTERM)
                    except OSError:
                        pass
                elif time.time() - signalled_at > float(self.cfg["stop_grace_seconds"]):
                    self.log("the trainer did not stop in time: killing it")
                    self.proc.kill()
            time.sleep(0.2)
        reader.join(timeout=10)
        with self.lock:
            self.trainer.update(state="exited", exit_code=rc)
            self.proc = None
        self.log(f"the trainer exited with code {rc}")
        return rc

    # --- secrets ---

    def _access_secret(self, e: dict) -> bytes:
        """The secret's latest version from Secret Manager, through gcloud. Its value only ever
        travels through this process's pipe."""
        cmd = list(self.cfg["gcloud"]) + ["secrets", "versions", "access",
                                          str(e.get("version") or "latest"),
                                          f"--secret={e['secret']}"]
        if e.get("project"):
            cmd.append(f"--project={e['project']}")
        waits = list(self.cfg.get("secret_retry_seconds") or [])
        for attempt in range(len(waits) + 1):
            try:
                p = subprocess.run(cmd, capture_output=True, timeout=120,
                                   stdin=subprocess.DEVNULL)
            except (OSError, subprocess.TimeoutExpired) as err:
                why = str(err)
            else:
                if p.returncode == 0:
                    return p.stdout
                why = redact(p.stderr, self.secrets).decode("utf-8", "replace").strip()[-400:]
            if attempt < len(waits) and self.stop_reason is None:
                self.log(f"secret {e['secret']} not read, trying again in {waits[attempt]:g} s: "
                         f"{why}")
                time.sleep(float(waits[attempt]))
            else:
                raise SecretError(f"secret {e['secret']} could not be read from Secret Manager "
                                  f"(gcloud secrets versions access): {why}")
        raise SecretError(f"secret {e['secret']}: stopped")

    def fetch_secrets(self) -> None:
        """Each of ``secrets`` into ``secrets_dir``/FILE, owner only. The values are kept here
        first, so nothing can be uploaded with one in it from then on."""
        entries = self.cfg.get("secrets") or []
        if not entries:
            return
        os.makedirs(self.secrets_dir, mode=0o700, exist_ok=True)
        os.chmod(self.secrets_dir, 0o700)
        for e in entries:
            value = self._access_secret(e)
            core = value.strip()
            if len(core) < SECRET_MIN_BYTES:
                raise SecretError(f"secret {e['secret']} is shorter than {SECRET_MIN_BYTES} "
                                  f"bytes: too short to be kept out of the logs")
            if core not in self.secrets:
                self.secrets.append(core)
            path = os.path.join(self.secrets_dir, e["file"])
            tmp = os.path.join(self.secrets_dir, f".{e['file']}.tmp")
            if os.path.lexists(tmp):
                os.unlink(tmp)
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(value)
            os.replace(tmp, path)
        self.log(f"{len(entries)} secret(s) from Secret Manager in {self.secrets_dir} "
                 f"(owner only, never uploaded)")

    def forget_secrets(self) -> None:
        """Delete the secret files (the values stay in memory, to clean the last uploads)."""
        for e in self.cfg.get("secrets") or []:
            try:
                os.unlink(os.path.join(self.secrets_dir, e["file"]))
            except OSError:
                pass

    # --- the whole run ---

    def _retry(self, fn, what: str, seconds: float = 600.0) -> None:
        """Bucket calls at boot: the network can take a moment. Give up after ``seconds``
        (the supervisor then exits with an error and systemd restarts it)."""
        end = time.time() + seconds
        wait = 2.0
        while True:
            try:
                return fn()
            except StoreError as e:
                if time.time() + wait > end or self.stop_reason is not None:
                    raise
                self.log(f"could not {what}, retrying in {wait:.0f} s: {e}")
                time.sleep(wait)
                wait = min(60.0, wait * 2)

    def power_off(self, why: str) -> None:
        cmd = self.cfg.get("power_off") or []
        if not cmd:
            self.log(f"not powering off ({why}): no power_off command set")
            return
        self.log(f"powering off: {why}")
        try:
            subprocess.run(cmd, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as e:
            self.log(f"power off failed: {e}")

    def run(self, install_signals: bool = True) -> int:
        if install_signals:
            signal.signal(signal.SIGTERM, self._on_signal)
            signal.signal(signal.SIGINT, self._on_signal)
        self.log(f"supervisor for run {self.cfg['run']}, bucket {self.store}")
        self._retry(self._load_sessions, "read the sessions")
        self.write_status()
        if self.budget_reached():
            c = self.cost()
            return self._finish("budget", f"budget spent before the trainer started "
                                          f"(${c['total_usd']:.2f} of ${c['budget_usd']:.2f})")
        if self.store.get_bytes(STOP_MARKER) is not None:
            return self._finish("stopped", "a stop was requested (python -m tools.cloud resume "
                                           "clears it)")
        try:
            self.fetch_secrets()
        except SecretError as e:
            return self._finish("failed", str(e))
        try:
            return self._run_trainer_loop()
        finally:
            self.forget_secrets()

    def _run_trainer_loop(self) -> int:
        try:
            self._retry(self._init_checkpoints, "check the checkpoints")
        except BenchmarkReuse as e:
            return self._finish("failed", str(e))
        lane, big_lane = (threading.Thread(target=self._uploader, daemon=True),
                          threading.Thread(target=self._big_uploader, daemon=True))
        reporter = threading.Thread(target=self._reporter, daemon=True)
        for t in (lane, big_lane, reporter):
            t.start()
        crashes = 0
        outcome = None
        detail = None
        while self.stop_reason is None:
            rc = self.run_trainer(self.has_local_checkpoint())
            if self.stop_reason is not None:
                break
            if rc == 0:
                outcome, detail = "done", "the trainer finished"
                break
            crashes += 1
            with self.lock:
                self.trainer["crashes"] = crashes
            if crashes > int(self.cfg["max_trainer_crashes"]):
                outcome = "failed"
                detail = f"the trainer crashed {crashes} times (last exit code {rc})"
                break
            self.log(f"trainer crash {crashes} of at most {self.cfg['max_trainer_crashes']}: "
                     f"restarting in {self.cfg['crash_backoff_seconds']} s")
            end = time.time() + float(self.cfg["crash_backoff_seconds"])
            while time.time() < end and self.stop_reason is None:
                self._check_triggers()
                time.sleep(0.2)
        # Stop the upload lanes, then upload what is new: the checkpoints, then the small
        # artifacts, then the big ones, so a stop at the cap loses the least. The status goes
        # first: it says why the machine stopped, which the recovery loop needs, and it is
        # small. The reporter goes on reporting until the last upload is done.
        self._quit.set()
        if outcome == "done" and self.cfg.get("delete_when_finished"):
            # Before the uploads: from here on a machine that goes off in any way has files that
            # nothing else has.
            self.keep([n for n, _size in self.big_left()])
        if outcome == "done":
            # What a finished run was for, and it takes seconds. A big checkpoint on its way can
            # take longer than the cap leaves.
            self.flush_small(time.time() + min(120.0, float(self.cfg["final_upload_seconds"])))
        lane.join(timeout=float(self.cfg["final_upload_seconds"]))
        if self.stop_reason == "shutdown" and self.metadata is not None \
                and self.metadata.preempted():
            self.stop_reason = "preempted"
        self.outcome = outcome
        self.write_status()
        self.flush_checkpoints(time.time() + float(self.cfg["final_upload_seconds"]))
        left = self.flush_big(big_lane)
        if outcome == "done" and not left and self.cfg.get("last_args"):
            detail += f"; {self.last_step()}"
        self._quit_reporter.set()
        reporter.join(timeout=float(self.cfg["final_upload_seconds"]))
        if self.stop_reason == "shutdown" and self.metadata is not None \
                and self.metadata.preempted():
            self.stop_reason = "preempted"
        if left and self._going_down():
            # Not a final state, whatever the trainer did: after a preemption the next start
            # sends them; at the cap, the disk keeps them. If the trainer had finished, status.json
            # names them (keep), and recover starts this machine again, never a new one.
            self.stop_reason = "preempted" if self.preempted else "shutdown"
            outcome = self.outcome = None
        elif left and outcome == "done" and self.cfg.get("delete_when_finished"):
            # Its uploads failed. A final state would delete the disk, and with it the only copy
            # of what the run was for. So the machine goes off, and recover starts it again.
            self.stop_reason = UNSENT
            outcome = self.outcome = None
        note = (f"; {len(left)} big artifact(s) ({sum(b for _n, b in left) / 1e9:.1f} GB) not "
                f"uploaded: the disk keeps them") if left else ""
        if outcome is not None:
            return self._finish(outcome, detail + note)
        reason = self.stop_reason
        if reason == "budget":
            c = self.cost()
            return self._finish("budget", f"estimated cost ${c['total_usd']:.2f} reached the "
                                          f"cap ${c['budget_usd']:.2f}{note}")
        if reason == "stopped":
            return self._finish("stopped", "stop requested" + note)
        # shutdown, preempted or unsent: not a final state. The next start resumes.
        self._close()
        if reason == UNSENT:
            self.power_off(f"finished{note}, and the next start sends them")
        if reason == "preempted" and self.cfg.get("power_off_after_preemption"):
            self.power_off("preempted: saved, powering off before Google does")
        return 0

    def _close(self) -> None:
        self.write_status()
        self.upload_logs()

    def unsent(self) -> list[tuple[str, int]]:
        """The big artifacts on this disk that the bucket doesn't hold, (name, bytes): deleting
        the machine would lose them. By name and size from the bucket's own list, so it is right
        too at a boot that ends before anything was compared. If the list can't be read, each one
        that this boot didn't send counts. Files taken from another run never go up."""
        with self.lock:
            sent = dict(self._art_uploaded)
        reused = [r["pattern"] for r in self.cfg.get("reuse_artifacts") or []]
        mine = [(n, st.st_size) for n, st in local_artifacts(
            self.ckdir, self.cfg.get("artifact_patterns") or [], self.cfg["checkpoint_pattern"])
            if st.st_size >= SMALL_ARTIFACT_BYTES and sent.get(n) != file_key(st)
            and not any(fnmatch.fnmatch(n, p) for p in reused)]
        if not mine:
            return []
        try:
            there = dict(self.store.list(ARTIFACTS))
        except StoreError as e:
            self.log(f"the bucket's list can't be read: {e}")
            there = {}
        return [(n, size) for n, size in mine if there.get(ARTIFACTS + n) != size]

    def _finish(self, state: str, detail: str) -> int:
        # A disk with the only copy of a big file is never deleted, whatever the state.
        left = self.unsent() if self.cfg.get("delete_when_finished") else []
        self.keep([n for n, _size in left])
        if left:
            detail += "; the machine is off but NOT deleted, only its disk has " \
                      + ", ".join(f"{n} ({size} bytes)" for n, size in left)
        self.outcome = state
        self.detail = detail
        self.log(f"run {state}: {detail}")
        self.write_state(state, detail, [n for n, _size in left])
        self._close()
        if self.cfg.get("delete_when_finished") and not left and self.delete_self(f"run {state}"):
            return 0
        flag = {"done": "power_off_when_done", "failed": "power_off_on_failure",
                "budget": "power_off_on_budget", "stopped": "power_off_on_stop"}[state]
        if left or self.cfg.get(flag):
            self.power_off(f"run {state}")
        return 0

    def delete_self(self, why: str) -> bool:
        """DELETE_WHEN_FINISHED: delete this machine and its disk (``self_delete``, else gcloud
        on the machine's name and zone from GCE's metadata), so nothing is left billing. False
        if it can't (no name, or the command fails): the machine then powers off as before,
        and recover deletes it."""
        cmd = self.cfg.get("self_delete")
        if not cmd:
            name, zone = self.session.get("instance"), self.session.get("zone")
            if not name or not zone:
                self.log(f"not deleting the machine ({why}): its name or zone is unknown")
                return False
            cmd = list(self.cfg.get("gcloud") or ["gcloud"]) + [
                "compute", "instances", "delete", name, f"--zone={zone}", "--quiet"]
        self.log(f"deleting this machine and its disk: {why}")
        try:
            r = subprocess.run(cmd, timeout=600)
        except (OSError, subprocess.TimeoutExpired) as e:
            self.log(f"the delete failed: {e}")
            return False
        if r.returncode != 0:
            self.log(f"the delete failed (exit {r.returncode})")
            return False
        return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run-config", required=True, help="run.json written by launch")
    args = ap.parse_args(argv)
    cfg = load_run_config(args.run_config)
    return Supervisor(cfg).run()


if __name__ == "__main__":
    sys.exit(main())
