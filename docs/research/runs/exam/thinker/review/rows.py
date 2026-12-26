import json,math,glob,os,random
D=os.environ.get('ROWS',os.path.dirname(os.path.abspath(__file__))+'/rows')+'/'   # the helpers' rows: strangers-2, copies-2, formula-2, amateur-2, learned-2 (.jsonl)
def hands(f):
    out=[];n=0
    for l in open(D+f+'.jsonl'):
        r=json.loads(l); n+=r['hands']; out+= [(h[0]/100,h[1],h[2]/100,h[3]/100) for h in r['each'][0]]
    return n,out
def tails(f):
    n,h=hands(f)
    x=[a[2] for a in h]; m=sum(x)/n; s2=sum(a*a for a in x)/n-m*m
    k4=sum((a-m)**4 for a in x)/n; k3=sum((a-m)**3 for a in x)/n
    top=sorted((abs(a) for a in x),reverse=True)
    print(f"{f:12} n {n} mean {100*m:+.2f} spread {s2**.5:.2f} skew {k3/s2**1.5:+.1f} kurt {k4/s2/s2:.0f} biggest {[round(v,1) for v in top[:8]]} top10 share {sum(v*v for v in top[:10])/sum(v*v for v in x):.0%}")
    # Hill
    for k in (20,50,100): print('   hill',k, round(k/sum(math.log(top[i]/top[k]) for i in range(k)),2), end='')
    print()
    # small pots looked at less often
    for W in (10,20,30,40):
        t=sum(a[1] for a in h); T=sum(a[1]*min(1,a[0]/W) for a in h)
        q=sum(a[2]**2 for a in h); Q=sum(a[2]**2/min(1,a[0]/W) for a in h)
        print(f"   whole_from {W}: thinking x{T/t:.2f} variance x{Q/q:.2f} product {T/t*Q/q:.2f}")
if __name__=='__main__':
    for f in ('strangers-2','copies-2','formula-2','amateur-2','learned-2'): tails(f)
