"""The pieces' exam (PLAN.md), read a second time. Written from the plan's words before any counted row was opened; uses nothing of pieces.py, told.py, braver.py or kit.py.

    python3 second.py ROWS SETTINGS        ROWS: a folder of archives. WORD= says when the manager gave the word, or PRACTICE=1

A session is the unit: its figure is chips a hand, which is bb/100 (a big blind is 100 chips). A part's error is the spread of its sessions / sqrt(sessions).
Groups are plain means of their tables, both tests together the mean of the two, errors in quadrature."""
import json, math, os, re, sys, tarfile

KINDS, STRANGERS, STRONG = ("formula", "amateur", "learned"), ("small", "second", "bot"), ("small", "second", "bot", "think")
CLOSED, MENDED = "5f581d9482a14d02984ba8d39b590460c39dcae1", "a125e87219d7ba18331af02140027f22a2cb9887"
# PLAN.md, "How many hands": hands a part, hands a session
HANDS = {**{f"{t}-{i}": (25800, 300) for t in STRONG for i in "12"}, **{f"{k}-{i}": (n, 300) for k, n in zip(KINDS, (16200, 39000, 16200)) for i in "12"},
         **{f"chips-{k}": (16200, 300) for k in KINDS}, **{f"check-dice-{k}": (3600, 300) for k in KINDS}, "check-ruler": (6000, 300), "check-ruler-chips": (600000, 300),
         "fcpa6": (20000, 20), "wide-t": (1200, 20), **{f"check-{c}": (1000200, 300) for c in ("bad", "mixed", "strong")}, "again-amateur-2-small-1": (2400, 300), "again-second-1": (2400, 300)}
MIXED = (10800, 12)     # hands a test over six kinds of table


def fig(x):
    n = len(x); m = sum(x) / n
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1) / n)
def mean(f): f = list(f); return sum(a for a, _ in f) / len(f), math.sqrt(sum(b * b for _, b in f)) / len(f)
def plus(*f): return sum(a for a, _ in f), math.sqrt(sum(b * b for _, b in f))
def z(f): return f[0] / f[1] if f[1] else math.copysign(math.inf, f[0]) if f[0] else 0.0
def show(f): return f"{f[0]:+.2f} ± {f[1]:.2f}"
def quiet(x):
    """Without the clocks."""
    return {k: quiet(v) for k, v in x.items() if k not in ("seconds", "thinking", "pricing")} if isinstance(x, dict) else [quiet(v) for v in x] if isinstance(x, list) else x


def load(folder):
    heads, rows, wrong, twice = {}, {}, [], 0
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".tar.xz"): continue
        with tarfile.open(os.path.join(folder, f)) as tar:
            for m in tar:
                text, part = tar.extractfile(m).read().decode(), m.name.split(".")[0]
                if m.name.endswith(".json"): heads.setdefault(part, []).append(json.loads(text)); continue
                for line in text.splitlines():
                    r = json.loads(line); n = r["number"] % 100_000     # two parts that share a seed lie 100,000 sessions apart
                    had = rows.setdefault(part, {}).get(n)
                    if had is None: rows[part][n] = r
                    else:
                        twice += 1
                        if quiet(had) != quiet(r): wrong.append(f"{part}, session {n}: played twice and not the same")
    return heads, rows, wrong, twice


def main(folder, cfg):
    heads, rows, wrong, twice = load(folder)
    mixed = {t: [p for p in rows if re.fullmatch(rf"({'|'.join(KINDS)})-[23]-({'|'.join(STRANGERS)})-{t}", p)] for t in "12"}
    for t in "12":
        if {(p.split("-")[0], p.split("-")[1]) for p in mixed[t]} != {(k, n) for k in KINDS for n in "23"} or len(mixed[t]) != 6: wrong.append(f"test {t}: not one table of each of the six kinds of mixed tables")
    want = {**HANDS, **{p: (MIXED[0] // 6, 300) for t in "12" for p in mixed[t]}}
    for p, (hands, each) in want.items():
        got = rows.get(p, {})
        if set(got) != set(range(hands // each)): wrong.append(f"{p}: {len(got)} of {hands // each} sessions, or other numbers")
        if any(r["hands"] != each for r in got.values()): wrong.append(f"{p}: a session of another length")
        if any(len(r["arms"]) != (3 if p in ("fcpa6", "wide-t") else 1) for r in got.values()): wrong.append(f"{p}: another number of bots")
        if any(a["odd"] for r in got.values() for a in r["arms"]): wrong.append(f"{p}: a bot said something else than it played")
    wrong += [f"{p}: not in the plan" for p in rows if p not in want] + [f"{p}: no head" for p in rows if p not in heads]
    for p, hs in heads.items():
        for h in hs:
            if not os.environ.get("PRACTICE") and h["commit"] != (MENDED if p in ("check-bad", "check-mixed") else CLOSED): wrong.append(f"{p}: played by {h['commit'][:9]}")
            wrong += [f"{p}: {n} is another file" for n, sha in h.get("files", {}).items() if sha != cfg["files"][n]["sha256"]]
    for k in ("engine", "settings"):
        if len({json.dumps(h[k]) for hs in heads.values() for h in hs}) != 1: wrong.append(f"more than one {k}")
    for a in ("amateur-2-small-1", "second-1"):
        wrong += [f"{a}, session {n}: another machine got something else" for n, r in rows.get("again-" + a, {}).items() if n in rows.get(a, {}) and quiet(r) != quiet(rows.get(a, {}).get(n))]
    print(f"{len(rows)} parts, {sum(map(len, rows.values()))} sessions, {twice} twice.")
    if wrong: print("\nNO VERDICT, the rows aren't right:\n" + "\n".join("- " + w for w in sorted(set(wrong))[:40])); return None

    full = lambda p: p.startswith(("fcpa6", "wide-t", "check-strong", *(t + "-" for t in STRONG)))       # there the figure is the mean over all hands that may be held, elsewhere the hand that was dealt
    way = lambda p, a=0: lambda r: r["arms"][a]["ways"][2 if full(p) else 1]
    chips = lambda r: r["arms"][0]["chips"]
    part = lambda p, get: fig([get(r) / r["hands"] for _, r in sorted(rows[p].items())])
    price, plain = (lambda p: part(p, way(p))), (lambda p: part(p, chips))
    gap = lambda p: part(p, lambda r: way(p)(r) - chips(r))
    same = lambda c, p: fig([(way(p)(rows[p][n]) - chips(r)) / r["hands"] for n, r in sorted(rows[c].items()) if n in rows[p]])       # prices less plain chips, of the evenings that both have
    f = {}
    for what, get in (("", price), (" chips", plain), (" gap", gap)):
        for t in "12":
            for g, tables in (("strong", STRONG), ("strangers", STRANGERS), ("weak", KINDS)): f[g + what, t] = mean(get(f"{x}-{t}") for x in tables)
            for x in STRONG + KINDS: f[x + what, t] = get(f"{x}-{t}")
            f["mixed" + what, t] = mean(map(get, mixed[t]))
        for g in ("strong", "strangers", "weak", "mixed", *STRONG, *KINDS): f[g + what] = mean([f[g + what, "1"], f[g + what, "2"]])

    # the exam's look at itself
    sick, ends = [], lambda x: x[0] - 1.96 * x[1]
    for c in ("check-bad", "check-ruler"):
        if z(price(c)) > -2.5 or ends(price(c)) > cfg["limits"]["weak"]: sick.append(f"{c}: not refused, {show(price(c))}")
    apart = {**{c: gap(c) for c in ("check-bad", "check-mixed", "check-strong")}, **{g: f[g + " gap"] for g in ("strong", "mixed", "weak")}, "check-ruler-chips": same("check-ruler-chips", "check-ruler"),
             **{f"chips-{k}": same(f"chips-{k}", f"{k}-1") for k in KINDS}}
    apart["three kinds' chips"], dice = mean(apart[f"chips-{k}"] for k in KINDS), mean(price(f"check-dice-{k}") for k in KINDS)
    sick += [f"{c}: prices and chips {show(x)} apart" for c, x in apart.items() if abs(z(x)) >= 3]
    if abs(z(dice)) >= 3: sick.append(f"other dice: {show(dice)}")

    # the attackers
    B, R = cfg["today's best over the bot without its thinking"], cfg["that bot over the fixed file"]
    less = lambda p, b: part(p, lambda r: way(p)(r) - way(p, b)(r))
    attack = {("fcpa6", "next"): less("fcpa6", 1), ("fcpa6", "the bot that doesn't think"): plus(less("fcpa6", 1), cfg["next over B"]["fcpa6"], B["fcpa6"]),
              ("wide-t", "R+"): plus(less("wide-t", 1), cfg["next over B"]["wide-t"], B["wide-t"], R["wide-t"])}

    def verdict(n, at):
        no = [f"{g}: {show(f[g])}" for g in ("strong", "strangers") if f[g][0] - n * f[g][1] <= -0.75] + [f"{k}: {show(f[k])}" for k in KINDS if f[k][0] - n * f[k][1] <= -2]
        no += [f"{t}: {show(f[t])}, two errors behind" for t in STRONG if z(f[t]) <= -2]
        no += [f"{a} against {w}: {show(x)}" for (a, w), x in attack.items() if x[0] + at * x[1] > {"fcpa6": 5, "wide-t": 20}[a]]
        won = ["strong players"] * all(z(f["strong", t]) >= 2.5 and z(f["strangers", t]) >= 2 for t in "12") + ["weak tables"] * all(z(f["weak", t]) >= 2.5 for t in "12")
        return ("the exam says nothing" if sick else "passes" if won and not no else "don't adopt"), won, no
    said, won, no = verdict(1.96, 2.06)
    print(f"\n**{said}**. Clear wins: {', '.join(won) or 'none'}. Refused by: {'; '.join(no) or 'nothing'}. Wrong with the exam itself: {'; '.join(sick) or 'nothing'}.")
    print("With other numbers of errors in every limit: " + ", ".join(f"{n}: {verdict(n, n)[0]}" for n in (1.64, 2, 2.06, 2.5, 3)) + ".")
    print("\n| | Test 1 | Test 2 | Both | In plain chips | Prices less chips |\n| --- | ---: | ---: | ---: | ---: | ---: |")
    for g in ("strong", *STRONG, "strangers", "weak", *KINDS, "mixed"): print(f"| {g} | {show(f[g, '1'])} | {show(f[g, '2'])} | {show(f[g])} | {show(f[g + ' chips'])} | {show(f[g + ' gap'])} |")
    print("\n| Mixed table | Test 1 | Test 2 |\n| --- | ---: | ---: |")
    for p in sorted(mixed["1"]): print(f"| {p[:-2]} | {show(price(p))} | {show(price(p[:-1] + '2'))} |")
    print("\n| One figure | |\n| --- | ---: |")
    for w, x in [*((f"{a} more than from {w}", x) for (a, w), x in attack.items()), *((f"{a} more than without the new thinking", less(a, 2)) for a in ("fcpa6", "wide-t")),
                 *((f"{c}, prices", price(c)) for c in ("check-bad", "check-mixed", "check-strong", "check-ruler")), *((f"{c}, chips", plain(c)) for c in ("check-bad", "check-mixed", "check-strong", "check-ruler-chips")),
                 *((f"plain chips of test 1, {k}", plain(f"chips-{k}")) for k in KINDS), ("plain chips of test 1, three kinds", mean(plain(f"chips-{k}") for k in KINDS)), ("other dice", dice),
                 *((f"prices less chips, {c}", x) for c, x in apart.items())]: print(f"| {w} | {show(x)} |")
    return said


if __name__ == "__main__":
    if not (os.environ.get("PRACTICE") or os.environ.get("WORD")): sys.exit("Counted rows are opened once, when none is missing. WORD='when and by whose word', or PRACTICE=1")
    print(f"# The pieces' exam, read a second time{' (made-up rows)' if os.environ.get('PRACTICE') else ': ' + os.environ['WORD']}\n")
    with open(sys.argv[2], encoding="utf-8") as at: main(sys.argv[1], json.load(at))
