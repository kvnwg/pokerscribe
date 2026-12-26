"""Bad thinking on a mend's back: the judge of kit/kit.py on claude/exam-thinker-1 at e6ef5b2ce, on made-up bots: python3 mend.py KIT_FOLDER"""
import sys, math, copy; sys.path.insert(0, sys.argv[1]); import kit
F, cfg = kit.Fig, kit.settings(); cfg = copy.deepcopy(cfg); cfg["candidate"]["read"] += "+tiny-check"
two = lambda m, s: (F(m, s*math.sqrt(2)), F(m, s*math.sqrt(2)))
def figs(strong, weak, pre=""):
    out = {}
    for t in cfg["strong"]:
        out[f"{pre}{t}-1"], out[f"{pre}{t}-2"] = two(strong, .14); out[f"{pre}alone-{t}-1"], out[f"{pre}alone-{t}-2"] = two(-strong, .16)
    for t in cfg["weak"]: out[f"{pre}{t}-1"], out[f"{pre}{t}-2"] = two(weak, .28)
    return out
checks = {c+" apart": F(0,.9) for c in ("check-bad","check-strong","check-weak")} | {"check-bad": F(-10.81,.42), "fcpa6": F(0,1.33), "wide-t": F(0,5.3)}
print("mended:", kit.mended(cfg))
for mend, think in (((0,0),(1,0)), ((2,0),(-1,0)), ((3,0),(-2,0)), ((0,3),(0,-1.9)), ((0,4),(-.4,-2.5))):
    total = [a+b for a, b in zip(mend, think)]
    f = {**checks, **figs(*total), **figs(*mend, "mended "), **figs(.5, .5, "cut ")}
    said, why, _ = kit.verdict(cfg, f)
    print(f"the mend wins {mend} (strong, weak), the thinking {think}: {said}; {why}")
