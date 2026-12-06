"""Every (b) shard done both in the container (s1b_lab/judged_n) and on a cloud run, compared bit
for bit: the job's digest (tools/s1b_b/job.py, piece_digest), the deal rows or rows byte for
byte, and the names of the report's fields that differ at all. Prints no value of a result.

    python3 compare_dupes.py CONTAINER_DIR CLOUD_RESULTS_DIR [CLOUD_RESULTS_DIR ...]
"""
import json
import os
import sys

sys.path.insert(0, os.environ.get("JOBREPO", "/home/user/pokerscribe"))
from tools.s1b_b import job as J  # noqa: E402

container, clouds = sys.argv[1], sys.argv[2:]


def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{p}.{k}" if p else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, f"{p}[{i}]")
    else:
        yield p, x


def files(base, kind):
    roles = {"es": ("json", "csv"), "er": ("json", "csv"), "a": ("json", "rows"), "t": ("json", "out")}[kind]
    return {r: f"{base}.{r}" for r in roles}


out = []
for cloud in clouds:
    for f in sorted(os.listdir(cloud)):
        if not f.endswith(".done.json") or f.startswith("s1b-b-eq-"):
            continue
        name = f[len("s1b-b-"):-len(".done.json")]
        if not os.path.exists(os.path.join(container, name + ".done")):
            continue
        kind = name.split("-")[0]
        table = name[2:].rsplit("-", 1)[0] if kind == "t" else None
        a = files(os.path.join(container, name), kind)
        b = files(os.path.join(cloud, "s1b-b-" + name), kind)
        da, db = J.piece_digest(a, table)["digest"], J.piece_digest(b, table)["digest"]
        raw = {r: open(a[r], "rb").read() == open(b[r], "rb").read() for r in ("csv", "rows") if r in a}
        ja, jb = (dict(flat(json.load(open(x["json"])))) for x in (a, b))
        rec = {"shard": name, "cloud": os.path.basename(os.path.dirname(os.path.abspath(cloud))),
               "same": da == db, "digest": da, "raw_same": raw,
               "json_keys_same": set(ja) == set(jb),
               "json_differing": sorted(k for k in ja if ja[k] != jb.get(k))}
        out.append(rec)
        print(json.dumps(rec))
print(json.dumps({"compared": len(out), "same": sum(r["same"] for r in out),
                  "differing_fields": sorted({k for r in out for k in r["json_differing"]})}))
