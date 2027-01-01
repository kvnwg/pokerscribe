import json, glob, os, sys, re, collections
base="/tmp/exam-rows/"
def group(n):
    n=re.sub(r"\.from.*","",n)
    if n.startswith("check"): return "checks of the ruler"
    if n.startswith("again"): return "played twice"
    if n.startswith(("fcpa6","wide","attack")): return "attackers"
    if n.startswith("tiny"): return "shown only (tiny)"
    if re.match(r"(formula|amateur|learned)-[23]-(big|small|second|bot)",n): return "mixed tables"
    if re.match(r"(formula|amateur|learned)-1-(small|second|bot)",n): return "shown only (one weak)"
    if re.match(r"(formula|amateur|learned)-[12]$",n): return "five weak"
    if n.startswith(("alone","best-alone")): return "other seating"
    return "strong tables"
for e in ("told","braver","four","c"):
    h=collections.Counter(); hands=collections.Counter(); seen=set()
    for d in sorted(os.listdir(base+e)):
        for f in glob.glob(base+e+"/"+d+"/**/*.jsonl",recursive=True):
            for line in open(f):
                line=line.strip()
                if not line: continue
                r=json.loads(line)
                if "arms" not in r: continue
                k=(re.sub(r"\.from.*","",d),r["number"])
                if k in seen: continue
                seen.add(k); h[group(d)]+=r.get("seconds",0)/3600; hands[group(d)]+=r["hands"]
    print("\n##",e,"core hours %.0f"%sum(h.values()))
    for k,v in h.most_common(): print("  %-28s %6.1f h  %4.0f%%  hands %9d  s/hand %.3f"%(k,v,100*v/sum(h.values()),hands[k],3600*v/hands[k]))
