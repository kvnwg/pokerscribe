import re,sys,glob,os,math
S=os.environ.get("OUT",os.path.dirname(os.path.abspath(__file__)))
order="mixed stations nits tags lags maniacs fish247 recs recmix".split()
for name in sys.argv[1:]:
    rows=[]
    for t in order:
        p=f"{S}/{name}-{t}.txt"
        if not os.path.exists(p): continue
        x=open(p).read()
        m=re.search(r"^ALL .*?replayed 6 times\s+([+-]?[\d.]+) ± *([\d.]+) bb/100 over (\d+)",x,re.M)
        b=re.search(r"base\s+([+-][\d.]+).*?other\s+([+-][\d.]+)",x)
        if m: rows.append((t,float(m[1]),float(m[2]),int(m[3]),b[1],b[2]))
    print(name)
    for r in rows: print(f"  {r[0]:9s} {r[1]:+7.1f} ± {r[2]:4.1f}   (raw base {r[4]}, other {r[5]}; {r[3]} hands)")
    seven=[r for r in rows if r[0] in order[:7]]
    if len(seven)==7:
        print(f"  mean of 7 {sum(r[1] for r in seven)/7:+7.1f} ± {math.sqrt(sum(r[2]**2 for r in seven))/7:4.1f}")
