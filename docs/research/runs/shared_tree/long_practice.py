"""LONG.md: finds what a machine has, and reads the test. The rule is on the page, written before any training. Standard library only.
  long_practice.py find W finer_five.txt FOLDER ...    links what is there already into W (card tables by their sums, strangers by their head, the outside bot by its size)
  long_practice.py sums TABLES NAME finer_five.txt     are these card tables the right ones?
  long_practice.py count OUT OUT ...                   how many sets are whole, opens no figure (OUT is long_practice.sh's folder of results)
  long_practice.py read OUT OUT ...                    the reading, once
  long_practice.py where OUT OUT ...                   after the reading, no rule: the exam's chance, by where `five` stands on the lab's scale and how much longer the next file trains
CHANCES=.../next_tree/one_tree/chances.py is the program for the exam's chances. Every figure is bb/100, the first file minus the second on the same cards, ± one error."""
import glob, hashlib, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from read import BOTH, LUCK, PEOPLE, STRONG, WEAK, mean, over as several, show

TINY = bool(os.environ.get("TINY")); LEAST, LEAST_END = (1, 1) if TINY else (5, 3)       # sets through 100 million rounds, and through 200 million, fewer aren't read
K60S = {"river": "1bb5508d4762b032", "turn": "91f94ce711d6afe5", "flop": "82de104bb115eb44"}       # the strangers' card tables: cards k60s 60 1317477 of run.sh
MENU = {"lean": '"menu":"six-lean"', "third": '"menu":"spec:pre_hu=3x,a/3.75x,a/2.6x,a/a '}; B_SIZE = 4221849608; KINDS = "the exam's three weak kinds"


def wanted(path):
    names = {"k60s": dict(K60S)}
    for w in (l.split() for l in open(path)):
        if w and w[0] == "sum" and w[1] in ("k200", "flopturn"): names.setdefault(w[1], {})[w[2]] = w[3]
    return names


def sums(folder): return {s: hashlib.sha256(open(f"{folder}/{s}.abs", "rb").read()).hexdigest()[:16] for s in ("river", "turn", "flop")}


def link(path, to):
    os.makedirs(os.path.dirname(to), exist_ok=True)
    if os.path.realpath(path) != os.path.realpath(to): os.path.lexists(to) and os.remove(to); os.symlink(os.path.realpath(path), to)


def find(w, five, roots):
    want = wanted(five); w = os.path.abspath(w); have = {n for n in want if os.path.exists(f"{w}/tables/{n}/done")}
    have |= {n for n in MENU if os.path.exists(f"{w}/files/{n}-1.bps")} | ({"b"} if os.path.exists(f"{w}/b/B-small.plcp") else set()); seen = set()
    for root in roots:
        for at, folders, files in os.walk(root):
            folders[:] = sorted(f for f in folders if f not in (".git", "node_modules", ".cargo", ".rustup", "deps", ".cache")); here = os.path.realpath(at)
            if here in seen or here == w or here.startswith(w + "/"): folders[:] = [] if here != at or here in seen or here == w else folders; continue
            seen.add(here)
            if {"river.abs", "turn.abs", "flop.abs"} <= set(files) and len(have & set(want)) < len(want):
                s = sums(at)
                for n in want:
                    if n not in have and s == want[n]:
                        for x in s: link(f"{at}/{x}.abs", f"{w}/tables/{n}/{x}.abs")
                        open(f"{w}/tables/{n}/done", "w").write("found\n"); have.add(n); print(f"found the card tables {n}: {at}")
            for f in files:
                p = f"{at}/{f}"
                if f.endswith(".bps") and not {"lean", "third"} <= have:
                    with open(p, "rb") as h: head = h.read(6000).decode("latin-1")
                    rounds = re.search(r'"iterations":(\d+)', head)
                    for n, menu in MENU.items():        # a stranger as run.sh made it: its tree, the odd card tables, about 10 million rounds
                        if n not in have and menu in head and "b0bd6856fd6d3dae" in head and '"players":6' in head and rounds and 5e6 < int(rounds[1]) < 20e6:
                            link(p, f"{w}/files/{n}-1.bps"); have.add(n); print(f"found the stranger {n}: {p}, {int(rounds[1]) / 1e6:.1f} million rounds")
                if f == "B-small.plcp" and "b" not in have and os.path.getsize(p) == B_SIZE and os.path.isdir(f"{at}/buckets-200"):
                    link(p, f"{w}/b/B-small.plcp"); link(f"{at}/buckets-200", f"{w}/b/buckets-200"); have.add("b"); print(f"found the outside bot: {p}")
    print("not here: " + (", ".join(x for x in ("k200", "flopturn", "k60s", "lean", "third", "b") if x not in have) or "nothing"))


def over(pairs):
    """Several sets together, 0.2 for the luck of a pair of trainings. None if a set lacks it."""
    return None if None in pairs or not pairs else several(pairs) if len(pairs) > 1 else [pairs[0][0], math.hypot(pairs[0][1], LUCK)]


def rows(out, s, table, arm):
    for group in ("through", "end"):
        path = f"{out}/{table}-{group}-{s}.jsonl"
        for line in open(path) if os.path.exists(path) else ():
            r = json.loads(line)
            if r["arm"] == arm: assert r["illegal"] == 0, (path, "an illegal move"); return r
    return None


def gap(have, tables, a, b):
    out, s = have; each = []
    for t in tables:
        x, y = rows(out, s, t, a), rows(out, s, t, b)
        if x is None or y is None: return None
        assert x["seed"] == y["seed"] and len(x["rows"]) == len(y["rows"]), (out, t); each.append([p - q for p, q in zip(x["rows"], y["rows"])])
    return mean([sum(v) / len(v) for v in zip(*each)])


def strangers(have, a, b):
    """The strangers this set has: two or three (the outside bot isn't on every machine)."""
    out, s = have; return gap(have, [t for t in BOTH if os.path.exists(f"{out}/{t}-through-{s}.jsonl")], a, b)


def lines(sets, a, b):
    alone = {f"  {t}": over([g for h in sets for g in [gap(h, [f"five-{t}", f"in-{t}"], a, b)] if g]) for t in STRONG}
    return {"among strangers": over([strangers(h, a, b) for h in sets]), **alone, "the exam's three weak kinds": over([gap(h, PEOPLE, a, b) for h in sets]),
            **{f"  {t}": over([gap(h, [t], a, b) for h in sets]) for t in PEOPLE}, "folk": over([gap(h, ["folk"], a, b) for h in sets])}


def whole(outs, group):
    have = sorted(((o, p.rsplit("-", 1)[1][:-6]) for o in outs for p in glob.glob(f"{o}/learned-{group}-*.jsonl")), key=lambda x: x[1])
    assert len({s for _, s in have}) == len(have), "the same set twice"; return have


def table(title, sets, pairs):
    f = {p: lines(sets, *p) for p in pairs}; name = lambda x: x.replace("k200-", "k200 ").replace("flopturn-", "flopturn ")
    print(f"\n### {title} ({len(sets)} sets)\n\n| | " + " | ".join(f"{name(a)} less {name(b)}" for a, b in pairs) + " |\n| --- |" + " --- |" * len(pairs))
    for n in f[pairs[0]]: print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(f[p][n]) if f[p][n] else "not played" for p in pairs) + " |")
    return f


def chance(f):
    """The exam's chance with these leads and a quarter lost, by ../next_tree/one_tree/chances.py: the row that counts."""
    words = [f"{k}={f[n][0]:+.3f}±{f[n][1]:.3f}" for k, n in (("strangers", "among strangers"), *((k, f"  {k}") for k in PEOPLE))]
    said = subprocess.run([sys.executable, os.environ.get("CHANCES", os.path.join(HERE, "../next_tree/one_tree/chances.py")), *words], capture_output=True, text=True, check=True).stdout
    print("\n`chances.py " + " ".join(words) + "`\n\n" + said); return float(re.search(r"Condition 5: ([\d.]+)", said)[1])


def attacks(outs):
    got = {}
    for p in sorted(p for o in outs for p in glob.glob(f"{o}/fcpa6-*.csv")):
        arm, s = os.path.basename(p)[6:-4].rsplit("-", 1); lines_ = [l.rstrip("\n").split(",") for l in open(p)]; d, a = lines_[0].index("deal"), lines_[0].index("a6")
        got[arm, s] = {int(l[d]): float(l[a]) / 6 for l in lines_[1:]}
    return got


def attacked(got, a, b):
    """fcpa6 wins more from a than from b: the mean over the sets that have both, the error of the deals (the same deals in every set) with the luck of the trainings left out."""
    sets = sorted({s for x, s in got if x == a} & {s for x, s in got if x == b})
    if not sets: return None
    keys = sorted(got[a, sets[0]]); m = mean([sum(got[a, s][k] - got[b, s][k] for s in sets) / len(sets) for k in keys]); return [m[0], m[1], len(sets)]


def verdict(lead, odds, worse):
    """LONG.md, "The rule", for one candidate: (yes or no, why). worse: what fcpa6 wins more from it than from k200-25, or None."""
    why = []
    if odds < 0.50: why.append(f"the exam's chance is {odds:.2f}, 0.50 is asked for")
    if lead["folk"][0] < -2 * lead["folk"][1]: why.append("behind at the folk by 2 errors")
    if worse is None: why.append("fcpa6 hasn't played yet: no yes without it")
    elif worse[0] > 5: why.append(f"fcpa6 wins {worse[0]:.1f} more, 5 allowed")
    return not why, "; ".join(why) or "all three conditions hold"


def choice(said):
    """said: {candidate: (yes, chance)}. The finer cards need a larger machine, so they have to be better by 0.05."""
    k, f = said["k200-100"], said["flopturn-100"]
    if k[0] and f[0]: return "flopturn-100" if f[1] >= k[1] + 0.05 else "k200-100"
    return "k200-100" if k[0] else "flopturn-100" if f[0] else None


def read(outs):
    sets, end = whole(outs, "through"), whole(outs, "end"); print(f"{len(sets)} sets through 100 million rounds ({', '.join(s for _, s in sets)}), {len(end)} through 200 million ({', '.join(s for _, s in end)})")
    if len(sets) < LEAST: sys.exit(f"fewer than {LEAST} sets: not read")
    table("1. What practice brings, 200 groups", sets, [("k200-50", "k200-25"), ("k200-100", "k200-50"), ("k200-100", "k200-25")])
    table("1b. What practice brings, finer cards", sets, [("flopturn-50", "flopturn-25"), ("flopturn-100", "flopturn-50"), ("flopturn-100", "flopturn-25")])
    table("2. Finer cards less 200 groups", sets, [(f"flopturn-{n}", f"k200-{n}") for n in (25, 50, 100)])
    f = table("3. The candidates, four times the practice", sets, [("k200-100", "k200-25"), ("flopturn-100", "k200-25")]); got, said = attacks(outs), {}
    for c in ("k200-100", "flopturn-100"):
        lead = f[c, "k200-25"]; print(f"\n**{c} less k200-25, the exam's chance:**", end=""); odds, worse = chance(lead), attacked(got, c, "k200-25"); yes, why = verdict(lead, odds, worse); said[c] = (yes, odds)
        print(f"fcpa6 wins more than from k200-25: " + ("not played" if worse is None else f"{worse[0]:+.1f} ± {worse[1]:.1f} ({worse[2]} sets)") + f"\n\n**{c}: {'YES' if yes else 'NO'}** ({why})")
    best = choice(said); print("\n**ANSWER: " + (f"{best}, four times as long" + (", with finer cards" if best.startswith("f") else ", with 200 groups") if best else "none, four times the practice is too small for an exam") + "**")
    print("\nSet by set, among strangers, then the three weak kinds:")
    for a, b in (("k200-100", "k200-25"), ("flopturn-100", "k200-25"), ("flopturn-100", "k200-100")):
        print(f"  {a} less {b}: " + ", ".join(show(strangers(h, a, b)) for h in sets) + " | " + ", ".join(show(gap(h, PEOPLE, a, b)) for h in sets))
    if len(end) < LEAST_END: print(f"\nAfter 200 million rounds: fewer than {LEAST_END} sets, not read")
    else:
        table("4. Shown only: eight times the practice", end, [("k200-200", "k200-100"), ("flopturn-200", "flopturn-100"), ("flopturn-200", "k200-200"), ("k200-200", "k200-25"), ("flopturn-200", "k200-25")])
    pairs = [(a, b) for a, b in (("flopturn-25", "k200-25"), ("flopturn-100", "k200-100"), ("flopturn-200", "k200-200"), ("k200-200", "k200-25"), ("flopturn-200", "k200-25")) if attacked(got, a, b)]
    if pairs: print("\nfcpa6 wins more: " + ", ".join("{} less {} {:+.1f} ± {:.1f} ({} sets)".format(a, b, *attacked(got, a, b)) for a, b in pairs))


def where(outs, at=(25, 50, 100, 200), times=(1, 2, 4, 8)):
    sets = whole(outs, "end"); prog = os.environ.get("CHANCES", os.path.join(HERE, "../next_tree/one_tree/chances.py"))
    for x in at:
        for t in times:
            for arm in ("flopturn", "k200"):
                if x * t > 200 or (arm == "k200" and t == 1): continue
                f = lines(sets, f"{arm}-{x * t}", f"k200-{x}"); words = [f"{k}={f[n][0]:+.3f}±{f[n][1]:.3f}" for k, n in (("strangers", "among strangers"), *((k, f"  {k}") for k in PEOPLE))]
                said = subprocess.run([sys.executable, prog, *words], capture_output=True, text=True, check=True).stdout
                print(f"{x} x{t} {arm}: strangers {show(f['among strangers'])} kinds {show(f[KINDS])} folk {show(f['folk'])} chance {re.search(r'Condition 5: ([0-9.]+)', said)[1]}", flush=True)


if __name__ == "__main__":
    what, args = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "find": find(args[0], args[1], args[2:])
    elif what == "sums":
        got, want = sums(args[0]), wanted(args[2])[args[1]]; print(got, want); sys.exit(got != want)
    elif what == "count":
        for g, n in (("through", "through 100"), ("end", "through 200")): print(n, "million rounds:", ", ".join(s for _, s in whole(args, g)) or "no set")
        print("fcpa6:", ", ".join("-".join(k) for k in sorted(tuple(os.path.basename(p)[6:-4].rsplit("-", 1)) for o in args for p in glob.glob(f"{o}/fcpa6-*.csv"))) or "nothing")
    elif what == "read": read(args)
    elif what == "where": where(args)
    else: sys.exit(__doc__)
