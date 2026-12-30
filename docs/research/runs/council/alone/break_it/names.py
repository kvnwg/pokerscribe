"""New names: what somebody takes from five and from two of ours in 100 hands who comes back under a new name after T hands, the first 10 of each name spent on opening the gate."""
import sys; sys.path.insert(0,'.')  # paper.py and rows/: bold/safety and bold/rented/rows.tar.xz of claude/bold-rented-1
from paper import Paper, form_of
R='rows/rented/safety/pay/'
five=Paper(R+'five'); weak=Paper(','.join(R+k for k in('formula','amateur','learned')))
D=lambda s,e:f'strike={s:.3f}/{e:.3f},books=0.120/0.020'; U=lambda s,e:f'strike={s:.3f}/{e:.3f},books=0.092/0.013'
for name,p,f in [('new five',five,'n,many=5,pays=0.95,credit=60,'+D(1.031,.12)),('new five, credit 30',five,'n,many=5,pays=0.95,credit=30,'+D(1.031,.12)),('new five, credit 15',five,'n,many=5,pays=0.95,credit=15,'+D(1.031,.12)),('today five',five,'n,many=5,pays=0.06,credit=7.5,'+U(.364,.085)),
 ('new two',weak,'n,many=2,pays=0.38,credit=60,'+D(.443,.1)),('today two',weak,'n,many=2,pays=0.06,credit=7.5,'+U(.180,.065)),('new one',weak,'n,many=1,pays=0.19,credit=60,'+D(.227,.059)),('today one',weak,'n,many=1,pays=0.06,credit=7.5,'+U(.096,.038))]:
    fo=form_of(f); best=[(100*p.best(fo,hands=T)[0][0]*T/100/(T+10),T+10) for T in (12,15,20,30,50,90,190,290)]
    print(f'{name:22}',', '.join(f'{T}: {v:.1f}' for v,T in best),flush=True)
