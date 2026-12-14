"""How a strategy plays a set of spots, by group (DIAGNOSIS.md, section 2, "The lab stand-in"): its
mean probability of R+'s own move there, of the all-in, and the share of spots where it plays
exactly the uniform file's probabilities (an information set training never reached, or one whose
regrets never moved). The all-in is the largest raise on the uniform file's menu at the spot (the
uniform file lists every action of the node; `six-lean` has the all-in at every node with a
raise, and it is the largest); a strategy that doesn't list it gives it probability 0.

    python -I docs/research/runs/s1b/r0_search/diagnosis/untrained.py SPOTS.json UNIFORM_REREAD.json REREAD.json

SPOTS.json is spots.py's or bet_spots.py's output; UNIFORM_REREAD.json and REREAD.json are
spots.py --from outputs over it, the first with the uniform file (mk_uniform.py), the second with
the strategy to read (one --strategy each). The flagged all-ins are grouped by how the tree read
them (allins.py) and the hand (AKo or other).
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allins  # noqa: E402

TOL = 1e-3


def probs_of(row):
    (name, ps), = row["probs"].items()
    return name, {json.dumps(m): p for m, p in ps}


def group(e, sp):
    if e["label"].startswith("all in"):
        c = allins.classify(sp)
        return ("all-in flag, " + ("limps read as opens, " if c["limp_read_as_open"] else "") + "read as "
                + c["abstract_level"] + (", AKo" if e["cls"] == "AKo" else ", other hands"))
    return e["label"]


def main():
    spots = json.load(open(sys.argv[1]))
    uni = {(r["table"], r["k"], r["decision"]): probs_of(r)[1] for r in json.load(open(sys.argv[2]))}
    rows = json.load(open(sys.argv[3]))
    kinds = {}
    for e in spots:
        for f in e.get("found", []):
            for sp in f["spots"]:
                kinds[(e["table"], f["k"], sp["decision"])] = group(e, sp)
    agg = collections.defaultdict(lambda: [0, 0.0, 0, 0.0])
    out = {"by_group": {}, "rows": []}
    for r in rows:
        key = (r["table"], r["k"], r["decision"])
        name, p = probs_of(r)
        u = uni[key]
        same = set(p) == set(u) and all(abs(p[m] - u[m]) < TOL for m in p)
        raises = [m for m in u if json.loads(m)[0] == "raise"]
        allin = p.get(max(raises, key=lambda m: json.loads(m)[1]), 0.0) if raises else 0.0
        g = kinds[key]
        out["rows"].append({"table": r["table"], "k": r["k"], "decision": r["decision"], "group": g,
                            "move": r["move"], "move_prob": r["move_prob"][name], "all_in_prob": allin,
                            "uniform_there": same})
        a = agg[g]
        a[0] += 1
        a[1] += r["move_prob"][name] or 0.0
        a[2] += same
        a[3] += allin
    for g, (n, s, u, ai) in sorted(agg.items(), key=lambda x: -x[1][0]):
        out["by_group"][g] = {"spots": n, "mean probability of R+'s move": round(s / n, 3),
                              "mean probability of the all-in": round(ai / n, 3),
                              "share played uniformly": round(u / n, 3)}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
