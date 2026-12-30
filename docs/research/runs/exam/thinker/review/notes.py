"""Two hands in a row, the bot (seat 0) writes a note after the first (who won) and plays the second by it. Exact.
1) council with notes against the plain file: forks inside each hand, the file playing on.
2) council+search against the council ITSELF: forks inside each hand with the council and its notes of that moment playing on, plus one term
   without any thinking: what the council wins in the second hand with the notes that the searcher's hand left, less with those its own would have left."""
from lemma import *
import sys
def notes(pols):
    out=[0]*3
    def go(h,c,r):
        seat,_,_,mv=S(h)
        if seat is None:
            p=pay(h,c,0); out[0 if p>0 else 1 if p<-1 else 2]+=r; return
        for q,m in zip(pols[seat](seat,c[seat],h,len(mv)),mv): go(h+(m,),c,r*q)
    for c in deals: go((),c,1/len(deals))
    return out
class Noted:
    def __init__(s,seed,k): s.p=Pol((seed,k))
    def __call__(s,*a): return s.p(*a)
C=[Noted('council',k) for k in (None,0,1,2)]; X=[Noted('both',k) for k in (None,0,1,2)]
w=lambda who:[who,O,O2]
def two(first,second): n=notes(w(first)); return mean(w(first),0)+sum(n[k]*mean(w(second[k]),0) for k in range(3))
plain=two(F,[F]*3); council=two(C[0],C[1:]); both=two(X[0],X[1:])
n=notes(w(C[0])); got=forks(w(C[0]),w(F),{0},0)+sum(n[k]*forks(w(C[1+k]),w(F),{0},0) for k in range(3))
line("a council with notes, against the file",council-plain,got)
nx=notes(w(X[0])); inside=forks(w(X[0]),w(C[0]),{0},0)+sum(nx[k]*forks(w(X[1+k]),w(C[1+k]),{0},0) for k in range(3))
term=sum((nx[k]-n[k])*mean(w(C[1+k]),0) for k in range(3))
line("search on a council, against the council, forks alone",both-council,inside); line("   and the term of the notes",both-council,inside+term)
