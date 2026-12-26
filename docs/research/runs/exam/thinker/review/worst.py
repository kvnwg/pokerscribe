"""How the file's gain can carry thinking that loses, and what a rule 'thinking wins by itself' does to good ones."""
from exams import *
def two(file,think,n=100000,nt=100000,turned=1.06,wv=1.75,filese=.2,reps=20000,own=False):
    f=math.sqrt(wv); n1=n/2
    fs=file+filese*rng.normal(size=(reps,2,1)); fw=file+filese*rng.normal(size=(reps,2,1))
    es=100*f*math.sqrt((STR**2).sum()/n1)/4; ew=100*f*math.sqrt((WEAK**2).sum()/n1)/3
    s=think+es*rng.normal(size=(reps,2)); w=think+ew*rng.normal(size=(reps,2))
    a=(s+fs[:,:,0])/math.hypot(es,filese); b=(w+fw[:,:,0])/math.hypot(ew,filese)
    win=(a>=2.5).all(1)|(b>=2.5).all(1)
    if own: win&=((s/es>=2.5).all(1)|(w/ew>=2.5).all(1))
    lim=(s.mean(1)+fs.mean((1,2))-1.96*math.hypot(es,filese)/2**.5>-.75)&(w.mean(1)+fw.mean((1,2))-1.96*math.hypot(ew,filese)/2**.5>-2)
    return 100*(win&lim).mean()
for file,think in ((2,-1),(1.5,-.5),(3,-1.5),(2,0),(0,2),(1,1)): print(f"file {file:+}, thinking {think:+}: gets through {two(file,think):.0f} of 100; if thinking must win by itself {two(file,think,own=True):.0f}")
