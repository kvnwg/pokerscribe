"""The free check of a book for 50 blinds (README.md here): what one free machine plays, and how it is read. $0.

    L=folder of train.sh BIN=target/release FIVE=five.bps K200=its card groups K60S=the strangers' LAB100=folder python3 check.py play STEP [STEP ...]
    L=folder python3 check.py read STEP [STEP ...]          only what is complete; every figure is read once

Steps: strangers, weak (the plain files); think, think-weak (the thinking over each); fcpa6, wide-t (the attackers); at100, think100 (what a free file lacks at 100 blinds, where both kinds exist).
Every step goes on after a stop. TRY=1: tiny sizes, practice cards, and files of 100 blinds in the place of those that aren't trained yet. Only the standard library."""

import glob
import json
import math
import os
import subprocess
import sys
import time

L = os.environ["L"]
E = os.environ.get
READ = "read=never-all-in+near-all-in+tiny-first"
THINK = "streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"      # our best bot's, ../../../exam/thinker/FROZEN_FIVE.md
KINDS = {"formula": 1316672, "amateur": 1316673, "learned": 1316674}
STRONG = 1316601
FILES = {
    "five": (E("FIVE"), E("K200")), "free50": (f"{L}/free50.bps", f"{L}/k90"), "half": (f"{L}/free50-80500000.bps", f"{L}/k90"), "quarter": (f"{L}/free50-40250000.bps", f"{L}/k90"),
    "mwi50": (f"{L}/mwi50.bps", E("K60S")), "odd50": (f"{L}/odd50.bps", E("K60S")),
    "five60": (f"{E('LAB100')}/longer-60/five/files/five-160.small.bps", f"{E('LAB100')}/longer-60/k60"), "lean100": (f"{E('LAB100')}/files/lean-1.bps", E("K60S")), "third100": (f"{E('LAB100')}/files/third-1.bps", E("K60S")),
}
# step: cards, blinds, the arms (each is held against `five`), tables, sessions of 300 hands or numbers of 100 hands a table, pieces (a piece costs a minute to open the files; the cards of a session or number are the same in any cut)
PLAIN = {
    "strangers": (1320791, 50, ("free50", "five", "half", "quarter"), ("mwi50", "odd50"), 20000, 2),
    "weak": (1320792, 50, ("free50", "five", "half", "quarter"), tuple(KINDS), 8000, 2),
    "at100": (1320796, 100, ("five60", "five"), ("lean100", "third100"), 20000, 2),
}
THOUGHT = {
    "think": (1320793, 50, ("free50", "five"), ("mwi50", "odd50"), 240, 6),
    "think-weak": (1320794, 50, ("free50", "five"), tuple(KINDS), 120, 4),
    "think100": (1320797, 100, ("five60", "five"), ("lean100", "third100"), 480, 8),
}
ATTACK = (1320795, 50, ("free50", "five"), {"fcpa6": 100000, "wide-t": 8000})
if E("TRY"):
    FILES.update(free50=FILES["five60"], half=FILES["five60"], quarter=FILES["five"], mwi50=FILES["lean100"], odd50=FILES["third100"])
    PLAIN = {k: (1320788, *v[1:4], 40, 1) for k, v in PLAIN.items()}
    THOUGHT = {k: (1320788, *v[1:4], 2, 1) for k, v in THOUGHT.items()}
    ATTACK = (1320788, *ATTACK[1:3], {"fcpa6": 200, "wide-t": 6})
ROWS = f"{L}/rows" + ("-try" if E("TRY") else "")


def name(file, tables=True):
    path, groups = FILES[file]
    return f"blueprint:{path}?tables={groups}&{READ}&map=1" if tables else f"blueprint:{path}?{READ}"


def table(t):
    return (t, KINDS[t]) if t in KINDS else ("strong:" + name(t), STRONG)


def run(out, *words, to_file=True):
    if os.path.exists(out) and os.path.getsize(out):
        return
    with open(out + ".part", "w") as f, open(out + ".err", "w") as err:
        code = subprocess.run([str(w) for w in words], stdout=f, stderr=err).returncode
    if code:
        sys.exit(f"{os.path.basename(out)} FAILED ({code}): " + open(out + ".err").read()[-400:])
    if not to_file:
        os.replace(out + ".made", out)
    else:
        os.replace(out + ".part", out)


def play(step):
    rows, b, threads = ROWS, E("BIN"), E("T", "4")
    os.makedirs(rows, exist_ok=True)
    if step in PLAIN:
        cards, blinds, arms, tables, sessions, pieces = PLAIN[step]
        for k, t in enumerate(tables):
            for p in range(pieces):
                each = sessions // pieces
                run(f"{rows}/{step}-{t}-{p:03}.json", f"{b}/trainer", "exam", "play", "--seed", table(t)[1], "--table", table(t)[0], "--stacks", blinds, "--stream", cards,
                    "--arms", ",".join(map(name, arms)), "--sessions", each, "--first", k * 1000000 + p * each, "--threads", threads)
    elif step in THOUGHT:
        cards, blinds, arms, tables, numbers, pieces = THOUGHT[step]
        for p in range(pieces):          # both files and all tables in turn: a stop leaves pairs
            each = numbers // pieces
            for k, t in enumerate(tables):
                for a in arms:
                    run(f"{rows}/{step}-{t}-{a}-{p:03}.jsonl", f"{b}/examples/forks", "--plain", name(a), "--arms", f"over:{THINK}@{name(a)}", "--seed", cards, "--table", table(t)[0], "--players", table(t)[1],
                        "--stacks", blinds, "--ways", "own,all", "--whole-from", 20, "--pairs", 300, "--hands", 100, "--first", k * 100000 + p * each, "--count", each, "--threads", threads, "--each", "no")
    elif step in ATTACK[3]:
        cards, blinds, arms, settings = ATTACK
        for a in arms:
            out = f"{rows}/{step}-{a}.csv"
            run(out, f"{b}/trainer", "lbr6", "--against", name(a, False), "--settings", step, "--players", 6, "--deals", settings[step], "--seed", cards, "--threads", threads, "--tables", FILES[a][1],
                "--play", name(a, False), "--stack-bb", blinds, "--out", out + ".json", "--deal-rows", out + ".made", to_file=False)
    else:
        sys.exit(f"no step {step}")
    with open(f"{L}/steps.txt", "a") as f:
        print(time.strftime("%FT%TZ", time.gmtime()), ("tried" if E("TRY") else "played") + f" {step}", file=f)


# ----- reading -----

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def together(figures):
    return sum(f[0] for f in figures) / len(figures), math.sqrt(sum(f[1] ** 2 for f in figures)) / len(figures)


def plain(step):
    """{table: {arm: what it wins more than `five`, its error}}"""
    _, _, arms, tables, sessions, pieces = PLAIN[step]
    out = {}
    for t in tables:
        parts = [json.load(open(f)) for f in sorted(glob.glob(f"{ROWS}/{step}-{t}-[0-9]*.json"))]
        n = sum(p["sessions"] for p in parts)
        if n != sessions:
            sys.exit(f"{step}, {t}: {n} of {sessions} sessions. Nothing is read before all are there")
        assert not any(sum(p["illegal"][a] for p in parts) for a in range(len(arms))), "a move that isn't allowed"
        five, out[t] = arms.index("five"), {}
        for i, a in enumerate(arms):
            if a != "five":
                lo, hi = min(i, five), max(i, five)
                s = [sum(m["sums"][j] for p in parts for m in p["minus"] if (m["a"], m["b"]) == (lo, hi)) for j in (0, 1)]
                m = s[0] / n
                out[t][a] = (m if i < five else -m, math.sqrt((s[1] / n - m * m) / (n - 1)))
    return out


def thought(step):
    """{table: what the thinking adds to the first file, to `five`, and the first less the second, number by number}"""
    _, _, arms, tables, numbers, _ = THOUGHT[step]
    out = {}
    for t in tables:
        adds = []
        for a in arms:
            rows = [json.loads(x) for f in sorted(glob.glob(f"{ROWS}/{step}-{t}-{a}-[0-9]*.jsonl")) for x in open(f)]
            adds.append({r["number"]: r["arms"][0]["ways"][2] / r["hands"] for r in rows})
            if len(adds[-1]) != numbers:
                sys.exit(f"{step}, {t}, {a}: {len(adds[-1])} of {numbers} numbers. Nothing is read before all are there")
        out[t] = [mean(list(a.values())) for a in adds] + [mean([adds[0][n] - adds[1][n] for n in adds[0]])]
    return out


def say(what, x):
    print(f"  {what:62} {x[0]:+7.2f} ± {x[1]:.2f}   ({x[0] / x[1] if x[1] else 0:+.1f} errors)")


def read(step):
    print(f"\n{step}")
    if step in PLAIN:
        f = plain(step)
        for a in PLAIN[step][2]:
            if a != "five":
                say(f"{a} minus five, ALL TABLES", together([f[t][a] for t in f]))
                for t in f:
                    say(f"  {t}", f[t][a])
    elif step in THOUGHT:
        a = THOUGHT[step][2][0]
        f, p = thought(step), plain({"think": "strangers", "think-weak": "weak", "think100": "at100"}[step])
        lead = {t: (p[t][a][0] + f[t][2][0], math.hypot(p[t][a][1], f[t][2][1])) for t in f}
        say(f"WITH THE THINKING, {a} minus five, ALL TABLES", together(list(lead.values())))
        for t in f:
            say(f"  {t}", lead[t])
        say(f"the thinking adds to {a}", together([f[t][0] for t in f]))
        say("the thinking adds to five", together([f[t][1] for t in f]))
    elif step in ATTACK[3]:
        won = []
        for a in ATTACK[2]:
            rows = [x.split(",") for x in open(f"{ROWS}/{step}-{a}.csv")][1:]
            assert len(rows) == ATTACK[3][step], "not all deals are there"
            won.append([float(r[3]) / float(r[1]) for r in rows])      # all-in equity a hand, in hundredths of a blind: bb/100
            say(f"{step} wins from {a}", mean(won[-1]))
        say(f"{step} wins MORE from {ATTACK[2][0]}", mean([x - y for x, y in zip(*won)]))
    else:
        sys.exit(f"no step {step}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("play", "read"):
        sys.exit(__doc__)
    for s in sys.argv[2:]:
        (play if sys.argv[1] == "play" else read)(s)
