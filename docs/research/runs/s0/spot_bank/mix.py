# The build's candidates: per stratum (class, street, players), the first PER candidates of
# each lineup's harvest in hand order, interleaved lineup by lineup.
import json, sys, collections
out, per, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
keep = collections.defaultdict(lambda: collections.defaultdict(list))
for f in files:
    for line in open(f):
        v = json.loads(line)
        st = (v['class'], 'r' if len(v['board'].split()) == 5 else 't', len(v['ranges']))
        if len(keep[st][f]) < per:
            keep[st][f].append(line)
n = 0
with open(out, 'w') as o:
    for st in sorted(keep):
        lists = [keep[st][f] for f in files]
        for i in range(per):
            for l in lists:
                if i < len(l):
                    o.write(l[i]); n += 1
        print(st, [len(l) for l in lists])
print(n, 'candidates')
