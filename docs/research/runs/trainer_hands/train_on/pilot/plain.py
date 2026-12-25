"""No hold: the regret from the chance alone (the mean over all of a chance's cells in the table's own file), X's sums next to nothing."""
import numpy as np, sys
import fillin as F
sh="shape3.csv"; n=F.slots(sh); cnt=np.zeros(20); tot=np.zeros(20); f,num=F.File("cA-holes.bps",n),F.Num("cA.num",n)
for q in F.pieces(sh):
    p,hole=f.play(q); r=num.r(q); ok=q.each((q.total(num.s(q))>0)&~hole); b=np.digitize(p,F.P); cnt+=np.bincount(b[ok],minlength=20); tot+=np.bincount(b[ok],np.arcsinh(r[ok]/1000),minlength=20)
t=1000*np.sinh(tot/np.maximum(cnt,1)); print("regret by chance:", dict(zip(["0"]+list(F.P),t[:15].round().astype(int))))
f=F.File("XB-holes.bps",n); out=np.memmap("B-plain.num","<f4","w+",shape=(2*n,))
for q in F.pieces(sh):
    p,hole=f.play(q); h=q.each(hole); out[q.at]=np.where(h,0,t[np.digitize(p,F.P)]); out[q.at.start+n:q.at.stop+n]=p
