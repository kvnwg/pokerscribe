"""Forks minus chips, every run with chips in numbers, weighed by its error: the reviewer's (big/, rank/) and the author's (results/ on claude/exam-thinker-1)."""
import math
MINE = {"strong": (-.26, .16), "lone": (.35, .45), "formula": (1.08, .75), "learned with notes": (2.57, 2.05), "amateur": (-.37, 4.17)}
THEIRS = {"thinker, copies": (.24, .80), "thinker, strangers": (-1.46, .81), "big-pot": (.02, 1.55), "council": (-1.27, 1.26), "thinker on big-tree, outside bot": (-.25, 1.18),
          "the same, S": (-.33, .78), "big formula": (.76, .75), "big amateur": (-.58, .91), "big learned": (-.89, .99)}
def pool(d):
    w = [1 / s ** 2 for _, s in d.values()]; m = sum(x * v for (x, _), v in zip(d.values(), w)) / sum(w)
    return m, 1 / math.sqrt(sum(w)), sum((x - m) ** 2 * v for (x, _), v in zip(d.values(), w)), len(d)
for n, d in (("reviewer", MINE), ("author", THEIRS), ("both", MINE | THEIRS)): print("%s: %+.2f ± %.2f, chi-square %.1f on %d" % (n, *pool(d)))
