# two unbiased counts of the same lead (priced moves, plain chips of the two bots' own sessions): the best weights, cross-fitted; and the plain file's own chips in the same session as a control with a mean that costs nothing to know
import json, glob, os, sys, math, re
base="/tmp/exam-rows/"
def rows(e,pat):
    out={}
    for d in sorted(os.listdir(base+e)):
        n=re.sub(r"\.from.*","",d)
        if not re.fullmatch(pat,n): continue
        for f in glob.glob(base+e+"/"+d+"/**/*.jsonl",recursive=True):
            for line in open(f):
                line=line.strip()
                if line:
                    r=json.loads(line)
                    if "arms" in r: out.setdefault(n,{})[r["number"]]=r
    return {n:[x[k] for k in sorted(x)] for n,x in out.items()}
def cov(a,b):
    ma=sum(a)/len(a); mb=sum(b)/len(b); return sum((x-ma)*(y-mb) for x,y in zip(a,b))/(len(a)-1)
for e,arm in (("told",0),("braver",0),("braver",1)):
    for lab,pat,w in (("five formula","formula-[12]",1),("five amateur","amateur-[12]",1),("five learned","learned-[12]",1),("mixed, two weak","(formula|amateur|learned)-2-.*-[12]",1),("mixed, three weak","(formula|amateur|learned)-3-.*-[12]",1),("strangers","(small|second|bot)-[12]",2)):
        P=rows(e,pat)
        if not P: continue
        W=[];C=[];F=[]
        for n,rs in P.items():
            a=[r["arms"][arm]["ways"][w]/r["hands"] for r in rs]; c=[r["arms"][arm]["chips"]/r["hands"] for r in rs]; f=[r["file"]/r["hands"] for r in rs]
            ma,mc,mf=sum(a)/len(a),sum(c)/len(c),sum(f)/len(f)
            W+=[x-ma for x in a]; C+=[x-mc for x in c]; F+=[x-mf for x in f]
        # two halves, weights from the other half
        def best(ix): 
            a=[W[i] for i in ix]; c=[C[i] for i in ix]; va,vc,ac=cov(a,a),cov(c,c),cov(a,c); d=va+vc-2*ac; return (vc-ac)/d if d>0 else 1
        n=len(W); h=[list(range(0,n,2)),list(range(1,n,2))]; res=[]
        for own,other in (h,h[::-1]):
            k=best(other); res+=[k*W[i]+(1-k)*C[i] for i in own]
        va,vc=cov(W,W),cov(C,C)
        r=cov(W,C)/math.sqrt(va*vc); rf=cov(W,F)/math.sqrt(va*cov(F,F)); rcf=cov(C,F)/math.sqrt(vc*cov(F,F))
        print(f"{e} arm {arm} {lab:18s} sessions {n:4d} sd priced {math.sqrt(va):5.1f} chips {math.sqrt(vc):5.1f} together, best weights {math.sqrt(cov(res,res)):5.1f} (variance x{cov(res,res)/va:.2f}); corr priced-chips {r:+.2f}, priced-file's chips {rf:+.2f}, chips-file's chips {rcf:+.2f}")
