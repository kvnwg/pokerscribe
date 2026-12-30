"""Made-up exams with a known truth, of the real settings' size, read by the exam's own reader.

    KIT=~/braver python3 docs/research/runs/exam/braver/check/verdicts.py [1 2 3 4 5 6 7 8]      (KIT: a checkout of the exam's branch)"""
from made import *
c, WHICH = cfg(), sys.argv[1:] or list("12345678")


if "1" in WHICH:
    print("== 1. a known truth")
    CASES = [("no difference", {}, "don't"), ("weak +4 everywhere", {"weak":4.}, "passes"), ("weak +4 in test 1 only", {"formula-1":4.,"amateur-1":4.,"learned-1":4.}, "don't"),
     ("weak +4, strong -1.0", {"weak":4.,"strong":-1.}, "don't"), ("weak +5, one weak kind -3", {"weak":5.,"amateur":-3.}, "don't"),
     ("weak +4, fcpa6 +15", {"weak":4.,"fcpa6":15.}, "don't"), ("weak +4, wide-t +15", {"weak":4.,"wide-t":15.}, "?"), ("weak +4, wide-t +90", {"weak":4.,"wide-t":90.}, "?"),
     ("weak +4, alone +1", {"weak":4.,"alone":1.}, "don't"), ("strong +0.8", {"strong":.8}, "?"), ("strong +0.8 but big-tree only", {"big-tree":3.2}, "don't"),
     ("strangers only -1, big-tree +3", {"weak":4.,"small":-1.,"second":-1.,"bot":-1.,"big-tree":3.}, "don't"), ("one stranger -2.0 alone, weak +4", {"weak":4.,"second":-2.}, "?"),
     ("weak -4", {"weak":-4.}, "don't"), ("bad bot not refused", {"weak":4.,"check-bad":0.}, "says nothing"), ("ruler sees nothing", {"weak":4.,"check-direct":0.}, "says nothing")]
    for what, t, want in CASES:
        h, why = verdict(c, rows(c, t, exact=True)); print(f"{what:34} want {want:13}| {h[33:90]} | {why[0][:150]}")

if "2" in WHICH:
    print("== 2. archives: missing, twice, mixed")
    K.HERE = TMP; ROWS = TMP + "/rows"
    def go(what, got, cut=lambda p, k: k % 3, after=None):
        pack(c, got, ROWS, cut)
        if after: after()
        try: h, why = verdict(c, K.load()); r = h[:70] + " | " + "; ".join(why)[:330]
        except SystemExit as e: r = "STOPS: " + str(e)[:200]
        except Exception as e: r = "CRASHES: " + type(e).__name__ + " " + str(e)[:120]
        print(f"* {what}: {r}")
    win = rows(c, {"weak": 12.}, exact=True)
    go("whole, three machines", win)
    g = copy.deepcopy(win); [g["learned-2"][1].pop(k) for k in list(g["learned-2"][1]) if k % 3 == 1]; go("one machine's rows of a part missing", g)
    def twice(change):
        def f():
            p = K.parts(c)["formula-1"]; h, rs = win["formula-1"]; r = copy.deepcopy(rs[7]); change(r)
            with tarfile.open(ROWS + "/formula-1.from-7.tar.xz", "w:xz") as tar:
                for nm, t in (("formula-1.json", json.dumps(h[0])), ("formula-1.7-1.jsonl", json.dumps(r) + "\n")):
                    i = tarfile.TarInfo(nm); i.size = len(t); tar.addfile(i, io.BytesIO(t.encode()))
        return f
    go("a session there twice, the same", win, after=twice(lambda r: None))
    go("twice, another figure", win, after=twice(lambda r: r["arms"][0]["ways"].__setitem__(1, 99.)))
    go("twice, only 'file' differs", win, after=twice(lambda r: r.__setitem__("file", 5.)))
    g = copy.deepcopy(win); other = "d6ae6db9" + "0"*56      # any other form
    for n in ("second-2", "alone-second-2"): g[n] = ([{**g[n][0][0], "files": {**g[n][0][0]["files"], "second": other}}], g[n][1])
    go("some machines had another form of the bigger stranger", g)
    g = copy.deepcopy(win); r = g["amateur-1"][1]; 
    for k in list(r)[:3]: r[k]["hands"] = 20
    go("rows with another number of hands", g)
    g = copy.deepcopy(win); g["strong-extra"] = g["small-1"]; go("a part that doesn't exist", g)
    g = copy.deepcopy(win); r = g["formula-1"][1]; r[99999] = {**r[0], "number": 99999}; go("a session too many", g)
    g = copy.deepcopy(win); g["formula-2"] = (g["formula-2"][0], copy.deepcopy(g["formula-1"][1])); go("test 2 holds the rows of test 1", g)
    g = copy.deepcopy(win); g["bot-1"] = ([{**g["bot-1"][0][0], "commit": "d"*40}], g["bot-1"][1]); go("one part from another commit", g)
    g = copy.deepcopy(win); 
    for n in ("again-formula-1",): g[n][1].clear()
    go("the parts played again missing", g)

if "3" in WHICH:
    print("== 3. after the rows are in")
    got = rows(c, {"weak": 3.}, exact=True)      # +3 at each: 1.1 to 1.6 errors in a test
    print("as committed:", verdict(c, got)[0][33:]); K.CLEAR = 1.0
    print("a reader changed after the rows are in:", verdict(c, got)[0][33:])
    c2 = {**c, "limits": {**c["limits"], "weak": -20.}}; K.CLEAR = 2.5
    print("a limit changed in the settings:", verdict(c2, got))
    t = B.read(c, rows(c, {"weak": 4., "check-direct": 0.}, exact=True)); print("says nothing, and yet the page shows", t.count("±"), "figures")

if "4" in WHICH:
    print("== 4. two candidates")
    c = cfg(**{"words B": raw["practice words B"]}); one = cfg()
    def show(what, a, b, change=None):
        g = rows(c, a, exact=True, b=b); change and change(g); t = B.read(c, g)
        print(f"* {what}:", [l[:3] + l[-75:] for l in t.splitlines() if l.startswith("| **A**") or l.startswith("| **B**")] or t[:200].replace("\n", " "))
        return t
    W = {"weak": 12.}
    t = show("A wins, B wins", W, W)
    show("A wins, B loses 1.0 among strong", W, {**W, "strong": -1.})
    show("A level, B wins", {}, W)
    show("A wins, fcpa6 +15 from B", W, {**W, "fcpa6": 15.})
    show("B's rows missing one session", W, W, lambda g: g["bot-1"][1].pop(3))
    show("check-direct sees nothing", {**W, "check-direct": 0.}, W)
    print("words of A on A's page, of B on B's:", [raw["practice words" + x] in p for x, p in zip(("", " B"), t.split("\n---\n")[1:])])
    g1 = rows(one, W, exact=True); alone = B.read(one, g1); a = t.split("\n---\n")[1].strip().replace("# Candidate A:", "# The exam of the braver council:")
    print("A's page beside B is the page of A alone:", a.strip() == alone.strip(), [ (x[:90], y[:90]) for x, y in zip(a.splitlines(), alone.strip().splitlines()) if x != y][:3])
    print("errors of a difference A less B:", [l for l in t.splitlines() if "All weak tables" in l][:1])

if "5" in WHICH:
    print("== 5. one candidate's ruler is off")
    W = {"weak": 12.}
    c = cfg(**{"words B": raw["practice words B"]})
    def off(g):
        for t in (1, 2):
            for r in g[f"learned-{t}"][1].values(): r["arms"][1]["chips"] += 300 * 60.
    g = rows(c, W, exact=True, b=W); off(g); t = B.read(c, g)
    for l in t.splitlines():
        if l.startswith("| **A**") or l.startswith("| **B**") or "the ruler and the plain chips" in l: print(l[:8], l[-150:])

if "6" in WHICH:
    print("== 6. how often a bot passes by the errors in the settings (sizes.py's own figures)")
    sys.path.insert(0, AT)
    import sizes as Z
    c = cfg(); se = Z.errors_of(c); Z.TRIES = 6000
    for what, w, s in (("level everywhere", (0, 0, 0), 0.), ("level at the weak tables, +0.8 at each stranger", (0, 0, 0), .8), ("+25, +10, +25, truly 0.75 worse at each stranger", (25, 10, 25), -.75),
                       ("+25, -2, +25", (25, -2, 25), 0.), ("+25, +10, +25", (25, 10, 25), 0.)):
        print(f"* {what}:", *Z.chance(c, se, dict(zip(c["weak"], w)), strong=s))

if "7" in WHICH:
    print("== 7. every session is somebody's, once, and nobody plays much longer than the rest")
    for b in (None, raw["practice words B"]):
        for fetch in ("0", "0.9"):
            os.environ["FETCH"], c, bad, span = fetch, cfg(**{"words B": b}), [], []
            for n in range(6, 31):
                all_, seen = B.parts(c), {}
                work = B.machines(c, n)
                for _, parts in work:
                    for name, share in parts:
                        a, z = (0, all_[name]["sessions"] - 1) if share == "1/1" else map(int, share.split("-"))
                        for k in range(a, z + 1): seen[name, k] = seen.get((name, k), 0) + 1
                want = {(p, k) for p, x in all_.items() for k in range(x["sessions"])}
                if set(seen) != want or set(seen.values()) != {1}: bad.append(n)
                h = [x for x, _ in work]; span.append((n, round(min(h), 1), round(max(h), 1)))
            print(f"* {'two candidates' if b else 'one'}, FETCH={fetch}: 6 to 30 machines, wrong at {bad or 'none'}; hours, shortest and longest at 16, 18, 20:", [x for x in span if x[0] in (16, 18, 20)])

if "8" in WHICH:
    print("== 8. A's page beside a B of any kind, against the page of an exam where A sits alone; and B's likewise")
    c, one, W = cfg(**{"words B": raw["practice words B"]}), cfg(), {"weak": 12.}
    solo = lambda words, true: B.read(cfg(words=words), rows(cfg(words=words), true, exact=True)).strip().splitlines()
    alike = lambda page, letter, alone: [(x, y) for x, y in zip(page.strip().replace(f"# Candidate {letter}:", "# The exam of the braver council:", 1).splitlines(), alone) if x != y] + [()] * abs(len(page.strip().splitlines()) - len(alone))
    for what, b in (("wins", W), ("level", {}), ("loses everywhere", {"weak": -20., "strong": -5., "alone": 9., "fcpa6": 40., "wide-t": 300.}), ("30 better", {"weak": 30., "strong": 5.})):
        _, pa, pb = B.read(c, rows(c, W, exact=True, b=b)).split("\n---\n")
        da, db = alike(pa, "A", solo(raw["practice words"], W)), alike(pb, "B", solo(raw["practice words B"], b))
        print(f"* B {what}: lines that differ, A's page {len(da)}, B's page {len(db)}", [y[0][:60] + " ... " + y[0][-90:] for y in db if y][:2])
    def broken(what, change):
        g = rows(c, W, exact=True, b=W); change(g)
        try: t = B.read(c, g); r = t[:75].replace("\n", " ") + " | " + "; ".join(l for l in t.splitlines() if l.startswith("- "))[:140]
        except (Exception, SystemExit) as e: r = f"CRASHES: {type(e).__name__} {e}"
        print(f"* {what}: {r}")
    some = lambda part, how: lambda g: [how(r) for k, r in g[part][1].items() if k < 20]
    broken("20 rows without B's arm, formula-1", some("formula-1", lambda r: r["arms"].pop(1)))
    broken("20 rows without B's arm, alone-small-1", some("alone-small-1", lambda r: r["arms"].pop(1)))
    broken("20 rows without B's arm, fcpa6", some("fcpa6", lambda r: r["arms"].pop(1)))
    broken("20 rows with A and B in each other's place, formula-1", some("formula-1", lambda r: r["arms"].insert(0, r["arms"].pop(1))))
    broken("B alone says something else than it plays", some("small-1", lambda r: r["arms"][1].__setitem__("odd", 1)))
    broken("B alone came out different where a part is played again", some("again-formula-1", lambda r: r["arms"][1].__setitem__("chips", 1.)))
    broken("a figure of B isn't a number", some("formula-1", lambda r: r["arms"][1]["ways"].__setitem__(1, float("nan"))))
    broken("a figure of B isn't a number, at the attacker", some("fcpa6", lambda r: r["arms"][1].__setitem__("ways", [float("nan")] * 3)))
