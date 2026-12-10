"""Join the runners' shards into this container's OUT before the reading (PREREG.md, Amendment 3).

    PFT_FILE=lab_t.bps python join_tr.py OUT

For each runner part P (1 to 3), from origin's claude/s1b-pf-tradeoffs-part<P>: every shard
(its `.done.json` and the files it lists) is checked against the sha256s its `.done.json`
records, its command against the one run_tr.py gives that shard (the binary's and the
interpreter's paths aside, which differ between containers), and its name against the part it
belongs to (results/split_e.txt, then places P modulo 4). The shards are then copied into OUT; a
shard already there is left as it is. Last, OUT must hold every shard of E and T exactly once:
384 and 980. Writes OUT/join.json.
"""
import hashlib
import json
import os
import subprocess
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_tr  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, *[".."] * 7))
SKIP = os.path.join(HERE, "results", "split_e.txt")


def git(*args, binary=False):
    out = subprocess.run(["git", "-C", REPO, *args], check=True, capture_output=True).stdout
    return out if binary else out.decode()


def tasks(step, part=None, skip=None):
    """The step's tasks as run_tr.py builds them, cut as Runner.run cuts them."""
    got = []
    a = types.SimpleNamespace(repo=REPO, engine="ENGINE", pe="PE", out=sys.argv[1], part=part,
                              skip=skip, slots=1)
    r = run_tr.Runner(a)

    def cut(ts):
        if skip:
            s = set(open(skip).read().split())
            ts = [t for t in ts if t.name not in s]
        if part:
            p, n = (int(x) for x in part.split("/"))
            ts = [t for i, t in enumerate(ts) if i % n == p]
        got.extend(ts)
    r.run = cut
    getattr(r, step)()
    return {t.name: t for t in got}


def same_command(want, got, work):
    """The command but for the binary's or interpreter's path (the first word); {work} is the
    shard's work folder, the same path in every container (OUT is /root/pft/out)."""
    return [str(x).replace("{work}", work) for x in want.cmd[1:]] == [str(x) for x in got[1:]]


def main(out):
    report, problems = {}, []
    for p in (1, 2, 3):
        br = f"claude/s1b-pf-tradeoffs-part{p}"
        git("fetch", "-q", "origin", br)
        ref = f"origin/{br}"
        mine = {**tasks("e", f"{p}/4", SKIP), **tasks("t", f"{p}/4")}
        names = [n for n in git("ls-tree", "--name-only", f"{ref}:shards").split()
                 if n.endswith(".done.json")]
        copied = kept = 0
        for dn in sorted(names):
            name = dn[:-len(".done.json")]
            done_bytes = git("show", f"{ref}:shards/{dn}", binary=True)
            done = json.loads(done_bytes)
            if name not in mine:
                problems.append(f"part {p}: {name} is not one of its shards")
                continue
            work = os.path.join("/root/pft/out", "work", name)
            if not same_command(mine[name], done["command"], work) or done["exit"] != 0:
                problems.append(f"part {p}: {name}'s command or exit differs")
                continue
            blobs = {}
            for f, sha in done["files"].items():
                b = git("show", f"{ref}:shards/{f}", binary=True)
                if hashlib.sha256(b).hexdigest() != sha:
                    problems.append(f"part {p}: {f} does not match its sha256")
                blobs[f] = b
            if os.path.exists(os.path.join(out, dn)):
                kept += 1
                continue
            for f, b in blobs.items():
                with open(os.path.join(out, f), "wb") as fh:
                    fh.write(b)
            with open(os.path.join(out, dn), "wb") as fh:
                fh.write(done_bytes)
            copied += 1
        report[f"part{p}"] = {"branch": br, "head": git("rev-parse", ref).strip(),
                              "shards": len(names), "expected": len(mine), "copied": copied,
                              "already_here": kept}
        if len(names) != len(mine):
            problems.append(f"part {p}: {len(names)} shards, not {len(mine)}")
    for step, n in (("e", 384), ("t", 980)):
        want = tasks(step)
        have = [k for k in want if os.path.exists(os.path.join(out, f"{k}.done.json"))]
        report[step] = {"expected": n, "built": len(want), "here": len(have)}
        if len(want) != n or len(have) != n:
            problems.append(f"{step}: {len(have)} of {len(want)} shards here, {n} expected")
    report["problems"] = problems
    report["passed"] = not problems
    with open(os.path.join(out, "join.json"), "w") as fh:
        json.dump(report, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print(json.dumps(report, indent=1, sort_keys=True))
    if problems:
        raise SystemExit("STOP: the join found a problem (join.json)")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
