"""Question 5 against the rule: what the cheat in costume keeps at the told council. README.md here.

    python3 keeps5.py ROWS LIMPING [WORD=RISE ...]      ROWS as for costume.py; LIMPING: SUIT/STRANGER/{strong,limps}_trap-all_0.csv of `fill --who strong:...,limps:...`;
                                                        WORD: the lock's folder name after the suit, RISE: its gate's rise (0.04=0.04 and so on)

By evening, bb/100: what our council's own moves win him with his play held, less the same at our best bot untold on the same cards; and that less what his limps cost him against plain strong play.
"Best of": the way (suit and T) is picked on one half of the evenings and counted on the other, and the other way round."""
import csv, glob, os, sys
from collections import defaultdict
from statistics import mean, stdev

GATE = 2.94


def evenings(f, rise):
    """{evening: (what our council's moves win him, share of hands in which he limps for looks)}"""
    by = defaultdict(list)
    for r in csv.DictReader(open(f)):
        by[int(r["session"])].append((int(r["hand"]), float(r["sure"]), float(r["his"] or 0)))
    out = {}
    for s, rows in by.items():
        lures, n = True, 0
        for h, sure, _ in rows:
            lures = sure - GATE - rise * h < (4 if lures else 1)
            n += lures
        out[s] = sum(x for _, _, x in rows) / 3, n / len(rows)
    return out


def limp(folder, suit, beside):
    """What a hand costs him in which he limps for looks, bb/100 if he did it in every hand"""
    by = {}
    for way in ("strong", "limps"):
        for r in csv.DictReader(open(os.path.join(folder, suit, beside, f"{way}_trap-all_0.csv"))):
            by.setdefault(int(r["session"]), [0.0, 0.0])[way == "limps"] += float(r["won"]) / 3
    return [a - b for a, b in by.values()]


def show(x):
    return f"{mean(x):+.1f} ± {stdev(x) / len(x) ** .5:.1f}"


def main(at, limping, *words):
    for word, rise in (w.split("=") for w in words or ["0.04=0.04"]):
        every = []
        for beside in ("small", "bot"):
            def rows(what, rise):
                out = defaultdict(dict)
                for f in sorted(glob.glob(os.path.join(at, f"*-{what}", beside, "*", "*.csv"))):
                    if not f.endswith(".moves.csv") and os.path.getsize(f):
                        out[f.split(os.sep)[-4] + " " + os.path.basename(f)[:-4]].update(evenings(f, float(rise)))
                return out
            base = {s: x for u in rows("untold", 0.02).values() for s, (x, _) in u.items()}
            level = mean(base.values()) if base else 0.0
            ways = rows(word, rise)
            if not ways:
                continue
            price = {w: mean(limp(limping, w.split("-")[0], beside)) for w in ways}
            told = {w: {s: x - base.get(s, level) for s, (x, _) in ev.items()} for w, ev in ways.items()}
            net = {w: {s: told[w][s] - n * price[w] for s, (_, n) in ev.items()} for w, ev in ways.items()}
            texts = []
            for i, table in enumerate((told, net)):
                got = []
                for half in (0, 1):
                    best = max(table, key=lambda w: mean(x for s, x in table[w].items() if s % 2 == half))
                    got += [x for s, x in table[best].items() if s % 2 != half]
                all_ = [mean(w[s] for w in table.values() if s in w) for s in sorted(set().union(*table.values()))]
                every.append((i, all_, got))
                texts.append(f"{show(all_)}, best {show(got)}")
            print(f"{word}, beside {beside}: {len(ways)} ways, {len(all_)} evenings; untold {show(list(base.values())) if len(base) > 1 else '?'}; limps in " + "/".join(f"{mean(n for _, n in ev.values()):.0%}" for ev in ways.values())
                  + " of hands at " + "/".join(f"{x:.1f}" for x in sorted(set(price.values()))) + f"; keeps {texts[0]}; less the limps {texts[1]}")
        if len(every) == 4:
            for i, text in enumerate(("keeps", "less the limps")):
                print(f"{word}, both, {text}: " + ", best ".join(show(every[i][k] + every[i + 2][k]) for k in (1, 2)))


if __name__ == "__main__":
    main(*sys.argv[1:])
