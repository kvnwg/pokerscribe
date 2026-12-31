# From exam FOUR's single hands: where the squares sit by the pot at the flop, and what another rule of looking would do.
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
bins=[0,1e-9,5,10,20,40,80,1e9]
for table in ("formula","amateur","learned","bot","second","small","five"):
    R=rows(table+"-1")
    has=[r for r in R if r["each"] and len(r["each"])>1]
    if not has: print(table,"no single hands"); continue
    w0=W.get(table,20)
    # thinking's addition: arm 1 less arm 0
    m2=collections.Counter(); cnt=collections.Counter(); hands=0; sess=[]; sumv=collections.Counter()
    secs=[];looked=[]
    for r in has:
        a={h[5]:h for h in r["each"][0]}; b={h[5]:h for h in r["each"][1]}
        hands+=r["hands"]; s=0; nl=0
        for i in set(a)|set(b):
            ha,hb=a.get(i),b.get(i); flop=max(ha[4] if ha else 0, hb[4] if hb else 0)/100
            v=((hb[2] if hb else 0)-(ha[2] if ha else 0))
            v1=(hb[2] if hb else 0)
            k=next(j for j in range(len(bins)-1) if bins[j]<=flop<bins[j+1])
            m2[k]+=v*v; cnt[k]+=1; sumv[k]+=v; s+=v; nl+=flop>0
        sess.append(s/r["hands"]); secs.append(r["seconds"]); looked.append(nl)
    n=len(sess); m=sum(sess)/n; var=sum((x-m)**2 for x in sess)/(n-1)
    indep=sum(m2.values())/hands/ (hands/n)
    print(f"\n{table}: {n} sessions, W={w0}, thinking adds {m:+.2f} ± {math.sqrt(var/n):.2f}; sd a session {math.sqrt(var):.1f}; as if hands were independent {math.sqrt(indep):.1f}; seconds a session {sum(secs)/n:.0f}, hands looked at after the flop {sum(looked)/n:.0f}")
    tot=sum(m2.values())
    for k in sorted(cnt): print("   flop pot %5s-%-6s hands listed %6d (%.1f%%)  share of squares %.3f  mean part %+.2f"%(("none" if k==0 else "%g"%bins[k]), "" if k==0 else "%g"%bins[k+1], cnt[k], 100*cnt[k]/hands, m2[k]/tot, sumv[k]/hands))
    # another W
    lst=[]
    for r in has:
        a={h[5]:h for h in r["each"][0]}; b={h[5]:h for h in r["each"][1]}
        for i in set(a)|set(b):
            ha,hb=a.get(i),b.get(i); flop=max(ha[4] if ha else 0, hb[4] if hb else 0)/100
            v=((hb[2] if hb else 0)-(ha[2] if ha else 0))
            if flop>0:
                p0=min(1,flop/w0); lst.append((flop,p0,v*v*p0))   # v*v*p0: the square of the unweighted value, counted once a looked-at hand
    # all hands with a flop: each looked-at hand stands for 1/p0
    allflop=sum(1/p for _,p,_ in lst)
    # cost model from a regression of seconds on hands looked at
    mx=sum(looked)/n; ms=sum(secs)/n; sxx=sum((x-mx)**2 for x in looked); b1=sum((x-mx)*(y-ms) for x,y in zip(looked,secs))/sxx if sxx else 0; a0=ms-b1*mx
    for w in (5,10,20,30,40,60,100):
        vv=sum(q/p0/min(1,f/w) for f,p0,q in lst)     # expected squares under the new rule
        ll=sum(min(1,f/w)/p0 for f,p0,_ in lst)/n
        c=a0+b1*ll
        base=(sum(q/p0/p0 for _,p0,q in lst))*(ms)
        print(f"     W={w:3d}: squares x{vv/sum(q/p0/p0 for _,p0,q in lst):.2f}, looked at {ll:5.1f} a session, seconds {c:5.0f}, squares x seconds {vv*c/base:.2f}")
