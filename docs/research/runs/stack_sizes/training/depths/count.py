"""Stack sizes at recorded six-player tables: how deep do people play for? python3 -I count.py ZIP EVERY OFFSET > out.json
Only sums leave this program: no names, no hands. The archive is somebody else's data: read inside the zip, searched with regular expressions."""
import collections, json, math, re, sys, zipfile
NAME = re.compile(r"/handhq/(ABS|FTP|ONG|PS|PTY)-2009-07-01_2009-07-23_(\d+)NLH_OBFU/.*\.phhs$")
EDGES = [0, 15, 25, 35, 45, 55, 65, 71, 85, 95, 105, 122, 141, 175, 225, 300, 1e9]
def numbers(t): return [float(x) for x in t.strip()[1:-1].split(",") if x.strip()]
def bin_of(x): return next(i for i in range(len(EDGES)-1) if x < EDGES[i+1])
z = zipfile.ZipFile(sys.argv[1]); every, off = int(sys.argv[2]), int(sys.argv[3])
files = [n for n in sorted(z.namelist()) if (m := NAME.search(n)) and 100 <= int(m[2]) <= 1000]
out = {k: collections.Counter() for k in ("own", "first", "decision", "money", "flop")}
by_site = collections.defaultdict(collections.Counter); hands = collections.Counter()
lone = collections.Counter()   # logs: sums for a finer curve, by whole big blind up to 400
fine = {k: collections.Counter() for k in ("first", "decision", "money")}
for name in files[off::every]:
    m = NAME.search(name); text = z.read(name).decode("utf8", errors="replace")
    hands["files"] += 1
    for block in re.split(r"(?m)^\[\d+\]\s*$", text)[1:]:
        f = dict(re.findall(r"(?m)^(\w+) = (.*)$", block))
        if f.get("variant") != "'NT'": continue
        b = numbers(f["blinds_or_straddles"])
        if len(b) != 6 or any(b[2:]) or b[1] <= 0 or any(numbers(f["antes"])): hands["other tables"] += 1; continue
        s = numbers(f["starting_stacks"])
        if len(s) != 6 or any(not 0 < x < 1e6 for x in s): hands["no stacks"] += 1; continue
        big = b[1]; st = [x/big for x in s]; hands["hands"] += 1; site = m[1]; hands[site] += 1
        for x in st: out["own"][bin_of(x)] += 1; by_site[site][bin_of(x)] += 1
        inn = [True]*6; bet = [min(b[i]/big, st[i]) for i in range(6)]; put = bet[:]; acted = [False]*6; board = 0
        eff = lambda p: min(st[p], max([st[q] for q in range(6) if q != p and inn[q]] or [0]))
        for a in re.findall(r"'([^']*)'", f["actions"]):
            w = a.split()
            if w[0] == "d":
                if w[1] == "db":
                    board += 1; bet = [0]*6
                    if board == 1 and sum(inn) > 1:
                        for p in range(6):
                            if inn[p]: out["flop"][bin_of(eff(p))] += 1
                continue
            p = int(w[0][1:]) - 1
            if w[1] not in ("f", "cc", "cbr"): continue
            e = eff(p); k = min(int(round(e)), 400)
            if not acted[p]: out["first"][bin_of(e)] += 1; fine["first"][k] += 1; acted[p] = True
            out["decision"][bin_of(e)] += 1; fine["decision"][k] += 1
            before = put[p]
            if w[1] == "f": inn[p] = False
            else:
                to = max(bet) if w[1] == "cc" else float(w[2])/big
                add = min(max(to - bet[p], 0), st[p] - put[p]); bet[p] += add; put[p] += add
            paid = put[p] - before
            if paid > 0: out["money"][bin_of(e)] += paid; fine["money"][k] += paid
json.dump({"edges": EDGES[:-1], "hands": hands, **{k: [out[k][i] for i in range(len(EDGES)-1)] for k in out},
           "sites": {k: [v[i] for i in range(len(EDGES)-1)] for k, v in by_site.items()}, "fine": {k: dict(sorted(v.items())) for k, v in fine.items()}}, sys.stdout)
