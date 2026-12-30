"""Puts the pieces of beside.rs together, each by its sessions. python3 long.py FILE; a line begins with `yes` or `no`: whole rivers or not."""
import re,sys,collections
R=collections.defaultdict(list); N=r'([+-][\d.]+) ± ([\d.]+)'
for l in open(sys.argv[1]):
    m=re.match(rf'(yes|no) (\w+) pair (\d): (\d+) sessions, ruler {N}, chips {N}, ruler less chips {N}',l)
    if m: w,k,p,n,*x=m.groups(); R[w,k,p].append((int(n),*map(float,x)))
def pool(v,i): n=sum(x[0] for x in v); return sum(x[0]*x[i] for x in v)/n,sum((x[0]*x[i+1])**2 for x in v)**.5/n
def beta(rs): d=sum((l/e)**2 for l,g,e in rs); return 100*sum(l*g/e/e for l,g,e in rs)/d,100*d**-.5
S=lambda f:f'{f[0]:+.2f} ± {f[1]:.2f}'
for w in('no','yes'):
    B=[]
    for (a,k,p),v in R.items():
        if a==w: r,c,g=pool(v,1),pool(v,3),pool(v,5); B.append((r[0],*g)); print(f'| {w} | {k}, pair {int(p)+1} | {sum(x[0] for x in v):,} | {S(r)} | {S(c)} | {S(g)} |')
    if B: print(f'| {w} | all | | | | {S((sum(b[1] for b in B)/len(B),sum(b[2]**2 for b in B)**.5/len(B)))} | stretch {S(beta(B))} parts in 100 |')
