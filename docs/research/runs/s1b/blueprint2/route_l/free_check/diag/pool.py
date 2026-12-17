"""Diagnostic (c), pooled over seeds (16 Dec 2026). Standard library only.

    python3 pool.py A_DIR:B_DIR [A_DIR:B_DIR ...]

Each pair is two runs on the same seed and cards with agent 1 differing (S and Vlm, or S and
S_off, the searcher with `multi=off`). Prints JSON: A minus B pooled over the pairs, the
clusters being (pair, deal), by the labels of `analyze.py` taken from A's decisions (or from
B's when A has no decision log), and for the hands where A searched a pot of three or more,
those where A moved all-in after the flop (a raise to 9,000 chips or more, the stack being
10,000) and the rest.
"""
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import POS, kinds_of, mean_se, read  # noqa: E402


def decisions(d):
    p = os.path.join(d, "decisions.jsonl")
    return read(p) if os.path.exists(p) else []


def pool(pairs):
    diff = defaultdict(dict)   # label -> {(pair, deal): [sum, count]}
    for i, (a_dir, b_dir) in enumerate(pairs):
        ha = read(os.path.join(a_dir, "hands.jsonl"))
        hb = {(h["deal"], h["rotation"]): h for h in read(os.path.join(b_dir, "hands.jsonl"))}
        da = decisions(a_dir) or decisions(b_dir)
        by_hand = defaultdict(list)
        for d in da:
            by_hand[(d["deal"], d["rotation"])].append(d)
        for h in ha:
            key = (h["deal"], h["rotation"])
            seat = h["agents"].index(1)
            b = hb[key]
            assert b["agents"].index(1) == seat
            x = h["scores"][seat] - b["scores"][seat]
            dec = by_hand.get(key, [])
            played = {d["kind"] for d in dec if d["result"] == "played"}
            search = ("multiway searched" if "multi" in played else
                      "pot of two searched" if "two" in played else "no search")
            k = kinds_of(h, seat)
            labels = ["all", "pos " + POS[seat], "search: " + search,
                      "preflop: " + k["preflop"]]
            if search == "multiway searched":
                allin = any(
                    m.split(":")[0] != "Preflop" and int(m.split(":")[1]) == seat
                    and m.split(":")[2].startswith("raise to ")
                    and int(m.split(":")[2].split()[-1]) >= 9000
                    for m in h["history"])
                labels.append("multiway searched, S all-in after the flop" if allin else
                              "multiway searched, no all-in by S")
            for lab in labels:
                u = diff[lab].setdefault((i, h["deal"]), [0.0, 0])
                u[0] += x
                u[1] += 1
    total = sum(c for _, c in diff["all"].values())
    out = {}
    for lab in sorted(diff):
        r = mean_se({k: tuple(v) for k, v in diff[lab].items()})
        # the group's share of the overall figure: its sum over all hands
        r["contribution_bb100"] = sum(s for s, _ in diff[lab].values()) / total
        out[lab] = r
    return {"pairs": [list(p) for p in pairs], "hands": total, "a_minus_b": out}


def main(argv):
    pairs = [tuple(a.split(":", 1)) for a in argv]
    print(json.dumps(pool(pairs), indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
