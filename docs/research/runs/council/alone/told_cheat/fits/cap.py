"""cap.py ROWS: how often the door is open to each costume as built, and if no hand may say more than 1 and the gate is flat (README.md)."""
import sys
from plan import *
for at in ('small','second'):
    by=load(Path(sys.argv[1])/at)
    for w in sorted(by):
        if name(w)[2] not in 'DG': continue
        o=[]
        for x in by[w].values():
            step=np.minimum(np.diff(x[:,1],prepend=0),1); s=np.cumsum(step); h=np.arange(len(x))
            bits=np.zeros((len(x),4)); d=np.diff(x[:,2:6],axis=0,prepend=0)
            for i in range(1,len(x)): bits[i]=np.maximum(bits[i-1]+d[i],0)
            under=bits.min(1)<=10+.3*h
            cap=(s>=2.94)&(h>=9); now=(x[:,1]>=2.94+.04*h)&(h>=9)
            o.append([now.mean(),cap.mean(),(now&under).mean(),(cap&under).mean()])
        print(at,w,'gate now %.0f%%, capped %.0f%%; with the line %.0f%%, %.0f%%'%tuple(100*np.mean(o,0)))
