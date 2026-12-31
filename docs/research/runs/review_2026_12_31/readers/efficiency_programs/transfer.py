# Builds transfer.csv: every pair of (cheap figure, dear figure) that the pages hold for one idea, and finds the
# line of each figure in its page by itself, so that no source is typed by hand. Prints how often the sign held
# and how much was left, by kind of cheap test. Reads the repository only.
import csv, math, os, sys
from collections import defaultdict
RUNS = "docs/research/runs/"
OUT = "docs/research/runs/review_2026_12_31/readers/transfer.csv"
rows = []
def add(idea, kind_of_change, tables, cheap_kind, c, cs, cf, dear_kind, d, ds, df, head=False, note="", cown=False, down=False):
    rows.append(dict(idea=idea, change=kind_of_change, tables=tables, cheap=cheap_kind, c=c, cs=cs, cf=cf,
                     dear=dear_kind, d=d, ds=ds, df=df, head=head, note=note, cown=cown, down=down))
R = "council/rest/"; A = "council/alone/"
LAB = "lab file, whole evenings"; REAL = "real file, whole evenings, no thinking"; EX = "exam (whole bot)"; EXF = "exam (file alone)"
WHOLE = "whole bot, whole evenings"
W = "council, weak tables"; S = "council, strong tables"; T = "thinking"; F = "file"; X = "attacker's price"
# --- council dials and forms at weak tables: lab file -> real file
def dice(name, lab, real, labf, realf):
    for t, c, d in zip(["three weak kinds", "formula", "amateur", "learned", "folk"], lab, real):
        add(name, W, t, LAB, *c, labf, REAL, *d, realf, head=(t == "three weak kinds"))
dice("deals=2", [(5.6,1.2),(5.4,2.8),(7.9,1.5),(3.5,1.4),(0.7,1.1)], [(7.3,0.9),(13.2,2.2),(2.4,1.5),(6.3,0.9),(3.4,1.0)], R+"MORE_DICE.md", R+"MORE_DICE_REAL.md")
dice("margin=0.7", [(6.4,0.8),(11.5,1.9),(3.3,1.1),(4.4,1.0),(0.3,0.9)], [(7.6,0.6),(14.8,1.6),(1.7,0.8),(6.3,0.7),(-0.1,0.7)], R+"MORE_DICE.md", R+"MORE_DICE_REAL.md")
add("deals=2 less margin=0.7", W, "three weak kinds", LAB, -0.8, 1.0, R+"MORE_DICE.md", REAL, -0.3, 0.9, R+"MORE_DICE_REAL.md", head=True, note="both say: no difference")
for t, c, d in zip(["three weak kinds", "formula", "amateur", "learned"], [(12.5,2.9),(18.8,6.5),(8.6,4.2),(10.1,3.8)], [(12.1,1.1),(21.0,2.5),(4.1,1.6),(11.3,1.2)]):
    add("deals=2&margin=0.7", W, t, LAB, *c, R+"THE_EXAMS_RULER.md", REAL, *d, R+"MORE_DICE_REAL.md", head=(t == "three weak kinds"), note="24 lab evenings only")
for t, c, d in zip(["three weak kinds", "formula", "amateur", "learned", "folk"], [(24.8,1.7),(30.1,3.8),(33.9,3.1),(10.3,1.6),(8.9,1.6)], [(31.6,1.4),(39.5,2.6),(40.0,2.8),(15.1,1.3),(14.3,1.6)]):
    add("planning, ahead=12:2 over B", W, t, LAB, *c, R+"MORE_PLANNING.md", REAL, *d, R+"MORE_DICE_REAL.md", head=(t == "three weak kinds"), note="pages print B less the planner; sign turned here")
for t, c, d in zip(["folk and three weak kinds", "folk", "formula", "amateur", "learned", "gut"], [(10.4,2.4),(5.8,4.9),(19.3,5.7),(11.6,5.1),(5.1,3.7),(24.6,7.9)], [(11.0,2.1),(9.2,4.2),(17.8,3.9),(8.3,5.1),(8.8,3.1),(22.1,7.8)]):
    add("fifth plan, plans=file", W, t, LAB, *c, R+"PLANNING.md", REAL, *d, R+"fifth_real/README.md", head=(t.startswith("folk and")))
for n, c, d, ca, da in [("bold-fitted",(15.6,1.7),(14.8,0.9),(9.4,3.1),(2.1,1.8)), ("bold-agreed",(11.1,1.5),(10.3,0.8),(2.2,2.6),(1.3,1.6)), ("bold-average",(10.5,1.5),(9.7,0.8),(1.7,2.5),(0.6,1.5)), ("V2",(8.4,1.6),(9.1,0.8),(-0.9,2.9),(-1.8,1.6)), ("average-0.24",(8.4,1.6),(8.8,0.8),(1.3,3.1),(-0.2,1.6))]:
    add("braver form "+n, W, "all five kinds", LAB, *c, "council/bold/fielded/README.md", REAL, *d, "council/bold/fielded/README.md", head=True, note="96 lab sessions a kind, 400 real ones")
    add("braver form "+n, W, "amateur", LAB, *ca, "council/bold/fielded/README.md", REAL, *da, "council/bold/fielded/README.md")
add("safer: leave out extra calls and bluffs", W, "three weak kinds / five", LAB, -5.3, 2.1, A+"safer/README.md", REAL, -12.7, 1.5, A+"safer/README.md", head=True, note="lab: three kinds; real: five kinds; page calls the lab no fair stand-in")
add("corrections twice as far", W, "own practice kinds / weak kinds", LAB, 5.8, 1.7, "council/bold/corrections/README.md", REAL, 1.8, 0.9, "council/bold/corrections/README.md", head=True, note="the lab's kinds were its own practice players, not the exam's")
add("told that it sits alone, less today's", "council, mixed tables", "two weak of five", LAB, 9.71, 1.94, A+"SITS_ALONE.md", REAL, 8.44, 1.07, A+"SITS_ALONE.md", head=True, note="lab: rise 0.04, real: the third-counted form with 0.02")
add("told that it sits alone, less today's", "council, mixed tables", "three weak of five", LAB, 11.13, 2.25, A+"SITS_ALONE.md", REAL, 13.32, 1.30, A+"SITS_ALONE.md", head=True, note="the same")
add("told, less itself untold", "council, mixed tables", "two weak of five", LAB, 9.68, 1.84, A+"SITS_ALONE.md", REAL, 9.94, 1.07, A+"SITS_ALONE.md", note="another count of the same idea")
add("told, less itself untold", "council, mixed tables", "three weak of five", LAB, 7.82, 1.89, A+"SITS_ALONE.md", REAL, 13.68, 1.26, A+"SITS_ALONE.md", note="another count of the same idea")
add("told, less today's, at one kind", "council, mixed tables", "amateur, two weak", LAB, -4.8, 3.4, A+"SITS_ALONE.md", REAL, 7.6, 1.7, A+"SITS_ALONE.md", note="real: two and three weak together; the lab's minus sign was noise")
# --- strikes of a cheat
add("price of a strike, agreed", X, "a cheat who knows all", "lab file, single hands", 0.19, None, "council/bold/rented/RESULTS.md", "real file, single hands", 0.26, None, "council/bold/rented/RESULTS.md", note="bb a hand; the lab's price too low")
add("price of a strike, today's", X, "a cheat who knows all", "lab file, single hands", 0.06, None, "council/bold/rented/RESULTS.md", "real file, single hands", 0.11, None, "council/bold/rented/RESULTS.md", note="bb a hand; the lab's price too low")
add("price of a strike, average", X, "a cheat who knows all", "lab file, single hands", 0.24, None, "council/bold/rented/RESULTS.md", "real file, single hands", 0.42, None, "council/bold/rented/RESULTS.md", note="bb a hand; the lab's price too low")
# --- council at strong tables
add("trust rule with a flat gate", S, "strangers", LAB, 0.16, 0.19, A+"README.md", REAL, -1.7, 0.6, A+"README.md", head=True, note="lab: 40 sessions, one stranger; real: 96 sessions, two strangers")
add("trust rule with a flat gate, second try", S, "strangers", LAB, -0.60, 0.48, A+"STRONG_TABLES.md", REAL, -0.33, 0.23, A+"README.md", note="lab with a stranger chosen because it looks like the real ones")
add("told that it sits alone", S, "strangers", LAB, -0.79, 0.59, A+"SITS_ALONE.md", REAL, -0.18, 0.12, A+"SITS_ALONE.md", head=True)
add("told that it sits alone, real file to exam", S, "strangers", REAL, -0.18, 0.12, A+"SITS_ALONE.md", EX, 0.03, 0.10, "exam/told/RESULTS.md")
# --- thinking and moves at strong tables, lab -> real
FORK = "lab file, one decision (fork)"; FORKR = "real file, one decision (fork)"
add("three or more in, with the brake", T, "strangers", FORK, 1.60, 0.40, "three_in/README.md", FORKR, 0.31, 0.04, "three_in/README.md", head=True)
add("three or more in, whole bot", T, "strong tables", FORKR, 0.31, 0.04, "three_in/README.md", WHOLE, 0.30, 0.22, "three_in/INSIDE.md", head=True, note="315,000 hands, undecided")
add("two files that agree", T, "outside bot", FORK, 2.65, 0.91, "strong_map/README.md", WHOLE, 2.24, 0.41, "strong_map/kit/RESULTS.md", head=True, note="real: four-flopturn as second file")
add("two files that agree", T, "coarse stranger (lab B / small)", FORK, 3.62, 1.76, "strong_map/README.md", WHOLE, -2.06, 0.51, "strong_map/kit/RESULTS.md", head=True, note="sign turned; the real second file shares five's river groups")
add("two files that agree", T, "other stranger (lab A / second)", FORK, 7.46, 1.39, "strong_map/README.md", WHOLE, 0.24, 0.59, "strong_map/kit/RESULTS.md", head=True)
add("river search on R4", T, "strangers", LAB, 1.8, 0.3, "exam/outside/PLAN.md", EXF, 0.23, 0.22, "exam/outside/RESULTS.md", head=True)
add("river search on R4", T, "outside bot", LAB, 2.19, 0.54, "exam/outside/PLAN.md", EXF, 1.61, 0.38, "exam/outside/RESULTS.md", head=True)
add("river search on R4", T, "three weak kinds", LAB, 1.3, None, "exam/outside/PLAN.md", EXF, 0.28, 0.22, "exam/outside/RESULTS.md", note="lab: mean of +0.7, +0.8, +2.4", cown=True)
add("known=0.01 (never a move the file makes under 1%)", T, "outside bot", FORK, -0.47, 0.37, "strong_guess/README.md", FORKR, 0.88, 0.10, "strong_guess/README.md", head=True, note="sign turned; the lab file has good moves under 1%")
add("blind=0.05 under the council", T, "amateur", FORK, 0.56, 0.15, "strong_guess/README.md", "real file, council open", 0.09, 0.02, "council_river/README.md", note="the lab's own fresh hands had said -0.08 +- 0.11")
add("blind=0.05 under the council", T, "learned", FORK, 0.05, 0.05, "strong_guess/README.md", "real file, council open", -0.23, 0.04, "council_river/README.md")
add("thinking on every street", T, "outside bot", "coarse lab file, whole evenings", 4.94, 0.76, "search_road/README.md", REAL, 2.25, 0.47, "search_road/README.md", head=True)
add("thinking on the river", T, "outside bot", "coarse lab file, whole evenings", 1.97, 0.69, "search_road/README.md", REAL, 1.18, 0.45, "search_road/README.md", head=True)
add("thinking in big pots of three", T, "copies", "older file and older searcher", 2.3, 1.0, "big_pots/README.md", FORKR, 0.10, 0.06, "big_pots/README.md", head=True)
# --- one decision -> whole evening
add("river blind=0.05&step=4 (soft)", T, "two lab strangers", FORK, 2.09, 0.39, "two_gears/README.md", "lab, whole bot", -1.39, 0.60, "two_gears/README.md", head=True, note="sign turned: +2.04 at one stranger, -4.82 at the other")
add("leaning=river", T, "strangers", FORKR, 0.31, 0.09, "two_gears/README.md", "lab, whole bot", -1.20, 0.23, "two_gears/README.md", head=True, note="sign turned")
add("the whisper on the river", T, "five weak kinds", FORKR, 0.13, 0.04, "small_parts/README.md", WHOLE, 0.14, 0.07, "small_parts/README.md", head=True)
add("three more bet sizes", T, "strong tables", "paper: against a perfect opponent", 0.36, 0.05, "exam/thinker/more_sizes/README.md", WHOLE, -0.01, 0.06, "exam/thinker/more_sizes/README.md", head=True)
# --- the same bot without its thinking -> with it (or practice -> exam)
NT = "real file, no thinking"
for t, c, d in zip(["three weak kinds", "formula", "amateur", "learned"], [(31.4,1.5),(50.0,2.9),(8.9,2.9),(35.4,1.8)], [(31.68,0.94),(50.98,2.21),(8.25,0.95),(35.82,1.46)]):
    add("braver council A", W, t, NT, *c, A+"README.md", EX, *d, "exam/braver/RESULTS.md", head=(t == "three weak kinds"))
for t, c, d in zip(["three weak kinds", "formula", "amateur", "learned"], [(21.8,1.2),(32.2,2.5),(11.7,2.1),(21.6,1.6)], [(21.73,0.78),(35.89,1.74),(7.70,0.89),(21.61,1.27)]):
    add("braver council B", W, t, NT, *c, A+"safer/README.md", EX, *d, "exam/braver/RESULTS.md", head=(t == "three weak kinds"))
add("braver council A", S, "strangers", NT, -0.10, 0.11, A+"README.md", EX, -0.06, 0.06, "exam/braver/RESULTS.md", head=True)
for t, c, d in zip(["three weak kinds", "formula", "amateur", "learned"], [(31.6,1.4),(39.5,2.6),(40.0,2.8),(15.1,1.3)], [(33.29,1.70),(44.06,3.40),(36.94,3.05),(18.87,2.29)]):
    add("planning (exam: planning and told)", W, t, NT, *c, R+"MORE_DICE_REAL.md", EX, *d, "exam/told/RESULTS.md", head=(t == "three weak kinds"), note="exam's mean is my own mean of its three rows", down=(t == "three weak kinds"))
add("told and planning, mixed tables", "council, mixed tables", "two and three weak", "plan's forecast from its parts", 17.0, None, "exam/told/PLAN.md", EX, 13.71, 0.81, "exam/told/RESULTS.md", head=True, cown=True, note="told +11.81 on the real file without thinking, and about 6 for planning from the lab")
add("one-blind question", W, "outside bot", NT, 8.6, 0.5, A+"one_blind/README.md", WHOLE, 9.1, 0.8, A+"one_blind/README.md", head=True, note="a trick against a book, no strength")
add("one-blind question", S, "five of ours", NT, -0.2, 0.1, A+"one_blind/README.md", WHOLE, -1.27, 0.64, A+"one_blind/README.md")
SS = "stack_sizes/"
add("book for 50 blinds", F, "strangers", NT, 3.79, 0.17, SS+"training/free_check/README.md", WHOLE, 1.53, 0.56, SS+"exam_50/LOOK.md", head=True)
add("book for 50 blinds", F, "formula", NT, 2.41, 0.16, SS+"exam_50/WHY.md", WHOLE, -3.06, 0.96, SS+"exam_50/WHY.md", head=True, note="sign turned; two counts together")
# --- strategy files: lab training -> full size file
LT = "lab training, files alone"
add("bigger tree (big-tree)", F, "strangers", LT, 0.11, 0.07, "trainer_hands/pairs/README.md", EXF, 0.39, 0.12, "exam/next/RESULTS.md", head=True)
add("bigger tree (big-tree)", F, "three weak kinds", LT, 1.85, 0.30, "trainer_hands/pairs/README.md", EXF, 2.44, 0.13, "exam/next/RESULTS.md", head=True)
add("tree five over big-tree", F, "strangers", LT, 1.36, 0.13, "shared_tree/LAST_WORD.md", EXF, 1.59, 0.15, "exam/fourth/RESULTS.md", head=True)
add("tree five over big-tree", F, "three weak kinds", LT, 0.79, 0.20, "shared_tree/LAST_WORD.md", EXF, 0.64, 0.14, "exam/fourth/RESULTS.md", head=True)
add("four-flopturn over five", F, "strangers / strong files", LT, 1.12, 0.10, "shared_tree/LONG.md", EXF, 1.25, 0.12, "exam/fifth/RESULTS.md", head=True)
add("four-flopturn over five", F, "three weak kinds", LT, 0.09, None, "shared_tree/LONG.md", EXF, 0.17, 0.13, "exam/fifth/RESULTS.md", note="lab: mean of +0.36, +0.51, -0.60", cown=True)
add("limps from every seat (L4096)", F, "strong files", LT, 1.2, 0.2, "big_tree/DETAILS.md", EXF, -0.25, 0.12, "big_tree/DETAILS.md", head=True, note="sign turned; lab: among files of one kind only, exam: with strangers")
add("limps from every seat (L4096)", F, "weak tables", LT, 9.4, None, "big_tree/DETAILS.md", EXF, 3.33, 0.15, "big_tree/DETAILS.md", note="six old weak tables in the lab, three new ones in the exam")
add("limps: what fcpa6 wins more", X, "attacker fcpa6", LT, 6.4, 1.1, "big_tree/DETAILS.md", EXF, 8.04, 1.51, "exam/first/RESULTS.md")
add("bigger tree: what fcpa6 wins more", X, "attacker fcpa6", LT, -2.84, 0.50, "trainer_hands/pairs/README.md", EXF, -1.21, 2.88, "exam/next/RESULTS.md")
add("four-flopturn: what BR6 wins more", X, "attacker BR6", LT, -3.26, 0.31, "shared_tree/LONG.md", "full size file", 0.69, 0.61, "next_tree/long_training/holes/RESULTS.md", down=True, note="sign turned: 6.24 +- 0.29 less 5.55 +- 0.54 (my own difference)")
# --- file alone in the exam -> the whole bot with thinking
add("tree five over big-tree", F, "strong files", "exam, file alone", 1.56, 0.13, "exam/fourth/RESULTS.md", EX, 1.22, 0.18, "exam/thinker/RESULTS_FIVE.md", head=True)
add("four-flopturn over five", F, "strong files", "exam, file alone", 1.25, 0.12, "exam/fifth/RESULTS.md", EX, -0.01, 0.19, "exam/thinker/RESULTS_FOUR.md", head=True, note="gone once the bot thinks")
# --- thinking: practice on the real file -> exam
add("thinking D on every street", T, "outside bot", "real file, 40,000 practice hands", 3.50, 0.37, "anchored/full/README.md", EX, 3.85, 0.30, "exam/thinker/RESULTS_D.md", head=True)
add("thinking D on every street", T, "formula", "real file, 11,000 practice hands", 1.07, 0.67, "anchored/full/README.md", EX, 0.09, 0.55, "exam/thinker/RESULTS_D.md")
add("thinking D on every street", T, "learned", "real file, 3,000 practice hands", 2.49, 0.83, "anchored/full/README.md", EX, 1.43, 0.63, "exam/thinker/RESULTS_D.md")
add("thinking C on the river", T, "outside bot", "real file, 40,000 practice hands", 1.61, 0.32, "anchored/full/README.md", EX, 1.71, 0.30, "exam/thinker/RESULTS.md", head=True)
add("safer council on the outside bot's file", W, "three weak kinds", "real file, short free test", 10.6, 0.8, "exam/outside/PLAN.md", EX, 10.11, 0.31, "exam/next/RESULTS.md", head=True)
add("safer council on big-tree", W, "three weak kinds", "lab file and an older exam, the smaller", 10.13, None, "exam/next/PLAN.md", EX, 12.77, 0.53, "exam/next/RESULTS.md", head=True, cown=True, note="+11.1, +11.2, +8.1")
add("outside bot's file at learned", F, "learned", LT, -1.45, 0.58, "exam/outside/PLAN.md", EXF, -1.45, 0.11, "exam/outside/RESULTS.md", head=True)
# --- a handful of sessions -> the same with many
FEW = "4 to 8 sessions a kind"
add("bold-fitted, 8 sessions", W, "five kinds", FEW, 24.0, 5.7, A+"README.md", REAL, 14.8, 0.9, "council/bold/fielded/README.md")
add("planning, 4 practice sessions", W, "folk", FEW, 79.0, 26.0, R+"PLANNING_BUILD.md", REAL, 26.2, 5.8, R+"PLANNING_BUILD.md")
add("planning, 4 practice sessions", W, "formula", FEW, -2.0, 22.0, R+"PLANNING_BUILD.md", REAL, 47.5, 3.6, R+"PLANNING_BUILD.md", note="practice said nothing, truth is 47")
# --- a better forecast -> better play
add("learned answers: a better forecast", W, "three weak kinds", "forecast, bits a decision", 0.078, 0.002, "council/answers/README.md", LAB, -2.0, 1.4, "council/answers/README.md", note="39 errors better as a forecast, no better as a player")

def fmt(x):
    s = ("%.3f" % abs(x)).rstrip("0").rstrip(".")
    return s
def variants(x, s):
    out = []
    for dx in (0, 1, 2, 3):
        for ds in (0, 1, 2, 3):
            a = f"{abs(x):.{dx}f}"
            if abs(float(a) - abs(x)) > 1e-9: continue
            if s is None: out.append(a); continue
            b = f"{s:.{ds}f}"
            if abs(float(b) - s) > 1e-9: continue
            out.append(f"{a} ± {b}")
    return sorted(set(out), key=len, reverse=True)
LINES = {("exam/told/PLAN.md", 17.0): "exam/told/PLAN.md:362", ("exam/next/PLAN.md", 10.13): "exam/next/PLAN.md:103 (mean of its three)", ("exam/outside/PLAN.md", 1.3): "exam/outside/PLAN.md:60 (mean of its three)",
         ("shared_tree/LONG.md", 0.09): "shared_tree/LONG.md (mean of its three)", ("exam/told/RESULTS.md", 33.29): "exam/told/RESULTS.md:77-79 (mean of its three)",
         ("next_tree/long_training/holes/RESULTS.md", 0.69): "next_tree/long_training/holes/RESULTS.md:11-12 (their difference)"}
cache = {}
def find(f, x, s, own):
    if f is None: return "MISSING"
    path = RUNS + f
    if path not in cache:
        cache[path] = open(path, encoding="utf-8").read().split("\n")
    if own: return LINES.get((f, x), f + " (own sum, see note)")
    for v in variants(x, s):
        for i, l in enumerate(cache[path], 1):
            if v in l: return f"{f}:{i}"
    return f"{f}:NOT FOUND {variants(x, s)}"
SAME = {("two files that agree", "outside bot"), ("river search on R4", "outside bot"), ("known=0.01 (never a move the file makes under 1%)", "outside bot"), ("thinking on every street", "outside bot"),
        ("thinking on the river", "outside bot"), ("thinking D on every street", "outside bot"), ("thinking C on the river", "outside bot"), ("one-blind question", "outside bot"), ("three or more in, whole bot", "strong tables")}
OTHER = {("trust rule with a flat gate", "strangers"), ("told that it sits alone", "strangers"), ("three or more in, with the brake", "strangers"), ("two files that agree", "coarse stranger (lab B / small)"),
         ("two files that agree", "other stranger (lab A / second)"), ("river search on R4", "strangers"), ("river blind=0.05&step=4 (soft)", "two lab strangers"), ("leaning=river", "strangers")}
def same(r):
    k = (r["idea"], r["tables"])
    return "yes" if k in SAME else "no" if k in OTHER else ""
bad = 0
with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["idea", "kind_of_change", "tables", "cheap_test", "cheap_bb100", "cheap_se", "dear_test", "dear_bb100", "dear_se", "left_of_it", "sign", "apart_in_errors", "counts_in_the_summary", "same_strong_opponent_in_both", "cheap_source", "dear_source", "note"])
    for r in rows:
        r["same"] = same(r)
        r["csrc"] = "council/bold/rented/RESULTS.md:%d" % {"price of a strike, agreed": 60, "price of a strike, today's": 59, "price of a strike, average": 61}[r["idea"]] if r["idea"].startswith("price of a strike") else find(r["cf"], r["c"], r["cs"], r["cown"]); r["dsrc"] = find(r["df"], r["d"], r["ds"], r["down"])
        for k in ("csrc", "dsrc"):
            if "NOT FOUND" in r[k] or "MISSING" in r[k]: bad += 1; print("??", r["idea"], r["tables"], k, r[k], file=sys.stderr)
        cz = r["c"] / r["cs"] if r["cs"] else None; dz = r["d"] / r["ds"] if r["ds"] else None
        r["cz"], r["dz"] = cz, dz
        if dz is None: sign = "held" if r["c"] * r["d"] > 0 else "turned"
        elif abs(dz) < 2: sign = "nothing left or undecided" if (cz is None or abs(cz) >= 2) else "both undecided"
        else: sign = "held" if r["c"] * r["d"] > 0 else "turned"
        r["sign"] = sign
        apart = (r["d"] - r["c"]) / math.hypot(r["cs"], r["ds"]) if r["cs"] and r["ds"] else None
        r["apart"] = apart
        w.writerow([r["idea"], r["change"], r["tables"], r["cheap"], r["c"], "" if r["cs"] is None else r["cs"], r["dear"], r["d"], "" if r["ds"] is None else r["ds"],
                    "%.2f" % (r["d"] / r["c"]), sign, "" if apart is None else "%+.1f" % apart, "yes" if r["head"] else "no", r["same"], r["csrc"], r["dsrc"], r["note"]])
print(len(rows), "rows,", bad, "sources not found")

# ------------------------------------------------------------------ the summary
def fit(rs):
    """Error-weighted share that is left: d = k * c, errors on both sides, by repeating the weights."""
    rs = [r for r in rs if r["cs"] and r["ds"]]
    if not rs: return None
    k = 1.0
    for _ in range(200):
        w = [1 / (r["ds"] ** 2 + (k * r["cs"]) ** 2) for r in rs]
        # total least squares score for a line through the origin
        num = den = 0.0
        for r, wi in zip(rs, w):
            m = wi * (r["ds"] ** 2 * r["c"] + k * r["cs"] ** 2 * r["d"])  # best guess of the true lab figure
            num += wi * m * r["d"]; den += wi * m * m
        k2 = num / den
        if abs(k2 - k) < 1e-9: break
        k = k2
    w = [1 / (r["ds"] ** 2 + (k * r["cs"]) ** 2) for r in rs]
    chi = sum(wi * (r["d"] - k * r["c"]) ** 2 for r, wi in zip(rs, w))
    info = 0.0
    for r, wi in zip(rs, w):
        m = wi * (r["ds"] ** 2 * r["c"] + k * r["cs"] ** 2 * r["d"]); info += wi * m * m
    return k, 1 / math.sqrt(info), chi, len(rs) - 1
import statistics
def group(name, rs):
    n = len(rs)
    if not n: return
    c = defaultdict(int)
    for r in rs: c[r["sign"]] += 1
    med = statistics.median(r["d"] / r["c"] for r in rs)
    f = fit(rs)
    print(f"{name:66s} n {n:3d}  held {c['held']:2d}  nothing left {c['nothing left or undecided']:2d}  turned {c['turned']:2d}  both undecided {c['both undecided']:2d}  median left {med:5.2f}" + (f"  fit {f[0]:5.2f} +- {f[1]:.2f} (chi2 {f[2]:.1f} for {f[3]})" if f else ""))
H = [r for r in rows if r["head"]]
print()
isl = lambda r: r["cheap"] == LAB and r["dear"] == REAL
group("1. council, weak tables: lab file -> real file", [r for r in H if r["change"] == W and isl(r)])
group("   the same without `safer` and `corrections`", [r for r in H if r["change"] == W and isl(r) and not r["idea"].startswith(("safer", "corrections"))])
group("2. council, mixed tables: lab file -> real file", [r for r in H if r["change"].endswith("mixed tables") and isl(r)])
group("3. council, weak tables: without the thinking -> exam with it", [r for r in H if r["change"] == W and r["cheap"] == NT])
group("4. strong tables: thinking or council, lab -> real file", [r for r in H if r["change"] in (T, S) and ("lab" in r["cheap"] or "older" in r["cheap"]) and not r["dear"].startswith("lab")])
group("5. strong tables: one decision or paper -> whole evenings", [r for r in H if r["change"] == T and ("fork" in r["cheap"] or "paper" in r["cheap"]) and ("whole" in r["dear"])])
group("6. files: lab training -> exam of the file alone", [r for r in H if r["change"] == F and r["cheap"] == LT])
group("7. files: alone or without thinking -> whole bot", [r for r in H if r["change"] == F and r["cheap"] in ("exam, file alone", NT)])
group("8. the real file, some thousand hands -> exam", [r for r in H if r["cheap"].startswith("real file, ") and "practice" in r["cheap"] or r["cheap"] == "real file, short free test" and r["head"]])
group("9. strong tables, the same opponent in both tests", [r for r in H if r["same"] == "yes"])
group("10. strong tables, other opponents in the dear test", [r for r in H if r["same"] == "no"])
print()
for kind in ("formula", "amateur", "learned", "folk", "gut"):
    group("council at " + kind + ": lab file -> real file", [r for r in rows if r["change"] == W and isl(r) and r["tables"] == kind])
for kind in ("formula", "amateur", "learned", "folk", "gut"):
    group("   the small dials alone (no planning) at " + kind, [r for r in rows if r["change"] == W and isl(r) and r["tables"] == kind and not r["idea"].startswith("planning")])
print()
yes = [r for r in H if r["cz"] is not None and r["cz"] >= 2.5 and r["dz"] is not None]
def dec(name, rs):
    if rs: print(f"{name:60s} cheap test said yes (2.5 errors): {len(rs):2d}, dear test said yes too: {sum(r['dz'] >= 2.5 for r in rs):2d}, turned against it by 2 errors: {sum(r['dz'] <= -2 for r in rs)}")
dec("council, weak and mixed tables", [r for r in yes if r["change"] in (W, "council, mixed tables")])
dec("thinking and council at strong tables", [r for r in yes if r["change"] in (T, S)])
dec("files", [r for r in yes if r["change"] == F])
