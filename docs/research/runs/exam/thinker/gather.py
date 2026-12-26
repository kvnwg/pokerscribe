"""Brings the rows of an exam together from every branch, unread, for the one reading (D.md): python3 gather.py FOLDER [EXAM]. EXAM: D if nothing is said, C for the first exam. Standard library only.

kit.py reads one folder, kit/rows-D/ beside it (C: kit/rows/). The machines' rows lie there on sixteen branches, those of machines that took over a piece in kit/rows-D-piece-1/ and so on. Two archives of one
name with something else in them are both kept, the second under a longer name: kit.py holds what was played twice against each other, and stops if it differs.
It opens the archives only to count which sessions are there. Nothing of what is in them is printed.
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = "docs/research/runs/exam/thinker/kit"


def git(*what):
    return subprocess.run(["git", "-C", HERE, *what], capture_output=True, check=True).stdout


def gather(folder, exam):
    """Every archive of the exam's rows on every branch of origin, each content once."""
    os.makedirs(folder, exist_ok=True)
    if os.listdir(folder):
        sys.exit(f"{folder} isn't empty: rows of another day could stay in it")
    seen, of, rows = set(), {}, "rows" if exam == "C" else f"rows-{exam}"
    for branch in git("for-each-ref", "refs/remotes/origin", "--format=%(refname:short)").decode().split():
        for path in git("ls-tree", "-r", "--name-only", "--full-tree", branch, KIT + "/").decode().splitlines():
            found = re.fullmatch(rf"{KIT}/{rows}(?:-piece-\d+)?/((.+)\.from-(\d+))\.tar\.xz", path)
            if not found:
                continue
            what = git("show", f"{branch}:{path}")
            if (mark := (found[1], hashlib.sha256(what).hexdigest())) in seen:
                continue
            seen.add(mark)
            name = found[1] + (f"-{of[found[1]]}" if found[1] in of else "")
            of[found[1]] = of.get(found[1], 0) + 1
            with open(os.path.join(folder, name + ".tar.xz"), "wb") as f:
                f.write(what)
            print(f"{name}.tar.xz from {branch}")


def count(folder, exam):
    """Which sessions are missing, and whether all rows are of one commit, one settings file and one engine."""
    os.environ["EXAM"] = "" if exam == "C" else exam
    sys.path.insert(0, os.path.join(HERE, "kit"))
    import kit as K
    cfg, have, made = K.settings(), {}, set()
    for path in glob.glob(os.path.join(folder, "*.tar.xz")):
        with tarfile.open(path) as tar:
            for m in tar.getmembers():
                text = tar.extractfile(m).read().decode()
                if m.name.endswith(".json"):
                    made.add(tuple(json.loads(text).get(k, "")[:9] for k in ("commit", "settings", "engine")))
                else:
                    have.setdefault(os.path.basename(path).split(".from-")[0], set()).update(json.loads(x)["number"] for x in text.splitlines())
    print("\nCommit, settings, engine: " + "; ".join(" ".join(x) for x in sorted(made)))
    first = last = 0
    for name, part in K.parts(cfg, K.small()).items():
        gone, runs = sorted(set(range(part["sessions"])) - have.get(name, set())), []
        for n in gone:
            if runs and runs[-1][1] == n - 1:
                runs[-1][1] = n
            else:
                runs.append([n, n])
        needed = part["table"] not in K.OURS and part["kind"] != "beside"
        first += needed and len(gone)
        last += len(gone)
        print(f"{name:16} {'whole' if not gone else 'missing ' + ', '.join(f'{a}-{b}' for a, b in runs)}" + ("" if needed or not gone else "   (the first page doesn't need it)"))
    print("\n" + (f"The first page still lacks {first} sessions." if first else "Everything is there for the first page."))
    print(f"The last page still lacks {last} sessions." if last else "Everything is there for the last page.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    git("fetch", "-q", "origin")
    gather(sys.argv[1], *(sys.argv[2:] or ["D"]))
    count(sys.argv[1], *(sys.argv[2:] or ["D"]))
