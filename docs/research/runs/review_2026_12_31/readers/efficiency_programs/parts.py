import json, glob, os, sys, math, collections
root = sys.argv[1]
def rows_of(d):
    out = {}
    for f in glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True):
        for line in open(f):
            line = line.strip()
            if not line: continue
            r = json.loads(line)
            if "arms" in r: out[r["number"]] = r
    return [out[k] for k in sorted(out)]
def ms(x):
    n=len(x); m=sum(x)/n; v=sum((y-m)**2 for y in x)/(n-1) if n>1 else float('nan'); return m, math.sqrt(v), math.sqrt(v/n)
tot=0
print("%-26s %5s %7s %8s | arm: mean se sd/sess z  chips(mean se) corr(ways,chips)  sec/sess thinking pricing share" % ("part","sess","hands","core h"))
for d in sorted(os.listdir(root)):
    rows = rows_of(os.path.join(root,d))
    if not rows: print(d,"none"); continue
    n=len(rows); hands=sum(r["hands"] for r in rows); sec=sum(r.get("seconds",0) for r in rows); tot+=sec
    line="%-26s %5d %7d %8.2f |" % (d,n,hands,sec/3600)
    for i,_ in enumerate(rows[0]["arms"]):
        w=[max(r["arms"][i]["ways"],key=abs)/r["hands"] if False else r["arms"][i]["ways"][1]/r["hands"] if len(r["arms"][i]["ways"])>1 else 0 for r in rows]
        c=[r["arms"][i]["chips"]/r["hands"] for r in rows]
        m,sd,se=ms(w); mc,sdc,sec_=ms(c)
        cov=sum((a-m)*(b-mc) for a,b in zip(w,c))/(n-1) if n>1 else 0
        corr=cov/(sd*sdc) if sd>0 and sdc>0 else 0
        th=sum(r["arms"][i].get("thinking",0) for r in rows); pr=sum(r["arms"][i].get("pricing",0) for r in rows)
        line+=" [%d] %+7.2f %5.2f sd%6.1f z%5.1f ch %+7.2f %5.2f r%.2f th%4.0f pr%4.0f f%.0f |" % (i,m,se,sd,m/se if se>0 else 0,mc,sec_,corr,th/n,pr/n,sum(r["arms"][i]["forks"] for r in rows)/n)
    line+=" s/sess %.0f" % (sec/n)
    print(line)
print("total core hours %.1f" % (tot/3600))
