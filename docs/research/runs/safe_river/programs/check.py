"""The shared ways (file, known=0.01, real hands, today's search) digit for digit as in the strong_guess rows."""
import json,sys
def load(f): return {(r["number"],x["deal"],i):x for r in map(json.loads,open(f)) for i,x in enumerate(r["rivers"])}
new,old,k=load(sys.argv[1]),load(sys.argv[2]),int(sys.argv[3])
both=sorted(set(new)&set(old)); bad=0
for q in both:
    a,b=new[q],old[q]
    ok=a["values"][:k]==b["values"][:k] and a["pot"]==b["pot"] and ("attack" not in a or not a["attack"] or a["attack"][:k]==b["attack"][:k])
    bad+=not ok
    if not ok and bad<4: print(q,a["values"][:k],b["values"][:k], a.get("attack",[])[:k], b.get("attack",[])[:k])
print(len(new),"rivers new,",len(old),"old,",len(both),"in both,",bad,"differ")
