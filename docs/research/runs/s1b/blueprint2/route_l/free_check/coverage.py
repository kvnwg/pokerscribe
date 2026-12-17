"""Item (vi) of the free check (PLAN.md section 8): at decision points the seven tables reach, the
share each file plays uniformly (an information set training never moved), on limp lines and in
pots of four or more players, Vlm against C on the same spots.

    python3 coverage.py DIR OUT.json

DIR holds `spots.py --from`'s rereads (`../../../r0_search/diagnosis/`), one a file and a spot
family: `{spots,bets}-{Vlm,C,uniform-Vlm,uniform-C}.json`. The families are the diagnosis's two
spot files, hands of the judged run at the seven tables: `spots.json` (R+'s flagged preflop
moves, 606 spot-lines) and `bet_spots.json` (its bets after the flop where B0 checks or calls,
364). Each file reads every spot on its own tree; `uniform-X` is X's tree with every
probability 0 (`mk_uniform.py`), so it plays each node's menu uniformly. The rereads pair by
position, each row checked to be the same spot (a hand may keep several lines with the same
decision, so the hand and decision alone don't name a spot-line).

- **Played uniformly** at a spot: `untrained.py`'s rule, the file's probabilities are the
  uniform file's to within 0.001 at every action, with the same actions.
- **Off the tree** at a spot: the file's reading has no decision point there (node None); such a
  spot is left out of both files' shares (counted).
- **Limp lines**: spots whose line, as Vlm's tree reads it (limps are on Vlm's tree from every
  seat), has a call before any raise: someone limped. Both families.
- **Pots of four or more**: the bet spots with four or more players in (`bet_spots.py`'s label).
- For each group: the spots on both trees, each file's share, and the paired comparison on the
  same spots, McNemar's z = (b - c) / sqrt(b + c), b the spots Vlm plays uniformly and C not, c
  the reverse (0 when b + c = 0).
- **The stop** (`plan.json`, item (vi)): on limp lines or in pots of four or more, Vlm's share
  at least 0.05 above C's with z at least 2.
"""
import json
import math
import os
import sys

TOL = 1e-3          # untrained.py's
FILES = ("Vlm", "C")
FAMILIES = ("spots", "bets")
GAP = 0.05
Z = 2.0
STOP_GROUPS = ("limp lines", "pots of four or more")


def probs_of(row):
    (name, ps), = row["probs"].items()
    return {json.dumps(m): p for m, p in ps}


def uniform_there(row, uni):
    p, u = probs_of(row), probs_of(uni)
    return set(p) == set(u) and all(abs(p[m] - u[m]) < TOL for m in p)


def limped(words):
    """A call before any raise on the line (the abstract line in words, spots.py)."""
    for w in words:
        if " raise to " in w:
            return False
        if w.endswith(" call"):
            return True
    return False


def load(d, family, name):
    """The reread's rows in the spot file's order (a hand may keep several lines with the same
    decision, so the rows pair by position, each checked to be the same spot)."""
    with open(os.path.join(d, f"{family}-{name}.json")) as f:
        return json.load(f)


def spot(r):
    return (r["table"], r["k"], r["decision"], json.dumps(r["move"]))


def mcnemar(b, c):
    return (b - c) / math.sqrt(b + c) if b + c else 0.0


def main(d, out_path):
    spots = []   # (family, key, groups, {file: (uniform, off)})
    for fam in FAMILIES:
        rows = {n: load(d, fam, n) for n in FILES}
        uni = {n: load(d, fam, "uniform-" + n) for n in FILES}
        keys = [spot(r) for r in rows["Vlm"]]
        for n in FILES:
            if [spot(r) for r in rows[n]] != keys or [spot(r) for r in uni[n]] != keys:
                raise SystemExit(f"{fam}: the rereads don't hold the same spots in the same order")
        for i, key in enumerate(keys):
            v = rows["Vlm"][i]
            groups = ["all"]
            if limped(v["abstract_line"]):
                groups.append("limp lines")
            if fam == "bets" and "4 or more players in" in v["label"]:
                groups.append("pots of four or more")
            per = {}
            for n in FILES:
                r, u = rows[n][i], uni[n][i]
                off = r["node"] is None or u["node"] is None
                per[n] = (not off and uniform_there(r, u), off)
            spots.append((fam, key, groups, per))
    out = {"groups": {}, "stop": [], "tolerance": TOL, "gap": GAP, "z": Z}
    for g in ("all", "limp lines", "pots of four or more"):
        mine = [s for s in spots if g in s[2]]
        on = [s for s in mine if not any(s[3][n][1] for n in FILES)]
        k = {n: sum(s[3][n][0] for s in on) for n in FILES}
        b = sum(s[3]["Vlm"][0] and not s[3]["C"][0] for s in on)
        c = sum(s[3]["C"][0] and not s[3]["Vlm"][0] for s in on)
        n = len(on)
        share = {f: (k[f] / n if n else None) for f in FILES}
        z = mcnemar(b, c)
        out["groups"][g] = {
            "spots": len(mine), "on_both_trees": n,
            "off_tree": {f: sum(s[3][f][1] for s in mine) for f in FILES},
            "uniform": k, "share": share, "vlm_only": b, "c_only": c, "z": round(z, 3),
            "by_family": {fam: sum(1 for s in on if s[0] == fam) for fam in FAMILIES},
        }
        if g in STOP_GROUPS and n and share["Vlm"] - share["C"] >= GAP and z >= Z:
            out["stop"].append(f"(vi) {g}: Vlm plays {share['Vlm']:.3f} of {n} spots uniformly, "
                               f"C {share['C']:.3f} (z {z:.2f})")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
