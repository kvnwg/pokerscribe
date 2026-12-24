"""The look afterwards (README.md): every pair of files at the ten tables, from after.sh's results. python3 -I after.py FOLDER"""
import json, math, os, sys
D=sys.argv[1]; T="mixed stations nits tags lags maniacs fish247 formula amateur learned".split()
R={t: json.load(open(os.path.join(D,t+".json"))) for t in T if os.path.exists(os.path.join(D,t+".json"))}
def g(t,a,b):
    m=R[t]["minus"]
    if f"{a} minus {b}" in m: return tuple(m[f"{a} minus {b}"])
    x=m[f"{b} minus {a}"]; return -x[0],x[1]
def mean(v): return sum(x for x,_ in v)/len(v), math.sqrt(sum(s*s for _,s in v))/len(v)
P=[("MWI","S"),("MWI","S-early"),("M","S-early"),("S","S-early"),("MWI","MWI-early"),("M","M-early"),("MWI2","MWI"),("LONG2","LONG"),("LONG","MWI"),("LONG2","MWI2"),("LONG","S"),("LONG","S-early"),("M","MWI")]
print("| | "+" | ".join(R)+" | All ten | The three |"); print("| --- |"+" --- |"*(len(R)+2))
for a,b in P:
    v={t:g(t,a,b) for t in R}
    f=lambda x:f"{x[0]:+.2f} ± {x[1]:.2f}"
    print(f"| {a} minus {b} | "+" | ".join(f"{x[0]:+.1f}" for x in v.values())+f" | {f(mean(list(v.values())))} | {f(mean([v[t] for t in T[7:] if t in v])) if any(t in v for t in T[7:]) else '-'} |")
