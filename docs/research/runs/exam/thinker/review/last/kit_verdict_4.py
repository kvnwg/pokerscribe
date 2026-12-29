"""The fourth draft's judge (kit/kit.py on claude/exam-thinker-1, 8cd4a1116) on the lab figures of `cut` and on made-up bots: python3 kit_verdict_4.py KIT_FOLDER"""
import sys; sys.path.insert(0, sys.argv[1]); import kit, math
F, cfg = kit.Fig, kit.settings(); two = lambda m, s: (F(m, s*math.sqrt(2)), F(m, s*math.sqrt(2)))
CUT = dict(copies=(1.15,.03), stranger=(1.50,.04), formula=(-.27,.06), amateur=(2.90,.07), learned=(.07,.03), alone=(-1.67,.05), fcpa6=(1.33,2.39), wide=(11.36,3.78))
def figs(x, pre=""):
    out = {}
    for t in cfg["strong"]:
        out[pre+t+"-1"], out[pre+t+"-2"] = two(*x["copies" if t=="copies" else "stranger"]); out[f"{pre}alone-{t}-1"], out[f"{pre}alone-{t}-2"] = two(*x["alone"])
    for t in cfg["weak"]: out[pre+t+"-1"], out[pre+t+"-2"] = two(*x[t])
    return out
checks = {c+" apart": F(0,.9) for c in ("check-bad","check-strong","check-weak")} | {"check-bad": F(-10.81,.42)}
def judge(name, x):
    f = {**checks, **figs(x), **figs(CUT,"cut "), "fcpa6": F(*x["fcpa6"]), "wide-t": F(*x["wide"])}
    said, why, out = kit.verdict(cfg, f); print("==", name, "->", said); [print("  -", w) for w in why]; return f
f = judge("cut as the bot itself", CUT)
for asked in (None, {"fcpa6":[1.33,2.39],"wide-t":[1.33+0,4.0]}, {"fcpa6":[0.5,1.3],"wide-t":[12.56,3.78]}, {"fcpa6":[4.0,1.3],"wide-t":[2.0,3.78]}):
    cfg["cut and the attackers"] = asked; print("HOLES", asked, *kit.holes(cfg, f), sep="\n   ")
G = dict(copies=(1,.14), stranger=(1,.14), formula=(0,.2), amateur=(0,.2), learned=(0,.2), alone=(-1,.2), fcpa6=(0,1.33), wide=(0,5.3))
judge("one better among strong", G); judge("fcpa6 +2.2", {**G,"fcpa6":(2.2,1.33)}); judge("fcpa6 +2.3", {**G,"fcpa6":(2.3,1.33)}); judge("wide +4.8", {**G,"wide":(4.8,5.3)}); judge("wide +5", {**G,"wide":(5,5.3)})
judge("second weak kind -1.7", {**G,"learned":(-1.7,.2)})
