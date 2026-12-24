"""Lets cargo reuse the cache for the source files that haven't changed
(.github/workflows/rust.yml, rust-slow.yml).

Cargo rebuilds a crate when one of its files is newer than the last build. A checkout writes every
file anew, so with the cache restored every crate of ours was still rebuilt, with all its test
programs. This goes by content instead:

    python3 tools/ci/cargo_freshness.py save      after a build: notes each file's content (git's
                                                  hash of it) in engine/target, which is cached
    python3 tools/ci/cargo_freshness.py restore   after the cache is restored: a file with the
                                                  content noted gets an old date, so it is older
                                                  than the build; any other keeps the checkout's
                                                  date, so what depends on it is rebuilt

A file that isn't as git has it is never noted, nor dated back. With no note, nothing is dated
back, and cargo rebuilds every crate, as before.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NOTE = os.path.join("engine", "target", "ci-sources.json")
OLD = 946684800  # 1 January 2000


def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], check=True, stdout=subprocess.PIPE).stdout.decode()


def contents(root):
    """Each tracked file's hash, leaving out the ones changed since the checkout."""
    changed = set(git(root, "diff", "--name-only", "-z").split("\0"))
    out = {}
    for line in git(root, "ls-files", "--stage", "-z").split("\0"):
        if line:
            about, path = line.split("\t", 1)
            mode, blob, stage = about.split()
            if stage == "0" and mode.startswith("100") and path not in changed:
                out[path] = blob
    return out


def save(root):
    files = contents(root)
    with open(os.path.join(root, NOTE), "w", encoding="utf-8") as f:
        json.dump(files, f)
    return len(files)


def restore(root):
    """How many files were dated back, and the ones under engine/ that weren't."""
    try:
        with open(os.path.join(root, NOTE), encoding="utf-8") as f:
            noted = json.load(f)
    except (OSError, ValueError):
        return 0, None
    now, same = contents(root), 0
    for path, blob in now.items():
        if noted.get(path) == blob:
            os.utime(os.path.join(root, path), (OLD, OLD))
            same += 1
    return same, sorted(p for p in now if p.startswith("engine/") and noted.get(p) != now[p])


def main(argv):
    if argv == ["save"]:
        print(f"Noted the contents of {save(ROOT)} files.")
    elif argv == ["restore"]:
        same, new = restore(ROOT)
        if new is None:
            print("The cache holds no note of its sources: cargo rebuilds every crate.")
        else:
            print(f"{same} files are as the cached build had them. Changed or new in engine/: {len(new)}")
            print("\n".join(f"  {p}" for p in new[:50]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
