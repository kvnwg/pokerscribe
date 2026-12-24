"""The rule in README.md, applied to the lab's readings (readings.csv)::

    python3 docs/research/runs/exam/br6_length/length.py

readings.csv: file, millions of iterations, seed, and what BR6 wins from the file and from the file without its rare moves,
each with its error, and the seconds. Standard library only."""
import csv
import math
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
# `cut` minus R+ in the two exams that BR6 has read with 600M iterations and 6M hands (exam/trial/, exam/first/ RESULTS.md).
READ, ERROR = (5.93, 5.55), 0.67
SMALL = 33          # millions of iterations: as much for the lab's files as 600M for R+
LIMIT, AIM = 5.0, 0.01
LENGTHS, HANDS = (600, 900, 1200, 1800, 2400, 3600, 7000), (6, 24, 60)
# On the rented machine: 600M took 195 seconds in the trial (175 to 202). The lab valued 4M hands in 6 seconds on 4 cores; with
# files of this size a hand costs more, so 1.5M a second on 64 is a careful guess. Four files read by BR6 with this length. $1.52 an hour.
SECONDS_A_MILLION, HANDS_A_SECOND, FILES, DOLLARS = 195 / 600, 1.5, 4, 1.52


def below(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def readings() -> dict:
    """The hole by file and length: a list of (hole, its error), one a seed."""
    out = defaultdict(list)
    with open(os.path.join(HERE, "readings.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["file"], int(r["millions"])].append((float(r["cut"]) - float(r["plain"]), math.hypot(float(r["cut_se"]), float(r["plain_se"]))))
    return out


def mean(xs: list) -> tuple:
    return sum(x for x, _ in xs) / len(xs), math.sqrt(sum(e * e for _, e in xs)) / len(xs)


def seeds_spread(holes: dict) -> float:
    """How much two trainings on other seeds differ beyond the error of the hands, one reading's standard deviation (0 if they don't)."""
    pairs = [(x[0], x[1]) for x in holes.values() if len(x) == 2]
    if not pairs:
        return 0.0
    more = sum((a[0] - b[0]) ** 2 / 2 - (a[1] ** 2 + b[1] ** 2) / 2 for a, b in pairs) / len(pairs)
    return math.sqrt(max(more, 0.0))


def growth(holes: dict, file: str, times: int, spread: float) -> tuple:
    """The hole after so many times the training, divided by the hole now, and its error."""
    (a, ea), (b, eb) = (mean(holes[file, SMALL * k]) for k in (1, times))
    na, nb = (len(holes[file, SMALL * k]) for k in (1, times))
    ea, eb = math.hypot(ea, spread / math.sqrt(na)), math.hypot(eb, spread / math.sqrt(nb))
    return b / a, b / a * math.hypot(ea / a, eb / b)


def main() -> None:
    holes = readings()
    files, spread = sorted({f for f, _ in holes}), seeds_spread(holes)
    print("| Small file | Training | The hole in `cut`, by seed | Together |\n| --- | --- | --- | --- |")
    for (f, m), xs in sorted(holes.items()):
        print(f"| {f} | {m}M | {', '.join(f'{x:+.1f}' for x, _ in xs)} | {mean(xs)[0]:+.2f} ± {mean(xs)[1]:.2f} |")
    print(f"\nTwo seeds differ by {spread:.2f} beyond the error of the hands.")
    measured = sorted({m // SMALL for _, m in holes if m > SMALL})
    grown = {}
    for k in measured:
        got = [(growth(holes, f, k, spread), f) for f in files if holes.get((f, SMALL * k))]
        for (g, e), f in got:
            print(f"{k} times the training, {f}: the hole is {g:.2f} ± {e:.2f} times as large.")
        grown[k] = min(got)[0]          # the smaller growth of the files counts
    base, base_error = sum(READ) / len(READ), ERROR / math.sqrt(len(READ))
    print(f"\n`cut` now: {base:.2f} ± {base_error:.2f}. The limit: {LIMIT:g}.\n\n| Iterations | Hands | `cut` would read | Its error, all four parts | It slips through | "
          "More minutes than now | More dollars |\n| --- | --- | --- | --- | --- | --- | --- |")
    best = None
    for n in LENGTHS:
        times = n / LENGTHS[0]
        if times > max([1, *grown]):
            continue                    # past the longest length measured nothing is guessed
        top = min((k for k in grown if k >= times), default=1)
        power = math.log(times) / math.log(top) if top > 1 else 0.0
        g, e = (grown[top][0] ** power, grown[top][0] ** power * power * grown[top][1] / grown[top][0]) if top > 1 else (1.0, 0.0)
        for h in HANDS:
            noise = ERROR * math.sqrt(6 / h)
            error = math.sqrt((base_error * g) ** 2 + (base * e) ** 2 + noise ** 2 + spread ** 2)
            slips = below((LIMIT - base * g) / error)
            minutes = FILES * ((n - 600) * SECONDS_A_MILLION + (h - 6) / HANDS_A_SECOND) / 60
            print(f"| {n:,}M | {h}M | {base * g:.2f} | {error:.2f} | {100 * slips:.1f}% | {minutes:.0f} | {minutes / 60 * DOLLARS:.2f} |")
            if slips < AIM and (best is None or minutes < best[0]):
                best = minutes, n, h
    print("\n" + (f"**The rule's answer: {best[1]:,}M iterations and {best[2]}M hands.**" if best else "**None of the measured lengths is enough: measure longer.**"))


if __name__ == "__main__":
    main()
