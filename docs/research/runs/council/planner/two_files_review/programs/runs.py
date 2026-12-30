import sys; sys.path.insert(0,'.')
import read_copy as R, numpy as np
paper=R.Paper("../payers,../payers2")
S=(0,0)
F={"V0 0.06":(.06,7.5,.298,R.NEVER,0),"V2= 0.12":(.12,5,.623,R.NEVER,0),"T td20 0.09":(.09,7.5,.417,.05,.134),"T gr20 0.12":(.12,7.5,.584,.12-1e-9,.365),"V td20 0.15":(.15,5,.742,.05,.134),"V gr20 0.18":(.18,5,.909,.12,.365)}
print("best plan with full freedom, bb/100 (middle), by hands at the table; in brackets big blinds a session")
for name,(P,cr,s,c,t) in F.items():
    out=[]
    for H in (10,25,50,100,300):
        chances=[(-paper.cost[n][0],*paper.steps[n]) for n in paper.names]
        for m in (5,):
            v=100*R.free_plan(chances,m*P,m*c,s,t,H,cr)
            out.append(f"{H}: {v:+5.1f} ({v*H/100:+.1f})")
    print(f"{name:12}", "  ".join(out), flush=True)
print("alone: share of 300 and of the first 100 hands that an account at one price pays for, trap6's bookings")
b=paper.booked["trap6"]
for name,(P,cr,s,c,t) in F.items():
    print(f"{name:12}", *(f"{100*sum(R.use(b[:,:H],P,min(c,1e3),cr,'open first')[:1]):.0f}%" for H in (300,100)), "and FILE2 alone", f"{100*R.use(b,P,min(c,1e3),cr,'open first')[1]:.0f}%")
