import json,sys,statistics as st
rows=[]
for f in sys.argv[1:]:
    for l in open(f):
        try: rows.append(json.loads(l))
        except Exception: pass
H=sum(r["hands"] for r in rows)
for a in range(len(rows[0]["arms"])):
    A=[r["arms"][a] for r in rows]
    d=sum(x["decisions"] for x in A); th=sum(x["thinking"] for x in A)
    per=[x["ways"][2]/r["hands"] for x,r in zip(A,rows)]; ch=[x["chips"]/r["hands"] for x,r in zip(A,rows)]
    t=sorted(e[1] for r in rows for e in r["each"][a] if e[1]>0.001)
    h=rows[0]["hands"]
    print(a,"tables",len(rows),"hands",H,"decisions",d,"forks",sum(x["forks"] for x in A),"odd",sum(x["odd"] for x in A),"think/hand %.3f a decision %.3f price/hand %.3f"%(th/H,th/max(d,1),sum(x["pricing"] for x in A)/H),
      "win %.2f ± %.2f"%(st.mean(per),st.stdev(per)/len(per)**.5),"spread a hand bb %.2f"%(st.stdev(per)*h**.5/100), "streets",[round(sum(x["streets"][i] for x in A)/H,2) for i in range(4)],"fork s p50/p95/max",[t[int(q*(len(t)-1))] for q in(.5,.95,1)] if t else None)
