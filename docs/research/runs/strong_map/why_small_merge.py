"""Adds what four-flopturn says (P.ft: rows of `strong_map --again P.jsonl` with it as the only helper) to the rows P.jsonl: P-4.jsonl.   python3 why_small_merge.py P"""
import json, sys
p = sys.argv[1]
more = {(x["hand"], x["line"]): x for x in map(json.loads, open(p + ".ft")) if not x.get("done")}
n = miss = off = 0
with open(p + "-4.jsonl", "w") as out:
    for line in open(p + ".jsonl"):
        x = json.loads(line)
        if not x.get("done"):
            y = more.get((x["hand"], x["line"])); n += 1
            if y is None: miss += 1; x["leads"].append(None); x["y"].append(0)
            else:
                assert y["moves"] == x["moves"]
                off += any(abs((a or 0) - (b or 0)) > 1e-3 for a, b in zip(x["v"], y["v"]))
                x["leads"].append(y["leads"][0]); x["y"].append(y["y"][0])
        out.write(json.dumps(x) + "\n")
print(n, "rows", miss, "missing", off, "paid otherwise")
