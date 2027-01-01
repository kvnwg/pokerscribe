# how much of a session's spread is pricing noise, how much one street, how heavy the tails are
import json, glob, os, sys, math
root=sys.argv[1]
def rows_of(d):
    out={}
    for f in glob.glob(os.path.join(d,"**","*.jsonl"),recursive=True):
        for line in open(f):
            line=line.strip()
            if line:
                r=json.loads(line)
                if "arms" in r: out[r["number"]]=r
    return [out[k] for k in sorted(out)]
def var(x):
    m=sum(x)/len(x); return sum((y-m)**2 for y in x)/(len(x)-1)
import re
groups={}
for d in sorted(os.listdir(root)):
    name=d.split(".")[0]
    if name.startswith(("check","again","fcpa6","wide","tiny")): continue
    key=re.sub(r"-[12]$","",name)
    if len(sys.argv)>2 and sys.argv[2]=="pool":
        m=re.match(r"(formula|amateur|learned)-([23])-",name)
        if m: key=f"{m[1]}-{m[2]} mixed"
    for i,r in enumerate(rows_of(os.path.join(root,d))): groups.setdefault(key,[]).append((name,r))
print("%-20s %5s %8s | mean  sd  sd without pricing noise | sd by street p f t r | share of variance in largest 1%%,5%% | kurt | sec/hand | var*sec" % ("table","sess","core h"))
for k,v in groups.items():
    for i in range(len(v[0][1]["arms"])):
        rows=[r for _,r in v]
        x=[r["arms"][i]["ways"][1]/r["hands"] for r in rows]
        if all(y==0 for y in x): continue
        # centre by part so that pooling two seeds is right
        parts={}
        for (n,r),y in zip(v,x): parts.setdefault(n,[]).append(y)
        mean=sum(sum(p)/len(p) for p in parts.values())/len(parts)
        res=[y-sum(parts[n])/len(parts[n]) for (n,_),y in zip(v,x)]
        dof=len(res)-len(parts); s2=sum(y*y for y in res)/dof
        noise=sum(r["arms"][i]["noise"][1]/r["hands"]**2 for r in rows)/len(rows)
        st=[math.sqrt(var([r["arms"][i]["streets"][s]/r["hands"] for r in rows])) for s in range(4)]
        q=sorted((y*y for y in res),reverse=True); tot=sum(q)
        one=sum(q[:max(1,len(q)//100)])/tot; five=sum(q[:max(1,len(q)//20)])/tot
        kurt=(sum(y**4 for y in res)/len(res))/((tot/len(res))**2)
        sec=sum(r["seconds"] for r in rows)
        print("%-20s %5d %8.1f | %+6.2f %5.1f %5.1f | %5.1f %5.1f %5.1f %5.1f | %.2f %.2f | %4.1f | %.2f | %.3g" % (k+f"[{i}]",len(rows),sec/3600,mean,math.sqrt(s2),math.sqrt(max(0,s2-noise)),*st,one,five,kurt,sec/sum(r["hands"] for r in rows),s2*sec/len(rows)))
