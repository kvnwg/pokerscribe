#!/usr/bin/env python3
"""Moves big files from one machine to another through a temporary git branch, at $0
(LAUNCH_CLOUD.md, step 8 and "In the container"): the free check's stage files from the
bucket, through Kevin's Mac, to the container that reads them.

    python3 relay.py send --branch B [--public-key PEM | --plain] [--remote origin]
                          [--part-mib 90] LABEL=SOURCE ...
    python3 relay.py receive --branch B [--key PEM] [--remote origin] --out DIR [LABEL ...]
    python3 relay.py new-key --key PEM --public-key PEM

`send` reads each SOURCE once: a bucket object (gs://..., streamed with `gcloud storage cat`;
its size is checked against the bucket's record, and its md5 too when the bucket has one) or a
local file. It takes the file's sha256 and md5 as it reads, compresses it with xz (Python's
lzma, preset 6) and cuts the result into parts of at most --part-mib MiB (GitHub refuses a file
over 100 MiB). The repo is public, so strategy files travel **encrypted**, as lab_n's did
(`runs/s1b/b_lab/cloud/CLOUD.md`, "The files"): each part with AES-256-CBC (`openssl enc`,
salted, under a key of 64 random hexadecimal characters made for this send), and that key with
the receiver's RSA public key (`openssl pkeyutl`, the key file `relay_pub.pem` beside this
script), so no secret passes between anyone: only the holder of the private key (the container
that reads them; never the repo) can open them. `--plain` sends without encryption (tables,
nothing secret). Each part goes straight into git's object store (`git hash-object -w`): no copy
in the working tree and no other file on the disk, so a Mac with little room is enough. The
parts, the sealed key and a manifest (manifest.json: for each LABEL its bytes, sha256, md5,
parts and where it came from, written without the bucket's name) make one commit with no
parent, pushed to the new branch B; a branch already there is refused (never overwritten). Once
pushed, every object the send wrote is deleted again, so the disk gets its room back. The branch
is deleted once its files are received (LAUNCH_CLOUD.md, "In the container").

`receive` fetches B, opens each file's parts in order, decompresses them and writes OUT/LABEL
(through a temporary name), and stops unless the size, sha256 and md5 are the manifest's. A file
already there with that sha256 is kept; one with other content is refused. It prints one JSON
line a file.

Standard library only, Python 3.9 or later; git and openssl on the PATH (macOS's LibreSSL
openssl will do), and gcloud for a gs:// source.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import lzma
import os
import re
import secrets
import subprocess
import sys
from typing import BinaryIO, Dict, List, Optional, Tuple

FORMAT = "relay/1"
LABEL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
BRANCH = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
READ = 8 << 20
HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC_KEY = os.path.join(HERE, "relay_pub.pem")
# openssl enc's salted output: "Salted__", 8 bytes of salt, then at most one block of padding.
ENC_OVERHEAD = 32
ENC = ["enc", "-aes-256-cbc", "-md", "sha256", "-salt", "-pass", "env:RELAY_KEY"]


def run(cmd: List[str], data: Optional[bytes] = None, env: Optional[dict] = None,
        what: Optional[str] = None) -> bytes:
    """A command's stdout; stops with its stderr on a failure."""
    r = subprocess.run(cmd, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=env)
    if r.returncode != 0:
        raise SystemExit(f"{what or ' '.join(cmd[:3])} failed: "
                         f"{r.stderr.decode(errors='replace').strip()}")
    return r.stdout


def git(*args: str, data: Optional[bytes] = None) -> bytes:
    return run(["git", *args], data=data, what=f"git {' '.join(args[:2])}")


def key_env(key: str) -> dict:
    """The environment for openssl: the key only there, never on a command line."""
    env = dict(os.environ)
    env["RELAY_KEY"] = key
    return env


WRITTEN: List[str] = []   # the objects this send wrote that were not in the repo before


def write_blob(data: bytes) -> str:
    sha = git("hash-object", "--stdin", data=data).decode().strip()
    if subprocess.run(["git", "cat-file", "-e", sha], stderr=subprocess.DEVNULL).returncode:
        WRITTEN.append(sha)
    return git("hash-object", "-w", "--stdin", data=data).decode().strip()


def object_path(sha: str) -> str:
    """The loose object's file, as git names it from here (it may be gone if git packed it)."""
    return git("rev-parse", "--git-path", f"objects/{sha[:2]}/{sha[2:]}").decode().strip()


def where(source: str) -> str:
    """The source as the manifest names it: a bucket object's path inside the bucket (never the
    bucket's name), or a local file's base name."""
    if source.startswith("gs://"):
        rest = source[5:]
        return rest.split("/", 1)[1] if "/" in rest else ""
    return os.path.basename(source)


def bucket_record(source: str) -> dict:
    """The bucket's size and md5 (base64; absent for a composite object) of an object."""
    out = run(["gcloud", "storage", "objects", "describe", source, "--format=json"],
              what=f"gcloud storage objects describe ({where(source)})")
    d = json.loads(out)
    size = d.get("size")
    md5 = d.get("md5_hash") or d.get("md5Hash")
    return {"size": int(size) if size is not None else None, "md5": md5}


def open_source(source: str) -> Tuple[BinaryIO, Optional[subprocess.Popen]]:
    if source.startswith("gs://"):
        p = subprocess.Popen(["gcloud", "storage", "cat", source], stdout=subprocess.PIPE)
        assert p.stdout is not None
        return p.stdout, p
    return open(source, "rb"), None


def send_one(label: str, source: str, chunk_bytes: int,
             key: Optional[str]) -> Tuple[dict, List[Tuple[str, str]]]:
    """Reads one source into parts; returns its manifest entry and the parts (name, blob)."""
    record = bucket_record(source) if source.startswith("gs://") else None
    stream, proc = open_source(source)
    sha, md5 = hashlib.sha256(), hashlib.md5()
    comp = lzma.LZMACompressor(format=lzma.FORMAT_XZ, preset=6)
    pending = bytearray()
    parts: List[Tuple[str, str]] = []
    size = xz = stored = 0
    env = key_env(key) if key else None
    suffix = ".xz.enc" if key else ".xz"

    def cut(final: bool) -> None:
        nonlocal xz, stored
        while len(pending) >= chunk_bytes or (final and pending):
            chunk = bytes(pending[:chunk_bytes])
            del pending[:chunk_bytes]
            xz += len(chunk)
            if key:
                chunk = run(["openssl", *ENC], data=chunk, env=env, what="openssl enc")
            stored += len(chunk)
            parts.append((f"{label}{suffix}.{len(parts):03d}", write_blob(chunk)))

    try:
        while True:
            block = stream.read(READ)
            if not block:
                break
            size += len(block)
            sha.update(block)
            md5.update(block)
            pending += comp.compress(block)
            cut(False)
        pending += comp.flush()
        cut(True)
    finally:
        stream.close()
    if proc is not None and proc.wait() != 0:
        raise SystemExit(f"gcloud storage cat failed for {where(source)} (exit {proc.returncode})")
    checked = []
    if record is not None:
        if record["size"] is not None:
            if record["size"] != size:
                raise SystemExit(f"{label}: read {size} bytes, the bucket says {record['size']}")
            checked.append("size")
        if record["md5"]:
            if base64.b64decode(record["md5"]) != md5.digest():
                raise SystemExit(f"{label}: md5 differs from the bucket's")
            checked.append("md5")
    entry = {"bytes": size, "sha256": sha.hexdigest(), "md5": md5.hexdigest(),
             "source": where(source), "checked_against_bucket": checked,
             "xz_bytes": xz, "stored_bytes": stored, "parts": [n for n, _ in parts]}
    return entry, parts


def send(args: argparse.Namespace) -> int:
    if not BRANCH.match(args.branch):
        raise SystemExit(f"--branch {args.branch!r}: letters, digits, '.', '_', '-' and '/'")
    if not 0 < args.part_mib <= 95:
        raise SystemExit("--part-mib: more than 0 and at most 95 (GitHub's limit is 100 MiB)")
    items: List[Tuple[str, str]] = []
    for it in args.items:
        label, sep, source = it.partition("=")
        if not sep or not LABEL.match(label) or not source:
            raise SystemExit(f"{it!r}: LABEL=SOURCE, LABEL letters, digits, '.', '_' and '-'")
        if any(label == l for l, _ in items):
            raise SystemExit(f"{label}: given twice")
        if not source.startswith("gs://") and not os.path.isfile(source):
            raise SystemExit(f"{label}: no file {source}")
        items.append((label, source))
    there = git("ls-remote", "--heads", args.remote, f"refs/heads/{args.branch}").strip()
    if there:
        raise SystemExit(f"{args.branch} is already on {args.remote}: give a new branch")
    key = None
    rows: List[str] = []
    manifest: Dict[str, object] = {
        "format": FORMAT,
        "made": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": {}}
    if not args.plain:
        pub = args.public_key
        if not os.path.isfile(pub):
            raise SystemExit(f"no public key {pub}")
        with open(pub, "rb") as f:
            pem = f.read()
        key = secrets.token_hex(32)
        sealed = run(["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", pub],
                     data=key.encode(), what="openssl pkeyutl -encrypt")
        rows.append(f"100644 blob {write_blob(sealed)}\tkey.rsa")
        manifest["encryption"] = {
            "parts": "openssl " + " ".join(ENC[:-2]),
            "key": "64 hexadecimal characters, sealed with the public key (key.rsa)",
            "public_key_sha256": hashlib.sha256(pem).hexdigest()}
    part_bytes = int(args.part_mib * (1 << 20))
    chunk_bytes = part_bytes - ENC_OVERHEAD if key else part_bytes
    blobs: List[Tuple[str, str]] = []
    for label, source in items:
        entry, parts = send_one(label, source, chunk_bytes, key)
        manifest["files"][label] = entry  # type: ignore[index]
        blobs += parts
        print(json.dumps({"label": label, **{k: entry[k] for k in (
            "bytes", "sha256", "xz_bytes", "stored_bytes", "checked_against_bucket")},
            "parts": len(parts)}), flush=True)
    text = (json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode()
    rows += [f"100644 blob {b}\t{n}" for n, b in blobs]
    rows.append(f"100644 blob {write_blob(text)}\tmanifest.json")
    tree = git("mktree", data=("\n".join(rows) + "\n").encode()).decode().strip()
    message = args.message or f"relay: {', '.join(l for l, _ in items)}"
    commit = git("commit-tree", tree, "-m", message).decode().strip()
    WRITTEN.extend([tree, commit])
    git("push", "-q", args.remote, f"{commit}:refs/heads/{args.branch}")
    # Every object this send wrote goes again (the parts, the key, the manifest, the tree and
    # the commit): the disk gets its room back, and this checkout holds nothing of the branch,
    # so a receive here later fetches it whole.
    freed = 0
    for sha in WRITTEN:
        p = object_path(sha)
        if os.path.exists(p):
            freed += os.path.getsize(p)
            os.remove(p)
    print(json.dumps({"pushed": args.branch, "commit": commit, "files": len(items),
                      "parts": len(blobs), "encrypted": key is not None,
                      "freed_bytes": freed}))
    return 0


def receive(args: argparse.Namespace) -> int:
    ref = f"refs/relay/{args.branch}"
    git("fetch", "-q", args.remote, f"+refs/heads/{args.branch}:{ref}")
    commit = git("rev-parse", ref).decode().strip()
    manifest = json.loads(git("cat-file", "blob", f"{commit}:manifest.json"))
    if manifest.get("format") != FORMAT:
        raise SystemExit(f"manifest format {manifest.get('format')!r}, not {FORMAT}")
    key = None
    if "encryption" in manifest:
        if not args.key or not os.path.isfile(args.key):
            raise SystemExit("the files are encrypted: --key, the private key's file")
        sealed = git("cat-file", "blob", f"{commit}:key.rsa")
        key = run(["openssl", "pkeyutl", "-decrypt", "-inkey", args.key], data=sealed,
                  what="openssl pkeyutl -decrypt (is it the right key?)").decode().strip()
        if not re.fullmatch(r"[0-9a-f]{64}", key):
            raise SystemExit("the opened key is not 64 hexadecimal characters")
    files = manifest["files"]
    labels = args.labels or sorted(files)
    missing = [l for l in labels if l not in files]
    if missing:
        raise SystemExit(f"not in the manifest: {missing}")
    os.makedirs(args.out, exist_ok=True)
    env = key_env(key) if key else None
    for label in labels:
        entry = files[label]
        out = os.path.join(args.out, label)
        if os.path.exists(out):
            h = hashlib.sha256()
            with open(out, "rb") as f:
                for block in iter(lambda: f.read(READ), b""):
                    h.update(block)
            if h.hexdigest() != entry["sha256"]:
                raise SystemExit(f"{out} is there with other content: move it away first")
            print(json.dumps({"label": label, "kept": out, "sha256": entry["sha256"],
                              "commit": commit}))
            continue
        tmp = out + ".relay-tmp"
        dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        sha, md5, size = hashlib.sha256(), hashlib.md5(), 0
        try:
            with open(tmp, "wb") as f:
                for part in entry["parts"]:
                    data = git("cat-file", "blob", f"{commit}:{part}")
                    if key:
                        data = run(["openssl", ENC[0], "-d", *ENC[1:]], data=data, env=env,
                                   what=f"openssl enc -d ({part})")
                    data = dec.decompress(data)
                    f.write(data)
                    sha.update(data)
                    md5.update(data)
                    size += len(data)
            if not dec.eof:
                raise SystemExit(f"{label}: the xz stream ends early")
            if size != entry["bytes"] or sha.hexdigest() != entry["sha256"] \
                    or md5.hexdigest() != entry["md5"]:
                raise SystemExit(f"{label}: {size} bytes, sha256 {sha.hexdigest()}: "
                                 f"not the manifest's")
        except BaseException:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise
        os.replace(tmp, out)
        print(json.dumps({"label": label, "written": out, "bytes": size,
                          "sha256": entry["sha256"], "source": entry["source"],
                          "commit": commit}), flush=True)
    return 0


def new_key(args: argparse.Namespace) -> int:
    """An RSA key pair: the private key (mode 600) stays on the receiving machine, the public
    key goes in the repo."""
    if os.path.exists(args.key):
        raise SystemExit(f"{args.key} is there already")
    os.makedirs(os.path.dirname(os.path.abspath(args.key)), exist_ok=True)
    old = os.umask(0o077)
    try:
        run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072",
             "-out", args.key], what="openssl genpkey")
    finally:
        os.umask(old)
    run(["openssl", "pkey", "-in", args.key, "-pubout", "-out", args.public_key],
        what="openssl pkey -pubout")
    with open(args.public_key, "rb") as f:
        print(json.dumps({"public_key": args.public_key,
                          "sha256": hashlib.sha256(f.read()).hexdigest()}))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    s = sub.add_parser("send")
    s.add_argument("--branch", required=True)
    s.add_argument("--remote", default="origin")
    s.add_argument("--part-mib", type=float, default=90.0)
    s.add_argument("--public-key", default=PUBLIC_KEY)
    s.add_argument("--plain", action="store_true", help="no encryption (nothing secret)")
    s.add_argument("--message")
    s.add_argument("items", nargs="+", metavar="LABEL=SOURCE")
    r = sub.add_parser("receive")
    r.add_argument("--branch", required=True)
    r.add_argument("--remote", default="origin")
    r.add_argument("--key", help="the private key's file (encrypted files)")
    r.add_argument("--out", required=True)
    r.add_argument("labels", nargs="*")
    k = sub.add_parser("new-key")
    k.add_argument("--key", required=True)
    k.add_argument("--public-key", required=True)
    a = ap.parse_args(argv)
    return {"send": send, "receive": receive, "new-key": new_key}[a.command](a)


if __name__ == "__main__":
    sys.exit(main())
