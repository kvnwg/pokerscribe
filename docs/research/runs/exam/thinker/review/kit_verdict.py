"""The exam's own judge for a bot that thinks (verdict in kit/kit.py on claude/exam-thinker-1, 3107756a) on the reviewer's lab figures of `cut` and `pure`: python3 kit_verdict.py KIT_FOLDER
Every stranger gets my one stranger's figure. fcpa6 and wide-T as measured for cut (for pure both at 0, with the plan's own errors). `cut without wide-T` is what stood on the page before he was measured."""
import math, sys
sys.path.insert(0, sys.argv[1])
import kit
F, cfg = kit.Fig, kit.settings(); two = lambda m, s: (F(m, s * math.sqrt(2)), F(m, s * math.sqrt(2)))
LAB = {"cut": dict(copies=(1.15, .03), stranger=(1.50, .04), formula=(-.27, .06), amateur=(2.90, .07), learned=(.07, .03), alone=(-1.67, .05), fcpa6=(1.33, 2.39), wide=(11.36, 3.78)),
       "pure": dict(copies=(2.17, .17), stranger=(3.46, .19), formula=(-2.12, .28), amateur=(6.63, .30), learned=(-.70, .21), alone=(-3.97, .25), fcpa6=(0, 2.1))}
LAB["cut without wide-T"] = {**LAB["cut"], "wide": (0, 7.5)}
for name, x in LAB.items():
    figs = {c + " apart": F(0, .9) for c in ("check-bad", "check-strong", "check-weak")} | {"check-bad": F(-10.81, .42), "fcpa6": F(*x["fcpa6"]), "wide-t": F(*x.get("wide", (0, 7.5)))}
    for t in cfg["strong"]:
        figs[t + "-1"], figs[t + "-2"] = two(*x["copies" if t == "copies" else "stranger"]); figs[f"alone-{t}-1"], figs[f"alone-{t}-2"] = two(*x["alone"])
    for t in cfg["weak"]: figs[t + "-1"], figs[t + "-2"] = two(*x[t])
    said, why, _ = kit.verdict(cfg, figs); print(f"{name}: {said}"); print("\n".join("  - " + w for w in why))
