"""X32's reading. `one NAME SEED OUT SECONDS`: one line for a pair of runs (OUT/b.rows the base file's, OUT/s.rows the searcher's).
`pool FILE [FILE ...]`: every kind of table pooled over all lines. The deal is the unit; bb/100."""
import array, json, math, sys

def rows(path):
    with open(path, "rb") as f:
        h = json.loads(f.readline()); a = array.array("d"); a.frombytes(f.read())
    k = h["fields"]; n = len(k); c = {x: i for i, x in enumerate(k)}; bb = h["config"]["big_blind"]
    assert h["agent"] == 1 and h["config"]["lineup"].count(1) == 1
    out = {}
    for r in range(0, len(a), n):
        d = out.setdefault(int(a[r + c["deal"]]), [0.0, 0.0, 0])
        d[0] += a[r + c["main"]]; d[1] += a[r + c["aivat"]]; d[2] += 1
    return {d: (m / k_ * 100 / bb, v / k_ * 100 / bb) for d, (m, v, k_) in out.items()}

def stat(n, s, q):
    m = s / n; return m, math.sqrt(max(q / n - m * m, 0) / (n - 1))

if sys.argv[1] == "one":
    name, seed, out, sec = sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    b, s = rows(out + "/b.rows"), rows(out + "/s.rows"); assert b.keys() == s.keys()
    line = {"among": name, "seed": seed, "deals": len(b), "seconds": sec}
    for j, w in enumerate(("main", "aivat")):
        d = [s[k][j] - b[k][j] for k in b]; line[w] = [sum(d), sum(x * x for x in d)]
        line[w + " base"] = [sum(b[k][j] for k in b), sum(b[k][j] ** 2 for k in b)]
    o = json.load(open(out + "/s.line.json"))["other_seats"][0]
    line.update({k: o[k] for k in ("decisions", "searched", "fallback", "unsolved")})
    line["illegal"] = sum(r["illegal_actions"] for f in ("b", "s") for r in json.load(open(f"{out}/{f}.report.json"))["results"])
    print(json.dumps(line))
else:
    t = {}
    for p in sys.argv[2:]:
        for l in open(p):
            x = json.loads(l); e = t.setdefault(x["among"], {"n": 0, "searched": 0, "illegal": 0})
            e["n"] += x["deals"]; e["searched"] += x["searched"]; e["illegal"] += x["illegal"]
            for w in ("main", "aivat", "main base", "aivat base"):
                v = e.setdefault(w, [0, 0]); v[0] += x[w][0]; v[1] += x[w][1]
    for k, e in t.items():
        f = lambda w: "%+.1f ± %.1f" % stat(e["n"], *e[w])
        print(f"{k}: {e['n']} deals, search minus file: plain {f('main')}, aivat {f('aivat')}; the file there: {f('main base')}, aivat {f('aivat base')}; searched {e['searched']}, illegal {e['illegal']}")
