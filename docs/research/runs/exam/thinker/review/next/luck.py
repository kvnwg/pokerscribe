"""How often 'a clear win at the weak tables, in both tests' comes by luck alone, or misses, when the noise is the real one: rivers of the guess's own test
drawn again and again, weighed as the exam does. Mean taken out in two ways."""
import gzip, json, os, sys
import numpy as np
R=sys.argv[1]      # next_spread.json.gz, claude/exam-thinker-1
got=json.load(gzip.open(R)); H=got["hands"]
rng=np.random.default_rng(1319401)
T={"formula":1,"amateur":2,"learned":1}
def draws(table, hands, n, how):
    r=np.array([(f,v) for f,_,v in got["rivers"][table]],float)
    p=np.minimum(1,r[:,0]/2000); v=r[:,1]
    w=v/p
    true=v.sum()/H               # chips a hand = bb/100
    S=hands//300
    M=np.empty(n);E=np.empty(n)
    lam=len(r)/H*300             # rivers a session
    # chance of a river being looked at: p; draw only looked-at ones
    q=p/p.sum(); lam_seen=lam*p.mean()
    for i in range(n):
        k=rng.poisson(lam_seen,S); tot=k.sum()
        j=rng.choice(len(r),tot,p=q)
        x=w[j]
        if how=="sign": x=x*rng.choice([-1,1],tot)
        s=np.bincount(np.repeat(np.arange(S),k),x,S)/300
        if how=="shift": s=s-true
        M[i]=s.mean(); E[i]=s.std(ddof=1)/np.sqrt(S)
    return M,E,true
n=int(sys.argv[2]) if len(sys.argv)>2 else 4000
for hands in (100_000,200_000,400_000):
    for how in ("as it is","shift","sign"):
        got_={t:draws(t,hands*k,n,how) for t,k in T.items()}
        m=sum(x[0] for x in got_.values())/3; e=np.sqrt(sum(x[1]**2 for x in got_.values()))/3
        z=m/e; a=(z>=2.5).mean(); lo=(z<=-2.5).mean()
        true=sum(x[2] for x in got_.values())/3*(how=="as it is")
        print(f"{hands:,} {how:9s} mean {m.mean():+.3f} (true {true:+.3f}) sd {m.std():.4f} mean error said {e.mean():.4f}; z>=2.5 once {100*a:.2f}% -> twice {100*a*a:.3f}%; z<=-2.5 once {100*lo:.2f}%"
              +"; "+", ".join(f"{t} sd {x[0].std():.3f} said {x[1].mean():.3f}" for t,x in got_.items()),flush=True)
