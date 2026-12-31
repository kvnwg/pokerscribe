"""Step 2 of README.md: `python3 read.py ROWS...`, folders or packs (machine-1-of-3.tar.xz) of play.sh. B with the word `draws=real` less B without, bb/100, by session. `--count`: only how many sessions there are."""
import csv
import io
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

import numpy as np

THREE = ("formula", "amateur", "learned")
LEAST = 96


def files(places):
    for place in map(Path, places):
        if place.is_dir():
            yield from ((p.name, p.read_text(encoding="utf-8")) for p in sorted(place.rglob("*.csv")))
        else:
            with tarfile.open(place) as pack:
                yield from ((Path(m.name).name, pack.extractfile(m).read().decode()) for m in pack if m.name.endswith(".csv"))


def read(places):
    """By table: the sessions, each with (priced, chips) of B over the file and of the word over B."""
    out, seen = defaultdict(list), set()
    for name, text in files(places):
        found = re.fullmatch(r"(?:weak(\d)-(\w+?)|strong-(\w+?))-(\d+)(?:-(\w+))?\.csv", name)
        assert found, f"{name}: not a block of play.sh"
        assert name not in seen, f"{name} is there twice"
        seen.add(name)
        sessions = defaultdict(dict)
        for x in csv.DictReader(io.StringIO(text)):
            arm = "plain" if x["arm"] == "plain" else "real" if x["arm"].endswith("&draws=real") else "B"
            assert arm not in sessions[x["session"]], f"{name}: session {x['session']} twice"
            sessions[x["session"]][arm] = [float(x[k]) * 100 / int(x["hands"]) for k in ("priced", "played")]
        weak, kind, strong = found[1], found[2], found[3]
        for number, s in sessions.items():
            p, b, r = (np.array(s[k]) for k in ("plain", "B", "real"))
            out[(weak, kind) if weak else ("0", strong)].append((b[0], b[1] - p[1], *(r - b)))
    return {k: np.array(v) for k, v in out.items()}


def mean(tables):
    """The plain mean of the tables, and its error from the sessions of each."""
    return np.mean([t.mean() for t in tables]), sum(t.var(ddof=1) / len(t) for t in tables) ** 0.5 / len(tables)


def verdict(three, folk, strong, others):
    (m, e), won = three, []
    won.append(("the three: +3.0 and 2.5 errors", m >= 3 and m >= 2.5 * e))
    won.append(("the folk: not one error behind", folk[0] >= -folk[1]))
    won.append(("five strong: not one error behind", strong[0] >= -strong[1]))
    won.append(("nowhere else 2.5 errors behind", all(m > -2.5 * e for m, e in others)))
    return won


def main(args):
    rows = read([a for a in args if a != "--count"])
    name = lambda k: f"{k[1]}, five strong" if k[0] == "0" else f"{k[1]}, {k[0]} weak"
    keys = sorted(rows, key=lambda k: (-int(k[0]), k[1]))
    print("; ".join(f"{name(k)}: {len(rows[k])}" for k in keys) + " sessions")
    few = [t for t in THREE if len(rows.get(("5", t), ())) < LEAST]
    if "--count" in args or few:
        print(f"No figure: {', '.join(few)} below {LEAST} sessions" if few else "Enough to read")
        return
    say = lambda x: f"{x[0]:+7.2f} ± {x[1]:.2f}"
    print(f"\n{'bb/100':34}{'the word, priced':>20}{'in chips':>20}{'B over the file':>20}")

    def line(label, ks):
        ks = [k for k in ks if k in rows and len(rows[k]) > 1]
        if ks:
            print(f"{label:34}" + "".join(f"{say(mean([rows[k][:, i] for k in ks])):>20}" for i in (2, 3, 0)))
            return mean([rows[k][:, 2] for k in ks])
        return (np.nan, np.nan)

    three = line("the three, five weak", [("5", t) for t in THREE])
    line("without formula: four kinds", [("5", t) for t in ("amateur", "learned", "gut", "folk")])      # shown, and decides nothing (README.md, "formula stands apart")
    strong = line("five strong, both", [k for k in keys if k[0] == "0"])
    line("two and three weak, all kinds", [k for k in keys if k[0] in "23"])
    for k in keys:
        line(name(k), [k])
    mixed = [[k for k in keys if k[0] == w] for w in "23"]
    others = [mean([rows[k][:, 2] for k in ks if len(rows[k]) > 1]) for ks in [[("5", "gut")], *mixed] if all(k in rows for k in ks) and ks]
    print()
    won = verdict(three, mean([rows["5", "folk"][:, 2]]) if ("5", "folk") in rows else (np.nan, np.nan), strong, others)
    for rule, holds in won:
        print(f"{'yes' if holds else 'NO '}  {rule}")
    print("WORTH TAKING" if all(h for _, h in won) else "not worth taking by the rules")


if __name__ == "__main__":
    main(sys.argv[1:])
