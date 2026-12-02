"""The speed table of A1 from results/speed.jsonl (written by speed.sh).

Each measurement is the mean of its rounds (two, in ABBA order); "x" is how many times
faster than base (a rate over base's rate, or base's time over the time), and "spread" is
the largest gap between a build's two rounds, as a share of their mean.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("results") / "speed.jsonl"
BUILDS = ("base", "lto", "ltonat")
RATES = ("it_per_s", "hands_per_second")  # larger is faster; everything else is a time


def main() -> None:
    values: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for line in PATH.read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        build, bench = d.pop("variant"), d.pop("bench")
        d.pop("round")
        for key, v in d.items():
            values[(bench, key)][build].append(float(v))
    print("| Bench | Measure | base | lto | ltonat | lto x | ltonat x | spread |")
    print("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for (bench, key), by in values.items():
        mean = {b: sum(by[b]) / len(by[b]) for b in BUILDS if by.get(b)}
        if "base" not in mean:
            continue
        rate = any(key.startswith(r) for r in RATES)
        spread = max(
            (max(v) - min(v)) / (sum(v) / len(v)) for v in by.values() if len(v) > 1 and sum(v)
        ) if any(len(v) > 1 for v in by.values()) else 0.0
        cells = [f"{mean[b]:,.1f}" if b in mean else "-" for b in BUILDS]
        speed = []
        for b in ("lto", "ltonat"):
            if b not in mean or mean[b] == 0:
                speed.append("-")
            else:
                speed.append(f"{(mean[b] / mean['base'] if rate else mean['base'] / mean[b]):.2f}")
        print(f"| {bench} | {key} | {' | '.join(cells)} | {' | '.join(speed)} | {100 * spread:.0f}% |")


if __name__ == "__main__":
    main()
