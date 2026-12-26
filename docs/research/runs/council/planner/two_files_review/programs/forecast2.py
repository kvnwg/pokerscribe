import sys; sys.path.insert(0, "/root/run/planner/two")
import paper as p, csv, numpy as np
kinds=["formula","amateur","learned","folk","gut"]
data={k:p.load(k) for k in kinds}
sh=lambda P,c,cr:{k:p.play(data[k],P,c,cr) for k in kinds}
show=lambda d,i:" ".join(f"{100*d[k][i]:3.0f}%" for k in kinds)
v0,v0s,v2,v19,v15,v20=sh(.06,1e3,7.5),sh(.12,1e3,7.5),None,sh(.19,1e3,5),sh(.15,1e3,7.5),sh(.20,1e3,7.5)
print(kinds)
for n,x in (("V0 .06",v0),("V0 .12",v0s),("V1b .15",v15),("V1b .20",v20),("V2 .19",v19)): print(n,show(x,1), "mean", round(100*np.mean([x[k][1] for k in kinds])))
G0={"formula":19.0,"amateur":7.1,"learned":7.4,"folk":16.4,"gut":31.4}; G2={"formula":24.2,"amateur":.9,"learned":5.5,"folk":26.4,"gut":62.5}
b=.35
def council(own,ref,s): return {k:own[k]*(s[k][1]/ref[k][1])**b for k in kinds}
def line(name,own,ref,sets,file=None):
    s={k:sets[k] for k in kinds}; keep=council(own,ref,s); add={k:(s[k][0]*file[k] if file and k in file else 0) for k in kinds}
    tot={k:keep[k]+add[k]-G0[k] for k in kinds}; four=kinds[:4]
    print(f"{name:14} FILE2 {show(s,0)} | council "+" ".join(f"{keep[k]:+5.1f}" for k in kinds)+" | FILE2 adds "+" ".join(f"{add[k]:+5.1f}" for k in kinds)+" | less today's bot "+" ".join(f"{tot[k]:+5.1f}" for k in kinds)+f" | four {np.mean([tot[k] for k in four]):+.1f} five {np.mean([tot[k] for k in kinds]):+.1f}; FILE2 alone, four: {np.mean([add[k] for k in four]):+.1f}")
none=sh(.12,1e3,5); line("V2= .12",G2,v19,none)
f20={"formula":10.83,"amateur":11.08,"learned":32.99,"folk":26.97}
def mix(a,b): return {k:(a if k in("formula","amateur") else b)[k] for k in kinds}
line("T .09/.12",G0,v0,mix(sh(.09,.05,7.5),sh(.12,.12,7.5)),f20)
line("V .15/.18",G2,v19,mix(sh(.15,.05,5),sh(.18,.12,5)),f20)
line("T .12 all",G0,v0,sh(.12,.05,7.5),f20)
line("V .20 all",G2,v19,sh(.20,.05,5),f20)
f10={"formula":6.22,"amateur":6.39,"learned":15.58,"folk":19.23}
line("T10 .07/.09",G0,v0,mix(sh(.07,.03,7.5),sh(.09,.07,7.5)),f10)
line("V10 .13/.15",G2,v19,mix(sh(.13,.03,5),sh(.15,.07,5)),f10)
