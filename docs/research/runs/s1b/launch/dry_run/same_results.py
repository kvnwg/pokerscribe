"""The dry run's check of PLAN.md's row q: the gate in two launches plays what the whole gate
plays, with the same results.

    python3 same_results.py WHOLE.json WHOLE_DIR PART.json PART_DIR [PART.json PART_DIR]
    python3 same_results.py --readings WHOLE.reading.json PARTS.reading.json

The first form compares every shard the parts ran with the whole gate's shard of the same
name: each result file (deal rows, arena rows, reports) the same once the launch's folder is
named alike and the timing fields are left out (TIMING: wall and CPU seconds, milliseconds,
LBR6's milliseconds by opponents among them, rates a second, memory). The decision speed's shards are left out whole: they measure time.
The second form compares two readings the same way (their ``parts`` aside). Prints what it
compared and exits 1 on any difference.
"""
import json
import os
import re
import sys

TIMING = re.compile(r"(^ms$|_ms$|_ms_|seconds|^cpu|per_second|^clock_|^rss_|^cpus_|"
                    r"^deadline_violations$|^fallback_rate$)")
PREFIX = "s1b-launch-"


def strip(x, dropped):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if TIMING.search(k):
                dropped.add(k)
            else:
                out[k] = strip(v, dropped)
        return out
    if isinstance(x, list):
        return [strip(v, dropped) for v in x]
    return x


def content(path, folder, whole_folder, dropped):
    with open(path, "rb") as f:
        raw = f.read().replace(folder.encode(), whole_folder.encode())
    if path.endswith(".json"):
        return strip(json.loads(raw), dropped)
    return raw


def shards(whole_cfg, whole_dir, parts):
    with open(whole_cfg) as f:
        whole = json.load(f)
    names, compared, dropped, bad = set(), {}, set(), []
    for cfg_path, folder in parts:
        with open(cfg_path) as f:
            cfg = json.load(f)
        for shard in cfg["run"]:
            names.add(shard)
            cond = max((c for c in cfg["conditions"] if shard.startswith(c + "-")), key=len)
            kind = cfg["conditions"][cond]["kind"]
            if kind == "latency":
                continue
            with open(os.path.join(folder, f"{PREFIX}{shard}.done.json")) as f:
                files = json.load(f)["files"]
            for name in sorted(files):
                if name.endswith((".err", ".out")):
                    continue
                a = content(os.path.join(folder, name), folder, whole_dir, dropped)
                b = content(os.path.join(whole_dir, name), whole_dir, whole_dir, dropped)
                compared[kind] = compared.get(kind, 0) + 1
                if a != b:
                    bad.append(name)
    missing = sorted(set(whole["run"]) - names)
    extra = sorted(names - set(whole["run"]))
    print(f"shards: the parts ran {len(names)}, the whole gate {len(whole['run'])}; missing "
          f"{missing or 'none'}, extra {extra or 'none'}")
    print(f"files compared by kind {json.dumps(compared, sort_keys=True)}; timing keys left out "
          f"{sorted(dropped)}")
    print(f"differing: {bad or 'none'}")
    return 0 if not (bad or missing or extra) else 1


def readings(a_path, b_path):
    dropped = set()
    with open(a_path) as f:
        a = strip(json.load(f), dropped)
    with open(b_path) as f:
        b = strip(json.load(f), dropped)
    for r in (a, b):
        r.pop("parts", None)
        (r.get("reported") or {}).pop("latency", None)  # the decision speed: time
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    print(f"readings (timing keys and the decision speed left out): "
          f"{'the same' if not diff else 'differ in ' + ', '.join(diff)}")
    return 1 if diff else 0


def main(argv):
    if argv[:1] == ["--readings"]:
        return readings(*argv[1:3])
    if len(argv) < 4 or len(argv) % 2:
        print(__doc__, file=sys.stderr)
        return 2
    return shards(argv[0], argv[1], list(zip(argv[2::2], argv[3::2])))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
