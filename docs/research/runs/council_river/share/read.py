"""python3 -I share_read.py KIND UNDER_FOLDER... -- SHARE_FOLDER...: the smaller share of "any hand" against C under the council, by session, bb/100. --spread: errors only."""
import glob, gzip, json, math, sys
args = [a for a in sys.argv[1:] if a != "--spread"]; quiet = "--spread" in sys.argv
kind, i = args[0], args.index("--")
def rows(folders):
    out = {}
    for d in folders:
        for p in sorted(glob.glob(f"{d}/{kind}*.jsonl.gz")):
            for line in gzip.open(p, "rt"):
                if line.strip():
                    r = json.loads(line)
                    if r["number"] in out:   # another machine played it too: rounding may differ by some chips, the first row counts
                        old = out[r["number"]]; assert [x["deal"] for x in old["rivers"]] == [x["deal"] for x in r["rivers"]], (p, r["number"])
                        assert old["ways"] != r["ways"] or max([abs(u - v) for x, y in zip(old["rivers"], r["rivers"]) for u, v in zip(x["values"], y["values"])] or [0]) < 50, (p, r["number"])
                        continue
                    out[r["number"]] = r
    return out
first, share = rows(args[1:i]), rows(args[i + 1:])
def per(r, way, than):
    a, b = r["ways"].index(way), r["ways"].index(than)
    return sum(x["values"][a] - x["values"][b] for x in r["rivers"]) / r["hands"]   # chips of a big blind of 100, so bb/100
def show(name, xs):
    n = len(xs)
    if n < 2: return print(f"{name}: {n} sessions")
    m = sum(xs) / n; e = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)
    print(f"{name}: {n} sessions, " + (f"± {e:.2f}" if quiet else f"{m:+.2f} ± {e:.2f} ({m / e if e else 0:+.1f} errors)"))
for way in ("guess", "known", "raises"):
    for rest in ("", "rest+"):
        show(f"{kind}: council+{rest}{way} less the council alone", [per(r, f"council+{rest}{way}", "council") for r in first.values()])
if share:
    both = sorted(set(first) & set(share)); far = 0
    for n in both:
        a, b = first[n], share[n]
        assert [x["deal"] for x in a["rivers"]] == [x["deal"] for x in b["rivers"]], n
        for w in ("file", "council", "guess"):
            u, v = a["ways"].index(w), b["ways"].index(w)
            far = max([far] + [abs(x["values"][u] - y["values"][v]) for x, y in zip(a["rivers"], b["rivers"])])
    print(f"{len(both)} sessions on both sides, the same three ways at most {far:.2f} chips apart")
    for rest in ("", "rest+"):
        show(f"{kind}: 5% less the council alone{', resting' if rest else ''}", [per(r, f"council+{rest}share", "council") for r in share.values()])
        show(f"{kind}: 5% less C (20%){', resting' if rest else ''}", [(per(share[n], f"council+{rest}share", "council") - per(first[n], f"council+{rest}known", "council")) for n in both])
