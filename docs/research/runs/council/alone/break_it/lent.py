import sys; sys.path.insert(0,'.')  # paper.py and rows/: bold/safety and bold/rented/rows.tar.xz of claude/bold-rented-1
from paper import Paper, form_of
R='rows/rented/safety/pay/'
five=Paper(R+'five'); weak=Paper(','.join(R+k for k in('formula','amateur','learned')))
one,all5=(.227,.059),(.206,.024)
def st(n):
    w=(5-n)/4; return n*(w*one[0]+(1-w)*all5[0]), n*(w*one[1]+(1-w)*all5[1])
for n in (2,3,4,5):
    s,e=st(n); cs=[60,60/n,60/n**2]
    f=form_of(f'x,many={n},pays={.19*n},credit=60,strike={s:.3f}/{e:.3f},books=0.120/0.020')
    for who,p in ([('weak',weak)] if n<5 else [])+[('five',five)]:
        x=p.worth(f,False,cs)
        print(n,who,' '.join(f'credit {c:.1f}: {a:+.1f} ({b:+.1f})' for c,(a,b,_) in zip(cs,x)),flush=True)
        if who=='weak' or n==5:
            print('   names, worst T: ',' '.join(f'credit {c:.1f}: {max((p.best(f,credits=[c],hands=T)[0][0]*T/(T+10),T+10) for T in (12,15,20,30,50,90,190,290))[0]:.1f}' for c in cs),flush=True)
