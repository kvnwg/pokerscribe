"""The check of the shelf's free books (CHECK.md here), written before a hand of it was played. One free machine, $0.

    L=folder BIN=target/release [TWO100=file] [FREE50=file K90=its card groups] [FIVE=file] [BASE=the book to beat] [JUDGE=small-50] python3 check.py train two-50|six-25           the strangers and what else has to be trained
    L=... python3 check.py play two-50|six-25 STEP [STEP ...]
    L=... python3 check.py read two-50|six-25 STEP [STEP ...]        only what is complete, each figure once

L is book.sh's folder: BOOK.bps, k200. Steps: strangers, weak (plain files); think, think-weak (the thinking over them); fcpa6, wide-t (the attackers); menu (two-50 only: the wide menu against the small one).
JUDGE is the arm that is judged: the book itself, or `small-50` for `two-50` (CHECK.md says when). ONLY=arm plays that arm's half of think, think-weak, fcpa6 and wide-t: the other half can follow later, on the same cards. Every step goes on after a stop. TRY=1: tiny sizes and practice cards. With STAND=file and STANDCARDS=its card groups that file takes the place of every one that isn't there."""
import glob, json, math, os, subprocess, sys, time

E, HERE = os.environ.get, os.path.dirname(os.path.abspath(__file__))
L, TRY, T = os.environ["L"], bool(E("TRY")), E("T", "4")
READ = "read=never-all-in+near-all-in+tiny-first"
THINK = "streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"      # our best bot's (../../exam/thinker/FROZEN_FIVE.md)
RIVER = "streets=river&blind=0.2&known=0.01&menu=six-lean"      # the river thinker of the first two-player book's question g: with two players the full thinking can't be counted (CHECK.md)
KINDS = {"formula": 1316672, "amateur": 1316673, "learned": 1316674}
K200, K60S = f"{L}/k200", f"{L}/k60s"
# The strangers' menus: sizes that our books don't have. ODD is free_check/train.sh's; THIRD bets a third, two thirds and more than the pot
AFTER = " flop_mw=0.65,a/a/- turn_mw=0.5,a/a/- river_mw=0.5,a/a/-"
ODD = "spec:pre_hu=3x,a/3.75x,a/2.6x,a/a pre_mw=3x,a/3.75x,a/2.6x,a/a open_sb=4x,a flop_hu=0.41,0.62,1.22,a/0.6,a/a turn_hu=0.4,0.87,1.8,a/0.6,a/a river_hu=0.4,0.87,1.8,a/0.6,a/a" + AFTER
TWO = {"odd2": "spec:pre_hu=3x,a/3.75x,a/2.6x,a/a open_sb=4x,a flop_hu=0.41,0.62,1.22,a/0.6,a/a turn_hu=0.4,0.87,1.8,a/0.6,a/a river_hu=0.4,0.87,1.8,a/0.6,a/a",
       "third2": "spec:pre_hu=2.2x,a/3.3x,a/2.4x,a/a open_sb=3.5x,a flop_hu=0.3,0.66,1.15,a/0.9,a/a turn_hu=0.3,0.66,1.15,a/0.9,a/a river_hu=0.3,0.66,1.15,a/0.9,a/a limp=merged"}
SMALL = "spec:pre_hu=2.5x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a open_sb=3x+1.5l,a flop_hu=0.33,0.5,0.75,1,1.5,a/0.75,a/a turn_hu=0.5,1,1.5,a/0.75,a/a river_hu=0.5,1,1.5,a/0.75,a/a limp=merged"       # `five`'s own, for two
BOOKS = {
    "two-50": {
        "chairs": 2, "blinds": 50, "base": E("BASE", "two-100"), "arms": ("two-50", "two-100", "small-100", "small-50", "half"),
        "files": {"two-50": (f"{L}/two-50.bps", K200), "half": (f"{L}/two-50-20000000.small.bps", K200), "two-100": (E("TWO100"), K200), "small-50": (f"{L}/small-50.bps", K200), "small-100": (f"{L}/small-100.bps", K200), "odd2": (f"{L}/odd2.bps", K60S), "third2": (f"{L}/third2.bps", K60S)},
        "train": {"small-50": (SMALL, K200, 1321233, 20000000, {}), "small-100": (SMALL, K200, 1321250, 20000000, {"stack_bb": 100}), "odd2": (TWO["odd2"], K60S, 1321234, 10000000, {}), "third2": (TWO["third2"], K60S, 1321235, 10000000, {})},
        "strangers": (1321238, ("odd2", "third2"), 40000, 10), "weak": (1321239, tuple(KINDS), 40000, 10),
        "think": (1321240, ("odd2", "third2"), 2000, 20), "think-weak": (1321241, tuple(KINDS), 1000, 10), "thinker": RIVER, "attack": (1321242, {"fcpa6": 400000, "wide-t": 40000}), "menu": ((1321243, 1321244), 40000, 10)},
    "six-25": {
        "chairs": 6, "blinds": 25, "base": E("BASE", "free50"), "arms": ("six-25", "free50", "five", "half"),
        "files": {"six-25": (f"{L}/six-25.bps", K200), "half": (f"{L}/six-25-80000000.small.bps", K200), "free50": (E("FREE50"), E("K90")), "five": (E("FIVE"), K200), "mwi25": (f"{L}/mwi25.bps", K60S), "odd25": (f"{L}/odd25.bps", K60S)},
        "train": {"mwi25": ("six-mwi", K60S, 1321236, 30000000, {"limp": "merged"}), "odd25": (ODD, K60S, 1321237, 30000000, {})},
        "strangers": (1321245, ("mwi25", "odd25"), 20000, 10), "weak": (1321246, tuple(KINDS), 8000, 8),
        "think": (1321247, ("mwi25", "odd25"), 240, 24), "think-weak": (1321248, tuple(KINDS), 120, 12), "thinker": THINK, "attack": (1321249, {"fcpa6": 100000, "wide-t": 8000})}}
MAY_BE_MISSING = {"two-100": "TWO100", "five": "FIVE"}      # an arm that is only shown beside the others when it isn't the base: without its file the rows are played without it
for _b in BOOKS.values():
    _b["arms"] = tuple(a for a in _b["arms"] if a == _b["base"] or a not in MAY_BE_MISSING or E(MAY_BE_MISSING[a]))
PRACTICE = 1321256
JUDGE = E("JUDGE")
ONLY = E("ONLY")
ROWS = f"{L}/check-rows" + ("-try" if TRY else "")


def path(b, file):
    p = b["files"][file]
    if TRY and E("STAND") and not (p[0] and os.path.exists(p[0])):
        return E("STAND"), E("STANDCARDS", K200)
    if not p[0] or not p[1] or not os.path.exists(p[0]):
        sys.exit(f"{file}: the file isn't there ({p[0]})")
    return p


def name(b, file, tables=True):
    p, groups = path(b, file)
    return f"blueprint:{p}?tables={groups}&{READ}&map=1" if tables else f"blueprint:{p}?{READ}"


def sizes(b, step):
    """cards, tables, how much a table, pieces: tiny with practice cards for a try"""
    cards, tables, n, pieces = b[step]
    return (PRACTICE, tables, 2 if step.startswith("think") else 40, 2) if TRY else (cards, tables, n, pieces)


def run(out, *words, made=False):
    if os.path.exists(out) and os.path.getsize(out):
        return
    with open(out + ".part", "w") as f, open(out + ".err", "w") as err:
        code = subprocess.run([str(w) for w in words], stdout=f, stderr=err).returncode
    if code:
        sys.exit(f"{os.path.basename(out)} FAILED ({code}): " + open(out + ".err").read()[-400:])
    os.replace(out + (".made" if made else ".part"), out)


def said(text):
    with open(f"{L}/check-steps.txt", "a") as f:
        print(time.strftime("%FT%TZ", time.gmtime()), text, file=f)
    print(text, flush=True)


def train(book):
    if not os.path.exists(f"{K60S}/flop.abs"):
        subprocess.run([f"{E('BIN')}/abstraction-build", "build", "--buckets", "60", "--seed", "1321232", "--threads", T, "--out", K60S + ".part"], stdout=open(K60S + ".txt", "w"), stderr=subprocess.STDOUT, check=True)
        os.replace(K60S + ".part", K60S)
    b = BOOKS[book]
    for n, (menu, groups, seed, rounds, more) in b["train"].items():
        if os.path.exists(f"{L}/{n}.bps"):
            continue
        rounds, seed = (40000, PRACTICE) if TRY else (rounds, seed)
        step = rounds * 318 // 40000
        json.dump({"spec": {"players": b["chairs"], "stack_bb": b["blinds"], "menu": menu, "abstraction": groups, **more,
                            "training": {"seed": seed, "threads": int(T), "compact_scale": 100.0, "regret_floor": -3100000.0, "linear": [step, 40 * step], "dense": {}, "every_hand": True, "hands_per_deal": 128}},
                   "until": rounds, "strategies": {"at": [rounds // 2]}, "every_minutes": 30, "report_minutes": 5, "streamed_export": True, "stage_prefix": n, "written_first": True}, open(f"{L}/{n}.json", "w"))
        os.makedirs(f"{L}/{n}", exist_ok=True)
        go_on = ["--resume"] if os.path.exists(f"{L}/{n}/checkpoint.ckpt") else []
        subprocess.run([f"{E('BIN')}/trainer", "--config", f"{L}/{n}.json", "--checkpoint-dir", f"{L}/{n}", *go_on], stdout=open(f"{L}/{n}.jsonl", "a"), stderr=open(f"{L}/{n}.err", "a"), check=True)
        os.replace(f"{L}/{n}/strategy.bps", f"{L}/{n}.bps")
        subprocess.run(["rm", "-r", f"{L}/{n}"], check=True)
        said(f"trained {n}")


def play(book, step):
    b, bin_ = BOOKS[book], E("BIN")
    table = lambda t: (t, KINDS[t]) if t in KINDS else ("strong:" + name(b, t), 1316601)      # noqa: E731
    # Not `--stacks 50`: that deals six stacks, also with two chairs. `exam play` then stops, and `forks` goes on at a wrong table where the book is lost
    seats = ("--chairs", b["chairs"], "--stacks", "seats:" + ",".join([str(b["blinds"])] * b["chairs"]), "--threads", T)
    os.makedirs(ROWS, exist_ok=True)
    if step in ("strangers", "weak"):
        cards, tables, n, pieces = sizes(b, step)
        for k, t in enumerate(tables):
            for p in range(pieces):
                run(f"{ROWS}/{book}-{step}-{t}-{p:03}.json", f"{bin_}/trainer", "exam", "play", "--seed", table(t)[1], "--table", table(t)[0], "--stream", cards,
                    "--arms", ",".join(name(b, a) for a in b["arms"]), "--sessions", n // pieces, "--first", k * 1000000 + p * (n // pieces), *seats)
    elif step in ("think", "think-weak"):
        cards, tables, n, pieces = sizes(b, step)
        for p in range(pieces):                 # both files and all tables in turn: a stop leaves pairs
            for k, t in enumerate(tables):
                for a in ([ONLY] if ONLY else (JUDGE or book, b["base"])):
                    run(f"{ROWS}/{book}-{step}-{t}-{a}-{p:03}.jsonl", f"{bin_}/examples/forks", "--plain", name(b, a), "--arms", f"over:{b['thinker']}@{name(b, a)}", "--seed", cards, "--table", table(t)[0], "--players", table(t)[1],
                        "--ways", "own,all", "--whole-from", 20 if b["chairs"] == 6 else 10, "--pairs", 300, "--hands", 5 if TRY else 100, "--first", k * 100000 + p * (n // pieces), "--count", n // pieces, "--each", "no", *seats)
    elif step in b["attack"][1]:
        for a in ([ONLY] if ONLY else (JUDGE or book, b["base"])):
            out = f"{ROWS}/{book}-{step}-{a}.csv"
            run(out, f"{bin_}/trainer", "lbr6", "--against", name(b, a, False), "--settings", step, "--players", b["chairs"], "--deals", (200 if step == "fcpa6" else 6) if TRY else b["attack"][1][step], "--seed", PRACTICE if TRY else b["attack"][0],
                "--threads", T, "--tables", path(b, a)[1], "--play", name(b, a, False), "--stack-bb", b["blinds"], "--out", out + ".json", "--deal-rows", out + ".made", made=True)
    elif step == "menu" and "menu" in b:         # `two-50` in one chair, the small book in the other, twice on fresh cards. Two chairs, so the other's figure is the same with the sign turned
        both, n, pieces = ((PRACTICE, PRACTICE + 1), 40, 2) if TRY else b["menu"]
        for cards in both:
            for p in range(pieces):
                run(f"{ROWS}/{book}-menu-{cards}-{p:03}.json", f"{bin_}/trainer", "exam", "play", "--seed", 1316601, "--table", "strong:" + name(b, "small-50"), "--stream", cards, "--arms", f"{name(b, book)},{name(b, 'small-50')}",
                    "--sessions", n // pieces, "--first", p * (n // pieces), *seats)
    else:
        sys.exit(f"no step {step} for {book}")
    said(f"played {book} {step}")


# ----- reading: the arithmetic of ../training/free_check/check.py -----

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def together(figures):
    return sum(f[0] for f in figures) / len(figures), math.sqrt(sum(f[1] ** 2 for f in figures)) / len(figures)


def minus(files, sessions, i, j, arms):
    """What arm i wins more than arm j, in one chair on the same cards, and its error"""
    parts = [json.load(open(f)) for f in sorted(files)]
    n = sum(p["sessions"] for p in parts)
    if n != sessions:
        sys.exit(f"{n} of {sessions} sessions. Nothing is read before all are there")
    if any(sum(p["illegal"][a] for p in parts) for a in range(arms)):
        sys.exit("a move that isn't allowed")
    s = [sum(m["sums"][k] for p in parts for m in p["minus"] if (m["a"], m["b"]) == (min(i, j), max(i, j))) for k in (0, 1)]
    m = s[0] / n
    return (m if i < j else -m), math.sqrt((s[1] / n - m * m) / (n - 1))


def plain(book, step, a):
    b = BOOKS[book]
    _, tables, n, _ = sizes(b, step)
    return {t: minus(glob.glob(f"{ROWS}/{book}-{step}-{t}-[0-9]*.json"), n, b["arms"].index(a), b["arms"].index(b["base"]), len(b["arms"])) for t in tables}


def say(what, x):
    print(f"  {what:58} {x[0]:+7.2f} ± {x[1]:.2f}   ({x[0] / x[1] if x[1] else 0:+.1f} errors)")
    return x


def read(book, step):
    b = BOOKS[book]
    base, judged = b["base"], JUDGE or book
    if step == "menu" and "menu" not in b:
        sys.exit(f"no step {step} for {book}")
    print(f"\n{book}: {step}")
    if step in ("strangers", "weak"):
        for a in b["arms"]:
            if a != base:
                f = plain(book, step, a)
                say(f"{a} minus {base}, all tables", together(list(f.values())))
                for t in f:
                    say(f"  {t}", f[t])
    elif step in ("think", "think-weak"):
        _, tables, n, _ = sizes(b, step)
        p, lead, adds = plain(book, "strangers" if step == "think" else "weak", judged), {}, []
        for t in tables:
            x = []
            for a in (judged, base):
                rows = [json.loads(line) for f in sorted(glob.glob(f"{ROWS}/{book}-{step}-{t}-{a}-[0-9]*.jsonl")) for line in open(f)]
                x.append({r["number"]: r["arms"][0]["ways"][2] / r["hands"] for r in rows})
                if len(x[-1]) != n:
                    sys.exit(f"{t}, {a}: {len(x[-1])} of {n} numbers. Nothing is read before all are there")
            more = mean([x[0][k] - x[1][k] for k in x[0]])
            lead[t] = p[t][0] + more[0], math.hypot(p[t][1], more[1])
            adds.append([mean(list(y.values())) for y in x])
        say(f"WITH THE THINKING, {judged} minus {base}, all tables", together(list(lead.values())))
        for t in lead:
            say(f"  {t}", lead[t])
        for i, a in enumerate((judged, base)):
            say(f"the thinking adds to {a}", together([y[i] for y in adds]))
    elif step == "menu":
        both, n, _ = ((PRACTICE, PRACTICE + 1), 40, 2) if TRY else b["menu"]
        for cards in both:
            say(f"two-50 against the small menu's book, cards {cards}", minus(glob.glob(f"{ROWS}/{book}-menu-{cards}-[0-9]*.json"), n, 0, 1, 2))
    else:
        won = []
        for a in (judged, base):
            rows = [x.split(",") for x in open(f"{ROWS}/{book}-{step}-{a}.csv")][1:]
            if not TRY and len(rows) != b["attack"][1][step]:
                sys.exit("not all deals are there")
            won.append([float(r[3]) / float(r[1]) for r in rows])      # all-in equity a hand, in hundredths of a blind: bb/100
            say(f"{step} wins from {a}", mean(won[-1]))
        say(f"{step} wins MORE from {judged}", mean([x - y for x, y in zip(*won)]))


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("train", "play", "read") or sys.argv[2] not in BOOKS or (sys.argv[1] == "train") != (len(sys.argv) == 3):
        sys.exit(__doc__)
    if JUDGE and (sys.argv[2], JUDGE) != ("two-50", "small-50"):
        sys.exit("only small-50 may be judged in two-50's place")
    if ONLY and (sys.argv[1] != "play" or {"strangers", "weak", "menu"} & set(sys.argv[3:])):
        sys.exit("ONLY is for playing the steps whose rows are one book's alone")
    if sys.argv[1] == "train":
        train(sys.argv[2])
    for s in sys.argv[3:]:
        (play if sys.argv[1] == "play" else read)(sys.argv[2], s)
