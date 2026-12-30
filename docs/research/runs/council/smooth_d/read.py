"""Step 3 of README.md: `python3 read.py ROWS...`, folders or packs (machine-1-of-16.tar.xz) of play.sh. B with the doubles of the smooth crowd less B with those of the rows, bb/100, by session.
`--count`: only how many sessions there are. `--practice`: the practice evening, which says how many sessions the counted one needs and passes nothing. Needs numpy."""
import csv
import io
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

import numpy as np

WEAK = ("formula", "amateur", "learned", "folk", "gut")
STRONG = ("small", "second")
LEAST = 900        # sessions of each weak kind, or nothing is read
WORST_WEAK, WORST_STRONG, OPEN = -2.0, -0.5, 1.1


def files(places):
    for place in map(Path, places):
        if place.is_dir():
            yield from ((p.name, p.read_text(encoding="utf-8")) for p in sorted(place.rglob("*.csv")))
        else:
            with tarfile.open(place) as pack:
                yield from ((Path(m.name).name, pack.extractfile(m).read().decode()) for m in pack if m.name.endswith(".csv"))


def read(places):
    """By table: the sessions, each with the difference priced and in chips, B over the file, and the share of hands that were open with the new doubles and with the old."""
    out, seen = defaultdict(list), set()
    for name, text in files(places):
        found = re.fullmatch(r"(weak|strong)-(\w+?)-(\d+)\.csv", name)
        assert found, f"{name}: not a block of play.sh"
        assert name not in seen, f"{name} is there twice"
        seen.add(name)
        sessions = defaultdict(dict)
        for x in csv.DictReader(io.StringIO(text)):
            arm = "plain" if x["arm"] == "plain" else "new" if "&doubles=" in x["arm"] else "old"
            assert arm not in sessions[x["session"]], f"{name}: session {x['session']} twice"
            sessions[x["session"]][arm] = [float(x[k]) * 100 / int(x["hands"]) for k in ("priced", "played", "open")]
        for s in sessions.values():
            old, new = np.array(s["old"]), np.array(s["new"])
            out[found[1], found[2]].append((*(new - old)[:2], old[0], new[2], old[2]))
    return {k: np.array(v) for k, v in out.items()}


def mean(tables, column):
    """The plain mean of the tables, and its error from the sessions of each."""
    return np.mean([t[:, column].mean() for t in tables]), sum(t[:, column].var(ddof=1) / len(t) for t in tables) ** 0.5 / len(tables)


def verdict(weak, kinds, strong, opened):
    """The four rules of the page. `opened`: how often the council was open against strangers, with the new doubles over with the old."""
    return [
        (f"weak tables: {weak[0]:+.2f} less 2.5 errors above {WORST_WEAK}", weak[0] - 2.5 * weak[1] > WORST_WEAK),
        ("no weak kind behind by more than 2.5 errors", all(m >= -2.5 * e for m, e in kinds)),
        (f"strangers: {strong[0]:+.2f} less 2.5 errors above {WORST_STRONG}", strong[0] - 2.5 * strong[1] > WORST_STRONG),
        (f"open against strangers {opened:.2f} times as often, {OPEN} at most", opened <= OPEN),
    ]


def main(args):
    rows = read([a for a in args if not a.startswith("--")])
    practice = "--practice" in args
    print("; ".join(f"{k[1]}: {len(rows[k])}" for k in sorted(rows, key=lambda k: (k[0] != "weak", k[1]))) + " sessions")
    few = [k for k in WEAK if len(rows.get(("weak", k), ())) < (2 if practice else LEAST)] + [k for k in STRONG if len(rows.get(("strong", k), ())) < 2]
    if "--count" in args or few:
        print(f"No figure: too few sessions of {', '.join(few)}" if few else "Enough to read")
        return
    say = lambda x: f"{x[0]:+7.2f} ± {x[1]:.2f}"
    print(f"\n{'bb/100':22}{'new less old, priced':>22}{'in chips':>18}{'old over the file':>20}{'open, new and old, %':>24}")

    def line(label, tables):
        print(f"{label:22}{say(mean(tables, 0)):>22}{say(mean(tables, 1)):>18}{say(mean(tables, 2)):>20}{mean(tables, 3)[0]:16.2f}{mean(tables, 4)[0]:8.2f}")
        return mean(tables, 0)

    of = lambda side, names: [rows[side, k] for k in names]
    kinds = [line(k, of("weak", [k])) for k in WEAK]
    weak = line("the five weak kinds", of("weak", WEAK))
    [line(f"five strong, {k}", of("strong", [k])) for k in STRONG]
    strong = line("strangers, both", of("strong", STRONG))
    if practice:
        for what, tables, bar in (("weak tables", of("weak", WEAK), -WORST_WEAK), ("strangers", of("strong", STRONG), -WORST_STRONG)):
            each = (sum(t[:, 0].var(ddof=1) for t in tables) / len(tables)) ** 0.5
            need = (3.8 * each / bar) ** 2      # 2.5 errors, and 1.3 more: passed nine times in ten if both are as good
            print(f"{what}: a session differs by {each:.1f} bb/100; for nine chances in ten if nothing is lost it takes {need:.0f} sessions, {need / len(tables):.0f} a table")
        return
    print()
    won = verdict(weak, kinds, strong, mean(of("strong", STRONG), 3)[0] / mean(of("strong", STRONG), 4)[0])
    for rule, holds in won:
        print(f"{'yes' if holds else 'NO '}  {rule}")
    print("THE SMOOTH D MAY GO ALONG IN THE NEXT WHOLE BOT" if all(h for _, h in won) else "the smooth D stays at home")


if __name__ == "__main__":
    main(sys.argv[1:])
