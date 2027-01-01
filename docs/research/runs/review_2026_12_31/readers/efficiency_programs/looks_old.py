# Replays the win questions of the exams of C (rows/c) and of the whole new bot FOUR (rows/four, the exam's own program for the three pieces) at 25, 50, 75 and 100% of each table's sessions.
import sys, os, json, math, glob
sys.dont_write_bytecode = True
KIT = "docs/research/runs/exam/thinker/kit"
sys.path.insert(0, KIT)
os.environ["EXAM"] = "FOUR"
BARS = (5.35, 3.70, 2.96, 2.53); FR = (.25, .5, .75, 1.0)
ROOT = "/tmp/exam-rows/"
def rows_of(d):
    out = {}
    for f in glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                if "arms" in r: r.pop("each", None); out[r["number"]] = r
    return out
def cells(root):
    got = {}
    for d in sorted(glob.glob(root + "*.from-*")):
        n = os.path.basename(d).split(".from-")[0]
        if n == "attackers": continue
        got.setdefault(n, {}).update(rows_of(d))
    return got
def fig(x):
    n = len(x); m = sum(x) / n; return m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n)
def avg(fs): return sum(f[0] for f in fs) / len(fs), math.sqrt(sum(f[1] ** 2 for f in fs)) / len(fs)
def show(title, hrs, zs):
    stop = next((i for i, (m, s) in enumerate(zs) if m / s >= BARS[i]), None)
    fut = next((i for i in (1, 2) if zs[i][0] < 0), None)
    end = stop if stop is not None else fut
    if stop is not None and fut is not None: end = min(stop, fut)
    word = "never" if end is None else ("wins" if end == stop else "hopeless") + f" at look {end + 1}"
    print(f"{title}: core h {hrs:.1f}; " + "; ".join(f"{int(100 * f)}%: {m:+.2f} ± {s:.2f} (z {m / s:+.1f})" for f, (m, s) in zip(FR, zs)) + f" -> {word}, saves {hrs * (1 - FR[end]) if end is not None else 0:.1f}")
which = sys.argv[1]
if which == "c":
    got = cells(ROOT + "c/")
    print({k: (len(v), len(next(iter(v.values()))["arms"])) for k, v in got.items()})
    for kind, tables, w in (("strong files, the two tables whose rows are here", ("copies", "bot"), 2), ("weak tables", ("formula", "amateur", "learned"), 1)):
        for t in (1, 2):
            zs, hrs = [], sum(r["seconds"] for x in tables for r in got[f"{x}-{t}"].values()) / 3600
            for f in FR:
                fs = []
                for x in tables:
                    rs = got[f"{x}-{t}"]; ks = sorted(rs)[:max(2, round(f * len(rs)))]
                    fs.append(fig([(rs[k]["arms"][1]["ways"][w] - rs[k]["arms"][0]["ways"][w]) / rs[k]["hands"] for k in ks]))
                zs.append(avg(fs))
            show(f"C, {kind}, test {t}", hrs, zs)
else:
    import kit as K, new_file as N
    cfg = K.settings(os.path.join(KIT, "settings-FOUR.json"))
    parts = K.parts(cfg, K.small())
    got = cells(ROOT + "four/")
    alone, both = N.rented(cfg)
    lead_of = N.leads(cfg, both)
    print("parts", {k: (v["kind"], len(got.get(k, {}))) for k, v in parts.items()})
    sec = lambda n: sum(r["seconds"] for r in got.get(n, {}).values()) / 3600
    figs = {}
    for f in FR:
        cut = {n: ([], {k: rs[k] for k in sorted(rs)[:max(2, round(f * len(rs)))]}) for n, rs in got.items()}
        figs[f] = N.pieces(cfg, cut, parts, (cfg, {}, {}), lead_of)
    for q in ("strong", "weak"):
        for t in (1, 2):
            hrs = sum(sec(f"{x}-{t}") + sec(f"best-{x}-{t}") for x in cfg[q])
            zs = []
            for f in FR:
                a = K.average([figs[f][f"whole {x}-{t}"] for x in cfg[q]]); zs.append((a.mean, a.se))
            show(f"FOUR, {q}, test {t}", hrs, zs)
