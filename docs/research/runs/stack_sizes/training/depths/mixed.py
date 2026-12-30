"""How often the players still in play for different depths. python3 -I mixed.py ZIP EVERY OFFSET. Sums only."""
import collections, json, re, sys, zipfile
NAME = re.compile(r"/handhq/(ABS|FTP|ONG|PS|PTY)-2009-07-01_2009-07-23_(\d+)NLH_OBFU/.*\.phhs$")
def numbers(t): return [float(x) for x in t.strip()[1:-1].split(",") if x.strip()]
DEPTHS = (25, 50, 100, 200)
import math
def band(x): return min(range(4), key=lambda i: abs(math.log(max(x, 5)/DEPTHS[i])))
z = zipfile.ZipFile(sys.argv[1]); c = collections.Counter()
files = [n for n in sorted(z.namelist()) if (m := NAME.search(n)) and 100 <= int(m[2]) <= 1000]
for name in files[int(sys.argv[3])::int(sys.argv[2])]:
    text = z.read(name).decode("utf8", errors="replace")
    for block in re.split(r"(?m)^\[\d+\]\s*$", text)[1:]:
        f = dict(re.findall(r"(?m)^(\w+) = (.*)$", block))
        if f.get("variant") != "'NT'": continue
        b = numbers(f["blinds_or_straddles"])
        if len(b) != 6 or any(b[2:]) or b[1] <= 0 or any(numbers(f["antes"])): continue
        s = numbers(f["starting_stacks"])
        if len(s) != 6 or any(not 0 < x < 1e6 for x in s): continue
        st = [x/b[1] for x in s]; c["hands"] += 1
        c["hands, all six in one band"] += len({band(x) for x in st}) == 1
        inn = [True]*6; board = 0; last = None; street_bets = [0.]*6; allin = [False]*6; put = [b[0]/b[1], 1, 0, 0, 0, 0]; bet = put[:]
        first = {}
        for a in re.findall(r"'([^']*)'", f["actions"]):
            w = a.split()
            if w[0] == "d":
                if w[1] == "db":
                    board += 1; bet = [0.]*6
                    if board == 1:
                        n = sum(inn); c["flops"] += 1; c["flops of two"] += n == 2
                continue
            p = int(w[0][1:]) - 1
            if w[1] not in ("f", "cc", "cbr"): continue
            others = [st[q] for q in range(6) if q != p and inn[q]]
            if not others: continue
            e = min(st[p], max(others)); k = band(e); when = "pre" if board == 0 else "post"
            c[f"{when}: decisions"] += 1
            c[f"{when}: somebody else still in plays for another band"] += any(band(min(st[p], o)) != k for o in others)
            # an all-in to answer from somebody shorter than the depth we look up
            if max(bet) > bet[p] and any(allin[q] and inn[q] and q != p and band(min(st[p], st[q])) != k and bet[q] == max(bet) for q in range(6)): c[f"{when}: answers a short all-in with a deeper file"] += 1
            if max(bet) > bet[p] and any(allin[q] and q != p and bet[q] == max(bet) for q in range(6)): c[f"{when}: answers an all-in"] += 1
            if p in first and first[p] != k: c["the file changes in the middle"] += 1
            first[p] = k; c["decisions"] += 1
            if w[1] == "f": inn[p] = False
            else:
                to = max(bet) if w[1] == "cc" else float(w[2])/b[1]
                add = min(max(to - bet[p], 0), st[p] - put[p]); bet[p] += add; put[p] += add
                if st[p] - put[p] < 0.01: allin[p] = True
for k, v in sorted(c.items()): print(k, v)
