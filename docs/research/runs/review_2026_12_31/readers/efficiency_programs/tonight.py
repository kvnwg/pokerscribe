# What four looks would do to the exam of the pieces (exam/pieces/PLAN.md, sizes of lines A and B), if the pieces win what they won before.
import math, sys, random
sys.path.insert(0, "tools")
import sequential as S
def share(z_end, bars, looks=(.25, .5, .75, 1.0), n=200000, seed=1):
    """Expected share of the hands and the chance to pass; z_end = true lead in errors of the full size; bars as z at each look."""
    rnd = random.Random(seed); used = 0.0; ok = 0
    for _ in range(n):
        b = 0.0; last = 0.0; passed = None
        for t, bar in zip(looks, bars):
            b += rnd.gauss(z_end * (t - last), math.sqrt(t - last)); last = t
            if b / math.sqrt(t) >= bar: passed = t; break
        used += (passed or 1.0); ok += passed is not None
    return used / n, ok / n
win = (5.35, 3.70, 2.96, 2.53); veto = (4.33, 2.96, 2.36, 2.01)
print("win at the weak tables: +12.5 a test, error 0.99:", "share %.2f, pass %.3f" % share(12.5 / .99, win))
print("if the lead is half of that:", "share %.2f, pass %.3f" % share(6.25 / .99, win))
print("if it is +4:", "share %.2f, pass %.3f" % share(4 / .99, win), " fixed size: pass %.3f" % (0.5 * (1 + math.erf((4 / .99 - 2.5) / math.sqrt(2)))))
print("win at the strong tables, +1, error 0.27:", "share %.2f, pass %.3f" % share(1 / .27, win))
for k, lead, se in (("formula", 21.0, 1.47), ("amateur", 4.1, 1.29), ("learned", 11.3, .78)):
    print("limit -2 at", k, "(both tests): %.1f errors above:" % ((lead + 2) / se), "share %.2f, pass %.3f" % share((lead + 2) / se, veto))
print("limit -0.75 at the strangers, true +1:", "share %.2f, pass %.3f" % share(1.75 / .24, veto), " true 0:", "share %.2f, pass %.3f" % share(.75 / .24, veto))
