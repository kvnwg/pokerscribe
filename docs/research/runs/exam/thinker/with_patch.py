"""Do D's thinking and the big-raise patch do together what each does alone? Reads with_patch.sh's rows once: python3 with_patch.py OUT. The two lines are in D.md, "D with the patch"."""
import json
import math
import os
import sys

MARK, ALONE, ALONE_PATCH, COUNCIL, COUNCIL_PATCH, D, D_PATCH = range(7)
TABLES, HANDS = ("amateur", "bot"), 3000
NOTHING = [0.0, 0.0]


def hands(row):
    """By hand of a session, what each bot's own moves were worth against the file's there, in chips: by its forks and as dealt. A bot that never came to a decision isn't in the row, and that is 0."""
    arms = [{int(h[5]): h[2:4] for h in arm} for arm in row["each"]]
    return {k: [a.get(k, NOTHING) for a in arms] for k in range(row["hands"])}


def look(rows):
    """What the two lines ask, over the sessions of one table."""
    out = {"hands": 0, "marked": 0, "unmarked": 0, "thinks": 0, "alone differs": [], "first": [], "more": [], "odd": sum(a["odd"] for r in rows for a in r["arms"])}
    for r in rows:
        first = None
        for k, h in hands(r).items():
            marked = h[MARK] != NOTHING
            out["hands"] += 1
            out["marked" if marked else "unmarked"] += 1
            if marked:
                # What thinking adds beside the patch, less what it adds without it.
                out["more"].append(h[ALONE_PATCH][0] - h[MARK][0] - h[ALONE][0])
            else:
                out["thinks"] += h[ALONE] != NOTHING
                if h[ALONE] != h[ALONE_PATCH]:
                    out["alone differs"].append((r["number"], k))
            if first is None and h[D] != h[D_PATCH]:
                first = (r["number"], k, marked, h[COUNCIL] != h[COUNCIL_PATCH])
        out["first"].append(first)
    return out


def page(tables):
    lines, holds = [], True
    for name, rows in tables.items():
        x = look(rows)
        whole = sorted(r["number"] for r in rows) == list(range(len(rows))) and x["hands"] == HANDS
        one = not x["alone differs"]
        wrong = [f for f in x["first"] if f and not (f[2] or f[3])]
        holds &= whole and one and not wrong and not x["odd"]
        n, m = len(x["more"]), sum(x["more"]) / max(len(x["more"]), 1)
        error = math.sqrt(sum((v - m) ** 2 for v in x["more"]) / (n - 1) / n) if n > 1 else math.inf
        lines += [f"## {name}: {x['hands']:,} hands{'' if whole else f', NOT WHOLE ({HANDS:,} are asked)'}", "",
                  f"- **Line 1, the thinking alone: {'holds' if one else 'BROKEN'}.** {len(x['alone differs'])} of {x['unmarked']:,} hands without a very big raise differ. In {x['thinks']:,} of them it plays otherwise than the file."
                  + (f" They are {x['alone differs'][:10]}." if x["alone differs"] else ""),
                  f"- **Line 2, under the council: {'holds' if not wrong else 'BROKEN'}.** In {sum(f is not None for f in x['first'])} of {len(rows)} sessions the two differ somewhere. The first time it is a hand with a very big raise in "
                  f"{sum(bool(f and f[2]) for f in x['first'])}, one where the council alone differs too in {sum(bool(f and not f[2] and f[3]) for f in x['first'])}, any other in {len(wrong)}.",
                  f"- **Hands with a very big raise: {x['marked']:,}.** " + (f"There thinking adds {m:+.1f} ± {error:.1f} big blinds per 100 of them more with the patch than without. It decides nothing."
                                                                       if x["marked"] > 1 else "Too few to say what thinking wins in them."),
                  f"- `odd`: {x['odd']} (0 is asked).", ""]
    if set(tables) != set(TABLES):
        holds = False
        lines.append(f"Not all is here: {', '.join(TABLES)} are asked.")
    return "\n".join([f"# D with the patch: {'the two do together what each does alone' if holds else 'NOT SHOWN'}", "", *lines])


if __name__ == "__main__":
    print(page({t: [json.loads(line) for line in open(os.path.join(sys.argv[1], t + ".jsonl"), encoding="utf-8")] for t in TABLES if os.path.exists(os.path.join(sys.argv[1], t + ".jsonl"))}))
