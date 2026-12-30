"""Reads the one-blind question's rows by the rules of README.md, "How it is read", and those of the second step by "The second step".

    python3 read.py rows/*.tar.xz                 (or folders with the .jsonl files)
    python3 read.py --second rows2/*.tar.xz       the whole bot with its thinking
    python3 read.py --short rows2/short-*.tar.xz  its short form: the outside bot and five of ours alone

Everything is in bb/100: what our bot (the council; in the rows "with its head" the whole bot; beside it the plain file) wins more with the word than without it,
plus or minus one standard error over the tables.
"""
import json
import math
import os
import re
import sys
import tarfile

FLOOR = 5.0      # what it has to win at the outside bot
SHARP = 1.0      # the second step: every line's error has to be under this, or it is played on
MOST = 1.0       # what it may lose elsewhere, and what somebody may win by folding on purpose


def lines(places):
    for place in places:
        if os.path.isdir(place):
            for name in sorted(os.listdir(place)):
                if name.endswith((".jsonl", ".rows")):
                    with open(os.path.join(place, name)) as f:
                        yield name, f.read()
        else:
            with tarfile.open(place) as tar:
                for x in tar.getmembers():
                    if x.name.endswith((".jsonl", ".rows")):
                        yield os.path.basename(x.name), tar.extractfile(x).read().decode()


def gather(places):
    """By table: {number: [the bot, its plain file]}. For the evenings played against somebody who folds on purpose: {number: [plain file]}."""
    out = {}
    for name, text in lines(places):
        kind = re.sub(r"-\d+\.(jsonl|rows)$", "", name)
        rows = out.setdefault(kind, {})
        if kind.startswith("bait"):
            if name.endswith(".rows"):
                for line in text.splitlines():
                    number, (ask, bare) = json.loads(line)
                    rows[number] = [ask - bare]
            continue
        for line in text.splitlines():
            row = json.loads(line)
            # Chips by the calmest way there is, 100 to the blind.
            got = [arm["ways"][2] / row["hands"] for arm in row["arms"]]
            # Two machines may have played the same table: then to the same figure.
            assert rows.setdefault(row["number"], got) == got, (name, row["number"])
    return {kind: rows for kind, rows in out.items() if rows}


def mean(values):
    n = len(values)
    m = sum(values) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in values) / (n - 1) / n) if n > 1 else float("inf")


def second(places, short=False):
    """The second step: the whole bot with the word against the whole bot without it."""
    rows = gather(places)
    kinds = [("head-bot", "five of the outside bot"), ("head-ours", "five of ours, mended"),
             ("head-bait-3-0.3-himself", "one folds on purpose, then as always"), ("head-bait-3-0.3-least", "one folds on purpose, then least raise")]
    kinds = kinds[:2] if short else kinds
    sharp = {"head-bot": 1.5, "head-ours": 0.7} if short else {}
    print(f"{'':40}{'whole bot':>18}{'plain file':>18}{'tables':>8}")
    wrong, open_ = [], []
    for kind, name in kinds:
        got = list(rows.get(kind, {}).values())
        if len(got) < 2:
            open_.append(f"no rows: {name}")
            continue
        (x, se), file = mean([v[0] for v in got]), mean([v[1] for v in got])
        print(f"{name:40}{x:+10.2f} ± {se:.2f}{file[0]:+11.2f} ± {file[1]:.2f}{len(got):8}")
        if se > sharp.get(kind, SHARP):
            open_.append(f"too few tables: {name}, ± {se:.2f}")
        if kind == "head-bot" and (x < FLOOR or x < 2.5 * se):
            wrong.append(f"wins {FLOOR:.0f} at the outside bot, clearly above 0: {x:+.2f} ± {se:.2f}")
        if kind != "head-bot" and x < -MOST:
            wrong.append(f"loses at most {MOST:.0f}, {name}: {x:+.2f} ± {se:.2f}")
    print("\n" + ("OPEN" if open_ else "NO" if wrong else "YES"))
    for x in open_ + wrong:
        print("  " + x)
    print("What it wins at players with a book is a line of its own, never strength.")


def main(places):
    rows = gather(places)
    of = {}
    names = [("bot", "five of the outside bot"), ("small", "five of small"), ("second", "five of second"), ("big", "five of big-tree, plain"), ("ours", "five of ours, mended"), ("folk", "the folk"),
             ("formula", "formula"), ("learned", "learned"), ("amateur", "amateur"), ("mixed", "two weak ones, three strangers"),
             ("head-bot", "with its head, five of the outside bot"), ("head-ours", "with its head, five of ours")]
    print(f"{'':40}{'council':>18}{'plain file':>18}{'tables':>8}")
    for key, name in names:
        got = [v for kind, r in rows.items() if kind == key or key == "mixed" and kind.startswith("mixed-") for v in r.values()]
        if len(got) < 2:
            print(f"{name:40}{'no rows' if not got else 'one table':>18}")
            continue
        of[key], file = mean([v[0] for v in got]), mean([v[1] for v in got])
        print(f"{name:40}{of[key][0]:+10.2f} ± {of[key][1]:.2f}{file[0]:+11.2f} ± {file[1]:.2f}{len(got):8}")
    for kind in sorted(k for k in rows if k.startswith("bait")):
        of[kind] = mean([v[0] for v in rows[kind].values()])
        print(f"{'folds on purpose, ' + kind[5:]:40}{'':18}{of[kind][0]:+11.2f} ± {of[kind][1]:.2f}{len(rows[kind]):8}")
    wrong, open_ = [], []

    def rule(text, keys, bad):
        for key in keys:
            if key not in of:
                open_.append(f"{text}: no rows of {key}")
            elif bad(*of[key]):
                wrong.append(f"{text}: {key} {of[key][0]:+.2f} ± {of[key][1]:.2f}")

    rule(f"wins {FLOOR:.0f} at the outside bot, clearly above 0", ["bot"], lambda x, se: x < FLOOR or x < 2.5 * se)
    rule(f"loses at most {MOST:.0f} at the folk and among five of ours", ["folk", "ours"], lambda x, se: x < -MOST)
    rule(f"doesn't clearly win less than {FLOOR:.0f} there with its head", ["head-bot"], lambda x, se: x < FLOOR - 2 * se)
    rule(f"doesn't clearly lose more than {MOST:.0f} among five of ours with its head", ["head-ours"], lambda x, se: x < -MOST - 2 * se)
    rule("loses nothing clearly at the other files", ["small", "second", "big"], lambda x, se: x < -2 * se)
    rule(f"doesn't clearly lose more than {MOST:.0f} at the other weak ones", ["formula", "learned", "amateur", "mixed"], lambda x, se: x < -MOST - 2 * se)
    rule(f"somebody who folds on purpose wins at most {MOST:.0f} more", sorted(k for k in of if k.startswith("bait")) or ["bait"], lambda x, se: x < -MOST)
    print("\n" + ("NO" if wrong else "OPEN" if open_ else "YES"))
    for x in wrong + open_:
        print("  " + x)
    print("What it wins at players with a book is a line of its own, never strength.")


if __name__ == "__main__":
    if sys.argv[1:2] in (["--second"], ["--short"]):
        second(sys.argv[2:], sys.argv[1] == "--short")
    else:
        main(sys.argv[1:])
