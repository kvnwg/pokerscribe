"""From a pilot: the spread of a price between decisions and within the deals, and what follows for the number of deals. Shows no mean."""
import sys,math
f=sys.argv[1]; D=int(sys.argv[2]); hands=0; asked=0; v=[]; e=[]; cost=[]; own=[]
for x in open(f):
    c=x.strip().split(",")
    if c[0]=="whole": hands+=int(c[2]); asked+=int(c[3]); continue
    k=(len(c)-9)//4                      # councils: move, worth, error, ms each; 8 words before, 1 after
    m=c[8:8+k]; w=[float(a) for a in c[8+k:8+2*k]]; er=[float(a) for a in c[8+2*k:8+3*k]]
    v.append(w[1]-w[0]); e.append(er[1]); own.append(sum(map(float,c[8+3*k:8+4*k]))); cost.append(float(c[-1])/D)
n=len(v); mean=sum(v)/n; tot=sum((a-mean)**2 for a in v)/(n-1); within=sum(a*a for a in e)/n; sw=within*D; sb=max(tot-within,0.01)
per=n/hands; fixed=sum(own)/n*asked/n/1e3; c1=sum(cost)/n/1e3
print(f"{hands} hands, {n} differ ({100*per:.0f} in 100), own moves {fixed:.2f} s a differing move, a deal {c1:.3f} s; between {math.sqrt(sb):.2f} bb, one deal {math.sqrt(sw):.2f} bb")
for d in (8,16,24,32,48,64,100,200):
    var=sb+sw/d; se=lambda N:100*math.sqrt(var*per/N); core=per*300*(fixed+d*c1)
    N=per*1e4*var/0.6**2                 # hands for an error of 0.6
    print(f"  {d:4} deals: {core:6.0f} core s a session, error 0.6 after {N/300:5.0f} sessions = {N/300*core/3600/4:5.1f} h on 4 cores; at 64 sessions {se(64*300):.2f}")
