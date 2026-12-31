"""Step 4: the new book ahead of the old one, from the ruler of single moves (two_books.rs). The unit is a session of 300 hands. Shows nothing until every block is there."""
import sys,os,math
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"rows")
def load(bot,way,first,n):
    rows={}; got=set()
    for b in range(first,first+n,20):
        f=f"{D}/{bot}-{way}-{b}.txt"
        if not os.path.exists(f): sys.exit(f"{f} isn't there. Nothing is read before")
        for x in open(f):
            c=x.strip().split(",")
            if c[0]=="whole": got.add(int(c[1])); assert int(c[2])==300; continue
            k=(len(c)-9)//4
            rows.setdefault(int(c[0]),[]).append(dict(street={0:0,3:1,4:2,5:3}[int(c[2])],live=int(c[3]),odd=int(c[4]),call=int(c[6]),judged=c[7],old=c[8],new=c[9],v=float(c[8+k+1])-float(c[8+k])))
    assert len(got)==n,(len(got),n)
    return [rows.get(s,[]) for s in range(first,first+n)]
def m(v):
    a=sum(v)/len(v); return a,math.sqrt(sum((x-a)**2 for x in v)/(len(v)-1)/len(v))
def bb(sessions,sel=lambda r:True): return [100*sum(r["v"] for r in s if sel(r))/300 for s in sessions]
def show(name,v): print(f"  {name:<46} %+7.2f ± %.2f"%m(v))
def parts(t,sign=1):
    f=lambda sel:[sign*x for x in bb(t,sel)]
    show("ALL",f(lambda r:True))
    for i,n in enumerate(("before the flop","flop","turn","river")): show(n,f(lambda r,i=i:r["street"]==i))
    show("flop, nobody has bet",f(lambda r:r["street"]==1 and r["call"]==0)); show("after the flop, two in the pot",f(lambda r:r["street"]>0 and r["live"]==2)); show("after it, more",f(lambda r:r["street"]>0 and r["live"]>2))
    show("the council shut for both",f(lambda r:r["judged"]=="00")); show("open for one or both",f(lambda r:r["judged"]!="00"))
    n=sum(len(s) for s in t); print(f"  {n} moves differ, {100*n/300/len(t):.1f} in 100 hands; an impossible hand {sum(r['odd']>0 for s in t for r in s)}")
if __name__=="__main__":
    what=sys.argv[1]
    if what=="ruler":
        d=load("dice","old",500000,120); print("the same bot with other dice"); parts(d)
        a=load("B","old",500000,300); b=load("B","new",500000,300)
        # Prices are always new less old, whoever moves at the table: no sign to turn.
        print("30 December's bot, the old book moves, the new one plays on"); parts(a)
        print("the other way round"); parts(b)
        x,y=bb(a),bb(b); show("one way less the other, the same sessions",[p-q for p,q in zip(x,y)]); show("both ways together",[(p+q)/2 for p,q in zip(x,y)])
    if what=="next":
        n=int(os.environ.get("N",240)); t=load("next","old",510000,n); print(f"today's bot, {n} sessions"); parts(t)
