#!/usr/bin/env python3
"""Reads the rows of "B on every street" (../README.md) by the rule written there. It refuses a row that isn't whole.
  python3 every.py outside FOLDER ...                 line 1: every against river, alone
  python3 every.py lines every|river WEAK ATTACKERS   lines 2 and 3: that bot against d. WEAK: the folder of its rows at the weak tables, ATTACKERS: the one of fcpa6 and wide-t
  python3 every.py spread TABLE FOLDER ...            how far a session's figure goes up and down, and what it costs. Prints no gain, on any number of sessions
A folder is searched to its bottom for TABLE-FIRST-COUNT.jsonl, packed (.gz) or not. A figure is bb/100, its error by sessions."""
import gzip
import json
import math
import pathlib
import re
import sys

COUNT = {"outside": 14000, "formula": 350, "amateur": 450, "learned": 120, "fcpa6": 800, "wide-t": 400}  # the sessions that count, from 0 on
HANDS = {"outside": 20, "formula": 300, "amateur": 300, "learned": 300, "fcpa6": 20, "wide-t": 10}
WEAK, ATTACKERS = ("formula", "amateur", "learned"), ("fcpa6", "wide-t")
ARMS = {"every": 0, "river": 1, "d": 2}  # in an attacker's row; since `every` is out also `river` and `d` alone, so they are counted from the end


def digits(x):
    """A row without its times: what has to come out the same on every machine."""
    if isinstance(x, dict):
        return {k: digits(v) for k, v in x.items() if k not in ("seconds", "thinking", "pricing", "each")}
    return [digits(v) for v in x] if isinstance(x, list) else x


def same(a, b):
    """Whether two machines got the same for a session, in the arms that both played."""
    k = min(len(a["arms"]), len(b["arms"]))
    return digits(a | {"arms": a["arms"][-k:]}) == digits(b | {"arms": b["arms"][-k:]})


def sessions(table, folders):
    """What is there of a table by its session numbers, each once. Two machines may have played the same one, if it came out the same."""
    seen = {}
    for folder in folders:
        for file in sorted(pathlib.Path(folder).rglob("*")):
            if not re.fullmatch(re.escape(table) + r"-\d+-\d+\.jsonl(\.gz)?", file.name):
                continue
            with (gzip.open if file.suffix == ".gz" else open)(file, "rt") as lines:
                for row in map(json.loads, lines):
                    if row["number"] in seen and not same(row, seen[row["number"]]):
                        raise SystemExit(f"{table}: session {row['number']} is there twice and not the same")
                    if row["hands"] != HANDS[table]:
                        raise SystemExit(f"{table}: a session of {row['hands']} hands, not {HANDS[table]}")
                    if any(arm["odd"] for arm in row["arms"]):
                        raise SystemExit(f"{table}: odd isn't 0")
                    seen[row["number"]] = row
    return seen


def whole(table, folders):
    seen = sessions(table, folders)
    there = sum(n in seen for n in range(COUNT[table]))
    if there < COUNT[table]:
        raise SystemExit(f"{table} isn't whole: {there} of {COUNT[table]} sessions. Nothing was read")
    return [seen[n] for n in range(COUNT[table])]


def values(table, rows, part, arm=None):
    """By session: what the first bot wins more than the second. For an attacker what he wins more from `arm` than from d."""
    def one(row):
        if table in ATTACKERS:
            arms = row["arms"]
            if len(arms) == 2 and arm == "every":
                raise SystemExit(f"{table}: session {row['number']} was played without `every`")
            return part(arms[ARMS[arm] - 3]) - part(arms[-1])
        return part(row["arms"][0])
    return [one(row) / HANDS[table] for row in rows]


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def count(arm):
    return arm["ways"][2]


def show(table, rows, held, line, arm=None):
    m, e = mean(values(table, rows, count, arm))
    print(f"{table:8} {m:+.2f} ± {e:.2f} (z {m / e:+.1f}), {len(rows) * HANDS[table]:,} hands. Asked for: {line}: {'yes' if held else 'NO'}")
    streets = [mean(values(table, rows, lambda x, s=s: x["streets"][s], arm)) for s in (1, 2, 3)]
    chips, by_chips = mean(values(table, rows, lambda x: x["chips"], arm))
    print("         flop, turn, river: " + ", ".join(f"{a:+.2f} ± {b:.2f}" for a, b in streets) + f"; chips {chips:+.1f} ± {by_chips:.1f}")
    return held


def main(what, *rest):
    if what == "spread":
        table, *folders = rest
        rows = list(sessions(table, folders).values())
        seconds = sum(a["thinking"] + a["pricing"] for r in rows for a in r["arms"]) / len(rows)
        for arm in ("river",) if table in ATTACKERS else (None,):
            _, e = mean(values(table, rows, count, arm))
            print(f"{table}{' ' + arm if arm else ''}: {len(rows)} sessions, one figure's spread {e * math.sqrt(len(rows)):.1f}, {seconds:.0f} seconds a session; error on {COUNT[table]} sessions {e * math.sqrt(len(rows) / COUNT[table]):.2f}")
        return
    if what == "outside":
        rows = whole("outside", rest)
        m, e = mean(values("outside", rows, count))
        held = show("outside", rows, m > 0 and m >= 2.5 * e, "at least 2.5 errors ahead")
    else:
        assert what == "lines" and rest[0] in ("every", "river"), __doc__
        arm, weak, attackers = rest
        tables = {t: whole(t, [weak]) for t in WEAK} | {t: whole(t, [attackers]) for t in ATTACKERS}  # all whole before one is read
        verdicts, figures = [], []
        for t in WEAK:
            m, e = mean(values(t, tables[t], count))
            figures.append((m, e))
            verdicts.append(show(t, tables[t], m > -2 * e, "not 2 errors behind"))
        m, e = sum(m for m, _ in figures) / 3, math.sqrt(sum(e * e for _, e in figures)) / 3
        verdicts.append(m > -2 * e)
        print(f"the mean {m:+.2f} ± {e:.2f} (z {m / e:+.1f}). Asked for: not 2 errors behind: {'yes' if verdicts[-1] else 'NO'}")
        for t in ATTACKERS:
            m, e = mean(values(t, tables[t], count, arm))
            verdicts.append(show(t, tables[t], m < 2 * e, "he wins no more by 2 errors", arm))
        held = all(verdicts)
    print("YES" if held else "NO")


if __name__ == "__main__":
    main(*sys.argv[1:])
