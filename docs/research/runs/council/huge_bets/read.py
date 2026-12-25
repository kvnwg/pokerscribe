"""What the council believed its bets of more than three pots would win, and what they won (PLAN.md here).

    python3 read.py same DIR OLD    every move and price of the diaries in DIR is the one in step 4's rows in OLD, to the last digit
    python3 read.py others DIR DIR  how many moves two runs of diaries don't have in common, by table, and of them the huge bets
    python3 read.py huge DIR        the tables and the rule; it needs all twelve files of run.sh

Needs numpy.
"""

import csv
import sys
from pathlib import Path

import numpy as np

TABLES = ["formula", "amateur", "learned", "folk"]
SESSIONS, FROM = 120, (0, 40, 80)
ERRORS = 2.5
PARTS = ["the luck of the choice", "the chance of a call", "what a call brings", "the file's own move"]
BINS = [5, 15, 40]
BIN_NAMES = ["up to 5 bb", "5 to 15", "15 to 40", "more"]


def lines(path):
    with open(path, newline="") as f:
        yield from csv.DictReader(x for x in f if not x.startswith("#"))


def same(folder, old):
    """How many moves there are; it stops at the first file that isn't the same."""
    count = 0
    for table in TABLES:
        for k in FROM:
            name = f"{table}-{k:03d}"
            first = lambda path: sorted(",".join(list(r.values())[:14]) for r in lines(path) if r["arm"] == "1")
            now, then = first(Path(folder) / f"huge-{name}.diary.csv"), first(Path(old) / f"chips-{name}.moves.csv")
            assert now == then, f"{name}: not the same moves"
            count += len(now)
    return count


def not_shared(one, two):
    """{table: [moves of the first run, those that the second hasn't, the second's that the first hasn't, and the same three for huge bets]}."""
    found = {}
    for table in TABLES:
        runs = [{tuple(r[x] for x in ("session", "hand", "street", "pot", "bet", "home", "move")): is_huge(r) for k in FROM for r in lines(Path(run) / f"huge-{table}-{k:03d}.diary.csv")}
                for run in (one, two)]
        count = lambda a, b, huge: sum(1 for m in a if m not in b and (a[m] or not huge))
        found[table] = [n for huge in (False, True) for n in (sum(1 for m in runs[0] if runs[0][m] or not huge), count(*runs, huge), count(*runs[::-1], huge))]
    return found


def show_others(one, two):
    for table, (moves, gone, new, huge, huge_gone, huge_new) in not_shared(one, two).items():
        print(f"{table:8} {moves} moves, {gone} of them not in the second run, which has {new} others; of the huge bets {huge}, {huge_gone} and {huge_new}")


def is_huge(r):
    """More than three pots, after the flop."""
    return int(r["street"]) > 0 and r["move"][0] == "R" and int(r["move"][1:]) > 3 * int(r["pot"])


KEEP = ["gain", "gain_2", "bb", "at_once", "won", "won_home", "fold", "worth_2", "worth_home_2", "told_fold_2"]


def moves(folder, table):
    """(huge, others): each {name: by move}, moves after the flop only, with "session"."""
    found = [], []
    for k in FROM:
        for r in lines(Path(folder) / f"huge-{table}-{k:03d}.diary.csv"):
            if int(r["street"]) > 0:
                assert (r["worth_2"], r["worth_home_2"]) != ("0.0000", "0.0000"), "asked anew without an answer"
                found[not is_huge(r)].append([int(r["session"])] + [float(r[x]) for x in KEEP])
    return tuple({name: np.array(x)[:, i] for i, name in enumerate(["session"] + KEEP)} for x in found)


def parts(x):
    """[believed, asked anew, won, then the four of PARTS] in bb a move. The four add up to believed less won."""
    m = {k: v.mean() for k, v in x.items()}
    called, truly = 1 - m["told_fold_2"], 1 - m["fold"]
    # What it costs, against winning the pot at once, that somebody stays in: all bets together, and each time it happens.
    cost, true_cost = m["at_once"] - m["worth_2"], m["at_once"] - m["won"]
    each, true_each = cost / max(called, 1e-9), true_cost / max(truly, 1e-9)
    return np.array([m["gain"], m["gain_2"], m["bb"], m["gain"] - m["gain_2"], (truly - called) * (true_each + each) / 2, (truly + called) / 2 * (true_each - each),
                     m["won_home"] - m["worth_home_2"]])


def when_called(x):
    """Our chips in the whole hand when somebody stays in, in bb: believed and true."""
    m = {k: v.mean() for k, v in x.items()}
    return [m["at_once"] - (m["at_once"] - m[worth]) / max(1 - m[fold], 1e-9) for worth, fold in (("worth_2", "told_fold_2"), ("won", "fold"))]


def jackknife(x, of):
    """`of(x)` and its error, by session."""
    here = np.unique(x["session"])
    without = np.array([of({k: v[x["session"] != s] for k, v in x.items()}) for s in here])
    return of(x), np.sqrt((len(here) - 1) / len(here) * ((without - without.mean(axis=0)) ** 2).sum(axis=0))


def culprit(by_table):
    """The plan's rule on {table: ([gap, the four parts], errors)}: the part's number, or None."""
    values, errors = (np.array([x[i] for x in by_table.values()]) for i in (0, 1))
    mean, error = values.mean(axis=0), np.sqrt((errors**2).sum(axis=0)) / len(values)
    fit = [k for k in range(1, 5) if mean[k] > ERRORS * error[k] and mean[k] >= mean[0] / 2 and not (values[:, k] < -ERRORS * errors[:, k]).any()]
    return max(fit, key=lambda k: mean[k]) - 1 if fit else None


def gap_and_parts(x):
    p = parts(x)
    return np.concatenate([[p[0] - p[2]], p[3:]])


def show_huge(folder):
    show = lambda v, e: f"{v:+.2f} ± {e:.2f}"
    all_moves = {t: moves(folder, t) for t in TABLES}
    for which, title in enumerate(["Bets of more than three pots after the flop", "All other moves after the flop that aren't the file's"]):
        print(f"{title}, bb a move over the file's\n| | " + " | ".join(TABLES) + " | plain mean |\n" + "| --- " * (len(TABLES) + 2) + "|")
        print("| moves | " + " | ".join(str(len(all_moves[t][which]["bb"])) for t in TABLES) + " | |")
        values, errors = zip(*(jackknife(all_moves[t][which], parts) for t in TABLES))
        gaps = {t: jackknife(all_moves[t][which], gap_and_parts) for t in TABLES}
        values, errors = np.array(values), np.array(errors)
        rows = [("believed", 0), ("asked anew", 1), ("won", 2)] + ([(name, 3 + k) for k, name in enumerate(PARTS)] if which == 0 else [(PARTS[0], 3), (PARTS[3], 6)])
        for name, k in rows[:3]:
            print(f"| {name} | " + " | ".join(show(v, e) for v, e in zip(values[:, k], errors[:, k])) + f" | {show(values[:, k].mean(), np.sqrt((errors[:, k] ** 2).sum()) / 4)} |")
        gap, error = np.array([gaps[t][0][0] for t in TABLES]), np.array([gaps[t][1][0] for t in TABLES])
        print("| **believed less won** | " + " | ".join(show(v, e) for v, e in zip(gap, error)) + f" | {show(gap.mean(), np.sqrt((error**2).sum()) / 4)} |")
        for name, k in rows[3:]:
            print(f"| of it: {name} | " + " | ".join(show(v, e) for v, e in zip(values[:, k], errors[:, k])) + f" | {show(values[:, k].mean(), np.sqrt((errors[:, k] ** 2).sum()) / 4)} |")
        if which == 0:
            chance = lambda x: np.array([1 - x["told_fold_2"].mean(), 1 - x["fold"].mean()])
            print("| somebody stays in, believed and true | " + " | ".join("{:.2f}, {:.2f}".format(*chance(all_moves[t][0])) for t in TABLES) + " | |")
            print("| our chips when somebody does, believed and true | " + " | ".join("{:+.0f}, {:+.0f}".format(*when_called(all_moves[t][0])) for t in TABLES) + " | |")
            high = [t for t, v, e in zip(TABLES, gap, error) if v > ERRORS * e]
            print(f"\nThe belief is too high at: {', '.join(high) or 'none'}")
            found = culprit(gaps)
            print(f"The culprit: {'none' if found is None else PARTS[found]}")
        print("\n| believed | " + " | ".join(TABLES) + " |\n" + "| --- " * (len(TABLES) + 1) + "|")
        for b, name in enumerate(BIN_NAMES):
            cells = []
            for t in TABLES:
                x = all_moves[t][which]
                x = {k: v[np.digitize(x["gain"], BINS) == b] for k, v in x.items()}
                if len(np.unique(x["session"])) < 10:
                    cells.append(f"{len(x['bb'])}: too few")
                    continue
                v, e = jackknife(x, lambda x: np.array([x["gain"].mean(), x["gain_2"].mean(), x["bb"].mean()]))
                cells.append(f"{len(x['bb'])}: {v[0]:.1f}, anew {v[1]:.1f}, won {v[2]:+.1f} ± {e[2]:.1f}")
            print(f"| {name} | " + " | ".join(cells) + " |")
        print()


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    {"same": lambda *x: print(f"{same(*x)} moves, all the same"), "others": show_others, "huge": show_huge}[what](*rest)
