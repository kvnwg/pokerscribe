"""D minus C on the same cards, by table number, and where each stands: python3 pair.py D.jsonl C.jsonl (what forks.rs wrote)."""
import json,math,sys
def L(f): return {(r:=json.loads(l))["number"]:r for l in open(f)}
D,C=L(sys.argv[1]),L(sys.argv[2])
assert set(D)==set(range(1440)) and set(D)<=set(C)
def st(v):
    n=len(v);m=sum(v)/n;return m,math.sqrt(sum((x-m)**2 for x in v)/(n-1)/n)
same=sum(D[n]["file"]==C[n]["file"] for n in D)
print("tables", len(D), "file's own chips the same in both runs:", same)
for name,g in [("all hands averaged",lambda r:r["arms"][0]["ways"][2]),("chips",lambda r:r["arms"][0]["chips"])]:
    print(name, "D minus C %+.2f ± %.2f"%st([(g(D[n])-g(C[n]))/50 for n in D]), "| C on these %+.2f ± %.2f"%st([g(C[n])/50 for n in D]))
m,e=st([D[n]["arms"][0]["ways"][2]/50 for n in D])
b,be=-0.515,0.509
t=math.hypot(e,be); print("level %+.3f ± %.3f z %.2f; gain %+.3f ± %.3f z %.2f"%(m+b,t,(m+b)/t,m,e,m/e))
