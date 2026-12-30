"""Is the ruler right? PLAN.md, "The ruler", on practice seeds and small lab files. Standard library only.

    B=LAB/B.bps CARDS=LAB/k10 S=LAB/S.bps S_CARDS=LAB/k10s OUT=folder T=4 python3 ruler.py NAME SESSIONS [FIRST]      # plays, or goes on; then prints
    OUT=folder python3 ruler.py read                                                                                 # prints all that is there

Each line counts one lead in four ways on the same cards: ``apart``, the exam's ruler; ``more``, one chair as the last exams had it, where both bots take notes of the same hands; ``two counts``,
each bot by itself with its forks, as D's and five's exams counted; ``chips``, the plain chips of the two bots' own sessions, where no fork is priced. The last figures are the differences,
with their own errors: the noise that both ways share is gone from them. MORE=1: the one chair too. MEND: a mend for the lab file. PAIRS: how often a changed move is played on (300 in the exam). NAMEs: see WHAT."""
import glob
import json
import os
import subprocess
import sys

import braver as B

K = B.K
OLD, V2 = B.TODAY, "pays=0.19&credit=5&agree=off&bluffs=agree"
# name: table, the two bots (the council's words, or None for the bot without thinking), do they think?, the seed
WHAT = {
    "formula": ("formula", V2, OLD, False, 1320525), "amateur": ("amateur", V2, OLD, False, 1320526), "learned": ("learned", V2, OLD, False, 1320527),
    "formula thinks": ("formula", V2, OLD, True, 1320528), "amateur thinks": ("amateur", V2, OLD, True, 1320529), "learned thinks": ("learned", V2, OLD, True, 1320530),
    "strong thinks": ("strong", V2, OLD, True, 1320531), "D over none, strong": ("strong", OLD, None, True, 1320532), "D over none, formula": ("formula", OLD, None, True, 1320533),
}


def bots(think, a, b):
    cfg = K.settings()
    read = lambda at, cards, how: f"{at}?tables={cards}&read={how}&map=1"
    at, mend = read(os.environ["B"], os.environ["CARDS"], cfg["read"]), os.environ.get("MEND")
    council = lambda words: f"council:{at}" + (f"&patch={mend}?from=1.6" if mend else "") + f"&{cfg['council']}&{words}"
    under = f"over:{cfg['searchers']['D']['search']}@" + (f"patched:blueprint:{at}|{mend}?from=1.6" if mend else f"blueprint:{at}")
    who = lambda words: council(OLD) if words is None else f"both:{council(words)}|{under}" if think else council(words)
    return f"blueprint:{at}", who(a), who(b)


def play(name, sessions, first):
    table, a, b, think, seed = WHAT[name]
    plain, new, old = bots(think, a, b)
    if table == "strong":
        table = f"strong:blueprint:{os.environ['S']}?tables={os.environ['S_CARDS']}&read=never-all-in+near-all-in&map=1"
    to = os.path.join(os.environ["OUT"], f"{name.replace(' ', '-').replace(',', '')}.{first}.jsonl")
    if os.path.exists(to):
        return
    with open(to + ".new", "w") as out:
        subprocess.run([os.path.join(K.ROOT, "engine/target/release/examples/forks"), "--plain", plain, "--arms", ",".join([f"apart:{new} than {old}", new, old] + [f"more:{new} than {old}"] * ("MORE" in os.environ)), "--table", table,
                        "--players", "1316601", "--seed", str(seed), "--hands", "300", "--first", str(first), "--count", str(sessions), "--pairs", os.environ.get("PAIRS", "300"), "--ways", "own", "--threads", os.environ.get("T", "4"),
                        "--whole-from", os.environ.get("WHOLE_FROM", "20"), "--each", "no", "--rivers", os.environ.get("RIVERS", "whole"), *(["--awake", os.environ["AWAKE"]] if "AWAKE" in os.environ else [])], check=True, stdout=out)
    os.replace(to + ".new", to)


def read():
    print("| Lead of | Hands | The ruler (`apart`) | Two counts | Chips | One chair (`more`) | Ruler less two counts | Ruler less chips | One chair less two counts | One hand is off by: ruler, two counts, chips | Core seconds a hand |")
    print("| --- | ---: |" + " ---: |" * 9)
    for name in WHAT:
        rows = [json.loads(x) for f in glob.glob(os.path.join(os.environ["OUT"], f"{name.replace(' ', '-').replace(',', '')}.*.jsonl")) for x in open(f) if x.strip()]
        rows = [r for r in rows if "arms" in r]
        if len(rows) < 2:
            continue
        way, n = lambda i: lambda r: r["arms"][i]["ways"][1], sum(r["hands"] for r in rows)
        apart, two, more, chips = way(0), lambda r: way(1)(r) - way(2)(r), way(3), lambda r: r["arms"][0]["chips"]
        fig, less = lambda get: K.of_sessions(rows, get), lambda a, b: K.of_sessions(rows, lambda r: a(r) - b(r))
        one = lambda get: f"{fig(get).se * n ** 0.5 / 100:.1f}"
        chair = all(len(r["arms"]) == 4 for r in rows)
        z = lambda f: f"{f} (z {f.z:+.1f})"
        print(f"| {name} | {n:,} | {fig(apart)} | {fig(two)} | {fig(chips)} | {fig(more) if chair else ''} | {z(less(apart, two))} | {z(less(apart, chips))} | {z(less(more, two)) if chair else ''} | {one(apart)}, {one(two)}, {one(chips)} | {sum(r['seconds'] for r in rows) / n:.3f} |")


if __name__ == "__main__":
    if sys.argv[1:] != ["read"]:
        if len(sys.argv) not in (3, 4) or sys.argv[1] not in WHAT:
            sys.exit(__doc__ + "\n" + ", ".join(WHAT))
        os.makedirs(os.environ["OUT"], exist_ok=True)
        play(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    read()
