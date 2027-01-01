"""Reads the rows of FLOP.md once, when every block is there (flop.sh wrote them).

    python3 -B -I flop_read.py FOLDER [noise] [BLOCKS] [trust=0.75] [files=FOLDER]

bb/100 over all hands, one flop decision at a time, paid by whoever really sits there; the three tables count the same. In a row `b` is today's mix of moves, `c` the forms' in the order of FORMS,
`v` what each move pays, `leads` how far each of the five files puts every move ahead of today's mix, with the error. `noise`: errors and counts alone, never a mean. `trust`: the most that
FREE.md lets the bot have. `files`: where the rows of flop_files.sh lie: `files-TABLE-K.jsonl`, what the dear form would do at the same
decisions, and `first-TABLE-K.jsonl`, form a once more at the first ones, which has to come out the same: else they weren't the same hands."""
import json
import sys
from math import sqrt

TABLES = ["outside", "second", "small"]
FORMS = {"a": "half", "b": "half, and he goes on from the end as our file does", "c": "three quarters", "d": "three quarters, and he goes on as our file does", "e": "all (a look)", "f": "all, and he goes on as our file does (a look)"}
TRUST = {"a": 0.5, "b": 0.5, "c": 0.75, "d": 0.75}
DEAR = {"g": "half, and he goes on from the end as the five files do"}
LEADS = (0, 0.25, 0.5, 1)                                # blinds: the least mean lead with which the files' move is played outright
ASKED = [("b", "a", "the round's end at half"), ("d", "c", "the round's end at three quarters"), ("c", "a", "more trust"), ("d", "a", "both")]


def figure(by, hands):
    m = sum(by) / hands
    return 100 * m, 100 * sqrt(max(sum(v * v for v in by) / hands - m * m, 0) / hands)


def together(each):
    return sum(f[0] for f in each) / len(each), sqrt(sum(f[1] ** 2 for f in each)) / len(each)


def all_in(x, m):
    move = x["moves"][m]
    return move[0] == "r" and x["behind"] * 100 <= float(move[1:]) + 0.01


def outright(x, least, who):
    """The files' own move: of all but all in the one with the largest mean lead over today's mix, if that is over one error of its own and at least `least`. None: today's mix stands."""
    files = [x["leads"][i] for i in who]
    if None in files:
        return None
    lead = {m: sum(f[m][0] for f in files) / len(files) for m in range(len(x["moves"])) if not all_in(x, m)}
    best = max(lead, key=lead.get, default=None)
    return best if best is not None and lead[best] >= least and lead[best] > sqrt(sum(f[best][1] ** 2 for f in files)) / len(files) else None


def equal(x, mix, chance):
    """EQUALS.md: of the moves that `mix` makes at least so often, never all in, the one that the files put ahead by the most on average, if it is ahead of the mix by more than an error. Then the
    mix is that move alone. The rows hold the leads over today's mix, so the error over another one is laid out from the move's own."""
    files = x["leads"]
    if None in files:
        return mix
    lead = [sum(f[m][0] for f in files) / len(files) for m in range(len(mix))]
    best = max((m for m in range(len(mix)) if mix[m] >= chance and not all_in(x, m)), key=lead.__getitem__, default=None)
    if best is None or lead[best] - sum(p * v for p, v in zip(mix, lead)) <= (1 - mix[best]) * sqrt(sum(f[best][1] ** 2 for f in files)) / len(files):
        return mix
    return [float(m == best) for m in range(len(mix))]


def table(folder, name, blocks, files=None):
    """By hand with a flop decision: what each form pays, less today's; and how often the files' own move is another one."""
    hands, asked, won, other = 0, 0, {}, {}
    for k in range(blocks):
        lines = [json.loads(line) for line in open(f"{folder}/{name}-{k}.jsonl")]
        beside, first = [{(x["hand"], x["line"]): x for x in map(json.loads, open(f"{files}/{what}-{name}-{k}.jsonl")) if not x.get("done")} if files else {} for what in ("files", "first")]
        assert not files or len(first) >= 10, f"{name}-{k}: too few decisions to see whether they are the same hands"
        (end,) = [x for x in lines if x.get("done")]
        hands += end["hands"]
        for x in lines:
            if x.get("done"):
                continue
            assert x["street"] == 1 and None not in x["v"] and len(x["c"]) == len(FORMS) and len(x["leads"]) == 5, "rows of another kind"
            asked += 1
            now, its = sum(p * v for p, v in zip(x["b"], x["v"])), won.setdefault((k, x["hand"]), {})
            mixes = list(zip(FORMS, x["c"]))
            if files:
                y = beside.pop((x["hand"], x["line"]))
                assert y["moves"] == x["moves"] and len(y["c"]) == len(DEAR)
                mixes += zip(DEAR, y["c"])
                again = first.pop((x["hand"], x["line"]), None)
                assert not again or again["moves"] == x["moves"] and all(abs(p - q) < 2e-4 for p, q in zip(again["c"][0], x["c"][0])), f"{name}-{k}, hand {x['hand']}: form a came out otherwise the second time"
            for f, mix in mixes:
                its[f] = its.get(f, 0.0) + sum(p * v for p, v in zip(mix, x["v"])) - now
                other[f] = other.get(f, 0.0) + sum(abs(p - q) for p, q in zip(mix, x["b"])) / 2
            for least, who in [*((least, range(5)) for least in LEADS), ("five alone", [4]), ("without five", range(4))]:
                m, key = outright(x, least if least in LEADS else 0, who), f"files {least}"
                its[key] = its.get(key, 0.0) + (0.0 if m is None else x["v"][m] - now)
                other[key] = other.get(key, 0.0) + (0.0 if m is None else 1 - x["b"][m])
        assert not beside and not first, "a decision too many"
    return hands, asked, list(won.values()), other


def main(folder, *rest):
    noise, blocks = "noise" in rest, next((int(x) for x in rest if x.isdigit()), 6)
    trust = next((float(x[6:]) for x in rest if x.startswith("trust=")), 0.75)
    files = next((x[6:] for x in rest if x.startswith("files=")), None)
    tables = {t: table(folder, t, blocks, files) for t in TABLES}
    print("; ".join(f"{t}: {n} hands, {asked} flop decisions" for t, (n, asked, _, _) in tables.items()))
    cell = (lambda f: f"± {f[1]:.2f}") if noise else (lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}")

    def less(x, y=None):
        each = [figure([w[x] - (w[y] if y else 0) for w in won], n) for n, _, won, _ in tables.values()]
        return together(each), each
    names = {**FORMS, **(DEAR if files else {}), **{f"files {x}": f"the files' own move, lead at least {x}" for x in LEADS}, "files five alone": "the same, `five` asked alone", "files without five": "the same, the four without `five`"}
    print("\n| less today's thinking | " + " | ".join(TABLES) + " | together | other moves in 100 hands |\n| --- |" + " ---: |" * 5)
    for f, name in names.items():
        (m, each), moved = less(f), sum(100 * other.get(f, 0) / n for n, _, _, other in tables.values()) / 3
        print(f"| {f}: {name} | " + " | ".join(map(cell, each)) + f" | {cell(m)} | {moved:.1f} |")
    print("\n| question | " + " | ".join(TABLES) + " | together | answer |\n| --- |" + " ---: |" * 4 + " --- |")
    for x, y, what in ASKED + ([("g", "a", "the dear form of the round's end"), ("g", "b", "the dear form less the cheap one")] if files else []):
        (m, e), each = less(x, y)
        behind = any(a + 2 * b < 0 for a, b in each)
        answer = "" if noise else "YES" if m > 2.5 * e and not behind else "NO" if behind or m + 2 * e < 0.3 else "NOT SURE"
        print(f"| {what}: {x} less {y} | " + " | ".join(map(cell, each)) + f" | {cell((m, e))} | {answer} |")
    if noise:
        return
    fit = {f: less(f) for f in TRUST if TRUST[f] <= trust}
    fit = {f: m for f, (m, each) in fit.items() if m[0] > 2.5 * m[1] and m[0] >= 0.3 and not any(a + 2 * b < 0 for a, b in each)}
    best = max(fit, key=lambda f: fit[f][0], default=None)
    print(f"\nLeaning on the flop, at most {trust:g}: " + (f"{best} GOES INTO THE WHOLE EVENINGS ({cell(fit[best])})" if best else "NOTHING GOES ON"))
    if files:
        (m, e), each = less("g", best)
        takes = m > 2.5 * e and not any(a + 2 * b < 0 for a, b in each)
        print(f"g less {best or 'today'}: {cell((m, e))} ({', '.join(map(cell, each))}): " + ("THE DEAR FORM TAKES ITS PLACE" if takes else "it doesn't take its place"))
        best = "g" if takes else best
    (m, e), each = less("files 0.5", best)
    far = m > 2.5 * e and not any(a + 2 * b < 0 for a, b in less("files 0.5")[1])
    print(f"The files' own move with a lead of half a blind, less {best or 'today'}: {cell((m, e))} ({', '.join(map(cell, each))}): " +
          ("THE FILES KNOW MORE THAN THE THINKING USES" if far else "not clearly more than the thinking uses"))


if __name__ == "__main__":
    main(*sys.argv[1:])
