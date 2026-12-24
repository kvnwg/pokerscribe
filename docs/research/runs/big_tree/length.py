"""The sums behind PLAN.md's length, price and number scale. python3 length.py prints them; nothing reads its output."""
import math
R4=11497*64/3600/1.92; print('R4 core hours, dense',round(R4,1))
rate=1.445888+0.0025+(500*0.08+(4000-3000)*0.005+(1000-140*1.048576)*0.04)/730
print('an hour',round(rate,3))
g=[3.45/2.4/2]  # a doubling, average over 1,024M to 4,096M
r=2.4**-0.5; first=3.45/2.4*1/(1+1/r)  # the second of the two doublings
print('last doubling before R4',round(first,3),'ratio',round(r,3))
for F in (4,8,16,23):
    U=R4*2.81/64/F
    print('F',F,'U h',round(U,2),'p4 = 4h is',round(4/U,1),'U; past R4', round(sum(first*r**k for k in range(1,60))*(1-r**math.log2(4/U)),2),'last doubling',round(first*r**(math.log2(4/U)),3),'per $',round(first*r**(math.log2(4/U))/(2*rate),4),'next per $',round(first*r**(math.log2(4/U)+1)/(4*rate),4),'halving next',)
for V in (60e3,85e3,120e3,150e3):
    for h in (4,):
        it=V*.71*h*3600; k=it/20.0757e6
        print('V',V,'it %.2fB'%(it/1e9),'highest at 1.5/doubling %.0f%%'%(4.47*1.5**math.log2(k)),'at .624 %.0f%%'%(4.47*k**.624),'line %.0f%%'%(4.47*k))
