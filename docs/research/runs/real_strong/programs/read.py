"""Reads what `real_strong look` wrote, one question at a time, by the rules in ../README.md.

    python3 -I read.py 1|2|3 DIR [TABLE...]        DIR holds real.jsonl and one file for every table of ours: same, outside, formula, amateur, learned

Every figure is a sum over a sum. Its error comes from days for question 1 on the real hands (two sessions of one day count as one), from sessions at our own
tables, and from hands for questions 2 and 3. Nothing is printed about a single player: Pluribus, and the five others together.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

LINE, SHARES = 0.03, (0, 5, 10, 20, 35, 50)
STREETS = {3: "river", 2: "turn", 1: "flop"}
VERSIONS = ("turned up", "all seen")


def ratio(rows):
    """(sum of y / sum of x, its error, sum of x) of rows (whose, y, x), the error from the sums of each `whose`."""
    of = defaultdict(lambda: [0.0, 0.0])
    for whose, y, x in rows:
        of[whose][0] += y
        of[whose][1] += x
    all_y, all_x, n = sum(v[0] for v in of.values()), sum(v[1] for v in of.values()), len(of)
    if not all_x or n < 2:
        return (all_y / all_x if all_x else float("nan")), float("nan"), all_x
    r = all_y / all_x
    return r, (n / (n - 1) * sum((y - r * x) ** 2 for y, x in of.values())) ** 0.5 / all_x, all_x


def load(folder, name):
    path = Path(folder) / f"{name}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def sides(name):
    """Who is looked at: at our own tables only the five others, for chair 0 is our file."""
    return {"Pluribus": 0, "the five others": 1} if name == "real" else {name: 1}


def percent(r, e):
    return f"{100 * r:.2f}% ± {100 * e:.2f}"


def first(name, looks):
    """Question 1. Returns the verdict's figures: (value, error) by what they are of."""
    whose = (lambda k: k // 2) if name == "real" else (lambda k: k)
    floor = 1 / len(looks)
    figures = {}
    for version in VERSIONS:
        rows = [(whose(x["session"]), x[version]) for x in looks]
        print(f"\n{name}, {version}: | who | hands watched | open | surely unlike us by play alone | open in hands 1-50, 51-100, 101-150, later |")
        for who, side in sides(name).items():
            parts = [ratio([(k, v["pairs"][side][p][1], v["pairs"][side][p][0]) for k, v in rows]) for p in range(4)]
            total = [ratio([(k, sum(p[c] for p in v["pairs"][side]), sum(p[0] for p in v["pairs"][side])) for k, v in rows]) for c in (1, 2)]
            print(f"| {who} | {total[0][2]:.0f} | {percent(*total[0][:2])} | {percent(*total[1][:2])} |", ", ".join(f"{100 * p[0]:.1f}%" for p in parts), "|")
            figures[version, f"open against {who}"] = total[0][:2]
        moves = [(k, [sum(d[c] for d in v["decisions"]) for c in range(4)]) for k, v in rows]
        opened, changed, chance = [ratio([(k, d[c], d[0]) for k, d in moves]) for c in (1, 2, 3)]
        print(f"| decisions: {opened[2]:.0f} | open at {percent(*opened[:2])} | another move possible at {percent(*changed[:2])} | chance of another move {percent(*chance[:2])} |")
        figures[version, "decisions at which it is open"] = opened[:2]
        for who, side in sides(name).items():
            left = ratio([(k, v["last"][side][1], v["last"][side][0]) for k, v in rows])
            print(f"| {who}: left in an account at the end | {left[0]:.2f} ± {left[1]:.2f} |")
    for who, side in sides(name).items():
        for what, seen in (("cards turned up", True), ("every showdown", False)):
            hands = ratio([(whose(x["session"]), 100 * sum(g[2] for g in x["gifts"] if g[0] == side and (g[1] or not seen)), x["hands"] * (1 if side == 0 else 5)) for x in looks])
            each = ratio([(whose(x["session"]), g[2], 1) for x in looks for g in x["gifts"] if g[0] == side and (g[1] or not seen)])
            print(f"| {who} gave away, {what} | {hands[0]:+.2f} ± {hands[1]:.2f} big blinds in 100 hands of a player | {each[0]:+.3f} ± {each[1]:.3f} at a showdown, {each[2]:.0f} of them |")
    shown = [sum(x["showdowns"][c] for x in looks) for c in range(4)]
    print(f"| showdowns {shown[0]}, hands at them {shown[1]}, turned up {shown[2]}, showdowns where our rule says the same {shown[3]} |")
    if name == "real":
        spread = {k: (r, max(e, floor)) for k, (r, e) in figures.items()}
        weak = [k for k, (r, e) in spread.items() if r - 1.645 * e > LINE]
        clear = all(r + 1.645 * e < LINE for r, e in spread.values())
        for k, (r, e) in spread.items():
            print(" ", *k, f"{percent(r, e)}, between {100 * (r - 1.645 * e):.2f}% and {100 * (r + 1.645 * e):.2f}%")
        print("QUESTION 1:", f"YES, it takes them for weak: {weak}" if weak else "NO, it leaves them alone" if clear else "ON THE LINE")


def second(name, looks):
    """Question 2. Returns what is missing of the bits that the reading promises, by who and street."""
    missing = {}
    for who, side in sides(name).items():
        print(f"\n{name}, the hands of {who}: | street | guesses | bits over any hand, by share |", " | ".join(f"{s}%" for s in SHARES), "| missing of the promised at 5% |")
        for street, word in STREETS.items():
            rows = [((x["session"], g[0]), g) for x in looks for g in x["guesses"] if g[1] == street and g[5] == side]
            told = [ratio([(k, g[8][s], 1) for k, g in rows]) for s in range(6)]
            away = [ratio([(k, g[8][s] - g[8][3], 1) for k, g in rows]) for s in range(6)]
            gap = ratio([(k, g[9][1] - g[8][1], 1) for k, g in rows])
            missing[who, street] = gap[:2]
            print(f"| {word} | {len(rows)} |", " | ".join(f"{t[0]:.3f} ± {t[1]:.3f}" for t in told), f"| {gap[0]:.3f} ± {gap[1]:.3f} |")
            print("|   less 20% | |", " | ".join("0" if s == 3 else f"{a[0]:+.3f} ± {a[1]:.3f}{' BETTER BY 3 ERRORS' if a[0] > 3 * a[1] else ''}" for s, a in enumerate(away)), "| |")
        for version in VERSIONS if looks and VERSIONS[0] in looks[0] else ():
            plain = {(x["session"], *g[:4]): g for x in looks for g in x["guesses"]}
            for street, word in STREETS.items():
                rows = [((x["session"], g[0]), g, plain[x["session"], *g[:4]]) for x in looks for g in x[version]["guesses"] if g[1] == street and g[5] == side]
                if len(rows) > 1:
                    base, mixes = ratio([(k, p[8][3], 1) for k, _, p in rows]), [ratio([(k, g[8][m] - p[8][3], 1) for k, g, p in rows]) for m in range(len(rows[0][1][8]))]
                    print(f"|   {word}, {version}, the council open: {len(rows)} | 20%: {base[0]:.3f} |", " | ".join(f"the council's guess {m[0]:+.3f} ± {m[1]:.3f}" for m in mixes), "|")
    return missing


def third(name, looks):
    """Question 3. Returns the bits missing at a decision, by who and file."""
    missing = {}
    files = len(looks[0]["moves"][0][4])
    for who, side in {**sides(name), **({"our file in chair 0": 0} if name == "same" else {})}.items():
        print(f"\n{name}, the moves of {who}: | street | file | decisions | kind of move: bits | expected | missing | with the size: bits | expected | missing |")
        for street, word in {0: "preflop", 1: "flop", 2: "turn", 3: "river", None: "all"}.items():
            rows = [((x["session"], m[0]), m[4]) for x in looks for m in x["moves"] if m[2] == side and street in (None, m[1])]
            for f in range(files):
                cells = []
                for c in (0, 2):
                    bits, hoped, gap = [ratio([(k, y(m[f]), 1) for k, m in rows]) for y in (lambda b: b[c], lambda b: b[c + 1], lambda b: b[c + 1] - b[c])]
                    cells += [f"{bits[0]:.3f} ± {bits[1]:.3f}", f"{hoped[0]:.3f}", f"{gap[0]:.3f} ± {gap[1]:.3f}"]
                    if street is None and c == 0:
                        missing[who, f] = gap[:2]
                print(f"| {word} | {f + 1} | {len(rows)} |", " | ".join(cells), "|")
            for f in range(1, files):
                gap = ratio([(k, m[f][0] - m[0][0], 1) for k, m in rows])
                print(f"|   file {f + 1} less file 1 | {gap[0]:+.4f} ± {gap[1]:.4f}{' BY 3 ERRORS' if abs(gap[0]) > 3 * gap[1] else ''} |")
    return missing


def main():
    question, folder, *names = sys.argv[1:]
    out = {}
    for name in names or ["real", "same", "outside", "formula", "amateur", "learned"]:
        looks = load(folder, name)
        if looks:
            print(f"\n## {name}: {len(looks)} sessions, {sum(x['hands'] for x in looks)} hands")
            for key, value in ({"1": first, "2": second, "3": third}[question](name, looks) or {}).items():
                out[name, *key] = value
    # How far from our file, beside the outside bot: nearer, further or about as far, by 2.5 errors.
    for key, (gap, error) in out.items():
        other = out.get(("outside", "outside", key[2]))
        if key[0] == "real" and other:
            z = (gap - other[0]) / (error ** 2 + other[1] ** 2) ** 0.5
            print(f"\n{key[1]}, {STREETS.get(key[2], '') if question == '2' else f'file {key[2] + 1}'}: missing {gap:.3f}, the outside bot {other[0]:.3f}:", "NEARER to our file" if z < -2.5 else "FURTHER from our file" if z > 2.5 else "ABOUT AS FAR", f"({z:+.1f} errors)")


if __name__ == "__main__":
    main()
