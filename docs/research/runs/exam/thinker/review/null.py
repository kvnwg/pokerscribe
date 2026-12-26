"""A bot with no edge anywhere in a made-up whole exam, hands drawn from the helpers' real rows (moved to mean 0), or the same rows mirrored (many small
wins, few big losses: the worst shape), or with fitted heavier tails; small pots looked at less often (20) and counted more. Everything of the win and the limits,
the other seating left out. Counts passes by the normal z and by a t of the 5 or 10 largest hands."""
import sys
from tail import *
def empirical(f,W,mirror):
    n,h=hands(f); x=np.zeros(n); w=np.ones(n)
    x[:len(h)]=[a[2] for a in h]; w[:len(h)]=[1/min(1,a[0]/W) if W else 1 for a in h]
    x=(-1 if mirror else 1)*x; return x-x.mean()*(1), w
class E:
    def __init__(s,f,W,mirror): s.x,s.w=empirical(f,W,mirror)
    def draw(s,n,reps):
        # multinomial counts over the rows; each kept 1 in w and counted w times
        m=len(s.x); lam=n/m/s.w; S=np.empty(reps);Q=np.empty(reps); xw=s.x*s.w
        big=np.argsort(-np.abs(xw))[:600]; small=np.setdiff1d(np.arange(m),big)
        c=rng.poisson(lam[big],size=(reps,len(big))); S=c@xw[big]; Q=c@xw[big]**2
        S=S-0.0; v=(lam[small]*xw[small]**2).sum(); mu=(lam[small]*xw[small]).sum()
        return S+mu+rng.normal(size=reps)*math.sqrt(v), Q+v
reps=60000
for mirror in (0,1):
    for W in (0,20):
        C,A=E('copies-2',W,mirror),E('strangers-2',W,mirror); K=[E(x+'-2',W,mirror) for x in ('formula','amateur','learned')]
        for n in (2500,12500,50000,100000):
            z=[]
            for ts in ([C,A,A,A],K):
                m,e=pooled(ts,n,reps); z.append(m/e)
            p=[(q>=2.5).mean() for q in z]
            print(f"{'mirrored' if mirror else 'as played'} W {W:2} {n:6} hands a table and test: strong {p[0]:.4f} weak {p[1]:.4f} (theory 0.0062); either question twice: 1 in {1/max(1e-9,p[0]**2+p[1]**2):,.0f} (theory 1 in 12,969)")
