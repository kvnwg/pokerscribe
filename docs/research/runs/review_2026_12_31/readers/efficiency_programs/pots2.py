# corrected: a looked-at hand with weight 1/p0 and weighted value v stands for 1/p0 hands of unweighted value u=v*p0. Squares under rule p1: sum over all hands u^2/p1 = sum over looked-at v^2*p0/p1
import json, glob, os, sys, math, re, collections
root="/tmp/exam-rows/four/"
W={"formula":10,"amateur":5,"learned":10}
def rows(name):
    seen={}
    for d in os.listdir(root):
        if re.sub(r"\.from.*","",d)!=name: continue
        for f in glob.glob(root+d+"/**/*.jsonl",recursive=True):
            for line in open(f):
                line=line.strip()
                if line:
                    r=json.loads(line)
                    if "arms" in r: seen[r["number"]]=r
    return [seen[k] for k in sorted(seen)]
edges=[0,3,4,5,6,8,10,15,20,40,80,1e9]
for table in ("formula","amateur","learned","bot","second","small","five"):
    R=[r for t in "12" for r in rows(table+"-"+t) if r["each"] and len(r["each"])>1]
    w0=W.get(table,20); n=len(R); lst=[]; secs=[]; looked=[]; pre=0
    for r in R:
        a={h[5]:h for h in r["each"][0]}; b={h[5]:h for h in r["each"][1]}; nl=0
        for i in set(a)|set(b):
            ha,hb=a.get(i),b.get(i); f=max(ha[4] if ha else 0, hb[4] if hb else 0)/100
            v=((hb[2] if hb else 0)-(ha[2] if ha else 0))
            if f>0: lst.append((f,min(1,f/w0),v)); nl+=1
            else: pre+=v*v
        secs.append(r["seconds"]); looked.append(nl)
    mx=sum(looked)/n; ms=sum(secs)/n; sxx=sum((x-mx)**2 for x in looked); b1=sum((x-mx)*(y-ms) for x,y in zip(looked,secs))/sxx; a0=ms-b1*mx
    se_b=math.sqrt(sum((y-a0-b1*x)**2 for x,y in zip(looked,secs))/(n-2)/sxx)
    base=pre+sum(v*v for _,_,v in lst)
    print(f"\n{table}: {n} sessions, W={w0}; seconds a session {ms:.0f} = {a0:.0f} + {b1:.2f} ± {se_b:.2f} x hands looked at ({mx:.1f})")
    m2=[]
    for lo,hi in zip(edges,edges[1:]):
        x=[(p,v) for f,p,v in lst if lo<=f<hi]
        if not x: m2.append(None); continue
        allh=sum(1/p for p,_ in x); u2=sum(v*v*p for p,v in x)/allh     # E[u^2 | pot]
        m2.append(u2)
        print("   flop pot %5g to %-6g: hands a session %6.2f, looked at %5.2f; root mean square of a hand %6.2f bb; share of the squares now %.2f"%(lo,hi,allh/n,len(x)/n,math.sqrt(u2)/100,sum(v*v for _,v in x)/base))
    def rule(p1):
        sq=pre+sum(v*v*p/max(1e-9,p1(f)) for f,p,v in lst); lk=sum(p1(f)/p for f,p,_ in lst)/n; return sq/base, lk, a0+b1*lk
    for name,p1 in [(f"W={w}",(lambda w:lambda f:min(1,f/w))(w)) for w in (3,5,7.5,10,15,20,30,40)]:
        s,l,c=rule(p1); print(f"     {name:7s} squares x{s:.2f}, looked at {l:5.1f}, seconds {c:5.0f}, squares x seconds {s*c/ms:.2f}")
    # the best rule by the pot alone, with the cost of a hand the same: chance as the root of E[u^2|pot], scaled
    def rms(f):
        for (lo,hi),u in zip(zip(edges,edges[1:]),m2):
            if lo<=f<hi: return math.sqrt(u) if u else 0
    best=None
    for scale in [x/20 for x in range(1,200)]:
        p1=lambda f:min(1,max(0.02,rms(f)/100*scale)); s,l,c=rule(p1)
        if best is None or s*c/ms<best[0]: best=(s*c/ms,s,l,c,scale)
    print("     best rule by the pot: squares x%.2f, looked at %.1f, seconds %.0f, squares x seconds %.2f"%(best[1],best[2],best[3],best[0]))
