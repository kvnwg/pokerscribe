import json,sys,math
rows=[json.loads(l) for p in sys.argv[1:] for l in open(p)]
ways=list(rows[0]["ways"])
print(len(rows),"flops; leaves",sum(r["leaves"] for r in rows)/len(rows),"points a leaf",sum(r["points"] for r in rows)/sum(r["leaves"] for r in rows))
def ms(x):
    n=len(x);m=sum(x)/n;return m,math.sqrt(sum((a-m)**2 for a in x)/max(n-1,1)/n)
for w in ways:
    e=ms([100*r["ways"][w]["exploitable"] for r in rows]); s=ms([r["ways"][w]["seconds"] for r in rows]); l=ms([r["ways"][w]["leaf_seconds"] for r in rows])
    print(f"{w:24} exploitable {e[0]:6.2f} ± {e[1]:.2f} % of the pot   {s[0]:6.2f} s, leaves {l[0]:6.2f} s")
