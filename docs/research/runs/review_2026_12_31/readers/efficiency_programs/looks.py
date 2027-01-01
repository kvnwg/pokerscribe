# Replays the win questions and the vetoes of the told and braver exams at a quarter, a half, three quarters and all of every table's sessions (in the order of their numbers).
import json, glob, os, sys, math, re
def rows_of(d):
    out={}
    for f in glob.glob(os.path.join(d,"**","*.jsonl"),recursive=True):
        for line in open(f):
            line=line.strip()
            if line:
                r=json.loads(line)
                if "arms" in r: out[r["number"]]=r
    return [out[k] for k in sorted(out)]
BARS=(5.35,3.70,2.96,2.53)
OBF025=(4.333,2.963,2.359,2.014)
def fig(x):
    n=len(x); m=sum(x)/n; return m, math.sqrt(sum((y-m)**2 for y in x)/(n-1)/n)
def avg(fs): return sum(f[0] for f in fs)/len(fs), math.sqrt(sum(f[1]**2 for f in fs))/len(fs)
root=sys.argv[1]; which=sys.argv[2]
P={d.split(".")[0]:rows_of(os.path.join(root,d)) for d in os.listdir(root)}
sec=lambda name:sum(r["seconds"] for r in P[name])/3600
STRONG=("small-","second-","bot-","big-tree-")
def at(name,frac,arm):
    w=2 if name.startswith(STRONG) else 1
    rows=P[name]; n=max(2,round(len(rows)*frac)); return fig([r["arms"][arm]["ways"][w]/r["hands"] for r in rows[:n]])
fr=(.25,.5,.75,1)
def show(title,names,arm,test_of):
    print("\n##",title)
    for t in (1,2):
        ns=[n for n in names if test_of(n)==t]
        hrs=sum(sec(n) for n in ns)
        z=[]; 
        for f in fr:
            m,s=avg([at(n,f,arm) for n in ns]); z.append((m,s,m/s))
        stop=next((i for i,(m,s,zz) in enumerate(z) if zz>=BARS[i]),None)
        print(f" test {t}: core h {hrs:.1f}; "+"; ".join(f"{int(100*f)}%: {m:+.2f} ± {s:.2f} (z {zz:.1f})" for f,(m,s,zz) in zip(fr,z))+f" -> passes at look {stop+1 if stop is not None else None}, saved {hrs*(1-fr[stop]) if stop is not None else 0:.1f} core h")
def veto(title,names,arm,limit,extra=0.0,extra_se=0.0):
    hrs=sum(sec(n) for n in names); z=[]
    # pooled over both tests, table by table
    for f in fr:
        m,s=avg([at(n,f,arm) for n in names]); m+=extra; s=math.hypot(s,extra_se); z.append((m,s,(m-limit)/s))
    stop=next((i for i,(m,s,zz) in enumerate(z) if zz>=OBF025[i]),None)
    print(f" veto {title}: core h {hrs:.1f}, limit {limit}; "+"; ".join(f"{int(100*f)}%: {m:+.2f} ± {s:.2f} (z over the limit {zz:.1f})" for f,(m,s,zz) in zip(fr,z))+f" -> holds at look {stop+1 if stop is not None else None}, saved {hrs*(1-fr[stop]) if stop is not None else 0:.1f} core h")
    return hrs, hrs*(1-fr[stop]) if stop is not None else 0
if which=="told":
    mixed=[f"{k}-{n}-{t}-{x}" for k in ("formula","amateur","learned") for n in (2,3) for t in ("big-tree","small","second","bot") for x in (1,2)]
    show("told: win at the mixed tables",mixed,0,lambda n:int(n[-1]))
    for k in ("formula","amateur","learned"): veto("five "+k,[k+"-1",k+"-2"],0,-2.0)
    veto("strangers",[f"{t}-{x}" for t in ("small","second","bot") for x in (1,2)],0,-0.75)
else:
    for arm,who in ((0,"A"),(1,"B")):
        show(f"braver {who}: win at the weak tables",[f"{k}-{x}" for k in ("formula","amateur","learned") for x in (1,2)],arm,lambda n:int(n[-1]))
        for k in ("formula","amateur","learned"): veto(who+" five "+k,[k+"-1",k+"-2"],arm,-2.0)
        veto(who+" strangers",[f"{t}-{x}" for t in ("small","second","bot") for x in (1,2)],arm,-0.75)
        veto(who+" copies",[f"big-tree-{x}" for x in (1,2)],arm,-0.75)
