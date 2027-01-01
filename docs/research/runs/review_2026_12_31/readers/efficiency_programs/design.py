# Factorial, one at a time, or many forms behind one chair? From the errors that MORE_DICE_REAL printed (64 rounds, one evening a kind and round).
import math
def Phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
kinds = ("formula", "amateur", "learned", "folk")
se = {"deals=2": (2.23, 1.47, .93, 1.03), "margin=0.7": (1.59, .79, .73, .66), "both": (2.45, 1.56, 1.19, 1.13), "no plan": (2.63, 2.80, 1.33, 1.57)}
print("1. In a ruler on the same cards every dial brings its own noise: variance of `both` over the sum of the two dials' variances")
r = [se["both"][k] ** 2 / (se["deals=2"][k] ** 2 + se["margin=0.7"][k] ** 2) for k in range(4)]
print("   ", ", ".join("%s %.2f" % x for x in zip(kinds, r)), " mean %.2f" % (sum(r) / 4))
print("2. Sum of the parts and the whole")
for n, a, b, c in (("deals=2 and margin=0.7 (MORE_DICE_REAL)", 7.31, 7.57, 12.11), ("fifth plan and planning (PLANNING_BUILD.md:70-72)", 13.2, 29.8, 34.6), ("told and planning (exam/told/PLAN.md:362, RESULTS.md:41)", 12, 5, 13.71)):
    print("    %-58s %5.1f + %5.1f = %5.1f, together %5.1f: %.2f" % (n, a, b, a + b, c, c / (a + b)))
print("3. One evening's sd, bb/100")
sd = {f: [x * 8 for x in v] for f, v in se.items()}
for f, v in sd.items():
    print("    %-10s" % f, ", ".join("%s %.1f" % x for x in zip(kinds, v)), " a round (one evening a kind), mean of the four kinds: %.2f" % (math.sqrt(sum(x * x for x in v)) / 4))
one = math.sqrt(sum(x * x for x in sd["margin=0.7"])) / 4
print("4. Eight dials as loud as margin=0.7, N rounds in all; error of one dial's figure in the mean of the four kinds")
add = sum(r) / 4
print("    %6s %22s %24s %24s" % ("rounds", "one at a time (N/8)", "2^(8-4), one form a round", "all behind one chair"))
for N in (32, 64, 128):
    single = one / math.sqrt(N / 8); fact = 2 * math.sqrt(4 * add) * one / math.sqrt(N); chair = one / math.sqrt(N)
    print("    %6d %22.2f %24.2f %24.2f" % (N, single, fact, chair))
print("5. Power of the one chair (a yes at 2.5 errors, and at 3.0 for sixteen forms at once), true gain in the mean of the four kinds")
for N in (32, 64, 128):
    s = one / math.sqrt(N)
    print("    %3d rounds, about %3.0f core hours at 20 minutes an evening, error %.2f:" % (N, N * 4 / 3, s), ", ".join("+%.0f: %2.0f%% / %2.0f%%" % (d, 100 * (1 - Phi(2.5 - d / s)), 100 * (1 - Phi(3.0 - d / s))) for d in (1, 2, 3)))
print("6. The judge's time in MORE_DICE_REAL, ms a move: forms one by one 206 + 405 + 205 + 404 = %d, with the answers of the same dice shared 206 + 405 = %d: %.0f%% saved" % (206 + 405 + 205 + 404, 611, 100 * (1 - 611 / 1220)))
