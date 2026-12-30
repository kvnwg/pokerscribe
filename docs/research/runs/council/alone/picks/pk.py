import csv,sys,statistics as st
W=[3.85,2.48,2.02,.55,.55,.55,0,0,0,0]   # what a strike with cards of each tenth brings against the mean one (first rented job, five open councils, three groups)
def load(f): return list(csv.DictReader(open(f)))
def read(f,price,few,pays):
    r=load(f); n=len(r); S=len({x['session'] for x in r}); fl=lambda k,j:float(r[j][k] or 0)
    ch=[0.0]*n                                  # the part of our councils that charged him in the hand
    for j in range(n-1):
        if r[j+1]['session']!=r[j]['session']: continue
        if pays: ch[j]=fl('charged',j)/(pays*few)
        else: ch[j]=min(1,max(0,(fl('account',j)+max(0,fl('booked',j))-fl('account',j+1))/price)) if fl('account',j)>=price*.99 and (fl('open',j)>0 or fl('want',j)==1) else 0
    good=[int(x['tenth'])<3 for x in r]
    return r,n,S,ch,good,fl
def line(f,form,few):
    price,pays={('T',5):(.30,0),('T',2):(.12,0),('B',5):(4.75,.19),('B',2):(.76,.19)}[form,few]
    r,n,S,ch,good,fl=read(f,price,few,pays)
    G=sum(ch[j] for j in range(n) if good[j])/S; A=sum(ch)/S
    w=[r[j]['want'] for j in range(n)]
    shut=[j for j in range(n) if w[j]=='1' and fl('high',j)<0 and fl('paid',j)>0]
    weak=[j for j in range(n) if w[j]=='2']
    print('%-22s charged %.1f an evening, good %.0f%%: %.3f of the roof (all alike %.3f); wanted and shut %.1f, opened %.0f%%; own cost %.1f, weak hands %.1f; over from hand %s; won %+.2f; notes'%('/'.join(f.split('/')[-4:-1]),A,100*G/max(A,1e-9),sum(ch[j]*W[int(r[j]['tenth'])] for j in range(n))/S/300,A/300,len(shut)/S,100*sum(ch[j]>0 for j in shut)/max(1,len(shut)),sum(fl('cost',j) for j in range(n))/n*100,len(weak)/S,[min([int(x['hand']) for x in r if x['session']==s and x['want']=='4'] or [300]) for s in sorted({x['session'] for x in r})][:4],st.mean(fl('won',j) for j in range(n))),[round(st.mean(fl('high',j) for j in range(n) if int(r[j]['hand'])==h),1) for h in (20,50,100,150,200,290)])
if __name__=='__main__':
    for f in sys.argv[1:]:
        k=f.split('/')[-2]; line(f,k[0],int(k[1]))
