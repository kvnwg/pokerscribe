"""Reads the rows of OWN_LEAN.md once, when every block is there (own_lean.sh wrote them).

    python3 -B own_lean_read.py FOLDER [BLOCKS] [STREET]

bb/100 over all hands, one decision at a time, paid by whoever really sits there; the three tables count the same. In a row `b` is today's mix of moves, `c` the four forms' mixes in the order of FORMS,
`v` what each move pays, `leads` each file's own opinion (near, elder, other, coarse, five) as [lead over today's mix, its error] a move."""
import json
import sys
from math import sqrt

TABLES = ["outside", "second", "small"]
FORMS = ["lean 0.5", "lean 0.75", "lean 1 (a look)", "lean 0.75 without coarse (a look)"]
NEAR, ELDER, OTHER, COARSE, FIVE = range(5)
STEPS = {"the step, mean of all five": ("mean", [NEAR, ELDER, OTHER, COARSE, FIVE]), "the step, mean without coarse (a look)": ("mean", [NEAR, ELDER, OTHER, FIVE]),
         "the step, least of all five (a look)": ("least", [NEAR, ELDER, OTHER, COARSE, FIVE])}


def all_in(x, m):
    move = x["moves"][m]
    return move[0] == "r" and x["behind"] * 100 <= float(move[1:]) + 0.01


def step(x, how, who):
    """The adviser's rule: of all moves but all in the best by the files' mean lead (over one error of its own) or by their smallest lead (each over one error). None: today's mix stands."""
    if None in x["leads"]:
        return None
    best, top = None, 0.0
    for m in range(len(x["moves"])):
        if all_in(x, m):
            continue
        each = [x["leads"][i][m] for i in who]
        lead = sum(a for a, _ in each) / len(each) if how == "mean" else min(a for a, _ in each)
        sure = lead > sqrt(sum(e * e for _, e in each)) / len(each) if how == "mean" else all(a > e for a, e in each)
        if sure and lead > top:
            best, top = m, lead
    return best


def table(folder, name, blocks, street):
    won, moved, hands, asked = {}, {}, 0, 0
    for k in range(blocks):
        lines = [json.loads(line) for line in open(f"{folder}/{name}-{k}.jsonl")]
        (end,) = [x for x in lines if x.get("done")]
        hands += end["hands"]
        for x in lines:
            if x.get("done") or x["street"] != street:
                continue
            assert None not in x["v"] and len(x["c"]) == len(FORMS) and len(x["leads"]) == 5, "rows of another kind"
            asked += 1
            now, got = sum(p * v for p, v in zip(x["b"], x["v"])), {}
            for form, (how, who) in STEPS.items():
                m = step(x, how, who)
                got[form] = (0.0, 0.0) if m is None else (x["v"][m] - now, 1 - x["b"][m])
            for form, mix in zip(FORMS, x["c"]):
                got[form] = sum(p * v for p, v in zip(mix, x["v"])) - now, sum(abs(p - q) for p, q in zip(mix, x["b"])) / 2
            for form, (gain, other) in got.items():
                its = won.setdefault(form, {})
                its[k, x["hand"]] = its.get((k, x["hand"]), 0.0) + gain
                moved[form] = moved.get(form, 0.0) + other
    return won, moved, hands, asked


def figure(by, hands):
    m = sum(by.values()) / hands
    return 100 * m, 100 * sqrt(max(sum(v * v for v in by.values()) / hands - m * m, 0) / hands)


def mean(figures):
    return sum(f[0] for f in figures) / len(figures), sqrt(sum(f[1] ** 2 for f in figures)) / len(figures)


def main(folder, blocks=6, street=3):
    tables = [table(folder, name, int(blocks), int(street)) for name in TABLES]
    cell = lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}"
    print(f"hands {', '.join(f'{n} {t[2]}' for n, t in zip(TABLES, tables))}; decisions in 100 hands {', '.join(f'{100 * t[3] / t[2]:.1f}' for t in tables)}\n")
    print("| form | plays otherwise, of 100 decisions | " + " | ".join(TABLES) + " | together |\n| --- |" + " ---: |" * (len(TABLES) + 2))
    said = {}
    for form in [*STEPS, *FORMS]:
        each = [figure(won[form], hands) for won, _, hands, _ in tables]
        said[form] = each
        print(f"| {form} | {100 * sum(t[1][form] / t[3] for t in tables) / len(tables):.1f} | " + " | ".join(cell(f) for f in each) + f" | {cell(mean(each))} |")
    print()
    yes = []
    for form in FORMS[:2]:
        (m, e), behind = mean(said[form]), [n for n, f in zip(TABLES, said[form]) if f[0] < 0]
        if m > 3 * e and not behind:
            yes.append(form)
        print(f"{form}: {cell((m, e))}, {m / e if e else 0:.1f} errors, behind at {behind or 'none'}: {'YES' if form in yes else 'NO'}")
    more = [figure({h: won[FORMS[1]][h] - won[FORMS[0]][h] for h in won[FORMS[0]]}, hands) for won, _, hands, _ in tables]
    m, e = mean(more)
    print(f"0.75 less 0.5: {', '.join(cell(f) for f in more)}, together {cell((m, e))}")
    if len(yes) == 2:
        print("goes on:", FORMS[1] if m > 2 * e and all(f[0] >= 0 for f in more) else FORMS[0])
    else:
        print("goes on:", yes[0] if yes else "neither")


if __name__ == "__main__":
    main(*sys.argv[1:])
