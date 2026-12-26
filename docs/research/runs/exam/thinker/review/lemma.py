"""The reviewer's own proof by counting, on a small three-handed game with random players, exact fractions of every deal and every move.
Game: 3 players, 5 cards of 5 ranks (one each), ante 1, one round: check or bet 1 (pot-size choice: bet 1 or bet 2), others fold/call, one raise.
All strategies are random tables. Checks the sum over forks against the plain difference, for every case the plan uses."""
import itertools, random, functools
R=random.Random(5)
N=3; CARDS=range(5)
class Pol:                       # a random table: chances by (seat, card, history, notes)
    def __init__(s,seed): s.seed=seed; s.t={}
    def __call__(s,seat,card,h,n,notes=0):
        k=(seat,card,h,notes)
        if k not in s.t:
            r=random.Random(hash((s.seed,)+k)); x=[r.random()**3+0.01 for _ in range(n)]; t=sum(x); s.t[k]=[y/t for y in x]
        return s.t[k]
def state(h):
    """h: tuple of moves. Returns (seat to act or None, committed, folded, moves)"""
    com=[1]*N; fold=[False]*N; bet=0; last=None; acted=0; seat=0; raises=0
    toact=[0,1,2]
    i=0
    while toact:
        seat=toact.pop(0)
        if i==len(h): return seat,com,fold,(['x','b','B'] if bet==0 else ['f','c']+(['r'] if raises==0 else []))
        m=h[i]; i+=1
        if m in 'bB': bet=1 if m=='b' else 2; com[seat]=1+bet; toact=[(seat+1)%3,(seat+2)%3]
        elif m=='r': raises=1; bet*=2; com[seat]=1+bet; toact=[s for s in ((seat+1)%3,(seat+2)%3) if not fold[s]]
        elif m=='c': com[seat]=1+bet
        elif m=='f': fold[seat]=True
        if sum(fold)==2: break
    return None,com,fold,[]
S=functools.lru_cache(None)(state)
def pay(h,cards,me):
    _,com,fold,_=S(h); live=[s for s in range(N) if not fold[s]]; w=max(live,key=lambda s:cards[s])
    return (sum(com) if w==me else 0)-com[me]
def value(h,cards,pols,me):
    seat,_,_,mv=S(h)
    if seat is None: return pay(h,cards,me)
    p=pols[seat](seat,cards[seat],h,len(mv))
    return sum(q*value(h+(m,),cards,pols,me) for q,m in zip(p,mv))
deals=list(itertools.permutations(CARDS,3))
def mean(pols,me): return sum(value((),c,pols,me) for c in deals)/len(deals)
def forks(bot,file,seats,me,look=None,skip_later=False):
    """Hands go by `bot` (all seats); at each decision of a seat in `seats` the bot's mix less the file's is priced with `file` in every seat on.
    look(h): the chance a hand is looked at once it has this history; it then counts 1/look."""
    tot=0
    def go(h,c,reach,w,done):
        nonlocal tot
        seat,com,fold,mv=S(h)
        if seat is None: return
        p=bot[seat](seat,c[seat],h,len(mv))
        if look and len(h)==2 and w==1:        # "the flop": looked at by the pot so far
            q=look(sum(com)); w=1/q; reach*=q
        if seat in seats:
            f=file[seat](seat,c[seat],h,len(mv))
            d=[a-b for a,b in zip(p,f)]
            if not (skip_later and done): tot+=reach*w*sum(x*value(h+(m,),c,file,me) for x,m in zip(d,mv)); done=True
        for q,m in zip(p,mv): go(h+(m,),c,reach*q,w,done)
    for c in deals: go((),c,1/len(deals),1,False)
    return tot
def averaged(bot,file,seats,me,think=None):
    """The same with everybody's cards redrawn at each fork by their chances of the moves so far (folded seats keep theirs). `think`: whose chances
    are believed for the others; the true ones if None."""
    think=think or bot; tot=0
    def weight(h,s,card):
        w=1
        for i in range(len(h)):
            seat,_,_,mv=S(h[:i])
            if seat==s: w*=(bot if s in seats else think)[s](s,card,h[:i],len(mv))[mv.index(h[i])]
        return w
    @functools.lru_cache(None)
    def term(h,keep):            # keep: ((seat,card),...) of the folded
        seat,_,_,mv=S(h); num=den=0; k=dict(keep)
        for c in deals:
            if any(c[s]!=x for s,x in k.items()): continue
            w=1
            for s in range(N):
                if s not in k: w*=weight(h,s,c[s])
            p=bot[seat](seat,c[seat],h,len(mv)); f=file[seat](seat,c[seat],h,len(mv))
            num+=w*sum((a-b)*value(h+(m,),c,file,me) for a,b,m in zip(p,f,mv)); den+=w
        return num/den
    def go(h,c,reach):
        nonlocal tot
        seat,_,fold,mv=S(h)
        if seat is None: return
        if seat in seats: tot+=reach*term(h,tuple((s,c[s]) for s in range(N) if fold[s]))
        for q,m in zip(bot[seat](seat,c[seat],h,len(mv)),mv): go(h+(m,),c,reach*q)
    for c in deals: go((),c,1/len(deals))
    return tot
B,F,O,O2,AB,AF,W=(Pol(x) for x in ('bot','file','other','other2','att-bot','att-file','wrong'))
def line(name,true,got): print(f"{name:78} plain {true:+.12f}  forks {got:+.12f}  apart {got-true:+.1e}")
for me in range(3):
    b=[O,O,O2]; f=list(b); b[me]=B; f[me]=F
    t=mean(b,me)-mean(f,me); line(f"one bot in seat {me} among two others",t,forks(b,f,{me},me))
    line("   everybody's cards averaged by their chances",t,averaged(b,f,{me},me))
    line("   small pots looked at less often, counted more",t,forks(b,f,{me},me,look=lambda pot:min(1,pot/9)))
    line("   WRONG ON PURPOSE: only the first changed move of a hand",t,forks(b,f,{me},me,skip_later=True))
    wrong=list(b); 
    for s in range(3):
        if s!=me: wrong[s]=W
    line("   WRONG ON PURPOSE: averaged by chances the others don't have",t,averaged(b,f,{me},me,think=wrong))
for me in range(3):
    b=[B]*3; f=[F]*3; b[me]=O; f[me]=O; t=mean(b,me)-mean(f,me)
    line(f"the other seating: one other in seat {me} among bots, its chips count",t,forks(b,f,{0,1,2}-{me},me)); line("   averaged",t,averaged(b,f,{0,1,2}-{me},me))
    b[me]=AB; f[me]=AF; t=mean(b,me)-mean(f,me)
    line(f"an attacker in seat {me} who knows whom he plays",t,forks(b,f,{0,1,2},me)); line("   WRONG ON PURPOSE: his own changed moves left out",t,forks(b,f,{0,1,2}-{me},me))
