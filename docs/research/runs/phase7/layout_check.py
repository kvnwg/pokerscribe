"""The layout check read on the Mac, by the rules pre-registered in experiments.md ("Phase 7: the
leaf tables' layout and f16") and set in layout_check.json, next to this file.

    python docs/research/runs/phase7/layout_check.py NEW [GATE]

NEW holds the check run's results, downloaded from the bucket as for the gate run (README.md,
"Read the results"); GATE the gate run's (default: results/, next to this file). The check
plays the gate run's first steps again with the new table layout, on the same leaf tables,
agent and seeds, so every figure that is not a time should come out the same to the last digit.
It compares:

- `bench.json`: every field but the times (`seconds`, the `*_ms_*` fields) and the fields the
  gate run's bench didn't have (`leaf_values`, `leaf_value_bytes`, `peak_resident_bytes`);
- `pilot.json` (seed 7501) and `match-01.json` (the gate's first chunk, seed 7601): every
  field but `timing`.

Three outcomes, by the rule of the Phase 7 - 8 checks job ("the same play", `tools/slumbot/job.py`):

- **bit-identical** (exit 0): every figure the same to the last digit;
- **the same play** (exit 3): every count, string and flag the same, every other number within
  1e-9 of its size (rounding), and AIVAT's figures (any number under an `aivat` key) within
  1e-6 bb/100. The layout plays as the gate agent did, but something changed a last digit (the
  report lists where);
- **differs** (exit 1): anything else.

Exit 2: a file is missing. It reports the times next to each other (the bench's decision
times per street, the matches' hands a second) and the bench's peak memory, and writes
NEW/layout_check.md and NEW/layout_check.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NEW_FIELDS = {"leaf_values", "leaf_value_bytes", "peak_resident_bytes"}
STREETS = ["flop", "turn", "river"]
FLOAT_TOLERANCE = 1e-9
AIVAT_TOLERANCE = 1e-6


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def is_time(key):
    return key == "seconds" or "_ms_" in key or key == "timing"


def within_rounding(old, new, path):
    """Whether two different numbers may still be the same play: floats (not counts) within
    FLOAT_TOLERANCE of their size, or within AIVAT_TOLERANCE under an `aivat` key."""
    if isinstance(old, bool) or isinstance(new, bool):
        return False
    if not (isinstance(old, float) or isinstance(new, float)):
        return False
    if not (isinstance(old, (int, float)) and isinstance(new, (int, float))):
        return False
    if ".aivat." in path + "." and abs(old - new) <= AIVAT_TOLERANCE:
        return True
    return abs(old - new) <= FLOAT_TOLERANCE * max(1.0, abs(old), abs(new))


def differences(old, new, path=""):
    """Where `new` differs from `old`, leaving out the times and the new bench fields: a list
    of (where, within rounding)."""
    out = []
    if isinstance(old, dict) and isinstance(new, dict):
        for k in sorted(set(old) | set(new)):
            if is_time(k) or (k not in old and k in NEW_FIELDS):
                continue
            p = f"{path}.{k}"
            if k not in old or k not in new:
                out.append((f"{p}: only in {'the check' if k in new else 'the gate run'}", False))
            else:
                out += differences(old[k], new[k], p)
    elif isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            out.append((f"{path}: {len(old)} entries, now {len(new)}", False))
        for i, (a, b) in enumerate(zip(old, new)):
            out += differences(a, b, f"{path}[{i}]")
    elif old != new or type(old) is not type(new):
        out.append((f"{path}: {old!r}, now {new!r}", within_rounding(old, new, path)))
    return out


def ratio(old, new):
    return old / new if old and new else None


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__)
        return 2
    new_dir = argv[1]
    gate_dir = argv[2] if len(argv) == 3 else os.path.join(HERE, "results")
    files = ["bench.json", "pilot.json", "match-01.json"]
    missing = [
        os.path.join(d, f)
        for d in (gate_dir, new_dir)
        for f in files
        if not os.path.exists(os.path.join(d, f))
    ]
    if missing:
        print("missing: " + ", ".join(missing))
        return 2
    report = {"files": {}, "rounding": {}, "times": {}}
    for f in files:
        diffs = differences(load(os.path.join(gate_dir, f)), load(os.path.join(new_dir, f)))
        report["files"][f] = [d for d, ok in diffs if not ok]
        report["rounding"][f] = [d for d, ok in diffs if ok]
    old, new = load(os.path.join(gate_dir, "bench.json")), load(os.path.join(new_dir, "bench.json"))
    for s in STREETS:
        report["times"][s] = {
            k: {"gate": old[s][k], "check": new[s][k], "faster": ratio(old[s][k], new[s][k])}
            for k in ("decision_ms_p50", "decision_ms_p95", "decision_ms_max")
        }
    report["times"]["bench_seconds"] = {
        "gate": old["seconds"], "check": new["seconds"], "faster": ratio(old["seconds"], new["seconds"])
    }
    for f in ("pilot.json", "match-01.json"):
        a = load(os.path.join(gate_dir, f))["timing"]["hands_per_second"]
        b = load(os.path.join(new_dir, f))["timing"]["hands_per_second"]
        report["times"][f + " hands_per_second"] = {"gate": a, "check": b, "faster": ratio(b, a)}
    report["bench_peak_resident_bytes"] = new.get("peak_resident_bytes")
    report["leaf_values"] = new.get("leaf_values")
    report["same"] = not any(report["files"].values())
    report["bit_identical"] = report["same"] and not any(report["rounding"].values())
    report["outcome"] = (
        "bit-identical" if report["bit_identical"] else "same play" if report["same"] else "differs"
    )

    lines = ["# The layout check", ""]
    lines.append(
        {
            "bit-identical": "**Bit-identical**: every figure but the times is the gate run's, to "
            "the last digit.",
            "same play": "**The same play, not bit-identical**: every count is the gate run's and "
            "every other figure within rounding (AIVAT within 1e-6 bb/100), but some last digits "
            "changed (below).",
            "differs": "**Something differs from the gate run** (below): the new layout is not "
            "the old one.",
        }[report["outcome"]]
    )
    lines.append("")
    for f in files:
        diffs, rounding = report["files"][f], report["rounding"][f]
        lines.append(
            f"- `{f}`: "
            + ("the same" if not diffs else f"{len(diffs)} differences")
            + (f", {len(rounding)} within rounding" if rounding else "")
        )
        lines += [f"  - {d}" for d in diffs[:20]]
        lines += [f"  - within rounding: {d}" for d in rounding[:20]]
    lines += ["", "| Time | Gate run | Check | Times faster |", "| --- | ---: | ---: | ---: |"]
    for k, v in report["times"].items():
        if k in STREETS:
            for m, t in v.items():
                lines.append(f"| {k} {m} | {t['gate']:.1f} | {t['check']:.1f} | {t['faster'] or 0:.2f} |")
        else:
            lines.append(f"| {k} | {v['gate']:.2f} | {v['check']:.2f} | {v['faster'] or 0:.2f} |")
    peak = report["bench_peak_resident_bytes"]
    lines += ["", f"The bench's peak memory: {peak / 1e9:.2f} GB." if peak else "No peak memory in bench.json."]
    with open(os.path.join(new_dir, "layout_check.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(new_dir, "layout_check.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, sort_keys=True)
    print("\n".join(lines))
    return {"bit-identical": 0, "same play": 3, "differs": 1}[report["outcome"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
