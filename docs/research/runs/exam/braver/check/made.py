"""Made-up rows of the REAL settings' size (all sessions, real spread), packed as machines pack them, then read by braver.py from the archives."""
import copy, importlib.util, io, json, os, random, shutil, sys, tarfile, tempfile
R = os.path.abspath(os.environ["KIT"])      # a checkout of the exam's branch; nothing is written into it
AT = R + "/docs/research/runs/exam/braver"
for x in ("PRACTICE","SMALL","SETTINGS","SHARE","WORDS","EXAM","ENGINE","MADE_FROM"): os.environ.pop(x, None)
TMP = tempfile.mkdtemp(); os.environ["W"] = TMP
sp = importlib.util.spec_from_file_location("b", AT + "/braver.py"); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B); K = B.K
raw = json.load(open(AT + "/settings.json"))
def cfg(**more):
    c = {**raw, "words": raw["practice words"], "words B": None, "open": [], "somebody who fakes weakness": {"holds": True, "said": "He wins 1."}, **more}
    return K.chosen(c)
USUAL = {"weak":0.,"strong":0.,"alone":0.,"fcpa6":0.,"wide-t":0.,"tiny":0.,"fcpa6-long":0.,"check-bad":-12.,"check-strong":3.,"check-weak":8.,"check-direct":4.}
def rows(c, true, seed=1, exact=False, b=None):
    """true: bb/100, by part, table (weak: name; alone: alone-x), kind. exact: each part's mean is the truth."""
    rng, got, n = random.Random(seed), {}, c["noise"]
    t = {**USUAL, **true}
    for name, p in K.parts(c).items():
        h = [{**K.made_by(c), "commit": "c"*40, "files": {f: c["files"][f]["sha256"] for f in K.needs(c, p)}}]
        if "again" in p:
            got[name] = (h, {k: {**copy.deepcopy(got[p["again"]][1][k]), "seconds": 9.} for k in range(p["sessions"])}); continue
        base = name[:-2] if name[-2:] in ("-1","-2") else name
        x = next(t[k] for k in (name, base, p["table"], p["kind"]) if k in t)
        one = next((n[k] for k in (p["table"], p["kind"]) if isinstance(n.get(k),(int,float))), 1.0)
        s = one * 100 / p["hands"] ** .5
        e = [rng.gauss(0, s) for _ in range(p["sessions"])]
        if exact: m = sum(e)/len(e); e = [y-m for y in e]
        out = {}
        for k in range(p["sessions"]):
            def arm(v):
                won = p["hands"]*v; return {"chips": won, "ways": [0., won, won], "forks": 3, "odd": 0, "thinking": 0., "pricing": 0., "streets": [0.,0.,0.,won]}
            zero = {**arm(0.), "ways":[0,0,0], "chips":0, "forks":0}
            L = x + e[k]; by = {"more": arm(L), "thinker": arm(L), "same": zero, "both": arm(L+7), "rival": arm(7.), "council": arm(3.)}
            if b is not None and "again" not in p:
                tb = {**USUAL, **b}; xb = next(tb[q] for q in (name, base, p["table"], p["kind"]) if q in tb); Lb = L - x + xb; by.update({"more B": arm(Lb), "both B": arm(Lb+7)})
            if p["kind"] == "direct": by["rival"] = arm(3.+L)
            out[k] = {"number": k, "hands": p["hands"], "seconds": 1., "file": 0., "arms": [by[b] for b in K.names_of(c, p)], "each": []}
        got[name] = (h, out)
    return got
def verdict(c, got):
    t = B.read(c, got).splitlines(); i = next((k for k,l in enumerate(t) if l.startswith("Why this")), None)
    return t[0], [l for l in (t[i+2:] if i is not None else t[2:]) if l.startswith("- ")][:5]
def pack(c, got, to, cut=lambda part, k: 0):
    """One archive a part and machine, as kit.pack does: cut(part, session) says which machine."""
    shutil.rmtree(to, ignore_errors=True); os.makedirs(to)
    for name, (h, rs) in got.items():
        by = {}
        for k in rs: by.setdefault(cut(name, k), []).append(k)
        for m, ks in by.items():
            with tarfile.open(f"{to}/{name}.from-{min(ks)}.tar.xz", "w:xz", preset=0) as tar:
                for nm, txt in ((name + ".json", json.dumps(h[0])), (f"{name}.{min(ks)}-{len(ks)}.jsonl", "".join(json.dumps(rs[k]) + "\n" for k in ks))):
                    i = tarfile.TarInfo(nm); i.size = len(txt.encode()); tar.addfile(i, io.BytesIO(txt.encode()))
