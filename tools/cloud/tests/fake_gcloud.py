#!/usr/bin/env python3
"""A stand-in for the gcloud CLI's storage commands, for the tests: gs://<bucket>/<path> is
the file $FAKE_GCS_ROOT/<bucket>/<path>. It answers like gcloud does: the same output formats
for ``ls -l``, "-" for stdin and stdout, and the same "matched no objects" errors.

Implemented: storage cp SRC DST, storage cp SRC... gs://FOLDER/ (each to FOLDER/its name),
storage cp gs://URL... DIR/ (each into DIR under its last name),
storage cat URL..., storage ls [-l] URL, storage rm URL...,
and secrets versions access latest --secret=S [--project=P]: Secret Manager is the folder
$FAKE_GCS_ROOT/secrets/<P or "-">/<S>, a missing secret fails as gcloud does (NOT_FOUND).
Every call is appended to $FAKE_GCS_ROOT/calls.log.

$FAKE_GCS_HOLD (optional), "GLOB=FILE": an upload of a file whose name matches GLOB waits until
FILE exists, so a test can keep a big table's upload in flight as long as it likes (it gives up
after two minutes).
"""
import fnmatch
import os
import shutil
import sys
import time

ROOT = os.environ.get("FAKE_GCS_ROOT")
HOLD = os.environ.get("FAKE_GCS_HOLD")


def hold(src):
    if not HOLD:
        return 0
    glob, _, release = HOLD.partition("=")
    if not fnmatch.fnmatch(os.path.basename(src), glob):
        return 0
    end = time.time() + 120
    while not os.path.exists(release):
        if time.time() > end:
            sys.stderr.write(f"fake gcloud: held upload of {src} never released\n")
            return 1
        time.sleep(0.05)
    return 0


def path_of(url):
    assert url.startswith("gs://"), url
    return os.path.join(ROOT, *url[len("gs://"):].split("/"))


def no_match(url):
    sys.stderr.write(f"ERROR: (gcloud.storage) One or more URLs matched no objects: {url}\n")
    return 1


def cp(src, dst):
    if dst.startswith("gs://"):
        target = path_of(dst)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        tmp = target + ".fake-upload"
        if src == "-":
            with open(tmp, "wb") as f:
                f.write(sys.stdin.buffer.read())
        else:
            if not os.path.isfile(src):
                sys.stderr.write(f"ERROR: (gcloud.storage.cp) not found: {src}\n")
                return 1
            if hold(src):
                return 1
            shutil.copyfile(src, tmp)
        os.replace(tmp, target)
        return 0
    source = path_of(src)
    if not os.path.isfile(source):
        return no_match(src)
    if dst == "-":
        with open(source, "rb") as f:
            sys.stdout.buffer.write(f.read())
        return 0
    if os.path.isdir(dst):
        dst = os.path.join(dst, os.path.basename(source))
    shutil.copyfile(source, dst)
    return 0


def ls(urls, long):
    total = n = 0
    out = []
    for url in urls:
        p = path_of(url.rstrip("/"))
        if os.path.isfile(p) and not url.endswith("/"):
            entries = [(url, p)]
        elif os.path.isdir(p):
            base = url if url.endswith("/") else url + "/"
            entries = [(base + e + ("/" if os.path.isdir(os.path.join(p, e)) else ""),
                        os.path.join(p, e)) for e in sorted(os.listdir(p))
                       if not e.endswith(".fake-upload")]
        else:
            entries = []
        if not entries:
            return no_match(url)
        for u, fp in entries:
            if u.endswith("/"):
                out.append(f"{'':>32}{u}" if long else u)
            elif long:
                size = os.path.getsize(fp)
                stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(fp)))
                out.append(f"{size:>12}  {stamp}  {u}")
                total += size
                n += 1
            else:
                out.append(u)
    if long:
        out.append(f"TOTAL: {n} objects, {total} bytes")
    print("\n".join(out))
    return 0


def secret(args):
    flags = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
    version = next((a for a in args if not a.startswith("--")), "latest")
    path = os.path.join(ROOT, "secrets", flags.get("project", "-"), flags.get("secret", ""))
    if version != "latest" or not os.path.isfile(path):
        sys.stderr.write(f"ERROR: (gcloud.secrets.versions.access) NOT_FOUND: Secret "
                         f"[{flags.get('secret')}] not found or has no versions.\n")
        return 1
    with open(path, "rb") as f:
        sys.stdout.buffer.write(f.read())
    return 0


def main(argv):
    with open(os.path.join(ROOT, "calls.log"), "a") as f:
        f.write(" ".join(argv) + "\n")
    if argv[:3] == ["secrets", "versions", "access"]:
        return secret(argv[3:])
    if not argv or argv[0] != "storage":
        sys.stderr.write(f"fake gcloud: not implemented: {' '.join(argv)}\n")
        return 2
    cmd, rest = argv[1], [a for a in argv[2:]]
    if cmd == "cp":
        args = [a for a in rest if a == "-" or not a.startswith("-")]
        if len(args) > 2 or args[-1].startswith("gs://") and args[-1].endswith("/"):        # one file into a folder too
            dst = args[-1]
            if dst.startswith("gs://") and dst.endswith("/"):
                pairs = [(src, dst + os.path.basename(src)) for src in args[:-1]]
            elif os.path.isdir(dst) and all(a.startswith("gs://") for a in args[:-1]):
                pairs = [(src, dst) for src in args[:-1]]
            else:
                sys.stderr.write(f"fake gcloud: many sources need a folder: {dst}\n")
                return 2
            for src, to in pairs:
                rc = cp(src, to)
                if rc:
                    return rc
            return 0
        return cp(args[0], args[1])
    if cmd == "cat":
        for url in rest:
            p = path_of(url)
            if not os.path.isfile(p):
                return no_match(url)
            with open(p, "rb") as f:
                sys.stdout.buffer.write(f.read())
        return 0
    if cmd == "ls":
        long = "-l" in rest
        return ls([a for a in rest if not a.startswith("-")], long)
    if cmd == "rm":
        for url in rest:
            p = path_of(url)
            if not os.path.isfile(p):
                return no_match(url)
            os.unlink(p)
        return 0
    sys.stderr.write(f"fake gcloud: not implemented: storage {cmd}\n")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
