import re
src=open("forecast2.py").read()
for b in (.35,.45,.5,.55):
    ns={}; t=src.replace("b=.35",f"b={b}")
    # only the lines on the page, and the check at V0 0.12
    t+="\nm=council(G0,v0,v0s); print('V0 at 0.12:', round(np.mean(list(m.values())),2), 'of', round(np.mean(list(G0.values())),2), '=', round(100*np.mean(list(m.values()))/np.mean(list(G0.values()))),'%')\n"
    import io,contextlib
    f=io.StringIO()
    with contextlib.redirect_stdout(f): exec(t,ns)
    print("power",b)
    for l in f.getvalue().splitlines():
        if l.startswith(("V2= .12","T .09","V .15","V0 at")): print("  ",l)
