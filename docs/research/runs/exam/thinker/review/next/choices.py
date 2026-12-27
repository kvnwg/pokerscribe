"""Every choice that the next exam's kit takes, dealt out: python3 choices.py KIT, the folder kit/ of claude/exam-thinker-1."""
import sys, json, itertools, os, collections
os.chdir(sys.argv[1]); sys.path.insert(0,os.getcwd())
os.environ["EXAM"]="NEXT"
import kit as K, next_version as N, deal_next as DN
raw=json.load(open('settings-NEXT.json'))
have={m:set(f) for m,f,_ in DN.D.MACHINES}
n=0
for base,guess,lean,mend,plain in itertools.product(("five","big-tree"),("yes","no"),("no","river","every"),("no","both:"+"a"*64),("no","20")):
    try: c=N.chosen(raw,base,guess,lean,mend,plain=plain)
    except SystemExit as e: continue
    c=K.chosen(c); n+=1
    P=K.parts(c); got=collections.defaultdict(list)
    for m in DN.table(c):
        assert m['hours']<20
        for p,a,b in m['plays']:
            got[p]+=range(a,b+1)
            need=set(K.needs(c,P[p]))-{"patch"}
            assert need<=have[m['machine']]|{"five","big-tree"}, (m['machine'],need)
    for p,x in P.items():
        assert sorted(got[p])==list(range(x['sessions'])), (p,)
    seeds=[ (K.command(c,x,0,1,c['judging'],'f',4)) for k,x in P.items() if 'again' not in x]
    s=[q[q.index('--seed')+1] for q in seeds]; assert len(set(s))==len(s)
    cmds={k:K.command(c,x,0,1,c['judging'],'f',4) for k,x in P.items()}
    for k,x in P.items():
        who=K.names_of(c,x); q=cmds[k]; assert ('--rivers' in q)==('more' in who),k
print(n,"choices, every session once, every file where it is needed, one seed a part, whole rivers only where both sit in one chair")
