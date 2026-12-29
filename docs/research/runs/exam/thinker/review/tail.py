import json,math,sys
import numpy as np
from rows import hands
rng=np.random.default_rng(1319417)
U=2.0
class T:
    """One table's hands: small ones as a normal body, large ones from a cut-off power law fitted to the rows; `W`: pots under W bb looked at less often."""
    def __init__(s,f,W=0,alpha=None,cap=200.):
        n,h=hands(f); s.n=n
        x=np.array([a[2] for a in h]); pot=np.array([a[0] for a in h]); s.raw=100*x.sum()/n
        w=1/np.minimum(1,pot/W) if W else np.ones(len(x))
        t=np.abs(x)>U
        s.p=t.sum()/n; top=np.abs(x[t]); s.alpha=alpha or min(3,t.sum()/np.log(top/U).sum()); s.cap=cap
        s.w=w[t]; s.up=(x[t]>0).mean(); s.mw=0
        # body: kept with 1/w, counted w times
        b=x[~t]; s.bv=(b*b*w[~t]).sum()/n; s.body=b.sum()/n
        u=rng.random(400000); big=s.size(u); s.mean_tail=big.mean()
        s.mean=s.body+s.p*s.mean_tail*(2*s.up-1)
        s.var=s.bv+s.p*(big**2).mean()*s.w.mean()
        s.emp=math.sqrt((x*x*w).sum()/n)
    def size(s,u):
        c=1-(U/s.cap)**s.alpha
        return U*(1-u*c)**(-1/s.alpha)
    def draw(s,n,reps):
        """sum and sum of squares of n hands, centred at 0, reps times"""
        S=np.empty(reps);Q=np.empty(reps)
        for i in range(reps):
            w=s.w[rng.integers(0,len(s.w),rng.poisson(n*s.p))]; w=w[rng.random(len(w))<1/w]
            v=s.size(rng.random(len(w)))*np.where(rng.random(len(w))<s.up,1,-1)*w
            S[i]=v.sum();Q[i]=(v*v).sum()
        g=rng.normal(size=reps)*math.sqrt(s.bv*n)
        return S+g+(s.body-s.mean)*n, Q+s.bv*n
def se(S,Q,n): return np.sqrt(np.maximum(Q/n-(S/n)**2,1e-12)/n)
def pooled(tables,n,reps):
    m=0;v=0
    for t in tables:
        S,Q=t.draw(n,reps); m=m+100*S/n; v=v+(100*se(S,Q,n))**2
    k=len(tables); return m/k,np.sqrt(v)/k
if __name__=='__main__':
    reps=20000
    for W in (0,20):
        c,a=T('copies-2',W),T('strangers-2',W); w=[T(x+'-2',W) for x in ('formula','amateur','learned')]
        for t,nm in zip([c,a]+w,('copies','strangers','formula','amateur','learned')): print(f"W {W} {nm:9} fitted spread {math.sqrt(t.var):.2f} rows' own {t.emp:.2f} tail share {t.p:.4f} power {t.alpha:.2f} up {t.up:.2f}")
        for n in (2500,12500,50000):
            for nm,ts in (('strong',[c,a,a,a]),('weak',w)):
                m,e=pooled(ts,n,reps); z=m/e
                hi=(z>=2.5).mean(); lo=(z<=-2.5).mean(); hh=(z>=3.5).mean()
                print(f"  {n:6} hands a table and test, {nm:6}: P(z>=2.5) {hi:.4f} (normal 0.0062), twice {hi*hi:.1e} (3.9e-05); z<=-2.5 {lo:.4f}; z>=3.5 {hh:.5f} (0.00023); true error {m.std():.3f}, mean said {e.mean():.3f}, too small by a quarter in {(e<0.75*m.std()).mean():.3f}")
