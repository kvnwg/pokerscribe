"""Is the exam's printed error the real one? (../REVIEW.md)::

    python3 docs/research/runs/exam/trial/review/replay.py LAB strong,formula,amateur,learned

LAB holds small lab files made as in ``engine/crates/exam/README.md``, "On a free container" (one.bps, two.bps, k10/)
and one-again.bps, a copy of one.bps. Each table is played on 30 tuning seeds, 1,316,671 to 1,316,700, 100 sessions
each. The spread of the 30 readings of two minus one must match the error that ``read.py`` prints, and
one-again minus one must be exactly 0. $0, tuning seeds only."""
import itertools
import json
import math
import os
import statistics as st
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
sys.path.insert(0, REPO)
from tools.exam import read as R  # noqa: E402

EXAM = os.path.join(REPO, "engine", "target", "release", "exam")
SEEDS, SESSIONS = range(1316671, 1316701), 100
NAMES = ["two", "one", "again"]


def main() -> None:
    lab = os.path.abspath(sys.argv[1])
    arms = [f"blueprint:{lab}/{f}.bps?tables={lab}/k10&read=never-all-in+near-all-in&map=1" for f in ("two", "one", "one-again")]
    means = {}
    print("| Table | Spread over the seeds | Printed error | Ratio | A session's spread | The copy minus itself |\n| --- | --- | --- | --- | --- | --- |")
    for stream, t in enumerate(("strong", "formula", "amateur", "learned")):
        if t not in sys.argv[2].split(","):
            continue
        lines = []
        for seed in SEEDS:
            cmd = [EXAM, "play", "--seed", str(seed), "--stream", str(stream), "--table", f"strong:{arms[1]}" if t == "strong" else t,
                   "--arms", ",".join(arms), "--sessions", str(SESSIONS)]
            lines.append({**json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout), "names": NAMES})
        diff, copy = ([R.minus(x, a, "one") for x in lines] for a in ("two", "again"))
        means[t] = [f.mean for f in diff]
        spread, printed = st.stdev(means[t]), math.sqrt(st.mean(f.se ** 2 for f in diff))
        same = "0" if all(f.mean == f.se == 0 for f in copy) else "**not 0**"
        print(f"| {t} | {spread:.2f} | {printed:.2f} | {spread / printed:.2f} | {printed * math.sqrt(SESSIONS):.1f} | {same} |", flush=True)
    for a, b in itertools.combinations(means, 2):
        print(f"correlation over the seeds, {a} and {b}: {st.correlation(means[a], means[b]):+.2f}")
    for t, v in means.items():
        print(f"correlation of seed s and s + 1, {t}: {st.correlation(v[::2], v[1::2]):+.2f}")


if __name__ == "__main__":
    main()
