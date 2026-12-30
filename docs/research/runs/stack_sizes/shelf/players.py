"""How many players sit in the recorded hands, and how deep do they play? python3 -I players.py ZIP EVERY OFFSET > players.json
The sums of ../training/depths/count.py (same archive, same sites and stakes), for every number of players instead of six alone. Only sums leave this program: no names, no hands."""
import collections, json, re, sys, zipfile
NAME = re.compile(r"/handhq/(ABS|FTP|ONG|PS|PTY)-2009-07-01_2009-07-23_(\d+)NLH_OBFU/.*\.phhs$")
def numbers(t): return [float(x) for x in t.strip()[1:-1].split(",") if x.strip()]
z = zipfile.ZipFile(sys.argv[1]); every, off = int(sys.argv[2]), int(sys.argv[3])
files = [n for n in sorted(z.namelist()) if (m := NAME.search(n)) and 100 <= int(m[2]) <= 1000]
hands, by_site, left_out = collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter()
seats, depth = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)    # depth: players dealt in -> what a player plays for at the first move, whole big blinds up to 400
for name in files[off::every]:
    site = NAME.search(name)[1]
    for block in re.split(r"(?m)^\[\d+\]\s*$", z.read(name).decode("utf8", errors="replace"))[1:]:
        f = dict(re.findall(r"(?m)^(\w+) = (.*)$", block))
        if f.get("variant") != "'NT'": left_out["another game"] += 1; continue
        b = numbers(f["blinds_or_straddles"]); n = len(b); big = b[1] if n > 1 else 0
        if n < 2 or any(b[2:]) or big <= 0 or any(numbers(f["antes"])): left_out["antes or straddles"] += 1; continue
        hands[n] += 1; by_site[site][n] += 1; seats[n][f.get("seat_count", "?")] += 1
        s = numbers(f["starting_stacks"])
        if len(s) != n or any(not 0 < x < 1e6 for x in s): left_out["no stacks (counted among the players)"] += 1; continue
        st = [x / big for x in s]; inn = [True] * n; acted = [False] * n
        for a in re.findall(r"'([^']*)'", f["actions"]):
            w = a.split()
            if w[0] == "d":
                if w[1] == "db": break
                continue
            p = int(w[0][1:]) - 1
            if w[1] not in ("f", "cc", "cbr"): continue
            if not acted[p]:
                acted[p] = True; depth[n][min(int(round(min(st[p], max([st[q] for q in range(n) if q != p and inn[q]] or [0])))), 400)] += 1
            if w[1] == "f": inn[p] = False
json.dump({"hands": dict(sorted(hands.items())), "sites": {k: dict(sorted(v.items())) for k, v in by_site.items()}, "left_out": left_out, "seat_count": {k: dict(v) for k, v in sorted(seats.items())},
           "depth": {k: dict(sorted(v.items())) for k, v in sorted(depth.items())}}, sys.stdout)
