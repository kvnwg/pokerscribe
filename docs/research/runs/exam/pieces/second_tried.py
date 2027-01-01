"""Made-up exams, read by pieces.py and by second.py: the verdicts, and every figure on the first one's page that the second one doesn't print. No counted row. Run it here, while rows/ isn't there."""
import importlib.util, io, json, os, random, re, sys, tarfile, tempfile, contextlib, shutil, copy
T=tempfile.mkdtemp()
os.environ["PRACTICE"]="1"
def mod(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
X=mod("pieces_exam","pieces.py"); S=mod("second_reader","second.py"); K=X.K
os.environ.pop("PRACTICE"); cfg=K.settings(); os.environ.setdefault("W",T+"/w")
OUT=T+"/rows"
def make(lead, seed):
    rng=random.Random(seed); got={}
    usual={"check-bad":-60,"check-mixed":5,"check-strong":1,"check-ruler":-30,"check-ruler-chips":-30}
    for name,p in X.parts(cfg).items():
        h=[{**K.made_by(cfg),"commit":X.mended_commit() if name in X.MENDED else S.CLOSED,"files":{"five":cfg["files"]["five"]["sha256"]}}]
        if "again" in p: got[name]=(h,{n:{**copy.deepcopy(got[p["again"]][1][n]),"seconds":9.0} for n in range(p["sessions"]) if n in got[p["again"]][1]}); got[name][1].update({n:{**copy.deepcopy(got[p["again"]][1][0]),"number":n} for n in range(p["sessions"]) if n not in got[name][1]}); continue
        m=next((d[k] for d in (lead,usual) for k in (name,*([p["of"],"weak"] if p["kind"]=="plain" else []),p["table"] if p["kind"] in("strong","weak") else "",p["by"],p["kind"]) if k in d),0)
        rows={}
        for n in range(p["sessions"]):
            arms=[]
            for who in X.names_of(cfg,p):
                mm=m if who not in("rival","bare") else 0
                w2=p["hands"]*(mm+rng.gauss(0,3 if p["kind"]!="attack" else 12)); w1=w2+p["hands"]*rng.gauss(0,1.5); c=w2+p["hands"]*rng.gauss(0,lead.get("coarse",6))+p["hands"]*lead.get("gap",0)
                arms.append({"chips":c,"ways":[c]*3 if p.get("plain") else [rng.gauss(0,100),w1,w2],"forks":0 if p.get("plain") else rng.randrange(40),"odd":0,"thinking":rng.random(),"pricing":1.0})
            rows[n]={"number":n,"hands":p["hands"],"seconds":rng.random(),"arms":arms,"each":[]}
        got[name]=(h,rows)
    return got
def where(page,x):
    return [l[max(0,l.index(x)-70):l.index(x)+18] for l in page.splitlines() if x in l][0]
def pack(got):
    shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT); ps=X.parts(cfg)
    for name,(h,rows) in got.items():
        cut=max(1,len(rows)//2)
        for first in range(0,len(rows),cut):
            with tarfile.open(f"{OUT}/{name}.from-{first}.tar.xz","w:xz",preset=0) as t:
                for nm,tx in ((f"{name}.json",json.dumps(h[0])),(f"{name}.{first}-{cut}.jsonl","".join(json.dumps({**rows[n],"number":n+ps[name]["from"]})+"\n" for n in range(first,min(first+cut,len(rows)))))):
                    i=tarfile.TarInfo(nm); b=tx.encode(); i.size=len(b); t.addfile(i,io.BytesIO(b))
def loadk():
    # the kit's own loading of the same archives
    src,dst=OUT,os.path.join(X.HERE,"rows")
    assert not os.path.exists(dst); os.symlink(src,dst)
    try: return X.load(cfg)
    finally: os.unlink(dst)
nums=lambda t:re.findall(r"[+-]\d+\.\d\d ± \d+\.\d\d|[+-]inf ± \S+",t)
CASES={"win both":{"strong":2,"weak":8,"mixed":4},"tie":{},"win weak":{"weak":10},"weak -5":{"strong":2,"learned":-5},"fcpa6":{"weak":9,"fcpa6":9},"wide":{"weak":9,"wide-t":250},"check-bad level":{"weak":9,"check-bad":0},"ruler wrong":{"weak":9,"gap":5,"coarse":2},"dice":{"weak":9,"dice":9},
 "second behind":{"strong":4,"second":-4,"weak":9},"amateur -1.9":{"strong":2.5,"weak":8,"amateur":-1.9},"strong -0.7":{"weak":8,"strong":-0.7},"think alone":{"think":9},"strangers alone refuse":{"weak":8,"think":4,"small":-1,"bot":-1,"second":0}}
for i,(c,lead) in enumerate(CASES.items()):
    got=make(lead,i); pack(got); k=loadk()
    page=X.read(cfg,k); b=io.StringIO(); os.environ["PRACTICE"]="1"
    with contextlib.redirect_stdout(b): said=S.main(OUT,cfg)
    os.environ.pop("PRACTICE"); mine=b.getvalue()
    a,bb=nums(page),set(nums(mine)); miss=[x for x in a if x not in bb]
    print(f"{c}: kit '{page.splitlines()[0][:80]}' | second '{said}' | figures {len(a)}, not found in the second {len(miss)} {[where(page,x) for x in miss[:12]] if i==0 else miss}")
