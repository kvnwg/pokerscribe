import csv,sys,statistics as st
# after a hand in which he opened a shut gate: how far above the line the notes are, and how many hands pass until they are under it again; and what each kind of hand does to the notes
from collections import defaultdict
for f in sys.argv[1:]:
    r=list(csv.DictReader(open(f))); n=len(r); D=defaultdict(list); over=[]; wait=[]
    for j in range(n-1):
        if r[j+1]['session']!=r[j]['session']: continue
        a,b=float(r[j]['high']),float(r[j+1]['high']); w=r[j]['want']; D[w,a>=0].append(b-a)
        if a<0<=b and w=='1':
            over.append(b); k=j+1
            while k<n and r[k]['session']==r[j]['session'] and float(r[k]['high'])>=0: k+=1
            wait.append(k-j-1)
    print('/'.join(f.split('/')[-4:-1]),'crossings %d: %.1f above the line after it, %.0f hands (median %.0f) until under it'%(len(over),st.mean(over or [0]),st.mean(wait or [0]),st.median(wait or [0])),{f"{ {'0':'other','1':'good','2':'weak','3':'short','4':'over'}[k[0]]}{'+' if k[1] else '-'}":(len(v),round(st.mean(v),2)) for k,v in sorted(D.items())})
