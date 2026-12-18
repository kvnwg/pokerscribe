"""Summarizes the development runs of this folder: each checkpoint's last iterate, linear
average and the sampling statistics of the window before it.

    python watch.py [GAME]
"""
import glob, json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
game = sys.argv[1] if len(sys.argv) > 1 else "leduc3"
for d in sorted(glob.glob(os.path.join(here, "runs", game, "*"))):
    rows = [json.loads(l) for l in open(os.path.join(d, "metrics.jsonl")) if l.strip()]
    m = json.load(open(os.path.join(d, "manifest.json")))
    A = m["anchor"]
    print(os.path.basename(d))
    win = {}
    for r in rows:
        if r["kind"] == "window":
            win = r
            continue
        if r["k"] == 0:
            continue
        s = {k[2:]: round(v, 3) for k, v in win.items() if k.startswith("s_")}
        print("  %5.3fL last %.4f avg %s H %.3f tau %.4f %s cpu %.2f" % (
            r["t"] / A, r["exploitability"], "%.4f" % r["avg_linear"] if r["avg_linear"] else "-",
            r["entropy_info_sets"], win.get("alpha", 0) * win.get("adv_std", 0) * (26 if game == "leduc3" else 1),
            s, r["cpu_s"] / 3600))
