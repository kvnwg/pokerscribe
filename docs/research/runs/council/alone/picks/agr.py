from two import rows; import numpy as np, sys
O=sys.argv[1]
for w in ('trap-all','trap6'):
    x,y,p,g=rows(O,'storms100',w),rows('dis','storms100',w),rows('dis','plain',w),rows('dis','gives6',w); k=sorted(set(x)&set(y)&set(p)); one=lambda v:'%+.3f ± %.3f'%(v.mean(),v.std(ddof=1)/len(v)**.5); f=lambda a,b:one(np.array([a[i]-b[i] for i in k]))
    if k: print(w,len(k),O,'strike after storms',f(x,p),'| B',f(y,p),'| less B',f(x,y),'| B after gives:6',f(g,p))
