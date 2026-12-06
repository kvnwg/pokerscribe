"""(b)'s judged conditions put back together with 4add526's tools/shards.py (PREREG_N.md).

    python3 merge_b.py OUT_DIR

Run in the worker's scratchpad, whose layout the paths below assume. Every shard has one counted
copy: the first done where the finish times say so, else the cloud's (the copies were compared
bit for bit before this, duplicates.jsonl: 58 of 58 the same). Sources: the container
(s1b_lab/judged_n), the third cloud run (s1b-b-3: es-008 to es-063, es-067 to es-069,
t-maniacs-00) and the fourth (s1b-b-4, the rest). Writes sources.json (each counted file, its
origin and sha256), then er.json (R's arm alone, for its counts), e.json, a.json (the JSON lines
are the .out files) and t.json, shards.py's output. Checks first: every shard of every condition
has exactly one counted copy, and E's two arms are on one seed with one setting.
"""
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys

SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(SP, "wt4add526", "tools", "shards.py")
BOX = os.path.join(SP, "s1b_lab", "judged_n")
C3 = os.path.join(SP, "cloud3", "s1b-b-3", "results")
C4 = os.path.join(SP, "cloud4", "s1b-b-4", "results")
TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
# The fourth cloud run, from the manager (6 Dec 01:47 UTC): done 2026-12-05 17:47 UTC after about
# 2.37 hours ($4.21 at $1.777 an hour), so it started about 15:25 UTC. Its shards took at least
# 0.8 hours (es-096, the shortest E shard, 2,920 s), so none was done before about 16:13.
CLOUD4_START = dt.datetime(2026, 12, 5, 15, 25, tzinfo=dt.timezone.utc)
CLOUD4_DONE = dt.datetime(2026, 12, 5, 17, 47, tzinfo=dt.timezone.utc)

ROLES = {"er": ("csv", "json"), "es": ("csv", "json"), "a": ("rows", "json", "out"), "t": ("json",)}


def names():
    out = {"er": ["er-00", "er-01"], "es": [f"es-{i:03d}" for i in range(100)],
           "a": [f"a-{i:02d}" for i in range(20)]}
    out["t"] = [f"t-{t}-{i:02d}" for t in TABLES for i in range(20)]
    return out


def box_done(n):
    p = os.path.join(BOX, n + ".done")
    if not os.path.exists(p):
        return None
    return dt.datetime.fromtimestamp(os.path.getmtime(p), dt.timezone.utc)


def copies(n, cond):
    """The finished copies of shard n: (origin, {role: path})."""
    out = []
    ext = ROLES[cond]
    if box_done(n):
        out.append(("container", {e: os.path.join(BOX, f"{n}.{e}") for e in ext}))
    for origin, d in (("cloud s1b-b-lab-n-3", C3), ("cloud s1b-b-lab-n-4", C4)):
        if os.path.exists(os.path.join(d, f"s1b-b-{n}.done.json")):
            out.append((origin, {e: os.path.join(d, f"s1b-b-{n}.{e}") for e in ext}))
    return out


def counted(n, cond):
    cs = copies(n, cond)
    if not cs:
        raise SystemExit(f"{n}: no finished copy")
    if len(cs) == 1:
        return cs[0][0], cs[0][1], "the only copy"
    origins = [c[0] for c in cs]
    if origins != ["container", "cloud s1b-b-lab-n-4"]:
        raise SystemExit(f"{n}: unexpected copies {origins}")
    t = box_done(n)
    if t < CLOUD4_START:
        return cs[0][0], cs[0][1], f"first done (the container, {t:%d %b %H:%M} UTC, before the cloud run started)"
    if t > CLOUD4_DONE:
        return cs[1][0], cs[1][1], f"first done (the cloud; the container's at {t:%d %b %H:%M} UTC, after the cloud run ended)"
    return cs[1][0], cs[1][1], (f"order unknown (the container's at {t:%d %b %H:%M} UTC, during the cloud run, "
                               "whose download keeps no finish times); the cloud's, bit for bit the same")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(args, out):
    r = subprocess.run([sys.executable, "-I", TOOLS] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"shards.py {args[0]} failed: {r.stderr.strip()}")
    with open(out, "w") as f:
        f.write(r.stdout)


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    src, paths = {}, {}
    for cond, ns in names().items():
        paths[cond] = []
        for n in ns:
            origin, files, why = counted(n, cond)
            src[n] = {"origin": origin, "why": why,
                      "files": {os.path.basename(p): sha(p) for p in files.values()}}
            paths[cond].append(files)
    # E's arms: one seed and one setting but the opponent.
    reps = [json.load(open(f["json"])) for f in paths["er"] + paths["es"]]
    for r in reps:
        for k in ("seed", "players", "stack_bb", "rake", "settings"):
            if r.get(k) != reps[0].get(k):
                raise SystemExit(f"E: {k} differs between the arms' reports")
    with open(os.path.join(out_dir, "sources.json"), "w") as f:
        json.dump(src, f, indent=1, sort_keys=True)
    run(["lbr6", "--rows"] + [f["csv"] for f in paths["er"]] + ["--reports"] + [f["json"] for f in paths["er"]],
        os.path.join(out_dir, "er.json"))
    run(["lbr6", "--rows"] + [f["csv"] for f in paths["es"]] + ["--reports"] + [f["json"] for f in paths["es"]]
        + ["--minus"] + [f["csv"] for f in paths["er"]], os.path.join(out_dir, "e.json"))
    run(["arena", "--rows"] + [f["rows"] for f in paths["a"]] + ["--lines"] + [f["out"] for f in paths["a"]],
        os.path.join(out_dir, "a.json"))
    run(["tables"] + [f["json"] for f in paths["t"]], os.path.join(out_dir, "t.json"))
    print("merged:", ", ".join(f"{c} {len(v)}" for c, v in paths.items()))


if __name__ == "__main__":
    main()
