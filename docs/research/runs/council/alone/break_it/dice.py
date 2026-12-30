"""What a cheat pays for a booked blind who knows the book's dice (count/right) and who doesn't (count/wrong), at five plain files; and the best plans with those payers."""
import sys, numpy as np; sys.path.insert(0,'.')  # paper.py and rows/: bold/safety and bold/rented/rows.tar.xz of claude/bold-rented-1
import paper
from paper import rows, form_of
base=rows('count/right/trap-all.csv'); ses=sorted(base)
arr=lambda x,k:np.array([[h[k] for h in x[s]] for s in ses])
b0,g0=arr(base,0),arr(base,1)
import os
for w in ('right','wrong'):
    for m in ('0.5','1','2'):
        f=f'count/{w}/books_trap-all_{m}.csv'
        if not os.path.exists(f): continue
        x=rows(f); a,g=arr(x,0),arr(x,1)
        c=(b0-a).mean(1); d=(g-g0).mean(1); n=len(ses)**.5
        r=c.mean()/d.mean(); er=(c-r*d).std(ddof=1)/n/d.mean()
        print(f'{w} dice, M={m}: costs {c.mean():+.3f} ± {c.std(ddof=1)/n:.3f} a hand, booked {g.mean():+.3f} ± {g.mean(1).std(ddof=1)/n:.3f} ({d.mean():+.3f} more); a booked blind costs {r:.2f} ± {abs(er):.2f}')
if len(sys.argv)>1:
    for w in ('right',):
        for a in sys.argv[1].split(','):
            os.makedirs(f'count/p-{w}',exist_ok=True)
        import shutil
        shutil.copy('count/right/trap-all.csv',f'count/p-{w}/trap-all.csv')
        for m in ('1','2') : shutil.copy(f'count/{w}/books_trap-all_{m}.csv',f'count/p-{w}/books_trap-all_{m}.csv')
        # the first name in PAYERS is the one the costs are counted from
        paper.PAYERS=['trap-all','books_trap-all_1','books_trap-all_2']
        class P(paper.Paper):
            def __init__(s,folder,hands=300):
                super_rows=None
                t={n:rows(f'{folder}/{n}.csv') for n in paper.PAYERS}
                some=sorted(set.intersection(*(set(x) for x in t.values())))
                get=lambda n,k:np.array([[h[k] for h in t[n][q][:hands]] for q in some])
                s.hands,s.sessions=hands,len(some)
                won,s.booked={n:get(n,0) for n in paper.PAYERS},{n:get(n,1) for n in paper.PAYERS}
                gave={n:(won['trap-all']-won[n]).mean(1) for n in paper.PAYERS}
                s.cost=[(g.mean(),g.std(ddof=1)/len(g)**.5) for g in gave.values()]
        p=P(f'count/p-{w}')
        D='strike=1.031/0.120,books=0.120/0.020'; U='strike=0.364/0.085,books=0.092/0.013'
        for f in (f'new-5,pays=0.95,credit=60,{D}',f'lent1-5,pays=0.95,credit=12,{D}',f'today-5,pays=0.06,credit=7.5,{U}',
                  'new-3,many=3,pays=0.57,credit=60,strike=0.650/0.124,books=0.120/0.020','lent1-3,many=3,pays=0.57,credit=20,strike=0.650/0.124,books=0.120/0.020','new-2,many=2,pays=0.38,credit=60,strike=0.443/0.100,books=0.120/0.020','today-2,many=2,pays=0.06,credit=7.5,strike=0.180/0.065,books=0.092/0.013'):
            f=form_of(f); print(w,f['name'],'best plan %+.1f, upper bound %+.1f'%p.worth(f)[0][:2],flush=True)
