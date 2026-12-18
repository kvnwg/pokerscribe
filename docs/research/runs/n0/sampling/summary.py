"""The development runs of this folder at matching checkpoints (last iterate / linear average,
3-player Leduc, fractions of L = 2^27 decisions), with the references: plain D1 on 1,304,501 and
the uncorrected 3% exploration on 1,304,509 (fix/, its continuation from L), and plain D1 in the
diagnosis (to L) and in Addendum 6's gate (to 4L).

    python summary.py
"""
import glob, json, os, re

here = os.path.dirname(os.path.abspath(__file__))
L = 2 ** 27
AT = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0]


def from_metrics(path):
    pts = {}
    for line in open(path):
        r = json.loads(line)
        if r["kind"] == "checkpoint" and r["k"] > 0:
            pts[round(r["t"] / L * 16)] = (r["exploitability"], r["avg_linear"])
    return pts


def from_log(paths):
    pts = {}
    for p in paths:
        for line in open(p):
            m = re.search(r"checkpoint (\d+) t ([\d,]+) exploitability ([\d.]+) .*linear average ([\d.]+)", line)
            if m:
                pts[round(int(m.group(2).replace(",", "")) / L * 16)] = (float(m.group(3)), float(m.group(4)))
    return pts


runs = {"D1 1,304,501 (fix/)": from_log([os.path.join(here, "../fix/logs/dev_l3_D1_1304501.log")]),
        "E1 1,304,509, 3% uncorrected (fix/)": from_log([os.path.join(here, "../fix/logs/dev_l3_E1_1304509.log"),
                                                          os.path.join(here, "../fix/logs/dev_l3_E1c_1304509.log")])}
for d in sorted(glob.glob(os.path.join(here, "../results/diagnosis/leduc3/D1-*"))
               + glob.glob(os.path.join(here, "../results/gate_avg/leduc3/D1-*"))):
    name, seed = os.path.basename(d).split("-")
    runs[f"D1 {int(seed):,} ({os.path.basename(os.path.dirname(os.path.dirname(d)))})"] = from_metrics(
        os.path.join(d, "metrics.jsonl"))
for d in sorted(glob.glob(os.path.join(here, "runs/leduc3/*"))):
    m = os.path.join(d, "metrics.jsonl")
    if os.path.isdir(d) and os.path.exists(m):
        name, seed = os.path.basename(d).split("-")
        runs[f"{name} {int(seed):,}"] = from_metrics(m)
print("| Run | " + " | ".join(f"{a:g}L" for a in AT) + " | Furthest checkpoint |")
print("| --- |" + " ---: |" * (len(AT) + 1))
for name, pts in runs.items():
    cells = []
    for a in AT:
        p = pts.get(round(a * 16))
        cells.append("" if p is None else f"{p[0]:.3f} / {p[1]:.3f}")
    k = max(pts) if pts else None
    last = "" if k is None else f"{k / 16:g}L: {pts[k][0]:.3f} / {pts[k][1]:.3f}"
    print(f"| {name} | " + " | ".join(cells) + f" | {last} |")
