"""D of BREAK_IT.md: one, two and five of ours read the same way. python last.py FOLDER [FOLDER_OF_B]: the second one gives the strikes pooled with B's."""
import sys; from read import *
top=Path(sys.argv[1]); K=('formula','amateur','learned'); cells={}
for n in (1,2): cells[n]=[(read(top/f'b-new-{n}-trap-all'/k),read(top/f'b-file-{n}-trap-all'/k)) for k in K]
cells[5]=[(read(top/'five-new'),read(top/'five-file'))]
weak=[z for n in (1,2) for x,y in cells[n] for z in opened(x,y)]
if len(sys.argv)>2:
    b=Path(sys.argv[2]); weak+=[z for n in (2,3) for k in K for z in opened(read(b/f'b-new-{n}-trap-all'/k),read(b/f'b-file-{n}-trap-all'/k))]
pool=ratio([z[0] for z in weak],[z[1] for z in weak]); print('weak tables, pooled: an open council loses %+.3f ± %.3f a hand'%pool)
for n,c in cells.items():
    z=[o for x,y in c for o in opened(x,y)]; H=sum(len(s) for x,_ in c for s in x.values()); o=sum(v[1] for v in z)/H; s=ratio([v[0] for v in z],[v[1] for v in z])
    chips=tell([100*a/h for x,y in c for a,_,h in pairs(x,y)]); shut=tell([v[2] for v in z]); cnt=[h[3] for x,_ in c for q in x.values() for h in q if h[3]]
    p=pool if n<5 else s
    print(f"{n} of ours: {len(z)} sessions, open {o:.2f} ({o/n:.0%}), counted {sum(cnt)/max(1,len(cnt)):.2f}; its own strike {s[0]:+.3f} ± {s[1]:.3f}: takes {100*o*s[0]:+.1f} ± {100*o*s[1]:.1f}; pooled {100*o*p[0]:+.1f} ± {100*o*p[1]:.1f}; in chips {chips[0]:+.1f} ± {chips[1]:.1f}; shut hands {shut[0]:+.0f} ± {shut[1]:.0f} blinds a session")
