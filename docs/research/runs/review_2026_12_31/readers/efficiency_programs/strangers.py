# Gains at the exam's three strangers one by one (small, second, the outside bot; real files): are they alike?
import math
rows = [
 # name, (small), (second), (outside bot), source, what came of it
 ("thinking D on every street", (3.61,.27), (2.92,.30), (3.85,.30), "exam/thinker/RESULTS_D.md:22", "adopted, held on five"),
 ("thinking C on the river", (2.07,.30), (1.45,.27), (1.71,.30), "exam/thinker/RESULTS.md:17", "passed, held in D"),
 ("thinking D on five", (3.47,.19), (3.17,.19), (3.69,.23), "exam/thinker/RESULTS_FIVE.md:22", "adopted"),
 ("file big-tree over R4", (.28,.20), (.61,.20), (.28,.21), "exam/next/RESULTS.md:13-15", "adopted"),
 ("file five over big-tree", (1.40,.25), (1.91,.25), (1.45,.26), "exam/fourth/RESULTS.md:13-15", "adopted, held with the thinking"),
 ("lean 0.5 on the river, one decision", (1.06,.12), (1.33,.12), (1.04,.09), "lean_on_several/README.md:51", "open"),
 ("lean 0.5 on the turn, one decision", (.60,.20), (.48,.19), (.51,.16), "lean_on_several/README.md (The turn)", "open"),
 ("file four-flopturn over five", (.65,.25), (1.30,.26), (1.74,.23), "exam/fifth/RESULTS.md:23-25", "gone with the thinking"),
 ("river search on R4", (-1.74,.39), (.82,.39), (1.61,.38), "exam/outside/RESULTS.md", "not adopted"),
 ("limps (L4096) over R+", (1.66,.24), (.95,.24), (-.57,.32), "exam/first/RESULTS.md:13-15", "refused"),
 ("two files that agree, whole evenings", (-2.06,.51), (.24,.59), (2.24,.41), "strong_map/kit/RESULTS.md", "NO"),
 ("step by the files' mean on the turn, one decision", (-.93,.71), (1.58,.65), (3.01,.53), "lean_on_several/README.md (The turn)", "open"),
]
print("%-50s %22s %8s %9s %9s %9s" % ("", "small, second, bot", "mean", "printed", "chi2 (df)", "error for a new stranger"))
for n, a, b, c, src, end in rows:
    v = [x for x in (a, b, c) if x]
    k = len(v); m = sum(x[0] for x in v) / k; se = math.sqrt(sum(x[1] ** 2 for x in v)) / k
    w = [1 / x[1] ** 2 for x in v]; mw = sum(x[0] * y for x, y in zip(v, w)) / sum(w)
    chi = sum(y * (x[0] - mw) ** 2 for x, y in zip(v, w))
    s2 = sum((x[0] - m) ** 2 for x in v) / (k - 1); between = max(0, s2 - sum(x[1] ** 2 for x in v) / k)
    print("%-50s %22s %+8.2f %9.2f %6.1f (%d) %9.2f   %s | %s" % (n, ", ".join("%+.2f" % x[0] for x in v), m, se, chi, k - 1, math.sqrt(between + between / k + se ** 2) if between else se, end, src))
