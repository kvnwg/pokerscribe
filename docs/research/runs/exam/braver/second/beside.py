"""Every figure of the exam's page (RESULTS.md) beside the second reader's own. python3 beside.py ROWS SETTINGS RESULTS.md"""
import json, re, sys
from second import *
_, rows, _, _ = load(sys.argv[1]); cfg = json.load(open(sys.argv[2])); R = Rows(rows); page = open(sys.argv[3]).read()
num = lambda s: [(float(a), float(b)) for a, b in re.findall(r"([+-][\d.]+) ± ([\d.]+)", s)]
same = off = 0
def hold(what, theirs, mine):
    global same, off
    for i, (a, b) in enumerate(zip(theirs, mine)):
        ok = abs(a[0] - b[0]) < .0051 and abs(a[1] - b[1]) < .0051; same += ok; off += not ok
        if not ok: print(f"{what}, figure {i + 1}: theirs {a[0]:+.2f} ± {a[1]:.2f}, mine {show(b)}")
    if len(theirs) != len(mine): off += 1; print(f"{what}: {len(theirs)} figures there, {len(mine)} here")
halves = re.split(r"\n# Candidate [AB][^\n]*\n", page); row = lambda text, name: next(l for l in text.splitlines() if re.match(rf"\| \**{re.escape(name)}\b", l))
over = cfg["today's best over the bot without its thinking"]; fixed = cfg["that bot over the fixed file"]
def chips(kinds, i, t="12"): return mean(mean(fig(R.of(f"{k}-{u}", lambda a: a[i]["chips"])) for u in t) for k in kinds)
for i, text in enumerate(halves[1:]):
    f = figures(cfg, R, i, "all"); main = text.split("Where the lead comes from"); street, rest = main[1].split("What one strong file wins more"); tail = rest.split("The exam's look at itself:")[1]
    n = "AB"[i]
    for k in cfg["weak"]: hold(f"{n} {k}", num(row(main[0], k)), [f[k, "1"], f[k, "2"], f[k], chips([k], i), plus(f[k], over[k])])
    for k in cfg["strong"]: hold(f"{n} {k}", num(row(main[0], k)), [f[k, "1"], f[k, "2"], f[k], chips([k], i)]); hold(f"{n} alone {k}", num(row(rest, k)), [f["alone " + k]])
    hold(n + " all weak", num(row(main[0], "All weak")), [f["weak", "1"], f["weak", "2"], f["weak"], chips(cfg["weak"], i)])
    hold(n + " all strong", num(row(main[0], "All strong")), [f["strong", "1"], f["strong", "2"], f["strong"], chips(cfg["strong"], i), plus(f["strong"], over["strong"])])
    hold(n + " strangers", num(row(main[0], "The strangers")), [f["strangers"], plus(f["strangers"], over["strangers"])])
    hold(n + " alone, all", num(row(rest, "All of them")), [f["alone"], plus(f["alone"], over["alone"])]); hold(n + " alone, strangers", num(row(rest, "The strangers")), [f["alone strangers"], plus(f["alone strangers"], over["alone strangers"])])
    hold(n + " fcpa6", num(row(rest, "fcpa6")), [f["fcpa6"], plus(f["fcpa6"], over["fcpa6"])]); hold(n + " wide-T", num(row(rest, "wide-t")), [f["wide-t"], plus(f["wide-t"], over["wide-t"]), plus(f["wide-t"], over["wide-t"], fixed["wide-t"])])
    for k in cfg["weak"]: hold(f"{n} {k} by street", num(row(street, k)), [mean(fig(R.of(f"{k}-{t}", lambda a: a[i]["streets"][s])) for t in "12") for s in range(4)])
    hold(n + " strong by street", num(row(street, "Strong files")), [mean(fig(R.of(f"{k}-{t}", lambda a: a[i]["streets"][s])) for k in cfg["strong"] for t in "12") for s in range(4)])
    looks = [x for k in ("bad", "strong", "weak") for x in (R.way(f"check-{k}", 0, "all"), fig(R.of(f"check-{k}", lambda a: a[0]["chips"])))]
    direct = [R.way("check-direct", 0, "all"), R.way("check-direct", 1, "all", 2), fig(R.of("check-direct", lambda a: a[0]["ways"][2] - a[1]["ways"][2] + a[2]["ways"][2]))]
    hold(n + " the exam's looks", num(tail.split("\n---")[0]), looks + direct + [mean(R.gap(f"{k}-{t}", [i], "all") for k in q for t in "12") for q in (cfg["weak"], cfg["strong"])])
    hold(n + " beside", num(text.split("People who bet the least")[1].split("\n\nbb/100 that")[0]), [f["tiny"], f["fcpa6-long"]])
less = lambda kinds: mean(mean(R.way(f"{k}-{t}", 0, "all", 1) for t in "12") for k in kinds)
for k in cfg["weak"]: hold("A less B " + k, num(row(halves[0], k)), [less([k])])
hold("A less B weak", num(row(halves[0], "All weak")), [less(cfg["weak"])]); hold("A less B strong", num(row(halves[0], "All strong")), [less(cfg["strong"])])
print(f"{same} figures the same to the last digit shown, {off} not; {len(num(page))} on the page")
