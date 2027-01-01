# Equal sessions a table against the best split for the same core hours (sessions in proportion to sd / root of the seconds a session), per question; and hours needed for a planned error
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
def q(e,arm,lab,pat,w,key):
    P=rows(e,pat); G={}
    for n,rs in P.items():
        x=[r["arms"][arm]["ways"][w]/r["hands"] for r in rs]; m=sum(x)/len(x)
        g=G.setdefault(key(n),{"ss":0,"df":0,"sec":0,"n":0,"parts":0}); g["ss"]+=sum((y-m)**2 for y in x); g["df"]+=len(x)-1; g["sec"]+=sum(r["seconds"] for r in rs); g["n"]+=len(x); g["parts"]+=1
    # the figure is the mean over all parts, each the same weight; var = sum over groups parts^2 * s2/n / parts_total^2
    T=sum(g["parts"] for g in G.values()); var=0; hrs=0; s=0
    for k,g in G.items():
        g["s2"]=g["ss"]/g["df"]; g["c"]=g["sec"]/g["n"]; var+=(g["parts"]/T)**2*g["s2"]/g["n"]; hrs+=g["sec"]; s+=g["parts"]/T*math.sqrt(g["s2"]*g["c"])
    best=s*s/hrs     # variance with the best split at the same seconds
    print(f"{e}[{arm}] {lab}: error now {math.sqrt(var):.2f} in {hrs/3600:.1f} core h; with the best split of the same hours {math.sqrt(best):.2f}: variance x{best/var:.2f}")
    for k,g in G.items(): print(f"     {k:16s} sd {math.sqrt(g['s2']):5.1f}, {g['c']:5.0f} s a session, sessions now {g['n']}, best {g['parts']/T*math.sqrt(g['s2']/g['c'])*hrs/s:.0f}")
q("told",0,"mixed","(formula|amateur|learned)-[23]-.*-[12]",1,lambda n:"-".join(n.split("-")[:2]))
q("told",0,"five weak","(formula|amateur|learned)-[12]",1,lambda n:n.split("-")[0])
q("told",0,"strangers","(small|second|bot)-[12]",2,lambda n:n[:-2])
q("braver",0,"five weak","(formula|amateur|learned)-[12]",1,lambda n:n.split("-")[0])
q("braver",1,"five weak","(formula|amateur|learned)-[12]",1,lambda n:n.split("-")[0])
q("four",1,"five weak","(formula|amateur|learned)-[12]",1,lambda n:n.split("-")[0])
q("four",1,"strong","(small|second|bot|five)-[12]",2,lambda n:n[:-2])
