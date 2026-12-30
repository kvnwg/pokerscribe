import math,collections,os
d='/tmp/claude-0/s/282461850612/scratchpad/brk/count/'
g=math.log(19)
tot=collections.defaultdict(list)
for f in sorted(os.listdir(d)):
    if not f.endswith('.odds'): continue
    k,n=f[:-5].split('-'); n=int(n)
    S=collections.defaultdict(dict)
    for l in open(d+f):
        s,h,me,ab,o,p=l.split(); S[(int(s),int(h),int(me))][int(ab)]=float(o)
    out=collections.defaultdict(list); price=[]; at=collections.defaultdict(list); od=[]
    for (s,h,me),x in S.items():
        mates=[a for a in range(1,n+1) if a!=me]
        r=sum(x[a]>=g for a in mates)/len(mates)
        out['all'].append(r); out[(h-1)//100].append(r)
        many=1+sum(x[a]<g for a in x if a not in(me,0)); at[(h-1)//50].append(many)
        if h>50: price.append(1/many**2)
        if h==100: od+= [x[a] for a in mates]
    od.sort(); q=lambda p:od[int(p*(len(od)-1))]
    print(f"{k:8} {n} of ours: a mate ruled out {100*sum(out['all'])/len(out['all']):.1f}% of the hands (hands 1-100 {100*sum(out[0])/len(out[0]):.1f}, 101-200 {100*sum(out[1])/len(out[1]):.1f}, 201-300 {100*sum(out[2])/len(out[2]):.1f}); counted, by 50 hands: "+' '.join(f'{sum(v)/len(v):.2f}' for _,v in sorted(at.items()))+f"; mean 1/m2 from hand 51 {sum(price)/len(price):.3f} (right count {1/n**2:.3f}); a mate's odds at hand 100: 10/50/90/99% {q(.1):.1f} {q(.5):.1f} {q(.9):.1f} {q(.99):.1f}")
