"""Changed moves less plain chips in the exam's own rows at weak tables."""
import glob,json,os,sys,collections,numpy as np
def load(folder,part):
    out={}
    for f in sorted(glob.glob(f'{folder}/{part}.*/**/*.jsonl',recursive=True)):
        for l in open(f):
            try: r=json.loads(l)
            except ValueError: continue
            if 'arms' in r: out[r.get('number',r.get('table'))]=r
    return out
if __name__=='__main__':
    for folder in sys.argv[1:]:
        for part in [f'{k}-{t}' for k in('formula','amateur','learned') for t in(1,2)]+['check-bad','check-weak']:
            R=load(folder,part)
            if not R: continue
            n=len(R); a=len(next(iter(R.values()))['arms']); H=next(iter(R.values())).get('hands',300)
            print(os.path.basename(folder),part,n,'x',H,end=' ')
            for i in range(a):
                g=np.array([r['arms'][i]['ways'][1]-r['arms'][i]['chips'] for r in R.values()])/H; w=np.array([r['arms'][i]['ways'][1] for r in R.values()])/H
                print(f'| {w.mean():+6.2f} gap {g.mean():+6.2f} ± {g.std(ddof=1)/n**.5:4.2f}',end=' ')
            print()
