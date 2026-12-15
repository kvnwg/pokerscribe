"""A0 on a machine of Kevin's own (MANAGER.md, 15 Dec 2026: "A0 runs on Kevin's Mac"), dry run
at $0 in a container: LAUNCH.md part A's path, the job run directly with no tools/cloud
supervisor. Nothing here is a result: the figures check the pipeline, never Mark 3's strength.

    PYTHONPATH=. python3 docs/research/runs/s1b/blueprint2/route_l/dry_run/a0_local.py \\
        --root /root/a0local --mark3 /root/bp2dry/bucket/runs/six-lean-1/artifacts \\
        --tables /root/abstraction/k10 --engine /root/bp2dry/engine-bin --slots 2

What stands in for what:
- Mark 3's three files: ``rehearse.py``'s stand-in (six-test, 1M, 2M and 4M iterations, under
  Mark 3's names), in ``--mark3``; R+ is linked into the run folder (``ln -s``, as Kevin's
  ``~/phase8/six-lean-1/strategy-1024000000.bps`` is), the other two copied (as downloaded);
- the config: ``make_config a0-local``'s, with the k10 tables' sizes and sha256s in k200's
  place, the stand-ins' sizes and R+'s sha256, and rehearse.py's small readings (12 hands a
  table, fcpa6 4 deals, wide-T 2, the arena 2,000, the plan's seeds and tables);
- the bucket: a local folder; the upload is LAUNCH.md step M6's ``gcloud storage cp`` of the
  results folder into ``runs/s1b-bp2-a0/artifacts/``.

The steps (each checked; a failed check raises):
1. ``make_config a0-local`` from its command line; the config matches a0.json but for the
   machine's paths, cargo, bindings library, slots and memory.
2. The job from an empty run folder with the three files in it: it checks the sources, builds
   the bindings and lbr6 with this checkout's cargo (the build script's link arguments), plays,
   and is stopped (SIGTERM, as a closed Terminal window or a restart) once some shards are done.
3. The same command again: it goes on, plays only the shards left, reads, and ends "done"
   (exit 0) with every shard's three files and the summary.
4. The same command a third time: nothing is played again (exit 0, the shard count the same).
5. The results folder (every shard's files and the job's records, no build and no strategy
   file) and its upload into the local bucket's ``runs/s1b-bp2-a0/artifacts/``: Route L's
   REUSE_ARTIFACTS patterns pick the fcpa6 and wide-T shards against R+ (three files each),
   every report names its target by file name only (``plays``: no machine path in the paired
   signature), and Route L's reader reads them as A0's.

Writes ``report.json`` in --root and prints it.
"""
from __future__ import annotations

import argparse
import fnmatch
import glob
import json
import os
import shutil
import signal
import subprocess
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *[os.pardir] * 7))
sys.path.insert(0, REPO)

from tools.s1b_bp2 import job as J                    # noqa: E402
from tools.s1b_bp2 import make_config as MC           # noqa: E402
from tools.s1b_bp2 import read as R                   # noqa: E402

PREFIX = J.PREFIX
SHARDS = {"compare": 6, "fcpa6": 2, "wide-t": 1, "arena": 1000}
NAMES = {"R": "strategy-1024000000.bps", "M2048": "strategy-2048000000.bps",
         "M4096": "strategy-4096000000.bps"}
REUSE = ("s1b-bp2-r-fr-*", "s1b-bp2-r-wr-*")   # cloud-s1b-bp2-route-l.env.example


def check(ok: bool, what: str) -> None:
    if not ok:
        raise SystemExit(f"FAILED: {what}")
    print(f"ok: {what}", flush=True)


def lines(path: str) -> list:
    return J.read_jsonl(path)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    p.add_argument("--mark3", required=True, help="the stand-in Mark 3 files, under Mark 3's names")
    p.add_argument("--tables", required=True)
    p.add_argument("--engine", required=True, help="a blueprint binary built from this checkout")
    p.add_argument("--slots", type=int, default=2)
    a = p.parse_args()
    root = os.path.abspath(a.root)
    if os.path.exists(root):
        shutil.rmtree(root)
    run, bucket = os.path.join(root, "a0-run"), os.path.join(root, "bucket")
    os.makedirs(run)
    report = {"commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, text=True,
                                       capture_output=True).stdout.strip(), "steps": {}}

    # 1. The config, from make_config's command line.
    out = os.path.join(root, "a0-local.json")
    cargo = shutil.which("cargo")
    subprocess.run([sys.executable, "-m", "tools.s1b_bp2.make_config", "a0-local", out,
                    "--tables", a.tables, "--cargo", cargo, "--slots", str(a.slots)],
                   cwd=REPO, check=True)
    cfg = json.load(open(out))
    ref = MC.a0()
    same = {k: v for k, v in cfg.items()
            if k not in ("about", "tables", "sources", "bindings", "slots", "memory", "build")}
    check(same == {k: v for k, v in ref.items() if k in same} and set(same) == set(ref) - {
        "about", "tables", "sources", "bindings", "slots", "memory", "build"},
        "a0-local's config is a0.json's but for the machine's paths, cargo, slots and memory")
    check(cfg["sources"]["engine"]["digest"] == ref["sources"]["engine"]["digest"]
          and cfg["sources"]["python"] == ref["sources"]["python"],
          "a0-local's sources are this checkout's, as a0.json's")
    # The lab's stand-ins (rehearse.py's), written over the planned sizes and digests.
    cfg["phase"] = "dry-run"
    cfg["tables"]["files"] = {n: {"bytes": os.path.getsize(os.path.join(a.tables, n)),
                                  "sha256": J.sha256_of(os.path.join(a.tables, n))}
                              for n in J.TABLES}
    for k, f in cfg["files"].items():
        src = os.path.join(a.mark3, NAMES[k])
        f.update(bytes=os.path.getsize(src),
                 sha256=J.sha256_of(src) if f["sha256"] else None)
    cfg["conditions"] = MC.a0_conditions(hands=12, fcpa6=4, wide=2, arena_deals=2000,
                                         shards=SHARDS)
    J.check_config(cfg)
    with open(out, "w") as f:
        json.dump(cfg, f, indent=1)
    planned = len(R.all_shards(cfg, "r"))
    report["shards"] = planned

    # The run folder: R+ linked, the other two copied.
    os.symlink(os.path.join(os.path.abspath(a.mark3), NAMES["R"]), os.path.join(run, NAMES["R"]))
    for k in ("M2048", "M4096"):
        shutil.copyfile(os.path.join(a.mark3, NAMES[k]), os.path.join(run, NAMES[k]))
    cmd = [sys.executable, "-m", "tools.s1b_bp2.job", "--config", out, "--checkpoint-dir", run,
           "--engine", os.path.abspath(a.engine)]
    log = os.path.join(root, "job.log")

    def start() -> subprocess.Popen:
        return subprocess.Popen(cmd, cwd=REPO, stdout=open(log, "a"), stderr=subprocess.STDOUT,
                                start_new_session=True)

    def done() -> int:
        return len(glob.glob(os.path.join(run, f"{PREFIX}*.done.json")))

    # 2. A first start, stopped part way.
    t0 = time.time()
    job = start()
    while done() < 20 and job.poll() is None:
        time.sleep(1)
    check(job.poll() is None, f"the job is playing ({done()} shards done)")
    os.killpg(job.pid, signal.SIGTERM)
    rc = job.wait(120)
    first = done()
    check(rc == J.EXIT_STOPPED and 0 < first < planned,
          f"SIGTERM stops it with exit {J.EXIT_STOPPED} part way ({first} of {planned} shards)")
    report["steps"]["first"] = {"seconds": time.time() - t0, "shards_done": first, "exit": rc}
    check(not [x for x in os.listdir(run) if x.endswith(".tmp")], "no partial files left")
    time.sleep(2)
    left = subprocess.run(["pgrep", "-f", run], capture_output=True, text=True).stdout.split()
    check(not left, f"no process of the run is left ({left})")
    builds = {n: J.sha256_of(os.path.join(run, n))
              for n in (f"{PREFIX}pokerscribe_engine.abi3.so", f"{PREFIX}lbr6")}

    # 3. Again: it goes on to the end.
    t0 = time.time()
    job = start()
    rc = job.wait(3600)
    check(rc == 0, f"the second start ends with exit 0 (got {rc})")
    check(done() == planned, f"every shard done ({done()} of {planned})")
    check(all(J.sha256_of(os.path.join(run, n)) == s for n, s in builds.items()),
          "the second start uses the first one's builds")
    starts = [x for x in lines(log) if x.get("event") in ("started", "resumed")]
    summary = json.load(open(os.path.join(run, J.SUMMARY)))
    check(summary.get("complete") is True and summary.get("kind") == "readings",
          "the summary is complete, kind readings")
    files = json.load(open(os.path.join(run, J.FILES)))
    report["steps"]["second"] = {"seconds": time.time() - t0, "exit": rc, "starts": len(starts),
                                 "files": files}
    played = [json.load(open(f)) for f in glob.glob(os.path.join(run, f"{PREFIX}*.done.json"))]
    check(all(d["exit"] == 0 for d in played), "every shard exit 0")
    report["peak_gb"] = max((d.get("peak_bytes") or 0) for d in played) / 2 ** 30

    # 4. A third time: nothing to do.
    t0 = time.time()
    job = start()
    rc = job.wait(1800)
    check(rc == 0 and done() == planned, "a third start plays nothing again and exits 0")
    report["steps"]["third"] = {"seconds": time.time() - t0, "exit": rc}

    # 5. The results folder and its upload (LAUNCH.md step M6): every shard's files and the job's
    # records, never a build or a strategy file; Route L's REUSE_ARTIFACTS patterns pick fr and wr.
    res = os.path.join(root, "a0")
    os.makedirs(res)
    keep = sorted(n for n in os.listdir(run) if n.startswith(f"{PREFIX}r-")
                  or (n.startswith(PREFIX) and n.endswith(".json")))
    for n in keep:
        shutil.copy2(os.path.join(run, n), os.path.join(res, n))
    check(not [n for n in keep if n.endswith(".bps") or n in builds],
          f"the results folder holds no strategy file and no build ({len(keep)} files)")
    check(len([n for n in keep if n.endswith(".done.json")]) == planned,
          "the results folder has every shard's done record")
    art = os.path.join(bucket, "runs", "s1b-bp2-a0", "artifacts")
    shutil.copytree(res, art)
    up = sorted(n for n in os.listdir(art) if any(fnmatch.fnmatch(n, pat) for pat in REUSE))
    c = cfg["conditions"]
    want = 3 * (R.shard_count(c["fr"]) + R.shard_count(c["wr"]))
    check(len(up) == want, f"Route L's patterns pick the fr and wr shards' files ({len(up)} of "
          f"{want})")
    for cond in ("fr", "wr"):
        n_done = len(glob.glob(os.path.join(art, f"s1b-bp2-r-{cond}-*.done.json")))
        check(n_done == R.shard_count(c[cond]), f"{cond}: {n_done} done records in the bucket")
    plays = {json.load(open(os.path.join(art, n))).get("plays")
             for n in up if n.endswith(".json") and not n.endswith(".done.json")}
    check(plays <= {None, f"blueprint:{NAMES['R']}?read={cfg['read']}"},
          f"the reports name R+ by file name only ({sorted(map(str, plays))})")
    for cond in ("fr", "wr"):
        rows, sig, illegal = R.lbr6_rows(cfg, art, "r", cond, c[cond])
        check(len(rows) == c[cond]["deals"], f"Route L's reader reads {cond} from the bucket "
              f"({len(rows)} deals)")
        check(illegal == {"lbr6": 0, "opponents": 0},
              f"{cond}: no illegal action in its reports ({illegal})")
    report["uploaded"] = {"files": len(keep), "reused_by_route_l": len(up)}
    path = os.path.join(root, "report.json")
    with open(path, "w") as f:
        json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
