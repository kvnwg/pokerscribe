"""a-00 under the fix (fixcheck.py, work/a-00/) against the container's own a-00 without it
(s1b_lab/judged_n/a-00.*, run_rest.sh): the job's digest, the rows byte for byte, and the names of
the report's fields that differ at all. Prints no value of the result.

    python3 compare_a00.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)
REPO = os.environ.get("JOBREPO", "/home/user/pokerscribe")
sys.path.insert(0, REPO)
from tools.s1b_b import job as J  # noqa: E402

fix = {"json": os.path.join(HERE, "work/a-00/result.json"),
       "rows": os.path.join(HERE, "work/a-00/result.rows")}
ref = {"json": os.path.join(SP, "s1b_lab/judged_n/a-00.json"),
       "rows": os.path.join(SP, "s1b_lab/judged_n/a-00.rows")}


def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{p}.{k}" if p else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, f"{p}[{i}]")
    else:
        yield p, x


a, b = (dict(flat(json.load(open(f["json"])))) for f in (fix, ref))
rec = {"name": "a-00", "reference": "the container's a-00 without the fix (run_rest.sh)",
       "digest": J.piece_digest(fix, None)["digest"],
       "same": J.piece_digest(fix, None)["digest"] == J.piece_digest(ref, None)["digest"],
       "raw_same": {"rows": open(fix["rows"], "rb").read() == open(ref["rows"], "rb").read()},
       "json_keys_same": set(a) == set(b),
       "json_differing": sorted(k for k in a if a[k] != b.get(k))}
with open(os.path.join(HERE, "results.jsonl"), "a") as f:
    f.write(json.dumps(rec) + "\n")
print(json.dumps(rec))
